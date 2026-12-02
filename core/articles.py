"""Awareness articles (Arabic + English).

STATUS: team DRAFTS — every article must be reviewed and approved by the counselling
unit's specialists before real use. General information only; no diagnosis or treatment.
Fields: slug, icon, cat, minutes, title{ar,en}, summary{ar,en}, body{ar,en}[], tips{ar,en}[], related[]
"""

CATEGORIES = [
    {"key": "basics", "icon": "🤝", "ar": "أساسيات", "en": "Basics"},
    {"key": "study", "icon": "📚", "ar": "الدراسة", "en": "Study"},
    {"key": "wellbeing", "icon": "🌿", "ar": "راحة نفسية", "en": "Wellbeing"},
    {"key": "relationships", "icon": "🫂", "ar": "علاقات", "en": "Relationships"},
]

ARTICLES = [
 {"slug": "what-is-counselling", "icon": "🤝", "cat": "basics", "minutes": 3,
  "title": {"ar": "يعني إيه إرشاد نفسي؟ وليه مش عيب", "en": "What is counselling, and why is it nothing to be ashamed of?"},
  "summary": {"ar": "الإرشاد مش للناس اللي عندها مشكلة كبيرة بس — هو مساحة آمنة تتكلم فيها.",
              "en": "Counselling is not only for big problems — it is a safe space to talk."},
  "body": {"ar": [
      "الإرشاد النفسي هو مقابلة سرية مع أخصائي بيساعدك تفهم اللي بتمر بيه وتلاقي طرق تتعامل بيها معاه.",
      "زيارة الوحدة مش معناها إن فيك حاجة غلط. طلبة كتير بييجوا عشان ضغط الدراسة، أو الغربة، أو مشاكل مع الأهل أو الأصحاب، أو عشان محتارين في اختيار القسم.",
      "الجلسات مجانية، وما حدش من الدكاترة أو أهلك بيعرف إنك جيت. الاستثناء الوحيد هو لو فيه خطر على حياتك أو حياة حد تاني.",
      "أول جلسة غالبًا بتكون تعارف: الأخصائي بيسمعك، وإنت اللي بتقرر تتكلم في إيه."],
   "en": [
      "Counselling is a confidential meeting with a specialist who helps you understand what you are going through and find ways to cope.",
      "Visiting the unit does not mean something is wrong with you. Many students come for study pressure, living away from home, problems with family or friends, or because they are unsure which department to choose.",
      "Sessions are free, and neither your professors nor your family are told you came. The only exception is when someone's life is in danger.",
      "The first session is usually an introduction: the specialist listens, and you decide what to talk about."]},
  "tips": {"ar": ["اكتب في ورقة اللي عايز تقوله قبل الجلسة", "مش لازم تحكي كل حاجة من أول مرة", "ممكن تحجز من غير ما تذكر اسمك من المساعد ده"],
           "en": ["Jot down what you want to say before the session", "You do not have to tell everything at once", "You can book through this assistant without giving your name"]},
  "related": ["exam-stress", "anxiety-basics"]},

 {"slug": "exam-stress", "icon": "📚", "cat": "study", "minutes": 4,
  "title": {"ar": "ضغط الامتحانات", "en": "Exam stress"},
  "summary": {"ar": "شوية قلق قبل الامتحان طبيعي وبيساعدك تركز. المهم ما يزيدش عن حده.",
              "en": "A little worry before an exam is normal and can help you focus. The key is keeping it from taking over."},
  "body": {"ar": [
      "التوتر قبل الامتحان رد فعل طبيعي من الجسم، وبدرجة بسيطة بيزوّد تركيزك.",
      "قسّم المذاكرة لأجزاء صغيرة بأهداف واضحة، وخد راحة قصيرة كل 45–50 دقيقة.",
      "النوم الكويس ليلة الامتحان أهم من السهر لآخر لحظة؛ المخ بيثبّت المعلومات وإنت نايم.",
      "لو القلق مأثر على نومك أو أكلك أو حياتك اليومية لفترة طويلة، كلم الوحدة واحجز جلسة."],
   "en": [
      "Pre-exam tension is a normal body reaction, and in small amounts it sharpens focus.",
      "Split revision into small parts with clear goals, and take a short break every 45–50 minutes.",
      "Good sleep the night before matters more than last-minute cramming; the brain consolidates what you learned while you sleep.",
      "If worry keeps affecting your sleep, eating or daily life for a long time, contact the unit and book a session."]},
  "tips": {"ar": ["خد نفس بطيء من مناخيرك 4 ثواني، اكتمه ثانيتين، وطلّعه 6 ثواني — كرر 5 مرات", "حضّر شنطتك وأدواتك من الليلة اللي قبلها", "بعد كل مادة، ماتراجعش الإجابات مع زمايلك لو بتوترك"],
           "en": ["Breathe in through the nose for 4 seconds, hold for 2, breathe out for 6 — repeat 5 times", "Prepare your bag and tools the night before", "After each exam, avoid comparing answers with classmates if it stresses you"]},
  "related": ["sleep-and-study", "time-management", "exam-day-grounding"]},

 {"slug": "sleep-and-study", "icon": "🌙", "cat": "wellbeing", "minutes": 3,
  "title": {"ar": "النوم والمذاكرة", "en": "Sleep and studying"},
  "summary": {"ar": "النوم مش وقت ضايع — هو جزء من المذاكرة.", "en": "Sleep is not wasted time — it is part of studying."},
  "body": {"ar": [
      "حاول تنام وتصحى في مواعيد ثابتة على قد ما تقدر، حتى في الإجازة.",
      "قلل الموبايل والشاشات قبل النوم بنص ساعة.",
      "قلل القهوة والمشروبات اللي فيها كافيين بعد العصر.",
      "لو فضلت مش عارف تنام أكتر من أسبوعين، اتكلم مع أخصائي في الوحدة."],
   "en": [
      "Try to sleep and wake at regular times as much as you can, even on holidays.",
      "Cut back on phone and screens for half an hour before bed.",
      "Reduce coffee and caffeinated drinks after the afternoon.",
      "If you still cannot sleep for more than two weeks, talk to a specialist at the unit."]},
  "tips": {"ar": ["اكتب أي أفكار شاغلاك في ورقة قبل ما تنام", "الأوضة هادية ومظلمة أحسن", "المنبه بعيد عن السرير عشان ما تتعودش على الغفوة"],
           "en": ["Write down any racing thoughts on paper before bed", "A dark, quiet room helps", "Keep the alarm away from the bed so you do not snooze"]},
  "related": ["exam-stress", "burnout"]},

 {"slug": "time-management", "icon": "⏰", "cat": "study", "minutes": 4,
  "title": {"ar": "تنظيم الوقت والتأجيل", "en": "Time management and procrastination"},
  "summary": {"ar": "التأجيل مش كسل — غالبًا هو هروب من مهمة حاسسها كبيرة أو صعبة.",
              "en": "Procrastination is rarely laziness — it is often avoiding a task that feels big or hard."},
  "body": {"ar": [
      "اكتب كل المطلوب منك في ورقة واحدة، ورتبه حسب الأهمية والميعاد.",
      "ابدأ بأصغر خطوة ممكنة: «هفتح الملف وأقرا أول صفحة» أسهل من «هذاكر المادة».",
      "جرب طريقة 25 دقيقة شغل و5 دقايق راحة.",
      "الوحدة بتعمل ورش عن تنظيم الوقت؛ اسأل عن ميعاد الورشة الجاية."],
   "en": [
      "List everything you must do on one page and rank it by importance and deadline.",
      "Start with the smallest possible step: “open the file and read page one” is easier than “study the subject”.",
      "Try 25 minutes of work followed by a 5-minute break.",
      "The unit runs time-management workshops; ask when the next one is."]},
  "tips": {"ar": ["حط الموبايل في أوضة تانية وقت التركيز", "كافئ نفسك بحاجة صغيرة بعد كل جلسة", "جهّز بكرة النهارده بالليل"],
           "en": ["Leave your phone in another room while focusing", "Reward yourself with something small after each session", "Plan tomorrow tonight"]},
  "related": ["exam-stress", "burnout"]},

 {"slug": "helping-a-friend", "icon": "🫂", "cat": "relationships", "minutes": 4,
  "title": {"ar": "صاحبك مش كويس؟ تعمل إيه", "en": "A friend is struggling — what can you do?"},
  "summary": {"ar": "مش مطلوب منك تحل المشكلة — المطلوب تسمع وتوصّله لحد متخصص.",
              "en": "You are not expected to fix it — listen, and help them reach a professional."},
  "body": {"ar": [
      "اسمعه من غير ما تحكم عليه أو تقلل من اللي هو حاسس بيه.",
      "لو قال كلام عن إنه عايز يموت أو يأذي نفسه، خد الكلام بجدية ومتوعدوش إنك هتخبي ده.",
      "شجّعه يكلم الوحدة أو الخط الساخن 16328، وممكن تعرض تروح معاه.",
      "لو في خطر فوري، اتصل بالإسعاف 123 وما تسيبوش لوحده.",
      "اهتم بنفسك كمان؛ إنك تساند حد ده بيتعب، ومن حقك تطلب دعم إنت كمان."],
   "en": [
      "Listen without judging or minimising what they feel.",
      "If they talk about wanting to die or hurt themselves, take it seriously and do not promise to keep it secret.",
      "Encourage them to contact the unit or the hotline 16328, and offer to go with them.",
      "If there is immediate danger, call the ambulance on 123 and do not leave them alone.",
      "Look after yourself too; supporting someone is tiring and you may ask for support as well."]},
  "tips": {"ar": ["ابدأ بـ «ملاحظ إنك مختلف الفترة دي، حابب تحكيلي؟»", "تجنب نصايح زي «فكّر إيجابي»", "خليك متاح وارجع اطمن عليه"],
           "en": ["Start with “I have noticed you seem different lately — want to talk?”", "Avoid advice like “just think positive”", "Stay available and check in again"]},
  "related": ["what-is-counselling", "low-mood"]},

 {"slug": "anxiety-basics", "icon": "🌀", "cat": "wellbeing", "minutes": 4,
  "title": {"ar": "القلق: إمتى يبقى طبيعي وإمتى أطلب مساعدة؟", "en": "Anxiety: when is it normal, and when to ask for help?"},
  "summary": {"ar": "القلق إحساس طبيعي، لكن لو بقى بياخد حياتك يبقى وقت تتكلم مع حد.",
              "en": "Anxiety is a normal feeling, but when it starts taking over your life it is time to talk to someone."},
  "body": {"ar": [
      "القلق ممكن يظهر في الجسم: خفقان، توتر في العضلات، صعوبة في التنفس، أو معدة مضطربة، وفي الأفكار: «هيحصل الأسوأ».",
      "ده بيحصل لناس كتير، خصوصًا وقت الامتحانات أو التغيير الكبير.",
      "ابدأ بطلب الدعم لو القلق مستمر أغلب الأيام لأسابيع، أو بيمنعك من الدراسة أو الخروج أو النوم.",
      "الأخصائي مش هيشخّصك من أول جلسة؛ هيسمعك ويساعدك تفهم اللي بيحصل وتجرب أدوات عملية."],
   "en": [
      "Anxiety can show up in the body — a racing heart, tense muscles, shortness of breath, an upset stomach — and in thoughts like “the worst will happen”.",
      "It happens to many people, especially around exams or big changes.",
      "Consider asking for support if it lasts most days for weeks, or stops you from studying, going out or sleeping.",
      "A specialist will not label you in the first session; they will listen and help you understand what is happening and try practical tools."]},
  "tips": {"ar": ["جرّب تمرين التنفس 4-2-6", "قلّل المنبهات زي الكافيين والطاقة", "اكتب القلق في ورقة وقسّمه لحاجات تقدر تتحكم فيها وحاجات لا"],
           "en": ["Try the 4-2-6 breathing exercise", "Cut back on stimulants such as caffeine and energy drinks", "Write the worry down and split it into what you can and cannot control"]},
  "related": ["exam-day-grounding", "exam-stress"]},

 {"slug": "exam-day-grounding", "icon": "🧘", "cat": "wellbeing", "minutes": 2,
  "title": {"ar": "تمارين تهدّي بيها نفسك في دقيقتين", "en": "Two-minute grounding exercises"},
  "summary": {"ar": "تنفس وتركيز على الحواس لما التوتر يعلى فجأة.", "en": "Breathing and sensory focus for when stress spikes suddenly."},
  "body": {"ar": [
      "لما التوتر يعلى فجأة، الهدف إنك ترجع للحظة الحالية، مش إنك تقاوم الإحساس.",
      "التمرينين دول بسيطين وتقدر تعملهم في قاعة الامتحان من غير ما حد يلاحظ.",
      "لو الإحساس بيتكرر كتير أو بيخوفك، ده سبب كويس تحجز جلسة."],
   "en": [
      "When stress spikes, the aim is to come back to the present moment, not to fight the feeling.",
      "These two exercises are simple and can be done in an exam hall without anyone noticing.",
      "If the feeling keeps returning or frightens you, that is a good reason to book a session."]},
  "tips": {"ar": ["التنفس: شهيق 4 ثواني، كتم ثانيتين، زفير 6 ثواني (5 مرات)", "5-4-3-2-1: سمّي 5 حاجات تشوفها، 4 تلمسها، 3 تسمعها، 2 تشمها، 1 تدوقها", "حط رجليك على الأرض وحس بتتقل جسمك على الكرسي"],
           "en": ["Breathing: in for 4, hold 2, out for 6 (5 times)", "5-4-3-2-1: name 5 things you see, 4 you touch, 3 you hear, 2 you smell, 1 you taste", "Plant your feet on the floor and feel your weight on the chair"]},
  "related": ["anxiety-basics", "exam-stress"]},

 {"slug": "homesickness", "icon": "🏠", "cat": "relationships", "minutes": 3,
  "title": {"ar": "الغربة والبعد عن الأهل", "en": "Living away from home"},
  "summary": {"ar": "الاشتياق للبيت طبيعي، وفيه طرق تخلي الغربة أخف.", "en": "Missing home is normal, and there are ways to make it easier."},
  "body": {"ar": [
      "الانتقال لمدينة جديدة معناه تغيير في الأكل والروتين والناس، ومن الطبيعي تحس بالوحدة أو الحنين.",
      "الإحساس ده غالبًا بيخف مع الوقت، ومعظم الطلبة الجداد بيمروا بيه.",
      "الروتين الثابت والتواصل المنتظم مع الأهل والانضمام لنشاط أو فريق بيساعدوا كتير."],
   "en": [
      "Moving to a new city means changes in food, routine and people, so feeling lonely or nostalgic is normal.",
      "The feeling usually eases with time, and most new students go through it.",
      "A steady routine, regular contact with family and joining an activity or team help a lot."]},
  "tips": {"ar": ["حدد ميعاد ثابت لمكالمة الأهل", "انضم لأسرة أو نشاط طلابي", "اتعرف على زميل واحد جديد كل أسبوع"],
           "en": ["Set a fixed time for calling home", "Join a student family or activity", "Get to know one new classmate each week"]},
  "related": ["what-is-counselling", "low-mood"]},

 {"slug": "burnout", "icon": "🔋", "cat": "study", "minutes": 4,
  "title": {"ar": "الإرهاق وفقدان الحماس", "en": "Burnout and losing motivation"},
  "summary": {"ar": "لما تحس إنك مرهق ومفيش حاجة بتفرق — ده إشارة تهدّي مش إشارة ضعف.",
              "en": "Feeling drained and indifferent is a signal to slow down, not a sign of weakness."},
  "body": {"ar": [
      "الإرهاق بيحصل بعد فترة طويلة من الضغط من غير راحة كفاية: تعب دايم، قلة تركيز، وإحساس إن المجهود مش بيفرق.",
      "ابدأ بتقليل الحمل لو تقدر، وخد راحة حقيقية بعيدة عن الشاشات.",
      "لو الإحساس ده مستمر وبتفقد الاهتمام بحاجات كنت بتحبها، الوحدة هتساعدك."],
   "en": [
      "Burnout follows a long stretch of pressure without enough rest: constant tiredness, poor focus and a feeling that effort makes no difference.",
      "Start by lowering the load if you can, and take real rest away from screens.",
      "If it persists and you lose interest in things you used to enjoy, the unit can help."]},
  "tips": {"ar": ["حط وقت للأكل والحركة والنوم زي ما بتحط وقت للمذاكرة", "قسّم الهدف الكبير لخطوات يومية صغيرة", "احتفل بالإنجاز الصغير"],
           "en": ["Schedule meals, movement and sleep as you schedule study", "Split the big goal into small daily steps", "Celebrate small wins"]},
  "related": ["time-management", "sleep-and-study"]},

 {"slug": "choosing-direction", "icon": "🧭", "cat": "study", "minutes": 3,
  "title": {"ar": "محتار في القسم أو المستقبل؟", "en": "Unsure about your department or future?"},
  "summary": {"ar": "الحيرة طبيعية، وفيه خطوات تساعدك تاخد قرار على أساس.", "en": "Uncertainty is normal, and some steps help you decide on solid ground."},
  "body": {"ar": [
      "اختيار القسم أو المسار قرار كبير ومن الطبيعي تحس بالتردد.",
      "اكتب الحاجات اللي بتستمتع بيها والحاجات اللي بتبرع فيها، وشوف أنهي أقسام بتجمعهم.",
      "اتكلم مع طلبة أكبر وخريجين، وشوف المواد الفعلية في القسم مش بس اسمه.",
      "الوحدة بتقدم جلسات إرشاد أكاديمي ومهني تساعدك ترتب أفكارك."],
   "en": [
      "Choosing a department or track is a big decision, and hesitation is normal.",
      "List what you enjoy and what you are good at, and see which departments combine them.",
      "Talk to older students and graduates, and look at the actual courses, not just the department name.",
      "The unit offers academic and career counselling sessions to help you organise your thoughts."]},
  "tips": {"ar": ["اعمل جدول بإيجابيات وسلبيات كل اختيار", "جرب مشروع صغير في المجال قبل ما تقرر", "القرار مش نهائي للأبد في أغلب الحالات"],
           "en": ["Make a pros-and-cons table for each option", "Try a small project in the field before deciding", "In most cases the decision is not permanent"]},
  "related": ["what-is-counselling", "burnout"]},

 {"slug": "conflict-with-others", "icon": "💬", "cat": "relationships", "minutes": 3,
  "title": {"ar": "مشاكل مع الأصحاب أو الأهل", "en": "Conflicts with friends or family"},
  "summary": {"ar": "الخلاف طبيعي، وطريقة الكلام ممكن تغيّر النتيجة.", "en": "Disagreements are normal, and how you talk can change the outcome."},
  "body": {"ar": [
      "الخلافات جزء من أي علاقة، والمهم نتعامل معاها من غير ما نجرح بعض.",
      "اختار وقت هادي للكلام، وابدأ بوصف إحساسك بدل اتهام الطرف التاني: «أنا حاسس إني…».",
      "اسمع للطرف التاني من غير مقاطعة، وحاول تفهم وجهة نظره حتى لو مش موافق.",
      "لو الخلاف بيأثر على نومك ودراستك أو حاسس إنك عالق، الأخصائي ممكن يساعدك تجهز للمحادثة."],
   "en": [
      "Conflicts are part of every relationship; what matters is handling them without hurting each other.",
      "Pick a calm time to talk and describe how you feel instead of blaming: “I feel…”.",
      "Listen to the other person without interrupting and try to understand their view even if you disagree.",
      "If the conflict affects your sleep or studies or you feel stuck, a specialist can help you prepare for the conversation."]},
  "tips": {"ar": ["خد استراحة لو الكلام سخن", "ركّز على موضوع واحد في المرة", "اعتذر عن جزئك لو كان فيه"],
           "en": ["Take a break if the talk heats up", "Focus on one issue at a time", "Apologise for your part if there was one"]},
  "related": ["helping-a-friend", "homesickness"]},

 {"slug": "low-mood", "icon": "🌧️", "cat": "wellbeing", "minutes": 4,
  "title": {"ar": "لما المزاج يقع: علامات تستاهل جلسة", "en": "When your mood drops: signs worth a session"},
  "summary": {"ar": "الحزن جزء من الحياة، لكن في علامات بتقول إن الوقت جه تطلب دعم.",
              "en": "Sadness is part of life, but some signs say it is time to ask for support."},
  "body": {"ar": [
      "كلنا بنمر بأيام وحشة. لكن لو الحزن أو الفراغ أو فقدان الاهتمام مستمرين أغلب الأيام لأسبوعين أو أكتر، ابدأ تتكلم مع حد.",
      "علامات تانية: تغيير كبير في النوم أو الأكل، انسحاب من الناس، أو صعوبة في التركيز.",
      "طلب المساعدة خطوة قوة. الأخصائي بيسمعك من غير حكم.",
      "لو جاتلك أفكار إنك تأذي نفسك أو إنك مش عايز تعيش، اتصل بالخط الساخن 16328 أو الإسعاف 123 أو اتكلم مع حد قريب منك فورًا."],
   "en": [
      "Everyone has bad days. But if sadness, emptiness or loss of interest lasts most days for two weeks or more, start talking to someone.",
      "Other signs: big changes in sleep or appetite, withdrawing from people, or trouble concentrating.",
      "Asking for help is a strong step. A specialist listens without judgement.",
      "If you have thoughts of hurting yourself or not wanting to live, call the hotline 16328 or the ambulance 123, or talk to someone close to you right away."]},
  "tips": {"ar": ["ابعت رسالة لصاحب أو حد من أهلك النهارده", "خد مشوار قصير برا البيت", "احجز جلسة من المساعد من غير ما تذكر اسمك"],
           "en": ["Message a friend or family member today", "Take a short walk outside", "Book a session through the assistant without giving your name"]},
  "related": ["helping-a-friend", "anxiety-basics"]},
]

# stored in the same shape the app expects
def by_slug(slug):
    return next((a for a in ARTICLES if a["slug"] == slug), None)
