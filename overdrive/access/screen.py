#!/usr/bin/python3
"""Qt preview and X11 lock background. i3lock alone handles authentication."""
import os,sys,subprocess,tempfile,re,shutil
from pathlib import Path
folder=Path(__file__).resolve().parent
mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
if mode not in ('preview','lock','check'):sys.exit('Use preview, check or lock')
if mode=='lock':
    import pwd
    if pwd.getpwuid(os.getuid()).pw_name=='gamer' or Path('/run/initramfs/livedev').exists():
        sys.exit('Live session: locking disabled. Use kx-screens to preview.')
    if not os.getenv('DISPLAY') or os.environ.get('XDG_SESSION_TYPE')!='x11':
        sys.exit('KinetiX Lock requires an XFCE X11 session.')
    if not shutil.which('i3lock'):sys.exit('i3lock unavailable')
    dims=re.search(r'current\s+(\d+)\s+x\s+(\d+)',subprocess.check_output(['xrandr','--current'],text=True))
    if not dims:sys.exit('Cannot read display dimensions')
    width,height=map(int,dims.groups())
if mode!='preview':os.environ['QT_QPA_PLATFORM']='offscreen'
os.environ['QT_QUICK_BACKEND']='software'
from PyQt6.QtCore import Qt,QUrl,QSize,QEvent,QObject
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtQuick import QQuickView
app=QGuiApplication(sys.argv[:1])
v=QQuickView()
v.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
v.setSource(QUrl.fromLocalFile(str(folder/'Main.qml')))
if v.status()!=QQuickView.Status.Ready or not v.rootObject().property('demo'):
    sys.exit('Preview failed to load in demo mode')
def toggle():
    v.rootObject().setProperty('locked',not v.rootObject().property('locked'))
class Keys(QObject):
    def eventFilter(self,obj,e):
        if e.type()==QEvent.Type.KeyPress:
            if e.key()==Qt.Key.Key_Escape:app.quit();return True
            if e.key()==Qt.Key.Key_Space:
                if not e.isAutoRepeat():toggle()
                return True
        return False
if mode=='preview':
    keys=Keys();app.installEventFilter(keys)
    area=app.primaryScreen().availableGeometry()
    w=min(1152,int(area.width()*.9),int(area.height()*1.48))
    v.resize(w,round(w*9/16))
    v.setTitle('KinetiX preview   •   Space switches screens   •   Esc closes')
    v.show()
    sys.exit(app.exec())
def capture(w,h):
    v.resize(w,h);v.show()
    for _ in range(5):app.processEvents()
    image=v.grabWindow()
    if image.isNull() or image.size()!=QSize(w,h):sys.exit('Cannot render screen')
    return image
if mode=='check':
    capture(1280,720);toggle();capture(1024,768)
    print('KX_SCREEN_RENDER_OK')
    sys.exit(0)
toggle()
with tempfile.TemporaryDirectory() as d:
    png=str(Path(d)/'lock.png')
    if not capture(width,height).save(png):sys.exit('Could not create the lock background')
    sys.exit(subprocess.call(['/usr/bin/i3lock','--nofork','--ignore-empty-password','--image',png]))
