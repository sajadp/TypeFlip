"""Desktop translations indexed by the English source label."""
LANGS={'auto':'System / Auto','en':'English','fa':'فارسی','ar':'العربية','ru':'Русский','tr':'Türkçe'}
SAMPLES={'Persian':'sghl','Persian Standard':'sghl','Arabic 101':'lvpfh','Russian':'ghbdtn',
         'Turkish Q':'i;ik','Turkish F':'kduof,f','Greek':'geia','Hebrew':'akuo','Ukrainian':'ghbdsn'}
def system_language():
    import ctypes,locale
    lang=locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(),'en').split('_')[0]
    return lang if lang in LANGS else 'en'

def default_layout(lang):
    return {'ar':'Arabic 101','ru':'Russian','tr':'Turkish Q','uk':'Ukrainian','he':'Hebrew','el':'Greek'}.get(lang,'Persian')

LABELS={}
for line in """Cannot save preferences|Tercihler kaydedilemedi|Не удалось сохранить настройки|تعذر حفظ الإعدادات
Select text and press the shortcut.|Metni seçip kısayola basın.|Выделите текст и нажмите сочетание клавиш.|حدّد النص واضغط على الاختصار.
Convert|Dönüştür|Преобразование|تحويل
Layout|Düzen|Раскладка|التخطيط
Mode|Mod|Режим|الوضع
Smart|Akıllı|Умный|ذكي
Full|Tam|Полный|كامل
From English|İngilizceden|С английской|من الإنجليزية
To English|İngilizceye|На английскую|إلى الإنجليزية
Correct accidental capitals in Persian|Farsçada yanlış büyük harfleri düzelt|Исправлять регистр для персидского|تصحيح الأحرف الكبيرة للفارسية
Try|Dene|Пример|تجربة
Result|Sonuç|Результат|النتيجة
Settings|Ayarlar|Настройки|الإعدادات
Language|Dil|Язык|اللغة
Light theme|Açık tema|Светлая тема|مظهر فاتح
Notifications|Bildirimler|Уведомления|الإشعارات
Start hidden with Windows|Windows ile gizli başlat|Запускать свёрнутым при входе|التشغيل في الخلفية مع ويندوز
Check for updates|Güncellemeleri denetle|Проверить обновления|التحقق من التحديثات
Exit|Çıkış|Выход|خروج
Hide to tray|Tepsiye küçült|Свернуть в трей|إخفاء في شريط المهام
Show|Göster|Показать|إظهار
Startup change failed|Başlangıç ayarı değiştirilemedi|Ошибка автозапуска|تعذر تغيير إعداد التشغيل
Resume|Sürdür|Продолжить|استئناف
Pause|Duraklat|Пауза|إيقاف مؤقت
Paused|Duraklatıldı|Приостановлено|متوقف مؤقتًا
Ready|Hazır|Готово|جاهز
Shortcut unavailable|Kısayol kullanılamıyor|Сочетание занято|الاختصار غير متاح
Conversions|Dönüşümler|Преобразований|التحويلات
Shortcut unavailable. Choose another.|Başka bir kısayol seçin.|Выберите другое сочетание клавиш.|اختر اختصارًا آخر.
Paste sent. Undo in the same app with Ctrl+Z|İşlem gönderildi. Geri al: Ctrl+Z|Готово. Отмена в редакторе: Ctrl+Z|تم الإرسال. للتراجع اضغط Ctrl+Z
No text copied|Metin kopyalanmadı|Текст не скопирован|لم يُنسخ أي نص
No change|Değişiklik yok|Без изменений|لا تغيير
Select text inside the cell|Hücre içindeki metni seçin|Выделите текст внутри ячейки|حدد النص داخل الخلية
Unsupported clipboard format|Pano biçimi desteklenmiyor|Формат буфера не поддерживается|تنسيق الحافظة غير مدعوم
Clipboard changed|Pano değişti|Буфер изменился|تغيّر محتوى الحافظة
Focus changed|Odak değişti|Фокус изменился|تغيّرت النافذة
Operation failed|İşlem başarısız|Ошибка операции|فشلت العملية
Check failed|Denetim başarısız|Ошибка проверки|فشل التحقق
No newer version|Yeni sürüm yok|Нет новых версий|لا يوجد إصدار أحدث
Open download?|İndirme açılsın mı?|Открыть загрузку?|فتح صفحة التنزيل؟""".splitlines():
    english,*translations=line.split('|')
    LABELS[english]=dict(zip(('tr','ru','ar'),translations,strict=True))
