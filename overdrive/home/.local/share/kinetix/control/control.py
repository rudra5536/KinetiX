import os,sys,shutil,subprocess,json,time
from pathlib import Path
os.environ['QT_QUICK_BACKEND']='software'
from PyQt6.QtCore import Qt,QObject,QUrl,QTimer,pyqtSlot,QLockFile
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtQuick import QQuickView
from keyboard import caps
import engine
from PyQt6.QtWidgets import QApplication,QFileDialog
base=Path(__file__).resolve().parent
backup=base/'original.json'
auto=base/'auto-off'
workspace=Path.home()
fields=[('xfwm4','/general/use_compositing'),('xfwm4','/general/show_popup_shadow'),('xfwm4','/general/show_frame_shadow'),('xfwm4','/general/box_move'),('xfwm4','/general/box_resize')]
profiles={'Lite':[False,False,False,True,True],'Balanced':[True,True,True,False,False],'Gaming':[False,False,False,False,False]}
def query(channel,*args):
    return subprocess.run(['xfconf-query','-c',channel,*args],check=True,capture_output=True,text=True,timeout=4).stdout.strip()
def read():
    keys={c:query(c,'-l').splitlines() for c in set(k[0] for k in fields)}
    return [query(c,'-p',p) if p in keys[c] else None for c,p in fields]
def change(values):
    for (c,p),old,v in zip(fields,read(),values):
        if old==v:continue
        if v is None:query(c,'-p',p,'-r')
        elif old is None:query(c,'-p',p,'-n','-t','bool','-s',v)
        else:query(c,'-p',p,'-s',v)
    if read()!=values:raise RuntimeError('Settings readback failed')
def mode():
    state=read()
    for name,values in profiles.items():
        if [str(v).lower() for v in values]==state:return name
    return 'Custom'
def apply(name):
    if name not in profiles and name!='Restore':raise ValueError(name)
    if name=='Restore' and not backup.exists():return 'No saved profile yet.'
    old=read()
    if not backup.exists():backup.write_text(json.dumps(old))
    new=json.loads(backup.read_text()) if name=='Restore' else [str(v).lower() for v in profiles[name]]
    try:change(new)
    except Exception:
        change(old)
        raise
    return 'Original settings restored.' if name=='Restore' else name+' desktop settings applied.'
