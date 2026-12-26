"""Windows clipboard transaction. Never place a sentinel on the clipboard."""
import ctypes as c
import time
from contextlib import contextmanager
from core.converter import convert

u,k=c.windll.user32,c.windll.kernel32
P=c.c_void_p
for fn in (u.GetForegroundWindow,u.GetClipboardOwner,u.GetClipboardData,u.SetClipboardData,k.GlobalAlloc,k.GlobalLock,k.GlobalSize,k.GlobalFree):
    fn.restype=P
seq=u.GetClipboardSequenceNumber

class Focus(c.Structure):
    _fields_=[('size',c.c_ulong),('flags',c.c_ulong),('active',P),('focus',P),('rest',c.c_byte*48)]

def target():
    info=Focus()
    info.size=c.sizeof(info)
    w=u.GetForegroundWindow()
    if not w or not u.GetGUIThreadInfo(0,c.byref(info)):raise RuntimeError('focus')
    return w,info.focus

def pid(w):
    n=c.c_ulong()
    u.GetWindowThreadProcessId(P(w),c.byref(n))
    return n.value

@contextmanager
def opened(hwnd):
    for _ in range(20):
        if u.OpenClipboard(P(hwnd)):break
        time.sleep(.005)
    else:raise RuntimeError('busy')
    try:yield
    finally:u.CloseClipboard()

def read(fmt):
    h=P(u.GetClipboardData(fmt))
    n=k.GlobalSize(h)
    if not n or n>64*1024**2:raise RuntimeError('format')
    addr=k.GlobalLock(h)
    if not addr:raise RuntimeError('format')
    try:return c.string_at(addr,n)
    finally:k.GlobalUnlock(h)

def snapshot(hwnd):
    with opened(hwnd):
        items={}
        fmt=0
        while (fmt:=u.EnumClipboardFormats(fmt)):
            if fmt in (1,7) and u.IsClipboardFormatAvailable(13):continue
            if fmt in (2,9) and u.IsClipboardFormatAvailable(8):continue
            if fmt not in (1,7,8,13,15,16,17) and fmt<49152:raise RuntimeError('format')
            if fmt>=49152:
                name=c.create_unicode_buffer(256)
                u.GetClipboardFormatNameW(fmt,name,256)
                if name.value in ('DataObject','Ole Private Data','Object Descriptor','Link Source','Embed Source'):
                    raise RuntimeError('format')
            items[fmt]=read(fmt)
            if sum(map(len,items.values()))>64*1024**2:raise RuntimeError('format')
        return seq(),items

def replace(hwnd,expected,items):
    blocks={}
    try:
        for fmt,data in items.items():
            h=blocks[fmt]=P(k.GlobalAlloc(0x42,len(data)))
            p=k.GlobalLock(h)
            if not p:raise RuntimeError('memory')
            c.memmove(p,data,len(data))
            k.GlobalUnlock(h)
        with opened(hwnd):
            if seq()!=expected:raise RuntimeError('changed')
            if not u.EmptyClipboard():raise RuntimeError('busy')
            for fmt,h in blocks.items():
                if not u.SetClipboardData(fmt,h):raise RuntimeError('write')
                blocks[fmt]=None
        return seq()
    finally:
        for h in blocks.values():
            if h:k.GlobalFree(h)

class Input(c.Structure):
    _fields_=[('type',c.c_uint),('vk',c.c_ushort),('scan',c.c_ushort),('flags',c.c_uint),('time',c.c_uint),('extra',P),('pad',c.c_byte*8)]
# INPUT union is pointer aligned on x64
class Key(c.Structure):
    _fields_=Input._fields_[1:]
class Event(c.Structure):
    _fields_=[('type',c.c_uint),('key',Key)]
def send(letter):
    events=(Event*4)(*(Event(1,Key(v,0,f)) for v,f in [(17,0),(ord(letter),0),(ord(letter),2),(17,2)]))
    if u.SendInput(4,events,c.sizeof(Event))!=4:raise RuntimeError('keys')

def send_text(value):
    data=value.encode('utf-16-le')
    units=(c.c_ushort*(len(data)//2)).from_buffer_copy(data)
    events=(Event*(len(units)*2))(*(Event(1,Key(0,v,flag)) for v in units for flag in (4,6)))
    if u.SendInput(len(events),events,c.sizeof(Event))!=len(events):
        raise RuntimeError('keys')

def window_class(w):
    buf=c.create_unicode_buffer(128)
    u.GetClassNameW(P(w),buf,128)
    return buf.value

def flip(hwnd,dest,options):
    for _ in range(100):
        if not any(u.GetAsyncKeyState(v)&32768 for v in (16,17,18,91,92)):break
        time.sleep(.01)
    else:raise RuntimeError('keys')
    def check():
        if target()!=dest:raise RuntimeError('focus')
    check()
    if window_class(dest[1])=='_WwG':
        import selection,comtypes
        comtypes.CoInitialize()
        try:
            if selection.word_range(dest[1],check,options):
                return
        finally:
            comtypes.CoUninitialize()
    try:
        before,old=snapshot(hwnd)
    except RuntimeError as err:
        if str(err)!='format':
            raise
        import selection,comtypes
        comtypes.CoInitialize()
        try:
            return selection.accessible(check,options,send_text,pid(dest[0]))
        except RuntimeError:
            raise
        except Exception:
            raise RuntimeError('format') from None
        finally:
            comtypes.CoUninitialize()
    check()
    if seq()!=before:raise RuntimeError('changed')
    send('C')
    for _ in range(75):
        time.sleep(.01)
        if seq()!=before:break
    else:raise RuntimeError('empty')
    with opened(hwnd):
        if not u.GetClipboardOwner() or pid(u.GetClipboardOwner())!=pid(dest[0]):raise RuntimeError('changed')
        current=seq()
    try:
        check()
        with opened(hwnd):
            if seq()!=current:raise RuntimeError('changed')
            if any(u.IsClipboardFormatAvailable(u.RegisterClipboardFormatW(name)) for name in
                   ('MSDEVLineSelect','VisualStudioEditorOperationsLineCutCopyClipboardTag')):
                raise RuntimeError('empty')
            if any(u.IsClipboardFormatAvailable(u.RegisterClipboardFormatW(name))
                   for name in ('Biff8','Biff12','XML Spreadsheet')):
                raise RuntimeError('cell')
            if not u.IsClipboardFormatAvailable(13):raise RuntimeError('empty')
            text=read(13).decode('utf-16-le',errors='replace').split(chr(0))[0]
            current=seq()
        result=convert(text,**options)
        if not text or result==text:raise RuntimeError('same')
        current=replace(hwnd,current,{13:(result+chr(0)).encode('utf-16-le')})
        check()
        if seq()!=current:raise RuntimeError('changed')
        send('V')
        # Keep a grace period for asynchronous paste in browser processes.
        time.sleep(.14)
    finally:
        if seq()==current:replace(hwnd,current,old)
        elif u.GetClipboardOwner()==hwnd:replace(hwnd,seq(),old)
