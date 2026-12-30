"""Read the X11 lock modifier and clear it only when set, on the preview display."""
import ctypes as c,os,sys
from pathlib import Path
class State(c.Structure):
    _fields_=[('group',c.c_ubyte),('locked_group',c.c_ubyte),('base_group',c.c_ushort),('latched_group',c.c_ushort)]+[(n,c.c_ubyte) for n in 'mods base_mods latched_mods locked_mods compat_state grab_mods compat_grab_mods lookup_mods compat_lookup_mods'.split()]+[('ptr_buttons',c.c_ushort)]
def caps(clear=False):
    if not os.environ.get('DISPLAY'):return 'Unavailable'
    lib=c.CDLL('libX11.so.6')
    ptr=c.c_void_p
    lib.XOpenDisplay.argtypes=[c.c_char_p];lib.XOpenDisplay.restype=ptr
    lib.XkbGetState.argtypes=[ptr,c.c_uint,c.POINTER(State)]
    lib.XkbLockModifiers.argtypes=[ptr,c.c_uint,c.c_uint,c.c_uint]
    lib.XSync.argtypes=[ptr,c.c_int];lib.XCloseDisplay.argtypes=[ptr]
    d=lib.XOpenDisplay(None)
    if not d:return 'Unavailable'
    try:
        s=State()
        if lib.XkbGetState(d,256,c.byref(s))!=0:return 'Unavailable'
        if clear and s.locked_mods & 2:
            if not lib.XkbLockModifiers(d,256,2,0):return 'Unavailable'
            lib.XSync(d,0)
            if lib.XkbGetState(d,256,c.byref(s))!=0:return 'Unavailable'
        return 'On' if s.locked_mods&2 else 'Off'
    finally:lib.XCloseDisplay(d)
if __name__=='__main__':
    if '--auto' in sys.argv and Path(__file__).with_name('auto-off').exists():sys.exit()
    state=caps(True)
    if '--auto' not in sys.argv:print('XFCE Caps Lock:',state)
