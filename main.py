from core.languages import LANGS,LABELS,SAMPLES,system_language,default_layout
import comtypes
import sys,os,json,threading,winreg,webbrowser,urllib.request,re,logging
from pathlib import Path

from PyQt6.QtWidgets import (QApplication,QWidget,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,
 QComboBox,QCheckBox,QLineEdit,QSystemTrayIcon,QMenu,QTabWidget,QFormLayout,QMessageBox)
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt,QTimer,pyqtSignal
from ctypes.wintypes import MSG
from desktop import u,k,c,P,target,flip
from core.converter import MAPS,convert

VERSION='1.3.0'
ROOT=Path(__file__).resolve().parent
HOME=Path(os.environ['APPDATA'])/'TypeFlip'
RUN=r'Software\Microsoft\Windows\CurrentVersion\Run'
BASE='https://sajadparvaneh.ir/typeflip/'
KEYS={'Ctrl + Space':(2,32),'Ctrl + Alt + F':(3,70),'Ctrl + Shift + F':(6,70),
      'Alt + Space':(1,32),'Ctrl + Alt + J':(3,74),'Ctrl + Shift + Space':(6,32)}
MODES=['smart','auto','forward','back']
SYSTEM=system_language()
DEFAULT=dict(layout=default_layout(SYSTEM),mode='smart',caps=True,light=False,lang='auto',notify=True,count=0,key=next(iter(KEYS)))
SMOKE='--smoke' in sys.argv

def config():
    try:
        data=json.loads((HOME/'preferences.json').read_text('utf8'))
        if 'lang' not in data and data.get('en') is True:
            data['lang']='en'
        opts={key:data.get(key,val) for key,val in DEFAULT.items()}
        if all(type(opts[x])==type(DEFAULT[x]) for x in DEFAULT) and opts['lang'] in LANGS and opts['layout'] in MAPS and opts['key'] in KEYS and opts['mode'] in MODES:return opts
    except (OSError,ValueError,AttributeError):pass
    return DEFAULT.copy()

def startup(on=None):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,RUN,0,winreg.KEY_READ if on is None else winreg.KEY_SET_VALUE) as key:
        try:
            if on is None:return bool(winreg.QueryValueEx(key,'TypeFlip')[0])
            if on:
                cmd=f'"{sys.executable}"'
                if not getattr(sys,'frozen',False):cmd+=f' "{__file__}"'
                winreg.SetValueEx(key,'TypeFlip',0,winreg.REG_SZ,cmd+' --hidden')
            else:winreg.DeleteValue(key,'TypeFlip')
        except FileNotFoundError:return False

def update(data):
    version=data['version']
    link=data.get('url',BASE+'TypeFlip.exe')
    if not re.fullmatch(r'\d{1,4}\.\d{1,4}\.\d{1,4}',version) or not re.fullmatch(r'https://sajadparvaneh\.ir/typeflip/[\w.-]+\.exe',link):raise ValueError
    if tuple(map(int,version.split('.')))>tuple(map(int,VERSION.split('.'))):return link
    return ''

