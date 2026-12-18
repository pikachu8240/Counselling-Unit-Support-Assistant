#!/usr/bin/env python3
"""Arabic presentation (right-to-left).  python build_slides_ar.py [out.pptx]"""
import json, os, sys
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G = lambda *a: os.path.join(REPO, *a)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "Arabic_Presentation.pptx")
TEAM = json.load(open(G("docs/report/source/team.json"), encoding="utf-8")); NAMES = [m["name"] for m in TEAM["students"]]
TEAL = RGBColor(0x11, 0x70, 0x5F); DARK = RGBColor(0x2B, 0x21, 0x18); CREAM = RGBColor(0xFA, 0xF6, 0xEE); GREY = RGBColor(0x6B, 0x72, 0x80); WHITE = RGBColor(255, 255, 255); LINE = RGBColor(0xD8, 0xD2, 0xC4); RED = RGBColor(0xB3, 0x26, 0x1E)
FONT = "Arial"; SW, SH = 13.333, 7.5
prs = Presentation(); prs.slide_width = Inches(SW); prs.slide_height = Inches(SH); BL = prs.slide_layouts[6]; N = [0]
def rtl(p, align=PP_ALIGN.RIGHT):
    p._p.get_or_add_pPr().set("rtl", "1"); p.alignment = align
def tb(s, x, y, w, h, lines, size=18, bold=False, color=DARK, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.TOP, bullet=False, gap=6):
    b = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = b.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    if isinstance(lines, str): lines = [lines]
    for i, t in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); rtl(p, align); p.space_after = Pt(gap)
        r = p.add_run(); r.text = ("•  " + t) if bullet else t; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = FONT
    return b
def rect(s, x, y, w, h, fill):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)); r.fill.solid(); r.fill.fore_color.rgb = fill; r.line.fill.background(); return r
def new(title=None, section=None):
    s = prs.slides.add_slide(BL); s.background.fill.solid(); s.background.fill.fore_color.rgb = CREAM; N[0] += 1
    if title:
        rect(s, SW - 0.22, 0, 0.22, SH, TEAL)
        tb(s, 0.6, 0.4, 11.9, 0.9, title, size=32, bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE)
        if section: tb(s, 6.6, 0.18, 5.9, 0.3, section, size=11, bold=True, color=GREY)
        tb(s, 0.6, SH - 0.45, 8, 0.3, "مساعد دعم وحدة الإرشاد · " + TEAM["presenter"] if False else "مساعد دعم وحدة الإرشاد", size=10, color=GREY, align=PP_ALIGN.LEFT)
        tb(s, SW - 1.4, SH - 0.45, 0.7, 0.3, str(N[0]), size=10, color=GREY, align=PP_ALIGN.LEFT)
    return s
def pic(s, path, x, y, w=None, h=None):
    iw, ih = Image.open(path).size
    if w and h: r = min(w / iw, h / ih); w, h = iw * r, ih * r
    elif w: h = w * ih / iw
    else: w = h * iw / ih
    return s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
def table(s, x, y, w, colw, rows, size=13, rowh=0.5):
    sh = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(rowh * len(rows))); t = sh.table
    for j, cw in enumerate(colw): t.columns[j].width = Inches(cw)
    for i, r in enumerate(rows):
        t.rows[i].height = Inches(rowh)
        for j, v in enumerate(r):
            c = t.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = TEAL if i == 0 else (WHITE if i % 2 else CREAM)
            tf = c.text_frame; tf.word_wrap = True; p = tf.paragraphs[0]; rtl(p); rr = p.add_run(); rr.text = str(v); rr.font.size = Pt(size); rr.font.name = FONT
            rr.font.bold = i == 0; rr.font.color.rgb = WHITE if i == 0 else DARK; c.vertical_anchor = MSO_ANCHOR.MIDDLE
def divider(n, title, sub):
    s = prs.slides.add_slide(BL); N[0] += 1; s.background.fill.solid(); s.background.fill.fore_color.rgb = TEAL
    tb(s, 0.8, 2.3, 11.7, 1.2, n, size=60, bold=True, color=WHITE); tb(s, 0.8, 3.5, 11.7, 0.9, title, size=40, bold=True, color=WHITE); tb(s, 0.8, 4.5, 11.7, 0.6, sub, size=18, color=RGBColor(0xCF, 0xE8, 0xE2))
