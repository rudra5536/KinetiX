"""Sync only profile files to the isolated Fedora preview on :94."""
import sys,shutil,subprocess as sp
from pathlib import Path
root=Path(__file__).resolve().parents[2]
source=root/'overdrive/home'
dest=root/'build/kxlab/home'
save=root/'build/kxlab/before-hardware'
container='kx-preview-94'
folder='.local/share/kinetix/control'
cmd=['docker','exec','-u','gamer',container,'/usr/bin/python3','-c',"""
import os,sys
from pathlib import Path
for p in Path('/proc').glob('[0-9]*'):
    try:
        if (p/'comm').read_text().strip()!='xfce4-session':continue
        env=dict(v.split('=',1) for v in (p/'environ').read_bytes().decode(errors='replace').split(chr(0)) if '=' in v)
        if env.get('DISPLAY') not in [':94',':94.0'] or not env.get('DBUS_SESSION_BUS_ADDRESS'):continue
    except OSError:continue
    os.execve(sys.executable,[sys.executable,'/home/gamer/.local/share/kinetix/control/'+sys.argv[1]]+sys.argv[2:],env)
sys.exit('No XFCE session on display 94')
"""]
files=[folder+'/'+name for name in ['hardware.py','engine.py','control.py','Control.qml']]
files.append('.config/autostart/kinetix-hardware.desktop')
def main():
    mount=sp.check_output(['docker','inspect','-f','{{range .Mounts}}{{if eq .Destination "/home/gamer"}}{{.Source}}{{end}}{{end}}',container],text=True).strip()
    if Path(mount).resolve()!=dest.resolve() or not (dest/folder/'keyboard.py').exists():
        sys.exit('Expected the existing KinetiX Lab preview on :94.')
    for rel in files:
        if not (save/rel).exists() and (dest/rel).is_file():
            (save/rel).parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(dest/rel,save/rel)
        (dest/rel).parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source/rel,dest/rel)
    for args in [['control.py','--check'],['hardware.py'],['hardware.py','--login'],['control.py','--profiles']]:
        sp.run(cmd+args,check=True)
if __name__=='__main__':main()
