"""Real Windows clipboard and EDIT control, isolated in a private window station."""
import ctypes as c
import sys,os
sys.path.insert(0,os.getcwd())
from desktop import u,P
import desktop as d

for fn in (u.CreateWindowStationW,u.CreateDesktopW,u.CreateWindowExW):fn.restype=P
station=u.CreateWindowStationW(None,0,0x000F037F,None)
assert station and u.SetProcessWindowStation(P(station)),c.GetLastError()
desk=u.CreateDesktopW('TypeFlipTest',None,None,0,0x000F01FF,None)
assert desk and u.SetThreadDesktop(P(desk)),c.GetLastError()
def edit(text):
    w=u.CreateWindowExW(0,'EDIT',text,0,0,0,200,50,None,None,None,None)
    assert w
    return w
app=edit('')
w=edit('sghl')
d.target=lambda:(w,w)
def send(key):u.SendMessageW(P(w),0x301 if key=='C' else 0x302,0,0)
d.send=send
d.u.GetAsyncKeyState=lambda _:0
fmt=u.RegisterClipboardFormatW('HTML Format')
old={13:'PRIVATE\0'.encode('utf-16-le'),fmt:b'html\0'}
d.replace(app,d.seq(),old)
u.SendMessageW(P(w),0xb1,0,-1)
d.flip(app,(w,w),{})
buf=c.create_unicode_buffer(80)
u.GetWindowTextW(P(w),buf,80)
assert buf.value=='سلام',repr(buf.value)
saved=d.snapshot(app)[1]
assert all(saved[x].startswith(y) for x,y in old.items())
try:d.flip(app,(w,w),{})
except RuntimeError as e:assert str(e)=='empty'
else:raise AssertionError('no selection')
print('Isolated Win32 EDIT + HTML + Unicode + no selection PASS')
