"""Tiny server-side translation table (Arabic / English) for the public pages.

Usage in templates:  {{ t('nav.chat') }}
The language is stored in the session ("ui_lang") and changed with /lang/<ar|en>.
All wording is a DRAFT pending approval by the counselling unit's specialists.
"""
LANGS = ("ar", "en")
DEFAULT = "ar"

S = {
    # ---------------------------------------------------------------- chrome
    "site.name": ("مساعد وحدة الإرشاد", "Counselling Unit Assistant"),
    "skip": ("تخطي إلى المحتوى", "Skip to content"),
    "nav.aria": ("القائمة الرئيسية", "Main navigation"),
    "nav.home": ("الرئيسية", "Home"),
    "nav.chat": ("المحادثة", "Chat"),
    "nav.awareness": ("توعية", "Awareness"),
    "nav.privacy": ("الخصوصية", "Privacy"),
    "nav.contact": ("تواصل معنا", "Contact"),
    "nav.staff": ("لوحة الموظفين", "Staff dashboard"),
    "em.need": ("محتاج مساعدة دلوقتي؟", "Need help right now?"),
    "em.hotline": ("الخط الساخن", "Hotline"),
    "em.unit": ("الوحدة", "Unit"),
    "em.contact": ("تواصل مع الوحدة", "Contact the unit"),
    "em.aria": ("أرقام الطوارئ", "Emergency contacts"),
    "toggle.lang": ("English", "العربية"),
    "toggle.lang.title": ("Switch to English", "التبديل للعربية"),
    "toggle.theme.title": ("تبديل الوضع: فاتح / داكن", "Toggle light / dark mode"),
    "foot.disclaimer": ("هذا مساعد آلي (برنامج كمبيوتر) وليس بديلًا عن الأخصائي. لا يقدّم تشخيصًا أو علاجًا.",
                        "This is an automated assistant (a computer program), not a replacement for a specialist. It gives no diagnosis or treatment."),
    "foot.privacy": ("بيان الخصوصية", "Privacy statement"),
    "foot.staff": ("دخول الموظفين", "Staff login"),

    # ---------------------------------------------------------------- home
    "home.eyebrow": ("متاح 24 ساعة · مجاني · سري", "Available 24/7 · Free · Confidential"),
    "home.title": ("خطوة صغيرة نحو <span>راحة بالك</span>", "A small step toward <span>feeling better</span>"),
    "home.lead": ("مساعد آلي تابع لوحدة الإرشاد النفسي والتوجيه بالكلية. يعرّفك بخدمات الوحدة، ويحجزلك جلسة مع أخصائي، ويوصلك لمقالات توعية مكتوبة من الأخصائيين — من غير ما تذكر اسمك.",
                  "An automated assistant of the Faculty's Counselling & Guidance Unit. It explains the unit's services, books a session with a specialist, and points you to awareness articles written by specialists — without asking your name."),
    "home.cta.chat": ("ابدأ المحادثة", "Start the chat"),
    "home.cta.book": ("احجز جلسة", "Book a session"),
    "home.pill1": ("🔒 من غير اسم", "🔒 No name needed"),
    "home.pill2": ("🕘 24 ساعة", "🕘 24/7"),
    "home.pill3": ("🤝 أخصائيين حقيقيين", "🤝 Real specialists"),
    "home.note": ("⚠️ أنا برنامج كمبيوتر، مش معالج: مش بقدّم تشخيص ولا علاج. لو حاسس إنك في خطر دلوقتي، استخدم الأرقام في الشريط الأحمر فوق.",
                  "⚠️ I am a computer program, not a therapist: no diagnosis, no treatment. If you feel in danger right now, use the numbers in the red banner above."),
    "home.panel.title": ("إزاي نقدر نساعدك؟", "How can we help?"),
    "home.panel.1": ("📅|احجز جلسة|اختار اليوم والوقت وطريقة التواصل", "📅|Book a session|Pick a day, time and contact method"),
    "home.panel.2": ("📚|تعرّف على الخدمات|إيه اللي بتقدمه الوحدة وإزاي توصلها", "📚|Explore services|What the unit offers and how to reach it"),
    "home.panel.3": ("🌙|مقالات توعية|ضغط الامتحانات، النوم، تنظيم الوقت", "🌙|Awareness articles|Exam stress, sleep, time management"),
    "home.trust.title": ("ليه تثق في المساعد ده؟", "Why you can trust it"),
    "home.trust.1": ("🛡️|الأمان أولًا|كل رسالة بتتفحص الأول؛ لو فيها إشارة لخطر، تظهرلك أرقام ناس حقيقيين فورًا.",
                      "🛡️|Safety first|Every message is checked first; if it hints at danger you immediately see real people's numbers."),
    "home.trust.2": ("🔒|خصوصية حقيقية|مش بنسأل عن اسمك، ومش بنحفظ نص رسايلك.",
                      "🔒|Real privacy|We never ask your name and never store what you type."),
    "home.trust.3": ("✅|ردود معتمدة|الردود مكتوبة ومراجعة من أخصائيين الوحدة، مش مولّدة عشوائيًا.",
                      "✅|Approved answers|Replies are written and reviewed by the unit's specialists, not randomly generated."),
    "home.how.title": ("إزاي بيشتغل", "How it works"),
    "home.how.1": ("اختار أو اكتب|اضغط على زرار من القائمة أو اكتب بكلامك العادي.", "Choose or type|Tap a button or write in your own words."),
    "home.how.2": ("فحص أمان أولًا|كل رسالة بتتفحص قبل أي رد.", "Safety check first|Every message is checked before any reply."),
    "home.how.3": ("رد معتمد|إجابة جاهزة من الوحدة، أو فورم الحجز.", "Approved reply|A ready answer from the unit, or the booking form."),
    "home.how.4": ("الوحدة تتواصل معاك|بالطريقة اللي اخترتها لتأكيد الميعاد.", "The unit contacts you|The way you chose, to confirm the time."),
    "home.faq.title": ("أسئلة سريعة", "Quick questions"),
    "home.faq.1": ("هل اللي بكتبه بيتحفظ؟|لا. الرسالة بتتحلل لحظيًا وبعدها بتتمسح. بنحفظ بس بيانات الحجز.",
                    "Is what I type saved?|No. The message is analysed instantly and then discarded. Only booking details are stored."),
    "home.faq.2": ("هل ده بديل عن الأخصائي؟|لا. ده مساعد بيوصّلك للأخصائي وللمعلومات الصح.",
                    "Does this replace a specialist?|No. It connects you to a specialist and to reliable information."),
    "home.faq.3": ("لو كنت في خطر دلوقتي؟|اتصل بالخط الساخن أو الوحدة من الشريط الأحمر، أو اضغط «تواصل مع الوحدة».",
                    "What if I'm in danger now?|Call the hotline or the unit from the red banner, or press “Contact the unit”."),

    # ---------------------------------------------------------------- chat page
    "chat.title": ("المحادثة", "Chat"),
    "chat.head": ("إزيك؟ أنا مساعد الوحدة", "Hi! I'm the unit's assistant"),
    "chat.sub": ("برنامج آلي، مش أخصائي", "An automated program, not a specialist"),
    "chat.crisis.title": ("شكرًا إنك قلتلي", "Thank you for telling me"),
    "chat.crisis.contact": ("تواصل مع الوحدة دلوقتي", "Contact the unit now"),
    "chat.crisis.book": ("احجز جلسة عاجلة", "Book an urgent session"),
    "chat.crisis.close": ("أنا في أمان دلوقتي – رجوع للمحادثة", "I'm safe now – back to the chat"),
    "chat.book.title": ("حجز جلسة", "Book a session"),
    "chat.book.aria": ("فورم الحجز", "Booking form"),
    "chat.book.day": ("اليوم", "Day"),
    "chat.book.time": ("الوقت", "Time"),
    "chat.book.method": ("طريقة التواصل", "Contact method"),
    "chat.book.contact": ("رقم الموبايل أو الإيميل", "Mobile number or email"),
    "chat.book.help": ("بنستخدمه بس عشان نأكد الميعاد. <b>مش هنسألك عن اسمك.</b>",
                       "Used only to confirm the time. <b>We never ask your name.</b>"),
    "chat.book.confirm": ("تأكيد الحجز", "Confirm booking"),
    "chat.book.cancel": ("إلغاء", "Cancel"),
    "chat.book.priv": ("🔒 رسايل المحادثة مش بتتحفظ. بنحفظ بس: رقم الحجز، اليوم، الوقت، طريقة ووسيلة التواصل.",
                       "🔒 Chat messages are not stored. We keep only: booking ID, day, time, contact method and contact."),
    "chat.book.details": ("التفاصيل", "Details"),
    "chat.menu.aria": ("اختيارات سريعة", "Quick choices"),
    "chat.menu.services": ("🏫 خدماتنا", "🏫 Our services"),
    "chat.menu.booking": ("📅 احجز جلسة", "📅 Book a session"),
    "chat.menu.stress": ("📚 ضغط الامتحانات", "📚 Exam stress"),
    "chat.menu.crisis": ("🆘 طوارئ", "🆘 Emergency"),
    "chat.input.label": ("اكتب رسالتك", "Write your message"),
    "chat.input.ph": ("اكتبلي اللي في بالك…", "Tell me what's on your mind…"),
    "chat.send": ("إرسال", "Send"),

    # ---------------------------------------------------------------- awareness
    "aw.title": ("مقالات توعية", "Awareness articles"),
    "aw.lead": ("معلومات عامة للتوعية بإعداد أخصائيين الوحدة (مسودات بانتظار الاعتماد). مش بديل عن جلسة مع أخصائي.",
                "General awareness information prepared with the unit's specialists (drafts pending approval). Not a replacement for a session."),
    "aw.read": ("اقرأ", "Read"),
    "aw.all": ("كل المقالات", "All articles"),
    "aw.cat.all": ("الكل", "All"),
    "aw.talk": ("عايز تتكلم مع حد عن ده؟", "Want to talk to someone about this?"),
    "aw.book": ("احجز جلسة", "Book a session"),
    "aw.draft": ("المحتوى: مسودة بانتظار اعتماد أخصائيي الوحدة.", "Content: a draft awaiting approval by the unit's specialists."),
    "aw.min": ("دقائق قراءة", "min read"),
    "aw.tips": ("خطوات عملية", "Practical steps"),
    "aw.related": ("مقالات ذات صلة", "Related articles"),

    # ---------------------------------------------------------------- contact
    "ct.title": ("تواصل مع الوحدة", "Contact the unit"),
    "ct.lead": ("اختار الطريقة الأنسب ليك. الوحدة بيرد عليها أخصائيين وموظفين حقيقيين.",
                "Choose the way that suits you. Real specialists and staff answer."),
    "ct.urgent.title": ("حالة طارئة؟", "Emergency?"),
    "ct.urgent.text": ("لو حاسس إنك في خطر دلوقتي أو مش قادر تفضل في أمان، اتصل فورًا:",
                       "If you feel in danger right now or cannot keep yourself safe, call immediately:"),
    "ct.urgent.hotline": ("الخط الساخن للصحة النفسية (مجاني)", "National mental-health hotline (free)"),
    "ct.urgent.amb": ("الإسعاف", "Ambulance"),
    "ct.reach": ("وسائل التواصل مع الوحدة", "Ways to reach the unit"),
    "ct.phone": ("تليفون", "Phone"),
    "ct.whatsapp": ("واتساب", "WhatsApp"),
    "ct.email": ("بريد إلكتروني", "Email"),
    "ct.visit": ("زيارة الوحدة", "Visit the unit"),
    "ct.location": ("المكان", "Location"),
    "ct.hours": ("مواعيد العمل", "Opening hours"),
    "ct.book.title": ("عايز تحجز ميعاد؟", "Want to book a time?"),
    "ct.book.text": ("احجز جلسة من غير ما تذكر اسمك، والوحدة هتتواصل معاك.", "Book a session without giving your name; the unit will contact you."),
    "ct.book.btn": ("احجز جلسة", "Book a session"),
    "ct.note": ("أرقام وعنوان الوحدة الحالية مؤقتة لحد ما الوحدة تعتمد بياناتها الرسمية.",
                "The unit's numbers and address are placeholders until the unit confirms its official details."),
    "ct.call": ("اتصل", "Call"),
    "ct.write": ("اكتب", "Write"),

    # ---------------------------------------------------------------- privacy
    "pv.title": ("بيان الخصوصية", "Privacy statement"),
    "pv.lead": ("المساعد ده معمول عشان تقدر تسأل وتحجز من غير ما تقلق على خصوصيتك. ده بالظبط اللي بنحفظه وليه.",
                "This assistant is built so you can ask and book without worrying about privacy. Here is exactly what we keep, and why."),
    "pv.keep": ("✅ اللي بنحفظه", "✅ What we keep"),
    "pv.keep.1": ("<b>الحجز:</b> رقم الحجز، تاريخ الطلب، اليوم والوقت المفضلين، طريقة ووسيلة التواصل وحالة الحجز — عشان الوحدة تقدر تكلمك وتأكد الميعاد.",
                  "<b>Booking:</b> booking ID, request date, preferred day and time, contact method and contact, and booking status — so the unit can reach you and confirm."),
    "pv.keep.2": ("<b>إحصائيات مجمّعة:</b> عدد الرسائل من كل نوع في كل يوم — عشان الوحدة تعرف الطلبة محتاجين إيه.",
                  "<b>Aggregate statistics:</b> the number of messages of each type per day — so the unit knows what students need."),
    "pv.keep.3": ("<b>الزيارات:</b> اسم الصفحة والتاريخ بس.", "<b>Visits:</b> page name and date only."),
    "pv.keep.4": ("<b>التقييم:</b> «الرد مفيد؟ نعم/لا» والتاريخ.", "<b>Feedback:</b> “Was this helpful? yes/no” and the date."),
    "pv.never": ("🚫 اللي مش بنحفظه أبدًا", "🚫 What we never keep"),
    "pv.never.1": ("اسمك (مش بنسأل عنه أصلًا)", "Your name (we never ask for it)"),
    "pv.never.2": ("نص أي رسالة بتكتبها في المحادثة", "The text of any message you type in the chat"),
    "pv.never.3": ("عنوان الـ IP أو نوع جهازك أو موقعك", "Your IP address, device type or location"),
    "pv.never.4": ("أي ربط بين الرسائل ورقم الحجز", "Any link between messages and a booking ID"),
    "pv.where.h": ("فين البيانات دي؟", "Where is the data?"),
    "pv.where": ("في ملف Excel واحد (<code>bookings.xlsx</code>) على كمبيوتر وحدة الإرشاد فقط. مش بيترفع على أي سيرفر خارجي ولا بيتبعت لأي جهة.",
                 "In one Excel file (<code>bookings.xlsx</code>) on the counselling unit's computer only. It is not uploaded to any external server or sent to anyone."),
    "pv.who.h": ("مين يقدر يشوفها؟", "Who can see it?"),
    "pv.who": ("موظفين الوحدة المصرّح لهم بس، من صفحة محمية بكلمة سر. الصفحة دي بتعرض الحجوزات والأعداد المجمعة فقط.",
               "Authorised unit staff only, from a password-protected page that shows bookings and aggregate counts only."),
    "pv.check.h": ("إزاي الرسالة بتتفحص؟", "How is a message checked?"),
    "pv.check": ("كل رسالة بتتحلل لحظيًا على جهاز الوحدة (قائمة كلمات + نموذج تعلم آلي) عشان نعرف نوع طلبك ونطمّن إنك مش في خطر، وبعدها النص بيتمسح فورًا.",
                 "Each message is analysed instantly on the unit's machine (a keyword list plus a machine-learning model) to understand your request and make sure you are not in danger; the text is then discarded immediately."),
    "pv.del.h": ("إلغاء أو مسح حجزك", "Cancel or delete your booking"),
    "pv.del": ("كلّم الوحدة برقم الحجز وهتتمسح بياناتك. الحجوزات اللي خلصت بتتمسح بشكل دوري (مقترح: كل 6 شهور).",
               "Contact the unit with your booking ID and your data is deleted. Completed bookings are purged periodically (suggested: every 6 months)."),
    "pv.limit.h": ("حدود السرية", "Limits of confidentiality"),
    "pv.limit": ("الأخصائيين ملتزمين بالسرية، إلا لو فيه خطر واضح على حياتك أو حياة حد تاني.",
                 "Specialists are bound by confidentiality, except where there is clear danger to your life or someone else's."),

    # ---------------------------------------------------------------- errors
    "err.home": ("الصفحة الرئيسية", "Home page"),
}


def tr(key, lang):
    pair = S.get(key)
    if pair is None:
        return key
    return pair[1] if lang == "en" else pair[0]


def split(key, lang, n=None):
    """Return the '|' separated parts of a translation (for cards)."""
    parts = tr(key, lang).split("|")
    return parts if n is None else (parts + [""] * n)[:n]
