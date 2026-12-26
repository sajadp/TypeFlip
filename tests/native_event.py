import os,sys,time
sys.path.insert(0,os.getcwd())
sys.argv.append('--smoke')
import main as m
app=m.QApplication(sys.argv)
win=m.Window()
win.bind('Ctrl + Alt + J')
assert win.active
events=[]
m.target=lambda:(1,2)
m.flip=lambda *a:events.append(a)
for i in range(2):assert m.u.PostMessageW(m.P(win.hwnd),0x312,1,0)
for _ in range(30):
    app.processEvents()
    time.sleep(.01)
assert len(events)==1 and win.o['count']==1,(events,win.o)
win.toggle()
assert m.u.PostMessageW(m.P(win.hwnd),0x312,1,0)
app.processEvents()
assert len(events)==1
win.toggle()
assert win.active
win.unbind()
print('Native event, duplicate guard, counter, pause and resume passed')
