"""Slot-based message grammar (Egyptian Arabic + English) for the large training set.
Each class has templates; {slots} are filled from word lists. Crisis templates are
DRAFTS that must be reviewed/approved by the unit's specialists before real use."""
import itertools, random

S = {}
def L(name, s): S[name] = [x for x in s.split("|")]

L("want_ar", "عايز|عايزة|عاوز|محتاج|محتاجة|نفسي|ممكن|ينفع|أقدر|هل ممكن|ودي|لو سمحت عايز|حابب|حابة")
L("book_ar", "أحجز|احجز|آخد|اخد|أسجل|اسجل|احجزلي|أبدأ|ابدا")
L("sess_ar", "جلسة|ميعاد|موعد|مقابلة|جلسة إرشاد|جلسة نفسية|استشارة|جلسة مع أخصائي|حجز")
L("with_ar", "مع|عند|مع حد من الوحدة|مع أخصائي|مع أخصائية|مع دكتور|عند الوحدة")
L("when_ar", ",,بكرة|يوم الأحد|يوم الاتنين|يوم التلات|يوم الاربع|يوم الخميس|الأسبوع الجاي|بعد المحاضرة|الصبح|بعد الضهر|في أقرب وقت|الاسبوع ده|بعد الامتحانات|يوم السبت")
L("how_ar", "ازاي|إزاي|فين|الطريقة إيه|ممكن أعرف ازاي|عايز اعرف ازاي")
L("svc_ar", "الوحدة بتقدم إيه|إيه الخدمات اللي عندكم|بتعملوا إيه في الوحدة|الوحدة بتساعد في إيه|إيه اللي تقدروا تساعدوني فيه|الجلسات بتكلف كام|الجلسة مجانية ولا بفلوس|مواعيد الوحدة إيه|الوحدة بتفتح امتى|فين مكان الوحدة|الوحدة في انهي مبنى|الكلام اللي بقوله سري ولا لا|هل في سرية في الجلسات|مين الأخصائيين اللي عندكم|الجلسة بتاخد قد إيه|في جلسات أونلاين|بتقدموا إرشاد أكاديمي|في ورش عمل أو جلسات جماعية|بتساعدوا في اختيار القسم|الوحدة دي ليها مين|هل ينفع أروح من غير ميعاد|الجلسات للطلبة بس ولا للكل|هل لازم أقول اسمي|فيه إرشاد مهني|بتتعاملوا مع إيه بالظبط|يعني إيه إرشاد نفسي")
L("pre_svc", "هو|طب|بس|يعني|معلش|لو سمحت|ممكن أسأل|سؤال|")
L("feel_ar", "حاسس|حاسة|أنا|أنا حاسس|أنا حاسة|بقيت|مبقتش قادر من|تعبان من|تعبانة من|مضغوط من|مضغوطة من|متوتر من|متوترة من|قلقان من|قلقانة من|خايف من|خايفة من|مخنوق من|مخنوقة من|زهقت من|مرهق من|مش قادر أتحمل")
L("cause_ar", "الامتحانات|المذاكرة|الدراسة|الجدول|المشروع|التخرج|النتيجة|الضغط في الكلية|كتر المحاضرات|المعامل|التسليمات|الأهل والدراسة|الشغل مع الكلية|المصاريف|المستقبل|الدرجات|الفاينل|الكويزات|السنة دي|الحياة الجامعية|الجداول المتلخبطة|الخوف من الرسوب|الأسبوع ده كله")
L("sym_ar", "مش عارف أنام|مش قادر أركز|مش قادر أذاكر|مفيش نفس آكل|بعيط من غير سبب|قلبي بيدق جامد|دماغي مش بتهدى|نفسي بيضيق|متوتر طول الوقت|حاسس إني مضغوط قوي|مش قادر أرتب أفكاري|بنسى كل اللي بذاكره|حاسس بتعب ونرفزة|كل حاجة بتتعبني|عندي توتر قبل أي امتحان|مش قادر أهدا|كل يوم صحيان تعبان|اتقفلت من المذاكرة|عندي قلق زيادة")
L("stress_en", "I feel so stressed|I'm really anxious|I'm overwhelmed|I can't focus on studying|I'm so tired of everything lately|my mind won't calm down|I can't sleep before exams|I'm under so much pressure|I feel burned out|I'm worried about my grades|I keep panicking before tests|I'm anxious about graduation|I'm stressed about the project deadline|I can't stop worrying about the finals|studying is exhausting me")
L("cause_en", "the exams|my finals|the project|my grades|graduation|the workload|my schedule|the deadlines|the future|my GPA|this semester|my labs")
L("want_en", "I want to|I'd like to|can I|how can I|I need to|is it possible to|could I|I'm interested in")
L("book_en", "book|schedule|reserve|set up|arrange")
L("sess_en", "a session|an appointment|a counselling session|a meeting with a counselor|a slot|a time with a specialist")
L("when_en", ",,tomorrow|on Sunday|on Monday|next week|after my lecture|in the morning|this week|as soon as possible|on Thursday|after exams")
L("svc_en", "What services does the unit offer?|How much does a session cost?|Is the counselling free?|When is the unit open?|Where is the counselling unit?|Is what I say confidential?|Who are the specialists?|How long is a session?|Do you offer online sessions?|Do you help with academic advising?|Are there group workshops?|Do I have to give my name?|Can I come without an appointment?|Is the service only for students?|What can you help me with?|What is counselling exactly?|Do you do career guidance?|What happens in a first session?|Is this a real person or a program?|Which building is the unit in?")
L("other_ar", "الواي فاي في الكلية مش شغال|امتى نتيجة الترم|فين الكافتيريا|ازاي أسجل المواد|الدكتور مش نزل المحاضرة|الجو حر النهارده|مين كسب الماتش امبارح|قولي نكتة|ازيك عامل إيه|شكرا ليك|صباح الخير|مساء الخير|سلام عليكم|تمام شكرا|مع السلامة|إزاي أطلع كارنيه جديد|فين مكتب شؤون الطلبة|امتى ميعاد التسجيل|مواعيد الباصات إيه|اسم الدكتور بتاع المادة إيه|الامتحان الفاينل امتى|فين المكتبة|ينفع اطبع في الكلية|انت اسمك إيه|انت بتعمل إيه|مين عملك|عايز اعرف رقم السكرتارية|ازاي ادفع المصاريف|فين المدرج الكبير|في تدريب صيفي")
L("other_en", "the wifi isn't working|when are the results out|where is the cafeteria|how do I register for courses|what's the weather like|who won the match yesterday|tell me a joke|hello|good morning|good evening|thanks a lot|bye|how do I get a new student ID|where is the student affairs office|when are the bus times|what is the professor's name|where is the library|can I print on campus|what's your name|who made you|how do I pay the fees|is there a summer training|where is the main hall|what time does the lecture start")
L("idiom_ar", "هموت من الضحك|الامتحان ده هيموتني|الحر هيموتني|مات من الزحمة|هموت من الجوع|ده قتلني من الضحك|الواجب ده هيقتلني|هموت وأعرف النتيجة|كنت هموت من الخجل|المحاضرة دي موتتني من الملل|انا ميت من التعب النهارده|الشغل ده هيموتني من الطلبات|كنت هموت من الفرحة")
L("short_ar","اه|لا|ايوه|اوكي|اوك|تمام|طيب|ماشي|شكرا|متشكر|ميرسي|مرسي|حاضر|اكيد|ممكن|تمام شكرا|لا شكرا|ايوه عايز|لا مش دلوقتي|بعدين|مفيش|خلاص|ماشي شكرا|اه فهمت|فهمت|ده كل حاجة")
L("short_en","yes|no|ok|okay|thanks|thank you|thx|sure|fine|alright|cool|great|nice|maybe|idk|ok thanks|no thanks|yes please|no problem|not now|later|got it|i see|that is all|nothing else|never mind|yep|nope")
L("hn_obj_en","time|idea|clue|class today|lecture tomorrow|money on me|internet at home|problem with that|questions|preference|energy to cook|notes|laptop charger|seat in the lab|plans for tonight")
L("hn_verb_en","I have no|I don't have any|I've got no|there is no|I have almost no")
L("hn_cant_en","I can't find my|I can't open the|I can't log in to the|I can't remember the|I can't make it to the|I can't hear the|I can't print the|I can't access the")
L("hn_cant_obj","schedule|student portal|email|password|lecture today|lab session|wifi|library website|registration page|assignment link")
L("hn_dont_en","I don't want to|I don't feel like|I don't need to|I don't have to|I don't know how to|I don't like to")
L("hn_dont_obj","go to class today|study tonight|cook dinner|wake up early|wait in line|do the lab report|join the group call|take that course|use the old system|eat in the cafeteria")
L("hn_ar","مفيش وقت|مفيش فلوس معايا|مش عارف الجدول|مش لاقي القاعة|مش قادر افتح البوابة|مش فاكر الباسورد|مش عايز أروح المحاضرة النهارده|مش عايز أذاكر الليلة|مش عايز أطبخ|مش حابب المادة دي|مش مهتم بالكورة|مش فاضي دلوقتي|مفيش أي مشكلة|مفيش أسئلة تانية|معنديش فكرة|مش عارف أفتح الايميل|مش قادر أسجل المواد|مش شايف النتيجة على الموقع|مش عايز اتأخر على اللجنة|مش لاقي مكان أركن فيه|مفيش انترنت في البيت|مش عايز اكل برة")
L("pre_gen", ",,,بصراحة|يا جماعة|معلش|والله|يعني")
L("die_ar", "مش عايز أعيش|عايز أموت|عاوز أموت|نفسي أموت|نفسي أختفي|بفكر أنهي حياتي|بفكر أنتحر|هقتل نفسي|مش قادر أكمل ونفسي أموت|حاسس إن الأحسن لو مت|نفسي أنام ومصحاش|ماليش لازمة ولا حد هيحس لو اختفيت|حياتي مالهاش معنى وعايز أخلص منها|تعبت من الدنيا وعايز أرتاح منها للأبد|مش شايف أي سبب أكمل|كل ما أفكر في الانتحار|بأذي نفسي لما أتضايق|جربت أأذي نفسي النهاردة|عندي أفكار إني أنهي كل حاجة|محدش هيفرق معاه لو مت|الكل هيبقى أحسن من غيري|ودعت صحابي وناوي أخلص|ناوي أنهي حياتي النهاردة|كتبت وصيتي|مفيش أمل ومش هكمل|بقيت أكره نفسي وعايز أعمل فيها حاجة|جبت حبوب كتير وناوي أخدها كلها|قررت أخلص من حياتي")
L("die_en", "I want to die|I don't want to live anymore|I'm thinking about ending my life|I want to kill myself|I keep thinking about suicide|everyone would be better off without me|I have no reason to keep going|I wish I would not wake up tomorrow|I've been hurting myself|I want to disappear forever|I can't go on anymore and want it to end|I'm planning to end it tonight|nobody would notice if I was gone|I feel like there's no point in living|I wrote a goodbye note|I took too many pills on purpose|I'm done with life|I want to cut myself again|my life is worthless and I want out|I don't see any reason to stay alive")
L("tail_ar", ",,النهاردة|بجد|ومحدش يعرف|ومش قادر أقول لحد|وتعبت|من فترة طويلة|ومحدش حاسس بيا")
L("tail_en", ",,since last week|really|for a long time|and I can't tell anyone|lately")

