from comtypes.client import GetModule
GetModule('UIAutomationCore.dll')
a=Analysis(['main.py'],hiddenimports=['comtypes.gen.UIAutomationClient','comtypes.gen.stdole'],datas=[('icon.ico','.'),('extension/layouts.json','extension')])
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,a.binaries,a.datas,[],name='TypeFlip-1.2.1',console=False,icon='icon.ico',upx=False,version='version.txt')
