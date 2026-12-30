import os,sys,json
from pathlib import Path
os.environ['QT_QUICK_BACKEND']='software'
from PyQt6.QtCore import Qt,QObject,QUrl,QTimer,pyqtSlot,QLockFile
from PyQt6.QtGui import QGuiApplication,QIcon,QRegion,QBitmap,QPainterPath
from PyQt6.QtQuick import QQuickView
from gi.repository import Gio
base=Path(__file__).resolve().parent
app=QGuiApplication(sys.argv)
lock=QLockFile(str(base/'open.lock'))
if '--check' not in sys.argv and not lock.tryLock(0): sys.exit(0)
QIcon.setThemeSearchPaths(['/usr/share/icons','/usr/share/pixmaps']+QIcon.themeSearchPaths())
QIcon.setThemeName('Papirus-Dark' if Path('/usr/share/icons/Papirus-Dark').exists() else 'breeze' if Path('/usr/share/icons/breeze').exists() else 'Adwaita')
icons=base/'icons'
icons.mkdir(exist_ok=True)
def icon(a):
    g=a.get_icon()
    if isinstance(g,Gio.FileIcon):return QUrl.fromLocalFile(g.get_file().get_path()).toString()
    f=icons/(Path(a.get_id()).name+'.png')
    if not f.exists() and isinstance(g,Gio.ThemedIcon):
        for name in list(g.get_names()) + ['application-x-executable','applications-other','folder']:
            pic=QIcon.fromTheme(name).pixmap(48,48)
            if not pic.isNull() and pic.save(str(f)):break
    return QUrl.fromLocalFile(str(f if f.exists() else base/'x.png')).toString()
pins=base/'pins.json'
chosen=json.loads(pins.read_text()) if pins.exists() else ['thunar.desktop','xfce4-terminal.desktop','xfce-settings-manager.desktop','xfce4-taskmanager.desktop']
apps={}
entries=[]
for a in Gio.AppInfo.get_all():
    if not a.get_id() or not a.should_show():continue
    key=a.get_id()
    apps[key]=a
    tags=(getattr(a,'get_categories',lambda:None)() or '').split(';')
    entries.append(dict(name=a.get_display_name(),detail=a.get_description() or a.get_executable(),key=key,icon=icon(a),game='Game' in tags,settings='Settings' in tags))
class Bridge(QObject):
    @pyqtSlot(str,int,result='QVariantList')
    def matches(self,s,tab):
        rows=[dict(e,pin=e['key'] in chosen) for e in entries if [True,e['key'] in chosen,e['game'],e['settings']][tab] and s.strip().casefold() in (e['name']+' '+e['detail']+' '+e['key']).casefold()]
        return sorted(rows,key=lambda e:(not e['name'].casefold().startswith(s.strip().casefold()),not e['pin'],e['name'].casefold()))
    @pyqtSlot(str)
    def toggle(self,key):
        if key in chosen:chosen.remove(key)
        else:chosen.append(key)
        pins.write_text(json.dumps(chosen))
    @pyqtSlot(str,result=str)
    def launch(self,key):
        try:
            if apps[key].launch([],None):QTimer.singleShot(0,app.quit);return ''
        except Exception as error:return str(error)
        return 'Could not start application'
backend=Bridge()
v=QQuickView()
v.setFlags(Qt.WindowType.FramelessWindowHint|Qt.WindowType.Tool|Qt.WindowType.WindowStaysOnTopHint)
v.setColor(Qt.GlobalColor.transparent)
v.rootContext().setContextProperty('bridge',backend)
v.rootContext().setContextProperty('logoUrl',QUrl.fromLocalFile(str(base/'x.png')))
v.engine().quit.connect(app.quit)
v.setSource(QUrl.fromLocalFile(str(base/'Menu.qml')))
if v.status()!=QQuickView.Status.Ready or not entries:sys.exit('Check QML dependencies and desktop entries')
if '--check' in sys.argv:print(len(entries),'desktop applications indexed');sys.exit(0)
screen=app.primaryScreen().geometry()
v.setPosition(round(screen.width()*.09),max(0,screen.height()-v.height()-76))
path=QPainterPath();path.addRoundedRect(0,0,v.width(),v.height(),15,15)
v.setMask(QRegion(path.toFillPolygon().toPolygon()))
v.show();v.raise_();v.requestActivate()
def focus():
    if v.isActive():v.activeChanged.connect(lambda:None if v.isActive() else app.quit())
    else:QTimer.singleShot(200,focus)
focus()
sys.exit(app.exec())
