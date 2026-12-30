"""Preview the read-only login and lock layouts inside the running KinetiX Lab."""
from pathlib import Path
import subprocess as sp,shutil,tempfile,sys
folder=Path(__file__).resolve().parent
home=folder.parents[1]/'build/kxlab/home'
container='kx-preview-94'
if not home.is_dir():sys.exit('Start the KinetiX Lab preview first.')
with tempfile.TemporaryDirectory(dir=home,prefix='.screen-preview-') as d:
    for n in ('Main.qml','backdrop.jpg','screen.py'):
        shutil.copyfile(folder/n,Path(d)/n)
    print('Open port 6084. Space switches screens. Esc closes the preview.',flush=True)
    dest='/home/gamer/'+Path(d).name+'/screen.py'
    sp.run(['docker','exec','-u','gamer',container,'/usr/bin/python3',dest,'preview'],check=True)