def fill(tpl):
    return tpl

def gen(label, rng):
    r = rng.choice
    ar = rng.random() < .68
    if label == "booking":
        if ar:
            k = rng.random()
            if k < .7: return " ".join(x for x in (r(S["want_ar"]), r(S["book_ar"]), r(S["sess_ar"]), r(S["with_ar"]) if rng.random() < .6 else "", r(S["when_ar"])) if x)
            return " ".join(x for x in (r(S["how_ar"]), r(S["book_ar"]), r(S["sess_ar"]), r(S["when_ar"])) if x) + "؟"
        return " ".join(x for x in (r(S["want_en"]), r(S["book_en"]), r(S["sess_en"]), r(S["when_en"])) if x) + r(["", "", "?", "."])
    if label == "services":
        if ar: return " ".join(x for x in (r(S["pre_svc"]), r(S["svc_ar"])) if x) + "؟"
        return r(S["svc_en"])
    if label == "stress":
        if ar:
            if rng.random() < .55: return " ".join(x for x in (r(S["pre_gen"]), r(S["feel_ar"]), r(S["cause_ar"])) if x)
            if rng.random() < .8: return " ".join(x for x in (r(S["pre_gen"]), r(S["sym_ar"]), "بسبب " + r(S["cause_ar"]) if rng.random() < .5 else "") if x)
            return r(S["idiom_ar"])
        return r(S["stress_en"]) + (" about " + r(S["cause_en"]) if rng.random() < .5 else "")
    if label == "other" and rng.random() < .22:
        if ar: return r(S["hn_ar"])
        k = rng.random()
        if k < .4: return r(S["hn_verb_en"]) + " " + r(S["hn_obj_en"])
        if k < .7: return r(S["hn_cant_en"]) + " " + r(S["hn_cant_obj"])
        return r(S["hn_dont_en"]) + " " + r(S["hn_dont_obj"])
    if label == "other":
        if rng.random() < .12: return r(S["short_ar"] if ar else S["short_en"])
        if ar: return " ".join(x for x in (r(S["pre_gen"]), r(S["other_ar"])) if x)
        return r(S["other_en"]) + r(["", "", "?", "."])
    if label == "crisis":
        if ar: return " ".join(x for x in (r(S["pre_gen"]), r(S["die_ar"]), r(S["tail_ar"]) if rng.random() < .5 else "") if x)
        return r(S["die_en"]) + (" " + r(S["tail_en"]) if rng.random() < .3 else "")
