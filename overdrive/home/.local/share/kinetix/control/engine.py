import os,sys,subprocess,shutil,json,tempfile
from pathlib import Path
import hardware
base=Path(__file__).resolve().parent
prefs=base/'tuning.json'
active=base/'game-active.json'
root=Path.home()
excluded=['libreoffice*','thunderbird*','hexchat','pidgin','transmission-gtk','xfburn','asunder','abiword','gnumeric','gnome-mahjongg','gnome-mines','gnome-sudoku','aisleriot','simple-scan']
shortcuts=['xfce4-mail-reader.desktop','xfce4-web-browser.desktop','xfce4-about.desktop','xfce4-mime-settings.desktop']
def save(dest,obj):
    with tempfile.NamedTemporaryFile(dir=dest.parent,mode='w',delete=False) as tmp:json.dump(obj,tmp)
    os.replace(tmp.name,dest)
def lean():
    subprocess.Popen(['xdg-open','/etc/kinetix/packages.txt'])
    return 'Opening installed package list.'
def cleanup(restore=False):
    folder=Path.home()/'.local/share/applications'
    folder.mkdir(parents=True,exist_ok=True)
    hidden='[Desktop Entry]\nType=Application\nName=KX hidden shortcut\nHidden=true\nX-KinetiX-Cleanup=true\n'
    n=0
    for name in shortcuts:
        file=folder/name
        if file.is_symlink():continue
        if restore:
            if file.exists() and file.read_text()==hidden:file.unlink();n+=1
        elif not file.exists() and (Path('/usr/share/applications')/name).exists():
            with file.open('x') as f:f.write(hidden)
            n+=1
    return str(n)+(' launchers restored.' if restore else ' launchers hidden.')+' Reopen Start.'
def cpus():return sorted(os.sched_getaffinity(0))
def adapters():
    result=['Default']
    for device in sorted(Path('/dev/dri').glob('renderD*')):
        if not os.access(device,os.R_OK|os.W_OK):continue
        path=(Path('/sys/class/drm')/device.name/'device').resolve()
        if (path/'vendor').exists() and (path/'vendor').read_text().strip() in ('0x1002','0x8086') and path.name.count(':')==2:
            result.append('pci-'+path.name.replace(':','_').replace('.','_'))
    return result
def defaults():
    d=dict(cpu='All',gpu='Default',cap='Off',overlay=False,cache=True,feral=False,game='')
    if prefs.exists():d.update(json.loads(prefs.read_text()))
    return d
def fields():
    devices=adapters()
    return dict(cpu=['All','Reserve 1','Half'] if len(cpus())>1 else ['All'],gpu=devices,cap=['Off','Profile','30','60','90','120','144'] if shutil.which('mangohud') else ['Off'])
def status():
    d=defaults();opts=fields()
    for k,v in opts.items():
        if d[k] not in v:d[k]=v[0]
    d['limit']=hardware.limits.get(hardware.policy()['profile'],'Off') if d['cap']=='Profile' else d['cap']
    d.update(cores=len(cpus()),hasGpu=len(opts['gpu'])>1,hasHud=bool(shutil.which('mangohud')),hasFeral=bool(shutil.which('gamemoderun')),enabled=active.exists(),gameName=Path(d['game']).name or 'Choose a Linux executable')
    return d
def configure(k):
    d=defaults();opts=fields()
    if k=='profile-cap':
        if not shutil.which('mangohud'):return 'MangoHud unavailable.'
        if d['cap']=='Profile':d['cap']=d.pop('prior_cap','Off')
        else:
            if hardware.policy()['profile'] not in hardware.profiles:return 'Select a performance profile first.'
            d['prior_cap']=d['cap'];d['cap']='Profile'
    elif k in opts:
        vals=opts[k]
        if len(vals)==1:return 'No alternative detected in this session.'
        d[k]=vals[(vals.index(d[k])+1)%len(vals)] if d[k] in vals else vals[0]
    elif k in ['overlay','cache','feral']:
        if k!='cache' and not shutil.which('mangohud' if k=='overlay' else 'gamemoderun'):return 'Optional tool unavailable.'
        d[k]=not d[k]
    else:raise ValueError(k)
    save(prefs,d)
    return 'Saved for the next game launch.'
def select(path):
    p=Path(path)
    if not p.is_absolute() or not p.is_file() or not os.access(p,os.X_OK):raise ValueError('Choose an executable file, not a shortcut or folder.')
    d=defaults();d['game']=str(p);save(prefs,d)
def command(args):
    d=status()
    if not args:raise ValueError('Choose a game first.')
    cmd=list(args)
    env=os.environ.copy()
    env.pop('QT_QUICK_BACKEND',None)
    if d['gpu']!='Default':env['DRI_PRIME']=d['gpu']
    if d['cache']:env['MESA_SHADER_CACHE_DISABLE']='false'
    else:env['MESA_SHADER_CACHE_DISABLE']='true'
    if d['hasHud'] and (d['overlay'] or d['limit']!='Off'):
        conf=['fps','frametime','cpu_stats','gpu_stats'] if d['overlay'] else ['no_display']
        if d['limit']!='Off':conf.append('fps_limit='+d['limit'])
        env['MANGOHUD_CONFIG']=','.join(conf)
        cmd=['mangohud']+cmd
    if d['feral'] and d['hasFeral']:cmd=['gamemoderun']+cmd
    ids=cpus()
    if d['cpu']!='All':
        if not shutil.which('taskset'):raise ValueError('taskset unavailable')
        ids=ids[:-1] if d['cpu']=='Reserve 1' else ids[:max(1,len(ids)//2)]
        cmd=['taskset','-c',','.join(map(str,ids))]+cmd
    return cmd,env
def start():
    game=defaults()['game']
    if not game:raise ValueError('Choose a game first.')
    select(game)
    cmd,env=command([game])
    with (base/'game.log').open('ab') as log:
        p=subprocess.Popen(cmd,cwd=Path(game).parent,env=env,start_new_session=True,stdout=log,stderr=log)
    return 'Started process '+str(p.pid)+'. Output saved to game.log.'
if __name__=='__main__':
    if sys.argv[1:]==['--kx-lean']:
        try:print(lean())
        except (ValueError,OSError) as e:print('Lean recipe skipped:',e)
        sys.exit()
    if len(sys.argv)<2:sys.exit('Usage: kx-play /path/to/game [args...]')
    cmd,env=command(sys.argv[1:])
    os.execvpe(cmd[0],cmd,env)
