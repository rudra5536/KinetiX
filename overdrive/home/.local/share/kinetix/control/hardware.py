"""Read Linux-visible hardware without privileges. Apply desktop settings once at login."""
from pathlib import Path
import json,os,subprocess,sys,time,re,tempfile,shutil

root=Path(__file__).resolve().parent
state=root/'performance.json'
active=root/'game-active.json'
backup=root/'original.json'
keys=['use_compositing','show_popup_shadow','show_frame_shadow','box_move','box_resize']
profiles={'Lite':[0,0,0,1,1], 'Standard':[0,0,0,0,0], 'Ultra':[1,0,0,0,0], 'Extreme':[1,1,1,0,0]}
limits={'Lite':'30','Standard':'60','Ultra':'90','Extreme':'144'}

def text(p):
    try:return Path(p).read_text(errors='replace').strip()
    except OSError:return ''

def save(path,obj):
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f:json.dump(obj,f)
    os.replace(f.name,path)

def policy():
    if not state.exists():return dict(auto=not backup.exists(),profile='Custom')
    return json.loads(state.read_text())

def size(mem,threads,cgroups):
    budget=float(threads)
    for folder in cgroups:
        limit=text(folder/'memory.max')
        if limit.isdecimal() and int(limit)>0:mem=min(mem,int(limit))
        cpu=text(folder/'cpu.max').split()
        if len(cpu)==2 and all(x.isdecimal() and int(x)>0 for x in cpu):
            budget=min(budget,int(cpu[0])/int(cpu[1]))
    return mem/2**30,budget

def groups():
    base=Path('/sys/fs/cgroup')
    yield base
    for line in text('/proc/self/cgroup').splitlines():
        if not line.startswith('0::/'):continue
        p=base
        for name in Path(line[4:]).parts:
            if name in ('..','/'):break
            p=p/name
            yield p

def cards():
    names=[];usable=False
    vendors={'0x1002':'AMD','0x8086':'Intel','0x10de':'NVIDIA','0x1af4':'VirtIO','0x1b36':'QEMU','0x15ad':'VMware'}
    for path in sorted(Path('/sys/class/drm').glob('card[0-9]*')):
        if not path.name[4:].isdigit():continue
        dev=path/'device'
        driver=(dev/'driver').resolve().name
        name=vendors.get(text(dev/'vendor'),'Graphics')+' '+text(dev/'device')
        slot=dev.resolve().name
        if shutil.which('lspci') and re.fullmatch('[a-fA-F0-9:.]+',slot):
            try:
                line=subprocess.check_output(['lspci','-s',slot],text=True,timeout=2,stderr=subprocess.DEVNULL).strip()
                if ': ' in line:name=line.split(': ',1)[1]
            except (OSError,subprocess.SubprocessError):pass
        names.append(name+' · '+(driver if driver!='driver' else 'driver unknown'))
        for node in (dev/'drm').glob('renderD*'):
            if driver in ('i915','xe','amdgpu','radeon','nouveau','nvidia') and os.access('/dev/dri/'+node.name,os.R_OK|os.W_OK):usable=True
    return ' / '.join(names) or 'No DRM adapter visible',usable

def decide(gib,cpus,gpu):
    # Allow for reserved memory below nominal RAM sizes.
    if gib<3.5 or cpus<2:return 'Lite','Low memory or less than two CPU equivalents.'
    if not gpu:return 'Standard','No supported physical render device accessible.'
    if gib>=14 and cpus>=8:return 'Extreme','At least 14 GiB, 8 CPU equivalents and GPU access.'
    if gib>=7 and cpus>=4:return 'Ultra','At least 7 GiB, 4 CPU equivalents and GPU access.'
    return 'Standard','Conservative settings for this CPU or memory budget.'

def detect():
    model=next((l.split(':',1)[1].strip() for l in text('/proc/cpuinfo').splitlines() if l.startswith('model name') and ':' in l),'Unknown CPU')
    mem=int(text('/proc/meminfo').split('MemTotal:')[1].split()[0])*1024
    threads=len(os.sched_getaffinity(0))
    gib,cpus=size(mem,threads,groups())
    gpu,usable=cards()
    name,reason=decide(gib,cpus,usable)
    return dict(model=model,memory=f'{gib:.1f} GiB',capacity=f'{cpus:g} CPUs',threads=threads,gpu=gpu,render=usable,recommended=name,reason=reason)

def xf(*args):
    return subprocess.check_output(['xfconf-query','-c','xfwm4',*args],text=True,stderr=subprocess.STDOUT,timeout=5).strip()
def read():
    known=xf('-l').splitlines()
    return [xf('-p','/general/'+k) if '/general/'+k in known else None for k in keys]
def write(values):
    if len(values)!=len(keys) or any(x not in [None,'true','false'] for x in values):raise ValueError('Invalid XFCE backup')
    for k,old,v in zip(keys,read(),values):
        if old==v:continue
        p='/general/'+k
        if v is None:xf('-p',p,'-r')
        elif old is None:xf('-p',p,'-n','-t','bool','-s',v)
        else:xf('-p',p,'-s',v)
    if read()!=values:raise RuntimeError('XFCE readback mismatch')

def apply(choice,info=None):
    if active.exists():return 'Game Mode is active. Switch it off to change profiles.'
    if choice=='Restore' and not backup.exists():return 'No saved settings yet.'
    auto=choice=='Auto'
    name=(info or detect())['recommended'] if auto else choice
    before=read()
    if not backup.exists():save(backup,before)
    after=json.loads(backup.read_text()) if name=='Restore' else [str(bool(x)).lower() for x in profiles[name]]
    try:
        write(after)
        save(state,dict(auto=auto,profile='Custom' if name=='Restore' else name))
    except Exception:
        write(before);raise
    return 'Original settings restored. Auto is off.' if name=='Restore' else name+(' applied automatically.' if auto else ' applied. Auto is off.')

def login():
    if not policy()['auto'] or active.exists():return
    for _ in range(30):
        try:
            if subprocess.run(['pgrep','-x','xfwm4'],stdout=subprocess.DEVNULL).returncode==0:
                if policy()['auto']:print(apply('Auto'))
                return
        except subprocess.SubprocessError:pass
        time.sleep(1)
    raise RuntimeError('XFCE unavailable. Kept existing settings.')

if __name__=='__main__':
    if '--login' in sys.argv:login()
    else:print(json.dumps(detect(),indent=2))
