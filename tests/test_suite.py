import unittest
from contextlib import nullcontext
from unittest.mock import patch,MagicMock
from core.converter import convert,MAPS
from main import update
import desktop as d

class Conversion(unittest.TestCase):
    def test_basic(self):
        for x in ('sghl','SGHL','Sghl'):
            self.assertEqual(convert(x),'سلام')
        self.assertEqual(convert('سلام'),'sghl')
        self.assertEqual(convert(';'),'ک')
        self.assertEqual(convert('پدر'),r'\nv')
        self.assertEqual(convert('پدر','Persian Standard'),'mnv')
    def test_layouts(self):
        for layout,keys in MAPS.items():
            for key,value in keys.items():
                self.assertEqual(convert(key,layout,'forward',False),value)
                if list(keys.values()).count(value)==1 and value not in ('\u200c','\u200d'):
                    self.assertEqual(convert(value,layout,'back',False),key,(layout,key,value))
    def test_mixed(self):
        rest=' https://example.com\na@b.co\t09123456789 hello `x = 2` C:\\test.txt'
        self.assertEqual(convert('sghl'+rest),'سلام'+rest)
        self.assertEqual(convert('123','Persian Standard','auto'),'۱۲۳')
        self.assertEqual(convert('۱۲۳','Persian Standard','auto'),'123')
        self.assertEqual(convert('می‌روم'),'ld‌v,l')
        self.assertEqual(convert('ghbdtn','Russian'),'привет')
        self.assertEqual(convert('','Persian'),'')
    def test_update(self):
        self.assertFalse(update({'version':'1.0.0'}))
        self.assertTrue(update({'version':'1.10.0'}))
        for x in ('file:///x','http://sajadparvaneh.ir/typeflip/a.exe','https://sajadparvaneh.ir.evil/typeflip/a.exe'):
            with self.assertRaises(ValueError):update({'version':'2.0.0','url':x})

class Transaction(unittest.TestCase):
    def setUp(self):
        self.n=1
        self.dest=(8,9)
        self.old={13:b'old',8:b'image',49152:b'html'}
        self.items=self.old
        self.keys=[]
        self.fail=self.no_copy=self.other=self.changed=False
        self.u=MagicMock()
        self.u.GetAsyncKeyState.return_value=0
        self.u.GetClipboardOwner.return_value=8
        self.u.IsClipboardFormatAvailable.side_effect=lambda fmt:fmt==13
        ctx=patch.multiple(d,u=self.u,seq=lambda:self.n,pid=lambda x:x,
            snapshot=lambda h:(self.n,self.old),opened=lambda h:nullcontext(),send=self.send,
            read=lambda f:self.items[f],replace=self.replace)
        focus=patch.object(d,'target',lambda:self.dest)
        focus.start()
        self.addCleanup(focus.stop)
        ctx.start()
        self.addCleanup(ctx.stop)
        timer=patch.object(d.time,'sleep',lambda _:None)
        timer.start()
        self.addCleanup(timer.stop)
    def replace(self,h,n,items):
        self.assertEqual(n,self.n)
        self.items=items
        self.n+=1
        return self.n
    def send(self,key):
        self.keys.append(key)
        if key=='C' and not self.no_copy:
            self.replace(1,1,{13:'sghl'.encode('utf-16-le')})
            if self.other:self.dest=(8,10)
        if key=='V':
            self.assertEqual(self.items[13].decode('utf-16-le'),'سلام\0')
            if self.fail:raise RuntimeError('paste')
            if self.changed:self.replace(1,self.n,{13:b'new'})
    def run_flip(self):d.flip(1,self.dest,{})
    def test_ok(self):
        self.run_flip()
        self.assertEqual(self.keys,['C','V'])
        self.assertEqual(self.items,self.old)
    def test_stale(self):
        self.no_copy=True
        with self.assertRaisesRegex(RuntimeError,'empty'):self.run_flip()
        self.assertEqual(self.keys,['C'])
    def test_focus(self):
        self.other=True
        with self.assertRaisesRegex(RuntimeError,'focus'):self.run_flip()
        self.assertEqual(self.keys,['C'])
        self.assertEqual(self.items,self.old)
    def test_error(self):
        self.fail=True
        with self.assertRaisesRegex(RuntimeError,'paste'):self.run_flip()
        self.assertEqual(self.items,self.old)
    def test_changed(self):
        self.changed=True
        self.run_flip()
        self.assertEqual(self.items,{13:b'new'})

