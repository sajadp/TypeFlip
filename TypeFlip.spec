from comtypes.client import GetModule
GetModule('UIAutomationCore.dll')
a=Analysis(['main.py'],excludes=['numpy','matplotlib','pandas','scipy'],hiddenimports=['comtypes.gen.UIAutomationClient','comtypes.gen.stdole'],datas=[('icon.ico','.'),('extension/layouts.json','extension')])
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,a.binaries,a.datas,[],name='TypeFlip-1.3.0',console=False,icon='icon.ico',upx=False,version='version.txt')
