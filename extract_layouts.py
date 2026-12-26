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
    # KBDTABLES.pusVSCtoVK on Windows x64. Turkish F assigns
    # different virtual keys to the same physical scan codes.
    vk_by_scan=c.cast(desc()[6],c.POINTER(c.c_ushort))
    count=c.c_ubyte.from_address(c.addressof(desc().contents)+56).value
    return {i:keys[vk_by_scan[i]&255] for i in range(min(count,57))
            if (vk_by_scan[i]&255) in keys}

us=layout('kbdus')
layouts={}
for label,name in zip(['Persian','Persian Standard','Arabic 101','Russian','Turkish Q','Turkish F','Ukrainian','Greek','Hebrew'],['kbdfa','kbdfar','kbda1','kbdru','kbdtuq','kbdtuf','kbdur','kbdhe','kbdheb']):
    out=layouts[label]={}
    for vk,pair in layout(name).items():
        if vk in us and vk in (*range(2,14),*range(16,28),*range(30,42),*range(43,54)):
            for a,b in zip(us[vk],pair):
                if 33<=ord(a)<=126 and ord(b)<0xf000:
                    out[a]=b

    print(label,len(out))
Path('extension/layouts.json').write_text(json.dumps(layouts,ensure_ascii=False,indent=2),encoding='utf8')
