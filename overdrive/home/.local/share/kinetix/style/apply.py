"""Apply XFCE preferences once per user. Preserve subsequent user choices."""
from pathlib import Path
import os,sys,json,subprocess as sp,shutil,time
home=Path.home()
base=Path(__file__).resolve().parent
backup=base/'prior.json'
keys=[('xsettings','/Net/IconThemeName','string','KinetiX'),
      ('xsettings','/Gtk/CursorThemeName','string','KinetiX'),
      ('xsettings','/Gtk/CursorThemeSize','int','32'),
      ('xfce4-notifyd','/theme','string','KinetiX')]
def query(c,*args):
    return sp.run(['xfconf-query','-c',c,*args],capture_output=True,text=True,timeout=10)
def read(c,k):
    r=query(c,'-p',k)
    return r.stdout.strip() if r.returncode==0 else None
def write(c,k,t,v):
    old=read(c,k)
    if old==v:return
    opt=['-r'] if v is None else (['-n','-t',t] if old is None else [])+['-s',v]
    r=query(c,'-p',k,*opt)
    if r.returncode or read(c,k)!=v:raise RuntimeError(k+': '+r.stderr)
def sample():
    if shutil.which('notify-send'):
        result=sp.run(['notify-send','-a','KinetiX','-t','4800','-i','kx-ready','KinetiX Overdrive','Your desktop theme is ready.'],timeout=12)
        if result.returncode==0:
            print('Sent native test notification.');return
    print('No native notification service detected. Showing a GTK sample only.',flush=True)
    import gi
    gi.require_version('Gtk','3.0')
    from gi.repository import Gtk,Gdk,GLib
    p=Gtk.CssProvider()
    p.load_from_path(str(home/'.themes/KinetiX/xfce-notify-4.0/gtk.css'))
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),p,800)
    w=Gtk.Window(type=Gtk.WindowType.POPUP)
    w.set_name('XfceNotifyWindow')
    w.set_keep_above(True)
    box=Gtk.Box(spacing=13);box.set_border_width(16);w.add(box)
    box.add(Gtk.Image.new_from_icon_name('kx-ready',Gtk.IconSize.DIALOG))
    v=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=4);box.add(v)
    for msg,n in [('KinetiX Overdrive','summary'),('Theme preview · Sample notification','body')]:
        l=Gtk.Label(label=msg,xalign=0);l.set_name(n);v.add(l)
    w.show_all();w.move(max(0,Gdk.Screen.width()-w.get_size()[0]-22),22)
    GLib.timeout_add(5000,Gtk.main_quit);Gtk.main()
def main():
    if '--auto' in sys.argv:
        if backup.exists() or (base/'disabled').exists():return
        time.sleep(2)
    if '--test' in sys.argv:sample();return
    if '--undo' in sys.argv:
        if backup.exists():
            for args in json.loads(backup.read_text()):write(*args)
        (base/'disabled').touch()
        print('Saved XFCE preferences restored.');return
    if not backup.exists():backup.write_text(json.dumps([[c,k,t,read(c,k)] for c,k,t,_ in keys]))
    for row in keys:write(*row)
    (base/'disabled').unlink(missing_ok=True)
    print('XFCE confirmed icons, 32 px cursor and notification preferences.',flush=True)
    if '--auto' not in sys.argv:sample()
if __name__=='__main__':main()