class Window(QWidget):
    done=pyqtSignal(str)
    checked=pyqtSignal(str)
    def __init__(self):
        super().__init__()
        self.o=DEFAULT.copy() if SMOKE else config()
        self.busy=self.paused=False
        self.active=None
        
        self.hwnd=int(self.winId())
        self.setWindowTitle('TypeFlip   •   '+VERSION)
        self.setMinimumWidth(460)
        self.tray=QSystemTrayIcon(self.windowIcon(),self)
        self.tray.activated.connect(lambda why:self.reveal() if why==QSystemTrayIcon.ActivationReason.DoubleClick else None)
        self.done.connect(self.finish)
        self.checked.connect(self.updated)
        self.root=QVBoxLayout(self)
        self.root.setContentsMargins(24,20,24,18)
        self.build()
        if not SMOKE:
            self.tray.show()
            self.bind(self.o['key'])

    @property
    def language(self):
        return SYSTEM if self.o['lang']=='auto' else self.o['lang']
    def tr2(self,fa,en):
        if self.language=='fa':return fa
        return LABELS.get(en,{}).get(self.language,en)
    def save(self):
        if SMOKE:return
        try:
            HOME.mkdir(exist_ok=True)
            tmp=HOME/'preferences.tmp'
            tmp.write_text(json.dumps(self.o),'utf8')
            tmp.replace(HOME/'preferences.json')
        except OSError:self.status.setText(self.tr2('ذخیره نشد','Cannot save preferences'))

    def build(self):
        t=self.tr2
        if self.root.count():
            self.root.takeAt(0).widget().deleteLater()
            self.menu.deleteLater()
        panel=QWidget()
        self.root.addWidget(panel)
        box=QVBoxLayout(panel)
        box.setSpacing(14)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight if self.language not in ('fa','ar') else Qt.LayoutDirection.RightToLeft)
        box.addWidget(QLabel('<span style="font-size:27px;font-weight:700;color:#9183ff">TypeFlip</span>   '+VERSION))
        box.addWidget(QLabel(t('متن را انتخاب کنید و میانبر را بزنید.','Select text and press the shortcut.')))
        self.hot=QComboBox()
        self.hot.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.hot.addItems(KEYS.keys())
        self.hot.setCurrentText(self.o['key'])
        self.hot.activated.connect(lambda:self.bind(self.hot.currentText()))
        box.addWidget(self.hot)
        tabs=QTabWidget()
        box.addWidget(tabs)
        def page(name):
            w=QWidget()
            tabs.addTab(w,name)
            f=QFormLayout(w)
            f.setSpacing(12)
            return f
        f=page(t('تبدیل','Convert'))
        def combo(label,values,labels,name):
            cb=QComboBox()
            cb.addItems(labels)
            cb.setCurrentIndex(values.index(self.o[name]))
            cb.activated.connect(lambda i:self.change(name,values[i]))
            f.addRow(label,cb)
        def flag(label,name):
            cb=QCheckBox(label)
            cb.setChecked(self.o[name])
            cb.clicked.connect(lambda v:self.change(name,v))
            f.addRow(cb)
        combo(t('چیدمان','Layout'),list(MAPS),list(MAPS),'layout')
        combo(t('حالت','Mode'),MODES,[t('هوشمند','Smart'),t('کامل','Full'),t('از انگلیسی','From English'),t('به انگلیسی','To English')],'mode')
        flag(t('اصلاح حروف بزرگ ناخواسته در فارسی','Correct accidental capitals in Persian'),'caps')
        self.sample=QLineEdit(SAMPLES[self.o['layout']])
        self.sample.setMaxLength(2048)
        self.out=QLineEdit()
        self.out.setReadOnly(True)
        f.addRow(t('آزمایش','Try'),self.sample)
        f.addRow(t('نتیجه','Result'),self.out)
        self.sample.textChanged.connect(self.preview)
        self.preview()
        f=page(t('تنظیمات','Settings'))
        combo(t('زبان','Language'),list(LANGS),list(LANGS.values()),'lang')
        flag(t('پوسته روشن','Light theme'),'light')
        flag(t('نمایش اعلان','Notifications'),'notify')
        cb=QCheckBox(t('اجرای مخفی با ویندوز','Start hidden with Windows'))
        try:cb.setChecked(startup())
        except OSError:cb.setEnabled(False)
        cb.clicked.connect(lambda on:self.autorun(cb,on))
        f.addRow(cb)
        self.up=QPushButton(t('بررسی نسخه جدید','Check for updates'))
        self.up.clicked.connect(self.check)
        f.addRow(self.up)
        self.status=QLabel()
        self.status.setWordWrap(True)
        box.addWidget(self.status)
        row=QHBoxLayout()
        box.addLayout(row)
        exit_btn=QPushButton(t('خروج','Exit'))
        exit_btn.clicked.connect(self.quit)
        row.addWidget(exit_btn)
        self.pause=QPushButton()
        self.pause.clicked.connect(self.toggle)
        row.addWidget(self.pause)
        hide=QPushButton(t('ادامه در پس‌زمینه','Hide to tray'))
        hide.clicked.connect(self.close)
        row.addWidget(hide)
        self.menu=QMenu(self)
        self.menu.addAction(t('نمایش','Show'),self.reveal)
        self.pauseAction=self.menu.addAction('',self.toggle)
        self.menu.addAction(t('خروج','Exit'),self.quit)
        self.tray.setContextMenu(self.menu)
        self.theme()
        self.refresh()

    def theme(self):
        bg,fg,surface,border=('#f5f6fc','#22243c','#ffffff','#d6d9ea') if self.o['light'] else ('#121426','#eff1ff','#20243b','#393e5e')
        self.setStyleSheet('''
        QWidget {background:%s;color:%s;font: 10pt "Segoe UI";}
        QComboBox,QLineEdit,QPushButton,QTabBar::tab,QMenu::item {background:%s;border:1px solid %s;border-radius:7px;padding:8px 12px;}
        QTabWidget::pane{border:0;padding-top:8px}
        QTabBar::tab:selected,QPushButton:hover,QMenu::item:selected {background:#6052cd;color:white}
        QCheckBox {spacing:9px;padding:4px}
        '''%(bg,fg,surface,border))
    def options(self):return {x:self.o[x] for x in ('layout','mode','caps')}
    def preview(self):self.out.setText(convert(self.sample.text(),**self.options()))
    def change(self,name,v):
        previous=self.sample.text()
        example=previous==SAMPLES[self.o['layout']]
        self.o[name]=v
        self.save()
        if name=='lang':
            self.build()
            self.sample.setText(previous)
            self.adjustSize()
        elif name=='layout' and example:
            self.sample.setText(SAMPLES[v])
            self.preview()
        elif name=='light':self.theme()
        else:self.preview()
    def autorun(self,box,on):
        try:startup(on)
        except OSError:
            box.setChecked(not on)
            self.status.setText(self.tr2('خطای ثبت در ویندوز','Startup change failed'))
    def refresh(self):
        t=self.tr2
        label=t('ادامه','Resume') if self.paused else t('توقف موقت','Pause')
        self.pause.setText(label)
        self.pauseAction.setText(label)
        state=t('متوقف','Paused') if self.paused else (t('آماده','Ready') if self.active else t('میانبر فعال نیست','Shortcut unavailable'))
        self.status.setText(state+'   •   '+t('تعداد تبدیل‌ها','Conversions')+'   '+str(self.o['count']))
        self.tray.setToolTip('TypeFlip • '+state+' • '+self.o['key'])
    def unbind(self):
        for i in (1,2):u.UnregisterHotKey(P(self.hwnd),i)
        self.active=None
    def bind(self,key):
        if self.paused:
            self.o['key']=key
            self.save()
            return
        old=self.active
        self.unbind()
        if u.RegisterHotKey(P(self.hwnd),1,KEYS[key][0]|0x4000,KEYS[key][1]):
            self.active=self.o['key']=key
            self.save()
        elif old and u.RegisterHotKey(P(self.hwnd),1,KEYS[old][0]|0x4000,KEYS[old][1]):self.active=old
        self.hot.setCurrentText(self.o['key'])
        self.refresh()
        if self.active!=key:
            self.status.setText(self.tr2('میانبر در دسترس نیست. میانبر دیگری انتخاب کنید.','Shortcut unavailable. Choose another.'))
            if not SMOKE:self.reveal()
    def toggle(self):
        self.paused=not self.paused
        self.unbind()
        self.refresh()
        if not self.paused:self.bind(self.o['key'])
    def nativeEvent(self,kind,msg):
        m=MSG.from_address(int(msg))
        if m.message==0x312:
            if not self.busy and self.active:
                try:dest=target()
                except RuntimeError:return True,0
                self.busy=True

                threading.Thread(target=self.process,args=(dest,self.options()),daemon=True).start()
            return True,0
        return False,0
    def process(self,dest,opts):
        try:flip(self.hwnd,dest,opts)
        except RuntimeError as e:self.done.emit(str(e))
        except Exception as e:
            logging.error(type(e).__name__)
            self.done.emit('error')
        else:self.done.emit('ok')
    def finish(self,result):
        self.busy=False
        t=self.tr2
        if result=='ok':
            self.o['count']+=1
            self.save()
        self.refresh()
        msg={'ok':t('تبدیل ارسال شد. بازگشت در همان برنامه با Ctrl+Z','Paste sent. Undo in the same app with Ctrl+Z'),
            'empty':t('متنی کپی نشد','No text copied'),'same':t('نیازی به تبدیل نبود','No change'),
            'cell':t('داخل سلول متن را انتخاب کنید','Select text inside the cell'),
            'format':t('قالب کلیپ‌بورد پشتیبانی نمی‌شود','Unsupported clipboard format'),
            'changed':t('کلیپ‌بورد تغییر کرد','Clipboard changed'),
            'focus':t('پنجره فعال تغییر کرد','Focus changed')}.get(result,t('عملیات کامل نشد','Operation failed'))
        self.status.setText(msg)
        if self.o['notify'] and not self.isActiveWindow():self.tray.showMessage('TypeFlip',msg,QSystemTrayIcon.MessageIcon.NoIcon,1400)
    def check(self):
        self.up.setEnabled(False)
        def work():
            try:
                endpoint='https://api.github.com/repos/sajadp/TypeFlip/releases/latest'
                with urllib.request.urlopen(endpoint,timeout=8) as r:
                    if r.url!=endpoint:raise ValueError
                    tag=json.loads(r.read(262144))['tag_name']
                    value=update({'version':tag.removeprefix('v')})
                    if value:value='https://github.com/sajadp/TypeFlip/releases/latest'
            except Exception:value='error'
            self.checked.emit(value)
        threading.Thread(target=work,daemon=True).start()
    def updated(self,value):
        self.up.setEnabled(True)
        if value=='error':self.status.setText(self.tr2('بررسی ناموفق بود','Check failed'))
        elif not value:self.status.setText(self.tr2('نسخه جدیدتری موجود نیست','No newer version'))
        elif QMessageBox.question(self,'TypeFlip',self.tr2('صفحه دانلود باز شود؟','Open download?'))==QMessageBox.StandardButton.Yes:webbrowser.open(value)
    def reveal(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
    def closeEvent(self,e):
        e.ignore()
        self.sample.setText(SAMPLES[self.o['layout']])
        self.hide()
    def quit(self):
        if self.busy:QTimer.singleShot(200,self.quit)
        else:
            self.unbind()
            self.tray.hide()
            QApplication.quit()

def main():
    k.CreateMutexW.restype=P
    mutex=k.CreateMutexW(None,0,'Local\\TypeFlip.Desktop'+('.Smoke' if SMOKE else ''))
    if k.GetLastError()==183:
        u.FindWindowW.restype=P
        w=u.FindWindowW(None,'TypeFlip   •   '+VERSION)
        if w:
            u.ShowWindow(P(w),9)
            u.SetForegroundWindow(P(w))
        return
    app=QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setWindowIcon(QIcon(str(ROOT/'icon.ico')))
    win=Window()
    if SMOKE:
        for key in KEYS:
            win.bind(key)
            if win.active:break
        assert win.active
        win.unbind()
        win.o=dict(DEFAULT,layout='Persian')
        win.build()
        app.processEvents()
        assert win.out.text()=='سلام' and not win.windowIcon().isNull()
        for lang in LANGS:
            win.change('lang',lang)
            app.processEvents()
            assert win.out.text()=='سلام'
        win.change('layout','Turkish Q')
        assert win.out.text()=='ışık'
        win.change('layout','Turkish F')
        assert win.out.text()=='merhaba'
        win.change('light',True)
        win.toggle()
        win.close()
        assert win.isHidden()
        print('PASS '+VERSION) if sys.stdout else None
        return
    if '--hidden' not in sys.argv or not win.active or not win.tray.isSystemTrayAvailable():win.reveal()
    sys.exit(app.exec())

if __name__=='__main__':main()

