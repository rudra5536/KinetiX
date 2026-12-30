import json,os,re,shutil,subprocess as sp,sys,time
import xml.etree.ElementTree as ET
from pathlib import Path
base=Path(__file__).resolve().parent
home=Path.home()
cfg=home/'.config'
app=home/'.local/share/kinetix/float'
saved=base/'saved.json'
ids=list(range(730,739))
def run(*args):
    return sp.check_output(args,text=True,timeout=20).strip()
def q(*args):return run('xfconf-query','-c','xfce4-panel',*args)
def nums(path):
    return [int(n) for n in q('-p',path).splitlines() if n.strip().isdigit()]
def prop(key,t,v):
    a=['-p',key]
    if key not in keys:a+=['-n']
    if isinstance(v,list):a+=['-a']
    else:v=[v]
    for x in v:a+=['-t',t,'-s',str(x)]
    q(*a);keys.add(key)
def layout(w,h):
    xml=ET.parse(base/'layout.xml').getroot()
    def walk(node,p=''):
        for c in node.findall('property'):
            k=p+'/'+c.get('name')
            k=k.replace('panel-72','panel-73').replace('plugin-72','plugin-73')
            t=c.get('type');v=c.get('value')
            if t=='array' and k!='/panels':
                vals=c.findall('value')
                yield k,vals[0].get('type'),(ids if k.endswith('/plugin-ids') else ['kx.desktop'])
            elif t not in ('empty','array') and k!='/configver':
                if k.endswith('/position'):v=f'p=0;x={w//2};y={h-41}'
                yield k,t,v
            yield from walk(c,k)
    return list(walk(xml))
def alive():
    return sp.run(['pgrep','-x','xfce4-panel'],stdout=sp.DEVNULL).returncode==0
def start():
    if not alive():
        with (base/'panel.log').open('ab') as f:
            sp.Popen(['xfce4-panel','--disable-wm-check'],start_new_session=True,stdin=sp.DEVNULL,stdout=f,stderr=f)
    time.sleep(2)
    if not alive():raise RuntimeError('See '+str(base/'panel.log'))
def stop():
    if alive():
        run('xfce4-panel','--quit')
        for _ in range(60):
            if not alive():return
            time.sleep(.1)
        raise RuntimeError('Panel still running, cancelled.')
def place(w,h):
    return f'p=0;x={w//2};y={h-41}'
def main():
    global keys
    undo='--undo' in sys.argv
    auto='--auto' in sys.argv
    if auto and (base/'disabled').exists():return
    w,h=map(int,re.search(r'current\s+(\d+)\s+x\s+(\d+)',run('xrandr','--current')).groups())
    keys=set(q('-l').splitlines())
    old=nums('/panels') if '/panels' in keys else []
    if undo:
        if not saved.exists():sys.exit('No previous layout saved')
        prev=json.loads(saved.read_text())
        stop()
        try:
            prop('/panels','int',prev)
            (base/'disabled').touch()
        finally:start()
        return
    if not saved.exists():
        if any(re.match(r'^/(panels/panel-73|plugins/plugin-73[0-8])(/|$)',k) for k in keys):sys.exit('Layout 73 already in use. No changes.')
        saved.write_text(json.dumps(old or [72]))
    if auto and old==[73] and '/panels/panel-73/plugin-ids' in keys and nums('/panels/panel-73/plugin-ids')==ids:
        prop('/panels/panel-73/position','string',place(w,h))
        if not alive():start()
        return
    for name in ['x.png','launcher.py','Menu.qml']:
        if not (app/name).is_file():raise RuntimeError('Missing menu asset '+name)
    print(run(sys.executable,str(app/'launcher.py'),'--check'))
    for i,name,cmd,icon in [(730,'Start','/usr/bin/python3 '+str(app/'launcher.py'),str(app/'x.png')),(731,'Files','thunar','system-file-manager'),(732,'Terminal','xfce4-terminal','utilities-terminal')]:
        path=cfg/f'xfce4/panel/launcher-{i}/kx.desktop'
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(f'[Desktop Entry]\nType=Application\nName={name}\nIcon={icon}\nExec={cmd}\nStartupNotify=false\nTerminal=false\n')
        path.chmod(0o755)
    stop()
    try:
        for row in layout(w,h):prop(*row)
        prop('/plugins/plugin-730/show-label','bool','false')
        prop('/panels','int',[73])
        if nums('/panels')!=[73] or nums('/panels/panel-73/plugin-ids')!=ids:raise RuntimeError('Panel readback mismatch')
        for i in range(730,733):
            if 'kx.desktop' not in q('-p',f'/plugins/plugin-{i}/items'):raise RuntimeError('Launcher readback failed')
        start()
        if nums('/panels')!=[73] or nums('/panels/panel-73/plugin-ids')!=ids:raise RuntimeError('XFCE changed the layout during startup')
        (base/'disabled').unlink(missing_ok=True)
        print('Panel 73 active. Nine items configured. Click the lime X.')
    except BaseException:
        if alive():stop()
        prop('/panels','int',old or [72]);start();raise
if __name__=='__main__':main()
