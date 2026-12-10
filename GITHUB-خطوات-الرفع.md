# رفع المشروع إلى GitHub

## لماذا لا أستطيع رفعه بنفسي؟

حاولت الاتصال بـ GitHub عبر أداة التطبيقات المتصلة، والنتيجة:

```
status: unsupported
```

أي أن **GitHub غير متاح كتطبيق متصل في هذه البيئة**. وجرّبت المتغيرات:

| المتغير | الحالة |
|---|---|
| `GITHUB_TOKEN` | ✗ غير موجود |
| `GH_TOKEN` | ✗ غير موجود |
| `GITHUB_PAT` | ✗ غير موجود |

بدون مفتاح شخصي، لا أستطيع إنشاء مستودع باسمك ولا الدفع إليه — لأن GitHub يرفض أي محاولة مجهولة الهوية.

**لكن جهّزت كل شيء**: المستودع مُهيّأ، والملفات مُودَعة، والأمر جاهز. ينقصه شيء واحد: مفتاحك.

---

## الطريقة 1 — أمر واحد (الأسهل)

### أ) أنشئ مفتاحًا
1. افتح https://github.com/settings/tokens
2. **Generate new token (classic)**
3. اختر صلاحية **`repo`** فقط
4. انسخ المفتاح (`ghp_...`)

### ب) شغّل الأمر
```bash
cd book-summaries-audio
GITHUB_USER=اسمك_على_جيت_هاب GITHUB_TOKEN=ghp_xxxxxxx ./push-to-github.sh
```

سيتولى السكربت: التحقق ← إنشاء المستودع ← الدفع ← طباعة الرابط.

**في النهاية يطبع:**
```
✓ تم الرفع
https://github.com/اسمك/book-summaries-audio
```

---

## الطريقة 2 — يدويًا (بدون سكربت)

### أ) أنشئ المستودع من المتصفح
افتح https://github.com/new
- **Repository name:** `book-summaries-audio`
- **Public** أو **Private** — كما تريد
- **لا** تضف README أو .gitignore (موجودان)

### ب) ادفع
```bash
cd book-summaries-audio
git remote add origin https://github.com/اسمك/book-summaries-audio.git
git branch -M main
git push -u origin main
```

سيطلب كلمة مرور — **استخدم المفتاح** (`ghp_...`) لا كلمة مرور حسابك.

---

## الطريقة 3 — رفع يدوي عبر المتصفح (بدون git)

إن لم يكن git متاحًا عندك:

1. حمّل نسخة المشروع من هذه المحادثة
2. افتح مستودعك على GitHub
3. **Add file → Upload files**
4. اسحب الملفات
5. **Commit changes**

**تحذير:** الرفع عبر المتصفح يحدّ الملف الواحد بـ 25 ميجابايت. الملفات في مشروعك:
- الملفات النصية: صغيرة جدًا ✅
- ملفات الصوت (8.4 م.ب كحد أقصى): ✅
- `SAMPLE-1080p-5min.mp4` (19.9 م.ب): ✅
- الفيديو الكامل: مستثنى أصلًا ✅

فكل شيء يمرّ.

---

## ماذا يوجد في المستودع؟

| المجموعة | التفاصيل |
|---|---|
| **ملخصات مكتوبة** | 9 ملفات `.md` |
| **نصوص صوتية** | 9 ملفات `.txt` |
| **ملفات صوتية** | 9 ملفات `.mp3` — 47 م.ب — 202:42 دقيقة |
| **فيديو** | مقتطف 1080p (5 دقائق) + صورة مصغّرة + حزمة نشر |
| **البناء** | `build-video.py` — يعيد الفيديو الكامل بأمر |
| **الأصول** | خطوط، خلفية، سكربتات المؤشر |

**الحجم الكلي:** 45 ملفًا، نحو 22 م.ب (بدون الفيديو الكامل).

---

## الفيديو الكامل — كيف تحصل عليه بعد الاستنساخ

```bash
git clone https://github.com/اسمك/book-summaries-audio.git
cd book-summaries-audio
pip install pillow numpy imageio-ffmpeg
python3 build-video.py
```

ينتج: `videos/كيف-تصبح-غنيا-كتاب-مسموع.mp4` — 1080p، 133 م.ب، 35:03.

**المدة:** نحو 28 دقيقة (9 للتحليل + 18 للترميز).

> ملف الصوت الكامل (35 دقيقة) موجود في المستودع، فيستطيع أي شخص إعادةبناء الفيديو دون أي مصادر خارجية.

---

## إن أردت الفيديو داخل المستودع مباشرة

GitHub يرفض أي ملف يتجاوز 100 ميجابايت. الحلول:

**1. Git LFS** (مدعوم، حتى 2 جيجا)
```bash
git lfs install
git lfs track "videos/*.mp4"
git add .gitattributes videos/how-to-get-rich-1080p-YOUTUBE.mp4
git commit -m "إضافة الفيديو الكامل"
git push
```

**2. إصدارات GitHub (Releases)** — الأنسب للفيديو
- افتح: `https://github.com/اسمك/book-summaries-audio/releases/new`
- ارفع الملف كمرفق (حتى 2 جيجا)
- يظهر كزر تحميل منفصل

**3. رابط خارجي** — ارفعه على Google Drive أو Archive.org وضع الرابط في README.

---

## بعد الرفع — تفعيل GitHub Pages (اختياري)

يمكنك عرض الملخصات كموقع مقروء:

1. `Settings` → `Pages`
2. Source: **Deploy from a branch**
3. Branch: `main` / root
4. **Save**

سيصير المستودع موقعًا على:
```
https://اسمك.github.io/book-summaries-audio/
```

(سأضيف ملف `index.html` إن أردت — قل لي.)
