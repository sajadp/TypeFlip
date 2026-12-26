"""Selection-only paths for Word and rich clipboard owners."""
import ctypes as c
from core.converter import convert

def word_range(handle, check, options):
    from comtypes.automation import IDispatch
    from comtypes.client.dynamic import Dispatch
    obj=c.POINTER(IDispatch)()
    hr=c.windll.oleacc.AccessibleObjectFromWindow(c.c_void_p(handle),-16,
            c.byref(IDispatch._iid_),c.byref(obj))
    if hr or not obj:
        return False
    window=Dispatch(obj)
    selection=window.Selection
    if selection.Type==1:
        raise RuntimeError('empty')
    if selection.Type!=2:
        raise RuntimeError('format')
    r=selection.Range
    raw=r.Text or ''
    text=raw.rstrip('\r\x07')
    if any(ch in text for ch in ('\x07','\x01','\x13')) or r.Fields.Count:
        raise RuntimeError('format')
    if not text:
        raise RuntimeError('empty')
    result=convert(text,**options)
    if result==text:
        raise RuntimeError('same')
    if (selection.Start,selection.End,selection.Text)!=(r.Start,r.End,raw):
        raise RuntimeError('changed')
    r.End=r.End-(len(raw)-len(text))
    check()
    r.Text=result
    return True

def accessible(check,options,send_text,pid):
    from comtypes.client import CreateObject
    from comtypes.gen import UIAutomationClient as a
    automation=CreateObject(a.CUIAutomation,interface=a.IUIAutomation)
    field=automation.GetFocusedElement()
    if field.CurrentProcessId!=pid or field.CurrentIsPassword:
        raise RuntimeError('format')
    pattern=field.GetCurrentPattern(a.UIA_TextPatternId).QueryInterface(a.IUIAutomationTextPattern)
    ranges=pattern.GetSelection()
    if ranges.Length!=1:
        raise RuntimeError('empty')
    text=ranges.GetElement(0).GetText(-1)
    if not text:
        raise RuntimeError('empty')
    if len(text)>1024 or any(ord(x)<32 for x in text):
        raise RuntimeError('format')
    result=convert(text,**options)
    if text==result:
        raise RuntimeError('same')
    if not automation.CompareElements(field,automation.GetFocusedElement()):
        raise RuntimeError('focus')
    again=pattern.GetSelection()
    if again.Length!=1 or again.GetElement(0).GetText(-1)!=text:
        raise RuntimeError('changed')
    check()
    send_text(result)