def bul(title, section, items, size=19):
    s = new(title, section); tb(s, 0.8, 1.6, 11.7, 5.2, items, size=size, bullet=True, gap=11); return s
SHOT = lambda f: G("docs/screenshots", f); FIG = lambda f: G("docs/figures", f)

# 1 title
s = prs.slides.add_slide(BL); N[0] += 1; s.background.fill.solid(); s.background.fill.fore_color.rgb = CREAM
for i, f in enumerate(("university.png", "faculty.png", "department.png")):
    pic(s, G("docs/report/source/logos", f), 1.6 + i * 3.7, 0.3, h=1.6)
rect(s, 0, 2.05, SW, 0.06, TEAL)
tb(s, 0.8, 2.25, 11.7, 0.4, "عرض تقني · معمل الذكاء الاصطناعي · المشروع الثاني", size=14, bold=True, color=GREY, align=PP_ALIGN.CENTER)
tb(s, 0.8, 2.7, 11.7, 1.1, "مساعد دعم وحدة الإرشاد", size=50, bold=True, color=TEAL, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.8, 3.85, 11.7, 0.5, "روبوت محادثة ثنائي اللغة بنظام كشف أزمات من طبقتين للطلاب الجامعيين", size=20, align=PP_ALIGN.CENTER)
tb(s, 6.9, 4.6, 5.6, 1.6, ["إعداد:"] + NAMES[:3], size=15, align=PP_ALIGN.RIGHT, gap=2); tb(s, 1.0, 4.6, 5.6, 1.6, [" "] + NAMES[3:], size=15, align=PP_ALIGN.RIGHT, gap=2)
tb(s, 0.8, 6.5, 11.7, 0.4, "تحت إشراف: د. وائل عبد الرحمن · برنامج الميكاترونيكس · كلية الهندسة · جامعة بنها · ديسمبر 2026", size=13, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
bul("الملخص", "نظرة عامة", ["كثير من الطلاب يترددون في التواصل مع وحدة الإرشاد: لا يعرفون خدماتها أو يخجلون أو تكون الوحدة مغلقة.", "المشروع «باب أمامي» يعمل 24 ساعة: يشرح الخدمات ويحجز موعداً دون سؤال عن الاسم ويقدّم مقالات معتمدة.", "فحص أزمات من طبقتين (كلمات حساسة + نموذج تعلم آلي) على كل رسالة قبل أي رد.", "النتائج: دقة 80.8% على 73 رسالة حقيقية، واسترجاع أزمات 100%، وإنذارات كاذبة 13.8%.", "لا أسماء ولا نصوص محادثات تُخزَّن، وكل الصياغات مسودات بانتظار اعتماد الأخصائي."])
bul("محاور العرض", "نظرة عامة", ["01 الفكرة والمشكلة", "02 البيانات والنماذج الخمسة", "03 فحص الأزمات والكلمات الحساسة", "04 النتائج ومصفوفات الالتباس", "05 الموقع ووظائفه (لقطات شاشة)", "06 تنظيم الفريق: من فعل ماذا", "07 فيديوهات العرض", "08 النشر وكيف نحسّنه", "09 الأمان", "10 رحلة المشروع والمشاكل", "11 القيود والعمل المستقبلي"], size=17)
divider("01", "الفكرة والمشكلة", "لماذا نحتاج باباً أمامياً آمناً لوحدة الإرشاد")
bul("المشكلة", "الفكرة", ["الطالب لا يعرف ماذا تقدم الوحدة، أو يخجل من الاتصال، أو يصل خارج ساعات العمل.", "رسالة أزمة واحدة تفوت أسوأ بكثير من إنذار كاذب: لذلك الأمان قبل الدقة.", "المساعد برنامج وليس معالجاً: لا يولّد نصائح، بل يختار من ردود معتمدة."])
bul("الحل: خمسة وعود", "الفكرة", ["الحجز: تقويم شهري بدون اسم، ويُعاد رقم حجز.", "معلومات الخدمات والمواعيد بالعربية والإنجليزية.", "دعم التوتر بمقالات توعية معتمدة (18 مقالاً).", "مسار أزمة لا يرتجل: توقف فوري وأرقام الطوارئ ورابط «تحدث مع شخص».", "خصوصية بالتصميم: لا اسم ولا نص محادثة ولا IP."])
s = new("مخطط تدفق الرسالة", "الفكرة"); pic(s, FIG("flow.png"), 1.2, 1.4, w=10.9); tb(s, 0.8, 6.0, 11.7, 1, ["فحص الأزمة يعمل دائماً أولاً؛ وإذا قلّت الثقة عن 40% تظهر قائمة خيارات بدل التخمين."], size=15, color=GREY)
s = new("المعمارية", "الفكرة"); pic(s, FIG("architecture.png"), 1.0, 1.4, w=11.3)
divider("02", "البيانات والنماذج", "من 366 رسالة إلى 200 ألف صف، وخمسة نماذج")
bul("البيانات", "البيانات", ["366 رسالة أصلية بالعامية المصرية والإنجليزية في 5 فئات: حجز، خدمات، توتر، أزمة، أخرى.", "ولّدنا 200,073 صف تدريب: 150 ألف من قواعد جُمل + 50 ألف تنويعات على الرسائل الأصلية.", "حجزنا 73 رسالة حقيقية قبل التوليد لا يراها النموذج أبداً: عليها نقيس الدقة.", "مجموعات اختبار منفصلة: 36 رسالة أزمة، 24 رسالة خادعة، 40 رسالة إنذار كاذب."])
bul("كيف يفهم النموذج النص؟ (TF-IDF)", "النماذج", ["تنظيف النص: توحيد الحروف العربية، إزالة التشكيل وتكرار الحروف، الأرقام الهندية.", "TF-IDF: وزن عالٍ للكلمة التي تتكرر في الرسالة وتندر في المجموعة.", "رؤيتان معاً: كلمات (1–2) ومقاطع حروف (2–5) لتفهم الأخطاء الإملائية.", "كل النماذج الخمسة تستخدم نفس الخصائص: مقارنة عادلة."])
s = new("النماذج الخمسة", "النماذج")
table(s, 0.6, 1.5, 12.1, [2.6, 5.0, 1.2, 1.5, 1.8], [["النموذج", "كيف يعمل", "الدقة", "إنذارات كاذبة", "الحكم"], ["Naive Bayes", "يعدّ تكرار الخصائص في الفئات", "76.7%", "8.6%", "عتبة غير موثوقة"], ["Logistic Regression", "نموذج خطي يعطي احتمالاً لكل فئة", "80.8%", "13.8%", "المختار"], ["Linear SVC", "أعرض هامش فاصل", "79.5%", "13.8%", "أبطأ"], ["SGD", "تدريب مثالاً بمثال", "78.1%", "100%", "لا يصلح"], ["Random Forest", "200 شجرة قرار تصوّت", "82.2%", "32.8%", "إنذارات كثيرة"]], size=14, rowh=0.7)
tb(s, 0.8, 5.9, 11.7, 1, "اخترنا الانحدار اللوجستي لأنه حقق: استرجاع أزمات 100% + أقل إنذارات كاذبة + دقة جيدة + احتمالات معايرة تصلح للعتبة.", size=16, color=GREY)
divider("03", "فحص الأزمات", "طبقتان: كلمات حساسة + نموذج")
s = new("الطبقتان", "الأزمات"); pic(s, FIG("layers.png"), 0.8, 1.4, w=6.2); tb(s, 7.3, 1.5, 5.3, 5, ["الطبقة 1: 135 كلمة وعبارة بالعربية والإنجليزية تتسامح مع الأخطاء الإملائية.", "الطبقة 2: احتمال الأزمة من النموذج ≥ العتبة 0.0538 (لرسائل من كلمتين فأكثر).", "أي طبقة تطلق الإنذار ← الأزمة: توقف الحوار وتظهر شاشة الطوارئ.", "الكلمات وحدها 61%، والنموذج وحده 86%، ومعاً 100%."], size=16, bullet=True)
s = new("الكلمات الحساسة وقواعد الأمان", "الأزمات")
tb(s, 0.8, 1.6, 11.7, 5, ["القائمة بالعربية (فصحى وعامية) والإنجليزية: عبارات صريحة مثل «عايز أموت» و«I want to die» وصياغات غير مباشرة.", "بعد فوات رسالتين في الاختبار أضفنا 11 كلمة؛ ونذكر بصراحة أن 100% نتيجة تطوير وليست اختباراً نظيفاً.", "القائمة مسودة: يعتمدها أخصائيو الوحدة، وأمثلة الأزمة يكتبها الأخصائيون فقط.", "الإنذار الكاذب يكلف نقرة؛ أما تفويت الأزمة فيكلف الكثير: لذلك العتبة منخفضة عن قصد."], size=17, bullet=True, gap=12)
divider("04", "النتائج", "الدقة ومصفوفات الالتباس")
s = new("النتائج الرئيسية", "النتائج")
table(s, 0.8, 1.6, 11.7, [6.2, 5.5], [["البند", "النتيجة"], ["دقة النموذج (73 رسالة حقيقية)", "80.8% · macro-F1 = 0.80"], ["استرجاع اختبار الأزمات (36)", "100%"], ["الرسائل الخادعة (24)", "100%"], ["الإنذارات الكاذبة", "13.8%"], ["الاختبارات الآلية والأمان", "15 اختبار + 29 فحص أمان"]], size=17, rowh=0.7)
s = new("أثر 200 ألف صف", "النتائج"); pic(s, FIG("v4_baseline_vs_large.png"), 1.5, 1.4, h=5.4)
s = new("مصفوفات الالتباس للنماذج الخمسة", "النتائج"); pic(s, G("reports/confusions/all_models.png"), 1.5, 1.3, h=5.7); tb(s, 0.8, 6.9, 11.7, 0.4, "الصفوف: الفئة الحقيقية، الأعمدة: المتوقعة، والقطر هو الإجابات الصحيحة.", size=12, color=GREY)
s = new("مصفوفة الالتباس للنموذج المختار", "النتائج"); pic(s, G("reports/confusions/LogisticRegression.png"), 0.8, 1.4, h=5.4); pic(s, FIG("confusion.png"), 7.0, 1.4, h=5.4)
divider("05", "الموقع ووظائفه", "لقطات من التطبيق الفعلي")
for fn, t in [("home_en.jpg", "الصفحة الرئيسية"), ("chat_conv.jpg", "الدردشة"), ("chat_booking_calendar.jpg", "تقويم الحجز"), ("chat_booked.jpg", "تأكيد الحجز برقم حجز"), ("crisis_en.jpg", "شاشة الأزمة"), ("awareness_en.jpg", "مقالات التوعية"), ("staff_dash.jpg", "لوحة الموظفين"), ("staff_try.jpg", "منصة اختبار الذكاء الاصطناعي"), ("staff_eval.jpg", "صفحة التقييم")]:
    s = new("لقطة: " + t, "الموقع"); pic(s, SHOT(fn), 4.2, 1.25, h=5.7)
s = new("وظائف الطالب والموظف", "الموقع")
table(s, 0.6, 1.5, 6.0, [1.8, 4.2], [["الموظف", "الوظيفة"], ["دخول", "مشفّر + CSRF + قفل بعد 5 محاولات"], ["اللوحة", "مؤشرات وحجوزات ورسوم"], ["منصة الاختبار", "يرى الاحتمالات والطبقة"], ["التقييم", "مصفوفة الالتباس وبوابة الأزمات"]], size=12, rowh=0.7)
table(s, 6.9, 1.5, 5.8, [1.8, 4.0], [["الطالب", "الوظيفة"], ["اللغة", "عربي/إنجليزي وفاتح/داكن"], ["الدردشة", "ردود معتمدة"], ["الحجز", "تقويم ووقت وطريقة تواصل"], ["الأزمة", "16328 + هاتف الوحدة"]], size=12, rowh=0.7)
divider("06", "تنظيم الفريق", "من فعل ماذا وكيف")
ROLES = json.load(open(os.path.join(HERE, "roles_ar.json"), encoding="utf-8"))
for i, (role, pts) in enumerate(ROLES):
    s = new(NAMES[i], "تنظيم الفريق"); rect(s, 0.8, 1.5, 11.7, 0.8, RGBColor(0xE3, 0xF1, 0xEE)); tb(s, 1.0, 1.55, 11.3, 0.7, role, size=22, bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 0.9, 2.6, 11.5, 4.3, pts, size=16, bullet=True, gap=10)
s = new("مراحل العمل", "تنظيم الفريق")
table(s, 0.8, 1.5, 11.7, [3.6, 2.3, 5.8], [["المرحلة", "التاريخ", "المخرج"], ["1 النظام الأول", "15 نوفمبر", "Flask وبيانات صغيرة وبوابة الأزمة وExcel"], ["2 الشفافية", "16 نوفمبر", "منصة الاختبار ووثائق النموذج"], ["3 الواجهة", "2 ديسمبر", "واجهة v3 والمقالات"], ["4 الحجم والتصميم", "12–13 ديسمبر", "200 ألف صف وSage والتقويم"], ["5 التسليم", "16–17 ديسمبر", "الأمان والتقرير والعرض والفيديوهات"]], size=15, rowh=0.7)
divider("07", "فيديوهات العرض", "جولة كاملة + طالب يحجز")
s = new("الفيديوهان", "العرض"); tb(s, 0.8, 1.6, 11.7, 5, ["الفيديو 1: جولة كاملة في الموقع (حوالي دقيقتين): الرئيسية، الدردشة، الحجز، الأزمة، المقالات، دخول الموظف، اللوحة، منصة الاختبار.", "الفيديو 2: طالب يدخل ويبدّل اللغة ويسأل ويحجز بالتقويم ويحصل على رقم حجز (حوالي 90 ثانية).", "الفيديو 3: الواجهة العربية وشاشة الأزمة (40 ثانية).", "الفيديو 4: منطقة الموظفين: الدخول واللوحة ومنصة الاختبار وصفحة التقييم (75 ثانية).", "الفيديو 5: الحجز من الموبايل (47 ثانية).", "كلها بدقة 1080p في مجلد 4_Videos."], size=18, bullet=True, gap=14)
divider("08", "النشر", "من الحاسوب إلى جهاز الوحدة ثم الإنترنت")
s = new("خطوات النشر بالترتيب", "النشر")
table(s, 0.6, 1.45, 12.1, [2.2, 9.9], [["الخطوة", "ماذا يحدث"], ["1 الكود", "مستودع GitHub هو المصدر الوحيد وكل منصة تسحب منه"], ["2 الخادم", "Flask عبر wsgi.py (PythonAnywhere: استنساخ، بيئة، pip install، تبويب Web)"], ["3 الإعدادات", "SECRET_KEY وSTAFF_PASSWORD_HASH وCOOKIE_SECURE=1 وبيانات الوحدة في config.py"], ["4 النموذج", "models/intent_model.joblib داخل المستودع: لا تدريب على الخادم"], ["5 الحجوزات", "bookings.xlsx يُنشأ بجانب التطبيق؛ يبقى على PythonAnywhere وجهاز الوحدة، ويُمسح في الطبقات المجانية لـ Render/HF"], ["6 الفحص", "HTTPS + security_check.py + حجز تجريبي + دخول موظف"]], size=14, rowh=0.72)
tb(s, 0.8, 6.65, 11.7, 0.5, "لم يُنشر الموقع بعد: النشر العام يحتاج موافقة الوحدة. وGitHub Pages لا يصلح لأنه لا يشغّل Python.", size=13, color=RED)
bul("كيف نحسّن النشر ليصبح موقعاً حقيقياً", "النشر", ["نطاق وHTTPS مع nginx وgunicorn بدل خادم Flask التطويري.", "قاعدة بيانات (SQLite/PostgreSQL) مع تصدير Excel.", "إشعار بريد/واتساب للوحدة وتذكير للطالب.", "حساب لكل مرشد مع صلاحيات وسجل تدقيق.", "تحسين الواجهة: مقالات من الأخصائي، إدخال صوتي، تطبيق ويب للموبايل، مراجعة إتاحة.", "مراقبة بلا بيانات شخصية ومراجعة شهرية للرسائل منخفضة الثقة."], size=18)
divider("09", "الأمان", "فحص صندوق أسود: ما صمد وما أصلحناه")
s = new("فحص الأمان: 29 من 29", "الأمان")
table(s, 0.8, 1.5, 7.2, [3.2, 1.3, 2.7], [["المجال", "العدد", "النتيجة"], ["التحكم بالوصول", "5", "نجح"], ["كشف المعلومات", "12", "نجح"], ["الترويسات", "5", "نجح"], ["CSRF", "3", "نجح"], ["القوة الغاشمة", "1", "نجح"], ["الحقن واجتياز المسارات", "3", "نجح"]], size=14, rowh=0.6)
tb(s, 8.4, 1.6, 4.3, 5, ["وجدنا في أول تشغيل ثغرتين: لا ترويسات أمان ولا قفل للمحاولات الخاطئة، فأصلحناهما.", "قبل أي نشر حقيقي: تغيير كلمة المرور والمفتاح السري وتفعيل HTTPS واختبار خارجي."], size=15, bullet=True)
divider("10", "رحلة المشروع", "ست نسخ ومشاكل وحلول")
s = new("تطور النظام", "الرحلة"); pic(s, FIG("evolution.png"), 0.8, 1.4, w=11.7)
s = new("المشاكل وحلولها", "الرحلة")
table(s, 0.6, 1.45, 12.1, [6.1, 6.0], [["المشكلة", "الحل"], ["استرجاع الأزمات 97% وفاتت 5 رسائل خادعة", "كلمات جديدة وقاعدة «لو متّ» وأمثلة مبالغة وعتبة أفضل"], ["تنويعات أكثر جعلت النموذج أسوأ", "قواعد الجُمل مع حجز 73 رسالة حقيقية"], ["فاتت رسالتان بعد إعادة التدريب", "11 كلمة جديدة مع ذكر أن الاختبار لم يعد نظيفاً"], ["لا ترويسات ولا قفل محاولات", "ترويسات أمان وقفل بعد 5 محاولات"], ["GitHub Pages لا يشغّل Flask", "تشغيل محلي وبرنامج ويندوز واستضافة بموافقة الوحدة"]], size=14, rowh=0.8)
divider("11", "ما بعد التسليم", "القيود والعمل المستقبلي")
bul("القيود بصراحة", "القيود", ["كل البيانات والكلمات والردود مسودات بانتظار اعتماد الأخصائي.", "نتائج 100% هي نتائج تطوير؛ المطلوب مجموعة أزمات جديدة من الأخصائي.", "صفوف التدريب مولّدة؛ الحقيقي منها 73 رسالة فقط.", "بيانات التواصل وكلمة المرور مؤقتة، وبرنامج ويندوز لم يُجرَّب، وروابط WHO وNHS لم يُتحقق منها.", "لم يُجرَّب على هواتف حقيقية ولا طلاب فعليين."], size=18)
bul("الخطوات القادمة", "القيود", ["مراجعة الأخصائي وكتابة مجموعة اختبار جديدة.", "مستويات خطورة وحوار أزمة (بموافقة الأخصائي فقط).", "قاعدة بيانات وإشعارات وحسابات للمرشدين ونشر حقيقي."], size=20)
s = prs.slides.add_slide(BL); N[0] += 1; s.background.fill.solid(); s.background.fill.fore_color.rgb = TEAL
tb(s, 0.8, 2.6, 11.7, 1.2, "شكراً لكم", size=60, bold=True, color=WHITE, align=PP_ALIGN.CENTER); tb(s, 0.8, 4.2, 11.7, 0.8, "أسئلتكم؟", size=28, color=WHITE, align=PP_ALIGN.CENTER)
prs.save(OUT); print("slides", N[0])
