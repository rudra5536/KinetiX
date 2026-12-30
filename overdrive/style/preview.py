"""Sync only theme files to the isolated Fedora preview on :94."""
import sys,shutil,subprocess as sp
from pathlib import Path
root=Path(__file__).resolve().parents[2]
source=root/'overdrive/home'
dest=root/'build/kxlab/home'
save=root/'build/kxlab/before-style'
container='kx-preview-94'
folder='.local/share/kinetix/style'
cmd=['docker','exec','-u','gamer',container,'/usr/bin/python3','-c',"""
import os,sys
from pathlib import Path
for p in Path('/proc').glob('[0-9]*'):
    try:
        if (p/'comm').read_text().strip()!='xfce4-session':continue
        env=dict(v.split('=',1) for v in (p/'environ').read_bytes().decode(errors='replace').split(chr(0)) if '=' in v)
        if env.get('DISPLAY') not in [':94',':94.0'] or not env.get('DBUS_SESSION_BUS_ADDRESS'):continue
    except OSError:continue
    os.execve(sys.executable,[sys.executable,'/home/gamer/.local/share/kinetix/style/apply.py']+sys.argv[1:],env)
sys.exit('No XFCE session on display 94')
"""]
files=['.local/share/kinetix/control/control.py','.local/share/kinetix/float/launcher.py','.local/share/applications/kinetix-control.desktop','.local/share/applications/kinetix-game.desktop']
def main():
    mount=sp.check_output(['docker','inspect','-f','{{range .Mounts}}{{if eq .Destination "/home/gamer"}}{{.Source}}{{end}}{{end}}',container],text=True).strip()
    if Path(mount).resolve()!=dest.resolve():sys.exit('Unexpected Docker home')
    if '--undo' in sys.argv:
        sp.run(cmd+['--undo'],check=True)
        for rel in files:
            if (save/rel).is_file():shutil.copy2(save/rel,dest/rel)
        return
    if '--test' in sys.argv:sp.run(cmd+['--test'],check=True);return
    for sub in ['.icons/KinetiX','.themes/KinetiX',folder]:
        shutil.copytree(source/sub,dest/sub,dirs_exist_ok=True)
    for rel in files:
        if not (save/rel).exists() and (dest/rel).is_file():
            (save/rel).parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(dest/rel,save/rel)
        shutil.copy2(source/rel,dest/rel)
    sp.run(cmd,check=True)
if __name__=='__main__':main()