def notify_mode(enabled):
    if not shutil.which('notify-send'):return
    try:
        subprocess.Popen(['notify-send','-a','KinetiX','-t','3800','-i','kx-game',
                          'Game Mode' if enabled else 'Game Mode off',
                          'Desktop effects disabled.' if enabled else 'Previous window effects restored.'],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except OSError:pass

def sample():
    a=list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
    return sum(a),a[3]+a[4]
class Backend(QObject):
    def __init__(self):
        super().__init__()
        self.prev=sample()
        self.wasActive=engine.active.exists()
        self.name='Custom'
        if '--test' not in sys.argv and '--check' not in sys.argv:
            try:self.name=mode()
            except Exception:self.name='Unknown'
    @pyqtSlot(result='QVariantMap')
    def stats(self):
        if self.wasActive!=engine.active.exists():
            self.wasActive=engine.active.exists()
            try:self.name=mode()
            except Exception:self.name='Unknown'
        now=sample();total=now[0]-self.prev[0]
        cpu=max(0,min(100,round(100*(1-(now[1]-self.prev[1])/total)))) if total else 0
        self.prev=now
        m={s.split(':')[0]:int(s.split()[1])/1048576 for s in Path('/proc/meminfo').read_text().splitlines() if s.startswith(('MemTotal:','MemAvailable:'))}
        ram=m['MemTotal'];used=ram-m['MemAvailable']
        disk=shutil.disk_usage(workspace if workspace.is_dir() else base)
        return dict(tune=engine.status(),cpu=cpu,threads=len(engine.cpus()),ram=round(100*used/ram),mem=f'{used:.1f} / {ram:.1f} GiB',storage=round(100*disk.used/disk.total),free=f'{disk.free/2**30:.1f} GiB free',profile=self.name,caps=caps(),auto=not auto.exists())
    @pyqtSlot(str,result=str)
    def action(self,key):
        try:
            if key=='boost':
                if engine.active.exists():
                    change(json.loads(engine.active.read_text()))
                    engine.active.unlink()
                    self.name=mode()
                    notify_mode(False)
                    return 'Previous window effects restored.'
                before=read()
                engine.save(engine.active,before)
                try:change([str(v).lower() for v in profiles['Gaming']])
                except Exception:
                    change(before);engine.active.unlink();raise
                self.name='Gaming'
                notify_mode(True)
                return 'Game Mode on. Turn it off here to restore your previous effects.'
            if key in ['cpu','gpu','cap','overlay','cache','feral']:return engine.configure(key)
            if key=='choose':
                file,_=QFileDialog.getOpenFileName(None,'Choose a trusted Linux game executable',str(workspace),'All files (*)',options=QFileDialog.Option.DontUseNativeDialog)
                if not file:return 'Selection cancelled.'
                engine.select(file)
                return 'Selected '+file
            if key=='run':return engine.start()
            if key=='separate':
                subprocess.Popen([sys.executable,str(base/'control.py'),'--game'],start_new_session=True)
                return 'Opening Game Mode.'
            if key=='hide':return engine.cleanup()
            if key=='unhide':return engine.cleanup(True)
            if key=='lean':return engine.lean()
            if engine.active.exists() and (key in profiles or key=='Restore'):return 'Turn off Game Mode before switching profiles.'
            if key in profiles or key=='Restore':
                message=apply(key);self.name=mode();return message
            if key=='clear':return 'Caps Lock: '+caps(True)
            if key=='auto':
                if auto.exists():auto.unlink();return 'Automatic unlock enabled.'
                auto.touch();return 'Automatic unlock disabled.'
            commands={'Terminal':['xfce4-terminal','--disable-server'],'Files':['thunar',str(workspace)],'Task Manager':['xfce4-taskmanager'],'Display':['xfce4-display-settings'],'Keyboard':['xfce4-keyboard-settings'],'Appearance':['xfce4-appearance-settings'],'XFCE Settings':['xfce4-settings-manager'],'Wallpaper':['xfdesktop-settings']}
            cmd=commands[key]
            if not shutil.which(cmd[0]):return key+' is unavailable in this session.'
            subprocess.Popen(cmd,start_new_session=True);return 'Opening '+key+'…'
        except Exception as e:return str(e)[:100]
def main():
    if '--retire' in sys.argv:
        if engine.active.exists():
            change(json.loads(engine.active.read_text()));engine.active.unlink()
        print(engine.cleanup(True))
        return
    if '--restore-only' in sys.argv:
        if backup.exists():print(apply('Restore'))
        return
    app=QApplication(sys.argv)
    app.setApplicationName('KinetiX Game Mode' if '--game' in sys.argv else 'KinetiX Control Center')
    backend=Backend()
    v=QQuickView()
    v.setTitle('KinetiX Game Mode' if '--game' in sys.argv else 'KinetiX Control Center')
    v.rootContext().setContextProperty('gameApp','--game' in sys.argv)
    from PyQt6.QtGui import QIcon
    v.setIcon(QIcon(str(base/'x.png')))
    v.rootContext().setContextProperty('core',backend)
    v.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
    v.setSource(QUrl.fromLocalFile(str(base/'Control.qml')))
    if v.status()!=QQuickView.Status.Ready:sys.exit('QML unavailable')
    if '--check' in sys.argv:
        v.setSource(QUrl())
        return
    from PyQt6.QtCore import QSize
    v.setMinimumSize(QSize(940,612))
    v.show()
    if '--test' in sys.argv:
        def snap(i):
            v.rootObject().setProperty('page',i)
            QTimer.singleShot(180,lambda:v.grabWindow().save('/tmp/center'+str(i)+'.png'))
        for n in range(6):QTimer.singleShot(1700+n*500,lambda n=n:snap(n))
        QTimer.singleShot(4900,app.quit)
    sys.exit(app.exec())
if __name__=='__main__':main()
