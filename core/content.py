"""Approved content shown by the assistant.

RULE: the assistant only shows text from this file. It never generates
advice, never diagnoses and never gives treatment advice.
STATUS: every text below is a DRAFT written by the student team and must be
reviewed and approved by the unit's specialists before any pilot.
"""
from config import NATIONAL_HOTLINE, UNIT

APPROVAL_STATUS = "DRAFT – pending approval by the counselling unit's specialists"

INTRO = {
    "ar": ("أهلًا بيك 👋 أنا <b>مساعد آلي</b> (برنامج كمبيوتر، مش إنسان) تابع لوحدة الإرشاد. "
           "أقدر أعرّفك بخدمات الوحدة، وأحجزلك جلسة من غير ما أسألك عن اسمك، وأوريك مقالات توعية. "
           "<br>أنا مش معالج ومش بقدّم تشخيص. لو محتاج تتكلم مع إنسان دلوقتي، استخدم الشريط الأحمر فوق."),
    "en": ("Hi 👋 I'm an <b>automated assistant</b> (a computer program, not a person) for the counselling unit. "
           "I can explain the unit's services, book a session without asking your name, and show awareness articles. "
           "<br>I'm not a therapist and I don't diagnose. To talk to a person now, use the red banner at the top."),
}

RESPONSES = {
    "services": {
        "ar": (f"<b>خدمات {UNIT['name_ar']}:</b><ul>"
               "<li>جلسات إرشاد نفسي فردية – <b>مجانية وسرية</b></li>"
               "<li>إرشاد أكاديمي: تنظيم الوقت، مهارات المذاكرة، اختيار القسم</li>"
               "<li>ورش وندوات توعية وجلسات دعم جماعي</li>"
               "<li>توجيه لجهات متخصصة لو احتاج الأمر</li></ul>"
               f"📍 {UNIT['location_ar']}<br>🕘 {UNIT['hours_ar']}<br>"
               f"☎️ {UNIT['phone']} – ✉️ {UNIT['email']}<br>"
               "الأخصائيين مش بيكتبوا أدوية، وما بيتكلموش عن جلستك مع أي حد إلا في حالة خطر على حياتك أو حياة غيرك."),
        "en": ("<b>Our services:</b><ul>"
               "<li>Individual counselling sessions – <b>free and confidential</b></li>"
               "<li>Academic guidance: time management, study skills, choosing a department</li>"
               "<li>Awareness workshops and group support sessions</li>"
               "<li>Referral to specialised services when needed</li></ul>"
               f"📍 {UNIT['location_en']}<br>🕘 {UNIT['hours_en']}<br>"
               f"☎️ {UNIT['phone']} – ✉️ {UNIT['email']}<br>"
               "Counsellors do not prescribe medication, and they keep what you say private unless "
               "someone's life is in danger."),
    },
    "stress": {
        "ar": ("واضح إن الفترة دي فيها ضغط عليك، وده شعور طبيعي وكتير من الطلبة بيمرّوا بيه. 💙<br>"
               "كتبت الوحدة مقالات قصيرة ممكن تفيدك: "
               "<a href='/awareness/exam-stress'>ضغط الامتحانات</a> · "
               "<a href='/awareness/sleep-and-study'>النوم والمذاكرة</a> · "
               "<a href='/awareness/time-management'>تنظيم الوقت</a><br>"
               "ولو حابب تتكلم مع أخصائي، أقدر أحجزلك جلسة دلوقتي."),
        "en": ("It sounds like you're under pressure right now — that's common and many students feel it. 💙<br>"
               "The unit wrote short articles that may help: "
               "<a href='/awareness/exam-stress'>Exam stress</a> · "
               "<a href='/awareness/sleep-and-study'>Sleep & study</a> · "
               "<a href='/awareness/time-management'>Time management</a><br>"
               "If you'd like to talk to a counsellor, I can book a session for you now."),
    },
    "booking": {
        "ar": "تمام 👍 اختار اليوم والوقت وطريقة التواصل في الفورم اللي تحت. <b>مش هنسألك عن اسمك.</b>",
        "en": "Sure 👍 choose a day, a time and how we should contact you below. <b>We won't ask for your name.</b>",
    },
    "other": {
        "ar": "أنا مساعد وحدة الإرشاد بس، فممكن ما أعرفش أرد على ده. اختار من القائمة أو اكتبلي محتاج إيه من الوحدة.",
        "en": "I'm only the counselling unit's assistant, so I may not be able to help with that. "
              "Please pick an option below or tell me what you need from the unit.",
    },
    "unsure": {
        "ar": "مش متأكد إني فهمتك صح 🙏 تحب تختار من القائمة؟",
        "en": "I'm not sure I understood 🙏 Would you like to choose from the menu?",
    },
}

CRISIS = {
    "ar": ("<b>شكرًا إنك قلت كده. اللي إنت حاسس بيه مهم، وإنت مش لوحدك.</b><br>"
           "أنا برنامج ومش هقدر أساعدك في ده لوحدي، لكن فيه ناس حقيقيين جاهزين يسمعوك <b>دلوقتي</b>:"),
    "en": ("<b>Thank you for telling me. What you're feeling matters, and you are not alone.</b><br>"
           "I'm a program and can't help with this on my own, but real people are ready to listen <b>right now</b>:"),
}

CRISIS_CONTACTS = [
    {"label_ar": "الخط الساخن للصحة النفسية (مجاني، 24 ساعة)", "label_en": "National mental-health hotline",
     "value": NATIONAL_HOTLINE, "href": f"tel:{NATIONAL_HOTLINE}"},
    {"label_ar": "تليفون وحدة الإرشاد", "label_en": "Counselling unit phone",
     "value": UNIT["phone"], "href": f"tel:{UNIT['phone']}"},
    {"label_ar": "واتساب الوحدة", "label_en": "Unit WhatsApp",
     "value": UNIT["whatsapp"], "href": f"https://wa.me/2{UNIT['whatsapp']}"},
    {"label_ar": "الإسعاف (لو في خطر فوري)", "label_en": "Ambulance (immediate danger)",
     "value": "123", "href": "tel:123"},
]

from core.articles import ARTICLES as AWARENESS, CATEGORIES as AWARENESS_CATEGORIES  # noqa: E402


def awareness_by_slug(slug):
    return next((a for a in AWARENESS if a["slug"] == slug), None)
