import ctypes as c,json,os
from pathlib import Path

def layout(name):
    dll=c.WinDLL(os.path.join(os.environ['SystemRoot'],'System32',name+'.dll'))
    desc=dll.KbdLayerDescriptor
    desc.restype=c.POINTER(c.c_void_p)
    table=desc()[1]
    keys={}
    while (ptr:=c.c_void_p.from_address(table).value):
        size=c.c_ubyte.from_address(table+9).value
        while (vk:=c.c_ubyte.from_address(ptr).value):
            pair=c.string_at(ptr+2,4).decode('utf-16-le')
            if vk!=255:
                keys[vk]=pair
            ptr+=size
        table+=16
    return keys

us=layout('kbdus')
layouts={}
for label,name in zip(['Persian','Persian Standard','Arabic 101','Russian'],['kbdfa','kbdfar','kbda1','kbdru']):
    out=layouts[label]={}
    for vk,pair in layout(name).items():
        if vk in us and (48<=vk<=90 or 186<=vk<=222 or vk==32):
            for a,b in zip(us[vk],pair):
                if 33<=ord(a)<=126 and ord(b)<0xf000:
                    out[a]=b
            if vk==32: print(label,repr(pair))
    print(label,len(out),out)
Path('extension/layouts.json').write_text(json.dumps(layouts,ensure_ascii=False,indent=2),encoding='utf8')
