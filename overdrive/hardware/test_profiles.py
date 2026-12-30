"""No hardware changes, XFCE or Docker required."""
import unittest,sys,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'home/.local/share/kinetix/control'))
import hardware as h,engine

class Profiles(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.p=p=Path(d.name)
        self.settings={'/general/box_move':'false'}
        for ctx in [patch.multiple(h,state=p/'policy',backup=p/'backup',active=p/'active',xf=self.xf),
                    patch.multiple(engine,prefs=p/'prefs',active=p/'active')]:
            ctx.start()
            self.addCleanup(ctx.stop)
    def xf(self,*args):
        if args==('-l',):return '\n'.join(self.settings)
        key=args[1]
        if '-r' in args:self.settings.pop(key)
        elif '-s' in args:self.settings[key]=args[-1]
        else:return self.settings[key]
    def test_ranges(self):
        for m,c,g,n in [(2,4,True,'Lite'),(16,1.5,True,'Lite'),(7.8,2,False,'Standard'),
                        (32,16,False,'Standard'),(4,2,True,'Standard'),(7,4,True,'Ultra'),(14,8,True,'Extreme')]:
            self.assertEqual(h.decide(m,c,g)[0],n)
    def test_quota(self):
        (self.p/'cpu.max').write_text('150000 100000')
        (self.p/'memory.max').write_text(str(2**31))
        self.assertEqual(h.size(32*2**30,16,[self.p]),(2,1.5))
    def test_manual_restore(self):
        old=h.read()
        h.apply('Auto',{'recommended':'Lite'})
        self.assertTrue(h.policy()['auto'])
        h.apply('Ultra')
        with patch.object(h,'detect',side_effect=AssertionError):h.login()
        self.assertEqual(h.policy(),{'auto':False,'profile':'Ultra'})
        h.apply('Restore')
        self.assertEqual(h.read(),old)
        self.assertFalse(h.policy()['auto'])
    def test_game(self):
        h.active.touch()
        old=h.read()
        h.apply('Extreme')
        h.login()
        self.assertEqual(old,h.read())
        self.assertFalse(h.state.exists())
    def test_caps(self):
        with patch('shutil.which',return_value='/mock'):
            h.apply('Lite')
            self.assertEqual(engine.command(['game'])[0],['game'])
            engine.save(engine.prefs,{'cap':'120'})
            engine.configure('profile-cap')
            for name,value in h.limits.items():
                h.apply(name)
                self.assertIn('fps_limit='+value,engine.command(['game'])[1]['MANGOHUD_CONFIG'])
            engine.configure('profile-cap')
            self.assertEqual(engine.status()['limit'],'120')
    def test_legacy(self):
        h.save(h.backup,h.read())
        self.assertFalse(h.policy()['auto'])
if __name__=='__main__':unittest.main(verbosity=2)
