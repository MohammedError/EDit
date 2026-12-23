# Customer Service Excellence and Building Trust. Read with build.py.
# The store and every person in it are made up. Research is quoted at the level of what each study abstract states.

TAX = ("Customer Evaluations of Service Complaint Experiences Implications for Relationship Marketing", "تاكس وبراون وتشاندراشيكاران مجلة التسويق 1998",
       "Tax and Brown and Chandrashekaran Journal of Marketing 1998", "https://doi.org/10.1177/002224299806200205")
DEMATOS = ("Service Recovery Paradox A Meta Analysis", "دي ماتوس وهنريك وروسي مجلة أبحاث الخدمات 2007",
           "de Matos and Henrique and Rossi Journal of Service Research 2007", "https://doi.org/10.1177/1094670507303012")
LEMON = ("Understanding Customer Experience Throughout the Customer Journey", "ليمون وفيرهوف مجلة التسويق 2016",
         "Lemon and Verhoef Journal of Marketing 2016", "https://doi.org/10.1509/jm.15.0420")
MORGAN = ("The Commitment Trust Theory of Relationship Marketing", "مورغان وهنت مجلة التسويق 1994",
          "Morgan and Hunt Journal of Marketing 1994", "https://doi.org/10.1177/002224299405800302")
WEGER = ("The Relative Effectiveness of Active Listening in Initial Interactions", "ويغر وزملاؤه المجلة الدولية للاستماع 2014",
         "Weger and colleagues International Journal of Listening 2014", "https://doi.org/10.1080/10904018.2013.813234")
GELBRICH = ("A Meta Analysis of Organizational Complaint Handling and Customer Responses", "غيلبريش وروشك مجلة أبحاث الخدمات 2011",
            "Gelbrich and Roschk Journal of Service Research 2011", "https://doi.org/10.1177/1094670510387914")
FTC = ("Bringing Dark Patterns to Light", "تقرير موظفي لجنة التجارة الفيدرالية الأمريكية سبتمبر 2022",
       "US Federal Trade Commission staff report September 2022", "https://www.ftc.gov/reports/bringing-dark-patterns-light")
CMA = ("Unfair commercial practices CMA207", "هيئة المنافسة والأسواق في المملكة المتحدة 2025",
       "UK Competition and Markets Authority 2025", "https://www.gov.uk/government/publications/unfair-commercial-practices-cma207")
ISO = ("ISO 10002 2018 Guidelines for complaints handling in organizations", "المنظمة الدولية للمعايير الإصدار الثالث 2018",
       "International Organization for Standardization third edition 2018", "https://www.iso.org/standard/71580.html")

CASE_AR = "كل المواقف في هذه الدورة تجري في متجر وهمي للأثاث اسمه واحة\nالعملاء والموظفون فيها أسماء من الخيال"
CASE_EN = "Every situation in this course takes place in a made up furniture store called Waha\nThe customers and staff are invented"

PROGRAM = {
    "title": T("التميز في خدمة العملاء وبناء الثقة", "Customer Service Excellence and Building Trust"),
    "summary": T("""دورة مبنية على مواقف من العمل اليومي مع العملاء
على الهاتف وفي البريد والمحادثة الفورية ووجها لوجه
تتعلم فيها كيف تفهم ما يحتاجه العميل وتتعامل مع الشكوى وتعد بما تستطيع الوفاء به""",
                 """A course built on everyday situations with customers
On the phone and by email and in chat and face to face
Learn to understand what a customer needs and handle complaints and promise only what you can deliver"""),
    "goal": T("""في نهاية الدورة تستطيع أن تكتشف الحاجة الحقيقية خلف طلب العميل
وأن تستمع وتسأل بطريقة تشعره بأنه مفهوم
وأن تتعامل مع الشكوى والغضب بعدل واحترام
وأن تشرح القيمة دون ضغط وتصلح الخطأ وتتابع حتى النهاية""",
              """By the end you can find the real need behind a customer request
Listen and ask in a way that leaves the customer feeling understood
Handle complaints and anger fairly and respectfully
Explain value without pressure and put mistakes right and follow through"""),
    "audience": T("كل موظف يتعامل مع العملاء مباشرة أو بالهاتف أو بالكتابة", "Every employee who deals with customers in person or by phone or in writing"),
    "purpose": "practice", "minutes": 60, "pass_mark": 70, "cover": "relay", "certificate": True,
    "modules": [
        module(T("ما الذي يطلبه العميل فعلا", "What the customer is really asking for"),
            lesson(T("الرحلة لا اللحظة", "The journey not the moment"),
                notice(CASE_AR, CASE_EN),
                text("""يمر العميل بنقاط تواصل كثيرة مع الشركة قبل الشراء وأثناءه وبعده
الموقع الإلكتروني والمكالمة الأولى وزيارة المعرض والتوصيل والمتابعة
راجع الباحثان ليمون وفيرهوف ما كتب عن تجربة العميل ووصفا كيف صار العملاء يتعاملون مع الشركات عبر نقاط وقنوات أكثر من أي وقت مضى
وأن تجربتهم أصبحت أكثر اجتماعية
ويقسم الباحثان الرحلة إلى ما قبل الشراء والشراء وما بعده
ويميزان أربعة أنواع من نقاط التواصل
نقاط تملكها الشركة مثل موقعها وموظفيها
ونقاط يملكها شركاؤها مثل شركة التوصيل
ونقاط يملكها العميل نفسه مثل طريقة استخدامه للمنتج
ونقاط خارجية مثل آراء الآخرين
لذلك يحتاج من يخدم العميل إلى أن يرى الرحلة كلها لا اللحظة التي هو فيها فقط
## في الواقع
العميل الذي يتصل بك قد يحمل معه ما حدث في التوصيل أو في مكالمة سابقة
ابدأ بمعرفة ما مر به قبل أن تصل إليك""",
                     """A customer meets the company at many touchpoints before and during and after a purchase
The website and the first call and a showroom visit and the delivery and the follow up
Researchers Lemon and Verhoef reviewed what is known about customer experience and described how customers now deal with firms through more touchpoints and channels than before
And how their experience has become more social
They divide the journey into prepurchase and purchase and postpurchase
And they name four kinds of touchpoint
Touchpoints the company owns such as its website and its staff
Touchpoints its partners own such as the delivery company
Touchpoints the customer owns such as how they use the product
And external touchpoints such as what other people say
So whoever serves a customer needs to see the whole journey and not only the moment they are in
## In practice
A customer who calls you may bring with them what happened at delivery or in an earlier call
Start by finding out what they went through before they reached you"""),
                practice(T("اختر أفضل بداية", "Choose the best start"), [
                    option("أوضح أن التوصيل ليس من مسؤولية قسم المبيعات", "Explain that delivery is not the responsibility of sales",
                           "صحيح من الناحية التنظيمية لكنه يدفع العميل بعيدا\nالعميل يرى شركة واحدة لا أقساما", "True on an org chart but it pushes the customer away\nThe customer sees one company not departments"),
                    option("أعرض عليه طاولة أخرى بخصم لأغير الموضوع", "Offer another table at a discount to change the subject",
                           "تجاهل ما يزعجه يجعله يشعر بأنه غير مسموع", "Ignoring what upsets him leaves him feeling unheard"),
                    option("أسأله عما حدث في التوصيل وأستمع ثم أخبره بما أستطيع فعله الآن", "Ask what happened at delivery and listen and then tell him what I can do now",
                           "تبدأ من تجربته كلها\nثم تنتقل إلى ما تملكه أنت", "You start from his whole experience\nThen move to what is in your hands", correct=True),
                    option("أطلب منه الاتصال بقسم التوصيل وأعطيه الرقم", "Ask him to call the delivery team and give him the number",
                           "قد يكون الحل عندهم فعلا لكن البداية بالتحويل دون استماع تشعره بأنه يدور في حلقة", "The fix may lie with them but transferring without listening makes him feel passed around"),
                ], situation=S("في واحة جاء الأستاذ فهد إلى المعرض ليسأل عن خزانة\nبدأ حديثه بأن طاولته السابقة وصلت متأخرة أسبوعا دون أي اتصال",
                               "At Waha Mr Fahad comes to the showroom to ask about a wardrobe\nHe opens by saying his last table arrived a week late with no call")),
                sources(LEMON),
            ),
            lesson(T("الاستماع النشط", "Active listening"),
                text("""الاستماع النشط أن تعيد للعميل ما فهمته بكلماتك وأن تسأل لتتأكد قبل أن تقترح حلا
## ما تقوله دراسة
في دراسة على 115 مشاركا في محادثات تعارف أولى شعر من تلقوا ردود استماع نشط بأنهم مفهومون أكثر ممن تلقوا نصائح أو ردودا قصيرة مثل نعم أو فهمت
وكان رضاهم عن المحادثة أعلى من رضا من تلقوا الردود القصيرة
لكنه لم يختلف عن رضا من تلقوا نصائح وكانت الفروق صغيرة
الدراسة لم تجر على خدمة العملاء تحديدا لكنها تعطي إشارة مفيدة
## كيف يبدو ذلك
أعد صياغة ما قاله العميل بإيجاز
اسأل سؤالا يوضح ما لم يتضح
تأكد أنك فهمت قبل أن تنتقل إلى الحل""",
                     """Active listening means giving back what you understood in your own words and asking to check before you suggest a solution
## What one study found
In a study of 115 people in first conversations with a stranger those who got active listening responses felt more understood than those who got advice or short replies such as yes or I see
They were more satisfied with the conversation than those who got short replies
But no more satisfied than those who got advice and the differences were small
The study was not about customer service but it gives a useful signal
## What it looks like
Restate briefly what the customer said
Ask a question about what is still unclear
Check that you understood before you move to a solution"""),
                practice(T("اختر الرد الذي يعكس الاستماع النشط", "Choose the reply that shows active listening"), [
                    option("لا تقلقي سنحل الأمر", "Do not worry we will sort it out",
                           "مطمئن لكنه لا يظهر أنك فهمت ما حدث", "Reassuring but it does not show you understood what happened"),
                    option("فهمت أن الكرسي وصل بلون مختلف عن الذي اخترته وأن الضيوف يصلون يوم الخميس هل هذا صحيح",
                           "So the chair arrived in a different colour from the one you chose and your guests arrive on Thursday is that right",
                           "تعيد ما فهمته وتسأل لتتأكد\nوتلتقط الموعد الذي يهمها", "You give back what you understood and check\nAnd you pick up the date that matters to her", correct=True),
                    option("هذا يحدث أحيانا مع شركة الشحن", "This happens sometimes with the shipping company",
                           "يبرر الخطأ قبل أن يفهم أثره عليها", "It excuses the mistake before understanding its effect on her"),
                    option("أنصحك بإرجاعه واختيار لون آخر من الموقع", "I suggest you return it and choose another colour on the website",
                           "نصيحة قبل الفهم\nوقد لا تناسب موعدها القريب", "Advice before understanding\nAnd it may not fit her near deadline"),
                ], situation=S("تقول السيدة نورة على الهاتف إن الكرسي وصلها بلون مختلف عن طلبها وإن لديها ضيوفا يوم الخميس",
                               "Ms Noura says on the phone that her chair arrived in a different colour from her order and that she has guests on Thursday")),
                sources(WEGER),
            ),
            lesson(T("أسئلة تكشف الحاجة", "Questions that uncover the need"),
                text("""كثير من الطلبات تأتي على شكل منتج
أريد أريكة
والحاجة خلفها قد تكون مكانا يتسع للعائلة أو قطعة تتحمل الأطفال أو شيئا يصل قبل مناسبة
## نوعان من الأسئلة
السؤال المفتوح يترك للعميل مساحة ليشرح مثل ما الذي تبحث عنه في الأريكة الجديدة
والسؤال المغلق يحسم تفصيلا مثل هل تفضل القماش أم الجلد
ابدأ بالمفتوح لتفهم ثم استخدم المغلق لتحدد
## انتبه
الأسئلة الكثيرة المتتالية تشعر العميل بأنه في تحقيق
اسأل ما تحتاجه فعلا لتساعده""",
                     """Many requests arrive in the shape of a product
I want a sofa
The need behind it may be room for the whole family or something that survives children or something that arrives before an occasion
## Two kinds of question
An open question gives the customer room to explain such as what are you looking for in a new sofa
A closed question settles a detail such as do you prefer fabric or leather
Start open to understand and then go closed to pin things down
## Be careful
A string of questions can make a customer feel interrogated
Ask what you actually need in order to help"""),
                practice(T("اختر السؤال الأنسب في البداية", "Choose the best question to start with"), [
                    option("هل تريدها بثلاثة مقاعد", "Do you want a three seater", "سؤال مغلق مبكر\nقد يفوتك ما يهم العميل حقا", "A closed question too early\nYou may miss what really matters"),
                    option("ما ميزانيتك بالتحديد", "What exactly is your budget", "مفيد لاحقا لكنه بداية تضع السعر قبل الحاجة", "Useful later but it puts price ahead of need"),
                    option("أخبرني عن المكان الذي ستوضع فيه ومن سيستخدمها", "Tell me about the room it will go in and who will use it",
                           "سؤال مفتوح يكشف الحاجة الحقيقية", "An open question that uncovers the real need", correct=True),
                    option("هل رأيت الأريكة الأكثر مبيعا عندنا", "Have you seen our best selling sofa",
                           "يقود العميل إلى منتج قبل أن تفهمه", "It steers the customer to a product before you understand them"),
                ], situation=S("دخل عميل إلى معرض واحة وقال أريد أريكة", "A customer walks into the Waha showroom and says I want a sofa")),
            ),
        ),
        module(T("قناة مختلفة وأسلوب مختلف", "Different channel different approach"),
            lesson(T("الهاتف والكتابة ووجها لوجه", "Phone and writing and face to face"),
                text("""العميل نفسه قد يتصل اليوم ويكتب غدا ويزور المعرض بعد أسبوع
وكل قناة تغير شيئا في طريقة التواصل
## على الهاتف
لا يرى العميل وجهك فصوتك ونبرتك هما كل ما يصله
أخبره بما تفعله حين تصمت مثل أبحث الآن في طلبك
## في البريد والمحادثة
ما تكتبه يبقى ويعاد قراءته وقد يرسل إلى غيرك
اكتب جملا قصيرة واضحة وأجب عن كل ما سأل عنه
المحادثة الفورية يتوقع فيها العميل ردا سريعا فإن احتجت وقتا فأخبره بذلك
## وجها لوجه
لغة الجسد والانتباه الكامل جزء من الرسالة
اترك الهاتف جانبا وانظر إلى العميل وهو يتحدث""",
                     """The same customer may call today and write tomorrow and visit the showroom next week
Each channel changes something about how you communicate
## On the phone
The customer cannot see your face so your voice and tone are all they get
Tell them what you are doing when you go quiet such as I am looking up your order now
## By email and chat
What you write stays and gets reread and may be forwarded
Write short clear sentences and answer everything they asked
In chat the customer expects a fast reply so if you need time say so
## Face to face
Body language and full attention are part of the message
Put your phone away and look at the customer while they speak"""),
                practice(T("اختر الرد المكتوب الأنسب", "Choose the best written reply"), [
                    option("وصلت رسالتك وسيتم التواصل معك", "We received your message and you will be contacted",
                           "لا يجيب عن السؤالين\nولا يحدد متى", "It answers neither question\nAnd gives no time"),
                    option("أهلا خالد\nالتوصيل الجديد يوم الأحد بين التاسعة والثانية عشرة\nوالتركيب مجاني ضمن طلبك\nسأتصل بك صباح السبت لتأكيد الموعد",
                           "Hello Khalid\nThe new delivery is on Sunday between nine and twelve\nAssembly is free with your order\nI will call you on Saturday morning to confirm",
                           "يجيب عن السؤالين بوضوح ويعد بمتابعة محددة", "It answers both questions clearly and promises a specific follow up", correct=True),
                    option("نعتذر عن أي إزعاج ونسعى دائما لتقديم أفضل خدمة لعملائنا الكرام", "We apologise for any inconvenience and always strive to give our valued customers the best service",
                           "عبارات عامة لا تجيب عن شيء", "Stock phrases that answer nothing"),
                    option("يرجى مراجعة الشروط والأحكام في الموقع لمعرفة تفاصيل التوصيل والتركيب", "Please see the terms and conditions on the website for delivery and assembly details",
                           "يحمل العميل عبء البحث عن جواب يملكه الموظف", "It hands the customer the job of finding an answer the employee already has"),
                ], situation=S("كتب خالد إلى واحة يسأل عن موعد التوصيل الجديد وهل التركيب مشمول\nأنت تعرف الإجابتين",
                               "Khalid writes to Waha asking for the new delivery date and whether assembly is included\nYou know both answers")),
            ),
        ),
        module(T("الشكوى والعميل الغاضب", "Complaints and upset customers"),
            lesson(T("ثلاثة أشياء يحكم بها العميل", "Three things a customer judges"),
                text("""درس الباحثون تاكس وبراون وتشاندراشيكاران تجارب عملاء قدموا شكاوى
ووجدوا أن معظمهم لم يكونوا راضين عن طريقة التعامل مع شكاواهم الأخيرة
واستعانوا بفكرة العدالة ليصفوا كيف يحكم العميل على الشكوى من ثلاث جهات""",
                     """Researchers Tax and Brown and Chandrashekaran studied the experiences of customers who complained
They found most were dissatisfied with how their recent complaints were handled
They used the idea of justice to describe how a customer judges a complaint from three sides"""),
                details(
                    ("النتيجة", "The outcome", "ما الذي حصل عليه العميل في النهاية\nإصلاح أو استبدال أو استرداد أو اعتذار مناسب",
                     "What the customer ended up with\nA repair or a replacement or a refund or a fitting apology"),
                    ("الإجراء", "The procedure", "كيف عولجت الشكوى\nهل كان الوصول سهلا وهل كانت المدة معقولة وهل عرف العميل ما سيحدث",
                     "How the complaint was handled\nWas it easy to raise and was the time reasonable and did the customer know what would happen"),
                    ("المعاملة", "The treatment", "كيف عومل العميل أثناء ذلك\nالاحترام والصدق والاهتمام الحقيقي",
                     "How the customer was treated along the way\nRespect and honesty and genuine care"),
                ),
                text("""## لماذا يهم ذلك
وجد الباحثون أن الرضا عن معالجة الشكوى يؤثر مباشرة في ثقة العميل والتزامه تجاه الشركة
وأن التجربة الجيدة السابقة مع الشركة لا تعوض المعالجة السيئة إلا جزئيا
## ماذا يعني لك
النتيجة وحدها لا تكفي
عميل يحصل على استرداد كامل بعد أن يعامل ببرود ويطارد الموظفين أسبوعين قد يخسر ثقته بالشركة رغم ذلك
## ما يضيفه تحليل لدراسات كثيرة
جمع الباحثان غيلبريش وروشك نتائج 87 دراسة نشرت بين عامي 1980 و2009 في تحليل واحد
ووجدا أن التعويض والمعاملة اللطيفة المحترمة والإجراءات السهلة السريعة تؤثر كلها في ولاء العميل وحديثه الإيجابي عن الشركة
وكتبا أن العميل لا الشركة هو من يقرر ما العادل
واقترحا أن يسأل الموظف صاحب الشكوى عن الحل الذي يراه مناسبا بدل فرض حل واحد
فالخيار يعطي العميل قدرا من التحكم في الحل
## حدود هذه الأدلة
هذه دراسات ارتباطية جمعت في تحليل واحد ولا تثبت أن خطوة بعينها تضمن رضا كل عميل""",
                     """## Why it matters
The researchers found that satisfaction with complaint handling directly affects customer trust and commitment to the company
And that a good earlier experience with the company only partly makes up for poor handling
## What it means for you
The outcome alone is not enough
A customer who gets a full refund after being treated coldly and chasing staff for two weeks may still lose trust in the company
## What an analysis of many studies adds
Researchers Gelbrich and Roschk combined the results of 87 studies published from 1980 to 2009 in one analysis
They found that compensation and courteous respectful treatment and easy prompt procedures all affect loyalty and positive word of mouth
They wrote that it is the customer and not the company who decides what is fair
And they suggest asking the person who complained what solution they would see as fair instead of imposing one
A choice gives the customer some control over the solution
## The limits of this evidence
These are correlational studies combined in one analysis and they do not prove that any single step will satisfy every customer"""),
                practice(T("اختر الجانب الذي أهمل في هذه الشكوى", "Choose the side that was neglected in this complaint"), [
                    option("النتيجة", "The outcome", "النتيجة كانت جيدة\nحصل على قطعة بديلة", "The outcome was good\nHe got a replacement"),
                    option("الإجراء", "The procedure",
                           "طول المدة وغياب المعلومات مشكلة في الإجراء\nوالمعاملة كانت محترمة", "The long wait and lack of information are a procedure problem\nThe treatment was respectful", correct=True),
                    option("المعاملة", "The treatment", "الموظفون كانوا مهذبين\nالمشكلة في مكان آخر", "Staff were polite\nThe problem lies elsewhere"),
                    option("لا شيء لأنه حصل على البديل", "Nothing since he got the replacement",
                           "حصوله على البديل لا يلغي ما مر به في الطريق", "Getting the replacement does not cancel what he went through on the way"),
                ], situation=S("حصل الأستاذ فهد في النهاية على خزانة بديلة\nكل من تحدث معه كان مهذبا\nلكنه انتظر ثلاثة أسابيع واتصل خمس مرات ولم يخبره أحد بما يحدث",
                               "Mr Fahad got a replacement wardrobe in the end\nEveryone he spoke to was polite\nBut he waited three weeks and called five times and nobody told him what was happening")),
                sources(TAX, GELBRICH),
            ),
            lesson(T("عميل غاضب على الهاتف", "An upset customer on the phone"),
                text("""هذا موقف واحد في ثلاث مراحل
كل اختيار له أثر على ما يحدث بعده""",
                     """This is one situation in three stages
Each choice affects what happens next"""),
                practice(T("المرحلة الأولى اختر ما تقوله أولا", "Stage one choose what you say first"), [
                    option("أرجوك اهدئي حتى أستطيع مساعدتك", "Please calm down so I can help you",
                           "ما يحدث بعدها\nترتفع نبرتها لأنها تشعر أن غضبها هو المشكلة لا ما حدث لها",
                           "What happens next\nHer voice rises because she feels her anger is being treated as the problem rather than what happened"),
                    option("أسمعك وأفهم أن انتظار يوم كامل دون أن يأتي أحد أمر مزعج جدا\nدعيني أفتح طلبك الآن",
                           "I hear you and I understand waiting a whole day with nobody turning up is really frustrating\nLet me open your order now",
                           "ما يحدث بعدها\nتهدأ نبرتها قليلا لأنها شعرت بأنك فهمت ما مرت به",
                           "What happens next\nHer tone eases a little because she feels you understood what she went through", correct=True),
                    option("فريق التوصيل يتبع شركة أخرى ولا علاقة لنا بالتأخير", "The delivery team is another company and the delay has nothing to do with us",
                           "ما يحدث بعدها\nتقول إنها اشترت من واحة لا من شركة الشحن وتطلب التحدث إلى المدير",
                           "What happens next\nShe says she bought from Waha not the courier and asks for the manager"),
                ], situation=S("تتصل السيدة ريم غاضبة\nأخذت إجازة من عملها لاستلام سرير ولم يحضر أحد ولم يتصل بها أحد",
                               "Ms Reem calls very upset\nShe took a day off work to receive a bed and nobody came and nobody called")),
                practice(T("المرحلة الثانية اختر ما تقوله الآن", "Stage two choose what you say now"), [
                    option("سيصلك السرير غدا بالتأكيد", "Your bed will definitely arrive tomorrow",
                           "ما يحدث بعدها\nترتاح قليلا\nلكنك لا تعرف إن كان غدا ممكنا وإذا لم يحدث ستخسر ثقتها نهائيا",
                           "What happens next\nShe relaxes a little\nBut you do not know tomorrow is possible and if it fails you lose her trust for good"),
                    option("لا أعرف متى سيصل فالنظام لا يعطيني موعدا", "I do not know when it will come because the system gives me no date",
                           "ما يحدث بعدها\nصادق لكنه يتركها بلا أي خطوة تالية فتشعر أنها وحدها", "What happens next\nHonest but it leaves her with no next step so she feels on her own"),
                    option("أرى أن الطلب أعيد إلى المستودع\nسأتصل بفريق التوصيل الآن وأعود إليك قبل الرابعة اليوم بموعد مؤكد",
                           "I can see the order went back to the warehouse\nI will call the delivery team now and come back to you before four today with a confirmed time",
                           "ما يحدث بعدها\nتعرف ما حدث وما ستفعله ومتى\nوهذا وعد تستطيع الوفاء به",
                           "What happens next\nShe knows what happened and what you will do and when\nAnd it is a promise you can keep", correct=True),
                ]),
                practice(T("المرحلة الثالثة اختر ما تفعله", "Stage three choose what you do"), [
                    option("أتصل بها قبل الرابعة وأخبرها بالموعد المؤكد وأسجل ما حدث في طلبها", "Call her before four with the confirmed time and record what happened on her order",
                           "ما يحدث بعدها\nوفيت بوعدك وتركت أثرا يمنع تكرار المشكلة", "What happens next\nYou kept your word and left a record that helps prevent a repeat", correct=True),
                    option("أرسل لها رسالة نصية بالموعد بعد الدوام لأنني انشغلت", "Text her the time after hours because I got busy",
                           "ما يحدث بعدها\nيصلها الموعد لكن بعد الوقت الذي وعدتها به فتتأكد أن الوعود هنا لا تحترم",
                           "What happens next\nShe gets the time but after the hour you promised so she concludes promises here are not kept"),
                    option("أترك ملاحظة لزميل في الوردية التالية ليتصل بها", "Leave a note for a colleague on the next shift to call her",
                           "ما يحدث بعدها\nقد يتصل وقد لا يتصل\nوالوعد كان منك أنت", "What happens next\nThey may call or may not\nAnd the promise was yours"),
                ], situation=S("أكد فريق التوصيل موعدا صباح الغد في الثالثة عصرا", "At three in the afternoon the delivery team confirms a slot tomorrow morning")),
            ),
            lesson(T("ما يتوقعه المعيار من الشركة", "What the complaints standard expects"),
                text("""المعيار الدولي ISO 10002 في إصداره الثالث لعام 2018 يقدم إرشادات لعملية معالجة الشكاوى داخل المؤسسة
من التخطيط والتصميم إلى التشغيل والتحسين
وهو موجه إلى المؤسسات من أي نوع وحجم
ولا يشمل النزاعات التي تحال إلى جهات خارج المؤسسة ولا نزاعات العمل
## من موضوعاته
بيئة تركز على العميل وتتقبل الملاحظات ومنها الشكاوى
الاعتراف باحتياجات أصحاب الشكاوى وتوقعاتهم
عملية شكاوى مفتوحة وفعالة وسهلة الاستخدام
تحليل الشكاوى وتقييمها لتحسين المنتجات والخدمات
## ماذا يعني ذلك لك
المعيار يصف ما تبنيه المؤسسة لا ما يقوله الموظف بالحرف
الطريقة التي تسجل بها الشكوى في شركتك ومن يتابعها تحددها إجراءات الشركة
إذا لم تكن تعرفها فاسأل مديرك
وما تسجله بدقة اليوم هو ما يساعد الشركة على التحسين غدا""",
                     """The international standard ISO 10002 in its third edition from 2018 gives guidance for the complaints handling process inside an organisation
From planning and design to operation and improvement
It is meant for organisations of any type and size
It does not cover disputes referred outside the organisation or employment disputes
## Some of what it covers
A customer focused environment that is open to feedback including complaints
Recognising the needs and expectations of people who complain
A complaints process that is open and effective and easy to use
Analysing and evaluating complaints to improve products and services
## What it means for you
The standard describes what an organisation builds and not a script for staff
How complaints are recorded in your company and who follows them up is set by company procedure
If you do not know it ask your manager
What you record accurately today is what helps the company improve tomorrow"""),
                practice(T("اختر العبارة الصحيحة عن هذا المعيار", "Choose the correct statement about this standard"), [
                    option("يحدد النص الذي يجب أن يقوله الموظف للعميل الغاضب", "It sets the words staff must say to an upset customer",
                           "المعيار يرشد المؤسسة في بناء العملية لا في كتابة نص للموظف", "It guides an organisation in building the process not a script for staff"),
                    option("ينطبق على الشركات الكبيرة فقط", "It applies to large companies only",
                           "موجه إلى المؤسسات من أي نوع وحجم\nوفيه ملحق للمنشآت الصغيرة", "It is meant for organisations of any type and size\nIt even has an annex for small businesses"),
                    option("يرشد المؤسسة إلى عملية شكاوى سهلة وفعالة تستفيد منها في التحسين", "It guides an organisation towards an easy and effective complaints process that feeds improvement",
                           "هذا من صلب نطاقه كما ينشر", "This is at the core of its published scope", correct=True),
                    option("يغطي نزاعات الموظفين مع الشركة", "It covers disputes between staff and the company",
                           "نزاعات العمل خارج نطاقه صراحة", "Employment disputes are explicitly outside its scope"),
                ]),
                sources(ISO),
            ),
        ),
        module(T("الصدق في التوقعات والإقناع", "Honest expectations and persuasion"),
            lesson(T("وعد تستطيع الوفاء به", "A promise you can keep"),
                text("""طرح الباحثان مورغان وهنت أن الثقة والالتزام في قلب العلاقات الناجحة بين الأطراف
واختبرا ذلك على بيانات من تجار إطارات السيارات
الثقة تبنى حين يتطابق ما تقوله مع ما يحدث
## في خدمة العملاء
قل ما تعرفه وما لا تعرفه
لا تعد بموعد أو نتيجة لا تملكها
إذا لم تعرف الجواب فقل متى ستعود به ثم عد في الوقت الذي قلته
الوعد الصغير الذي يتحقق أقوى من الوعد الكبير الذي يفشل""",
                     """Researchers Morgan and Hunt proposed that trust and commitment sit at the heart of successful relationships
They tested this with data from car tyre retailers
Trust grows when what you say matches what happens
## In customer service
Say what you know and what you do not know
Do not promise a date or an outcome you do not control
If you do not know the answer say when you will come back with it and then come back at that time
A small promise that is kept is stronger than a big one that fails"""),
                practice(T("اختر ما تقوله", "Choose what you say"), [
                    option("نعم سيصل قبل يوم السبت بالتأكيد", "Yes it will definitely arrive before Saturday",
                           "ما يحدث بعدها\nتشتري بثقة\nثم يصل الأربعاء التالي فتخسر ثقتها بك وبالمتجر",
                           "What happens next\nShe buys with confidence\nThen it arrives the following Wednesday and you lose her trust"),
                    option("الموعد المعتاد لهذه القطعة عشرة أيام لذلك لن يصل قبل السبت\nعندنا قطعة مشابهة في المستودع يمكن توصيلها الخميس إن ناسبتك",
                           "The usual time for this piece is ten days so it will not arrive before Saturday\nWe have a similar piece in the warehouse that could arrive on Thursday if it suits you",
                           "ما يحدث بعدها\nتعرف الحقيقة وتجد خيارا يلبي حاجتها الفعلية", "What happens next\nShe knows the truth and has an option that meets her real need", correct=True),
                    option("ربما يصل لكن لا أستطيع أن أضمن شيئا", "It might arrive but I cannot guarantee anything",
                           "ما يحدث بعدها\nصادق جزئيا لكنه يتركها حائرة دون معلومة ولا بديل", "What happens next\nPartly honest but it leaves her unsure with no facts and no option"),
                ], situation=S("تريد السيدة نورة طاولة طعام تصل قبل يوم السبت لعزيمة عائلية\nالمدة المعتادة لتوصيل هذه الطاولة عشرة أيام واليوم الثلاثاء",
                               "Ms Noura wants a dining table delivered before Saturday for a family dinner\nThe usual delivery time for this table is ten days and today is Tuesday")),
                sources(MORGAN),
            ),
            lesson(T("العميل المتردد والاعتراض", "Hesitant customers and objections"),
                text("""التردد أمر طبيعي قبل قرار شراء
والاعتراض غالبا سؤال لم يجب عنه بعد
## اشرح القيمة بربطها بالحاجة
اربط ما تقوله بما قاله العميل عن حاجته لا بقائمة مزايا عامة
إذا قال إن لديه أطفالا فحدثه عن القماش الذي يسهل تنظيفه لا عن التصميم الإيطالي
## إقناع أخلاقي
قدم المعلومة كاملة ومنها القيود والتكلفة الإجمالية والشروط
أعط العميل وقتا للتفكير إن طلبه
## ما لا تفعله أبدا
لا تخترع عجلة مثل العرض ينتهي اليوم إذا لم يكن ذلك صحيحا
لا تخف شرطا أو رسما سيكتشفه العميل لاحقا
لا تضغط على عميل قال إنه يريد أن يفكر
## ما تقوله جهات رقابية
وصف تقرير لموظفي لجنة التجارة الفيدرالية الأمريكية عام 2022 عدادات تنازلية على عروض ليست محدودة الوقت فعلا وادعاء أن المنتج أوشك على النفاد مع توفره ضمن الحيل المضللة
ووصف إخفاء رسوم إلزامية حتى آخر خطوة في الشراء بأنه نوع من الرسوم الخفية
وتعد هيئة المنافسة والأسواق البريطانية الادعاء الكاذب بأن العرض محدود الوقت لدفع العميل إلى قرار فوري ممارسة محظورة
هذه جهات أمريكية وبريطانية ولا تحدد أنظمة المملكة لكنها تبين كيف ينظر المنظمون إلى هذه الأساليب
وهذه الدورة لا تضع سياسة لشركة بعينها بل تشرح ممارسة تحمي الثقة التي رأيتها في الدرس السابق""",
                     """Hesitation is normal before a buying decision
And an objection is often a question that has not been answered yet
## Explain value by linking it to the need
Tie what you say to what the customer told you about their need and not to a general list of features
If they mention children talk about fabric that is easy to clean and not about Italian design
## Ethical persuasion
Give the full picture including limits and the total cost and the conditions
Give the customer time to think if they ask for it
## What you never do
Do not invent urgency such as the offer ends today if it is not true
Do not hide a condition or a fee the customer will find later
Do not push a customer who said they want to think
## What regulators say
A 2022 staff report of the US Federal Trade Commission described countdown timers on offers that are not really time limited and claims that an item is almost sold out when it is not among misleading tricks
It described holding back mandatory fees until the last step of a purchase as a kind of hidden fee
The UK Competition and Markets Authority treats falsely saying an offer is for a limited time to push an immediate decision as a banned practice
These are US and UK bodies and they do not set Saudi rules but they show how regulators see these methods
This course does not set the policy of any company and explains practice that protects the trust you saw in the last lesson"""),
                practice(T("اختر الرد الأنسب", "Choose the best reply"), [
                    option("هذا السعر لن يتكرر والعرض ينتهي الليلة", "You will not see this price again and the offer ends tonight",
                           "إذا لم يكن صحيحا فهو عجلة مخترعة\nوإن اكتشفها العميل خسرت ثقته", "If it is not true it is invented urgency\nIf he finds out you lose his trust"),
                    option("الفرق في السعر يعود إلى القماش المقاوم للبقع والهيكل الخشبي الصلب وأنت ذكرت أن عندك أطفالا\nإذا أحببت أن تفكر فهذه بطاقة بالتفاصيل والسعر الإجمالي",
                           "The price difference comes from the stain resistant fabric and the solid wood frame and you mentioned you have children\nIf you would like to think it over here is a card with the details and the total price",
                           "يربط القيمة بحاجته ويعطيه المعلومة كاملة ووقتا للتفكير", "It links the value to his need and gives him the full picture and time to think", correct=True),
                    option("كل عملائنا يختارون هذه الأريكة", "All our customers choose this sofa",
                           "تعميم غير دقيق غالبا ولا يجيب عن اعتراضه على السعر", "Usually not accurate and it does not answer his concern about price"),
                    option("يمكنني أن أخصم لك من السعر الآن إن قررت فورا", "I can knock something off the price right now if you decide immediately",
                           "الخصم قرار لا يملكه كل موظف\nوربطه بالقرار الفوري ضغط", "Not every employee can decide on a discount\nTying it to an instant decision is pressure"),
                ], situation=S("قال عميل في واحة إن الأريكة أغلى من أريكة رآها في متجر آخر وإنه يريد أن يفكر\nذكر في بداية الحديث أن لديه ثلاثة أطفال",
                               "A customer at Waha says the sofa costs more than one he saw elsewhere and that he wants to think about it\nEarlier he mentioned he has three children")),
                sources(MORGAN, FTC, CMA),
            ),
        ),
        module(T("إصلاح الخطأ والمتابعة", "Putting it right and following up"),
            lesson(T("استعادة الثقة بعد الخطأ", "Recovering after a failure"),
                text("""يتحدث بعض الناس عن مفارقة استعادة الخدمة
أي أن العميل قد يصبح أكثر رضا بعد خطأ عولج جيدا مما لو لم يحدث الخطأ أصلا
## ما تقوله الأبحاث
جمع الباحثون دي ماتوس وهنريك وروسي نتائج دراسات كثيرة في تحليل واحد
فوجدوا أثرا إيجابيا على الرضا
لكنهم لم يجدوا أثرا واضحا على نية الشراء مرة أخرى ولا على حديث العميل للآخرين ولا على صورة الشركة
## ماذا يعني لك
معالجة الخطأ جيدا ضرورية
لكن لا تعتمد عليها لتعويض الخطأ
منع الخطأ أفضل من إصلاحه
## عن الاعتذار
يشير غيلبريش وروشك إلى أبحاث تجد أن الاعتذار يحسن شعور العميل بالعدالة ورضاه
وينبهان إلى أنه قد يضر إذا توقع العميل تعويضا ولم يحصل على شيء
فالاعتذار جزء من الحل لا بديل عنه""",
                     """Some people talk about a service recovery paradox
The idea that a customer can end up more satisfied after a well handled failure than if nothing had gone wrong
## What the research says
Researchers de Matos and Henrique and Rossi combined the results of many studies in one analysis
They found a positive effect on satisfaction
But no clear effect on intention to buy again or on what customers tell others or on the company image
## What it means for you
Handling a failure well is essential
But do not count on it to make up for the failure
Preventing the mistake beats repairing it
## About apologising
Gelbrich and Roschk point to research finding that an apology improves the sense of fairness and satisfaction
They warn it can backfire when a customer expects compensation and gets nothing
So an apology is part of the solution and not a replacement for it"""),
                steps("""اعترف بما حدث دون تبرير أو إلقاء لوم
اعتذر عن أثر الخطأ على العميل
أخبره بما ستفعله الآن ومتى
أصلح ما تملك صلاحية إصلاحه وارفع ما لا تملكه إلى صاحب الصلاحية
تابع معه في الوقت الذي وعدت به
سجل ما حدث حتى لا يتكرر""",
                      """Acknowledge what happened without excuses or blame
Apologise for the effect on the customer
Tell them what you will do now and when
Fix what you are authorised to fix and pass the rest to whoever is
Follow up at the time you promised
Record what happened so it does not happen again"""),
                practice(T("اختر الخطوة التي تأتي أولا", "Choose what comes first"), [
                    option("أشرح له أن المستودع يعالج مئات الطلبات يوميا", "Explain that the warehouse handles hundreds of orders a day",
                           "تبرير يقلل من أثر ما حدث له", "An excuse that plays down what happened to him"),
                    option("أعرض عليه خصما على مشترياته القادمة", "Offer him a discount on his next purchase",
                           "قد يأتي التعويض لاحقا إن قرره صاحب الصلاحية لكنه ليس البداية\nهو يريد بابه الآن", "Compensation may come later if someone with authority decides but it is not the start\nHe wants his door now"),
                    option("أعترف بالخطأ وأعتذر عن انتظاره ثم أخبره متى سيصله الباب الصحيح", "Acknowledge the mistake and apologise for his wait and then tell him when the right door will arrive",
                           "تبدأ بالاعتراف ثم تعطيه خطوة واضحة وموعدا", "You start by acknowledging it and then give him a clear step and a time", correct=True),
                    option("أطلب منه إرسال صورة للباب الخاطئ قبل أي شيء", "Ask him to send a photo of the wrong door before anything else",
                           "قد تحتاج الصورة لاحقا لكن البداية بها تشعره بأنه متهم", "You may need the photo later but starting with it makes him feel accused"),
                ], situation=S("وصل للأستاذ فهد باب خزانة بمقاس خاطئ للمرة الثانية\nالخطأ من المستودع وأنت متأكد من ذلك",
                               "Mr Fahad has received a wardrobe door in the wrong size for the second time\nThe warehouse made the mistake and you are sure of it")),
                sources(DEMATOS, TAX, GELBRICH),
            ),
        ),
        module(T("التقييم الختامي", "Final assessment"),
            lesson(T("مواقف من واحة", "Situations at Waha"),
                text("""ثمانية مواقف عبر القنوات المختلفة
لكل موقف محاولتان
تحتاج إلى ست إجابات صحيحة من ثمان على الأقل""",
                     """Eight situations across different channels
You have two attempts at each
You need at least six correct answers out of eight"""),
                question(T("اختر ما تقوله أولا", "Choose what you say first"), [
                    option("هذا ليس قسمي سأحولك", "This is not my department I will transfer you",
                           "تحويل قبل الاستماع يشعره بأنه يدور في حلقة", "A transfer before listening makes him feel passed around"),
                    option("أخبرني بما حدث مع التركيب وسأرى ما أستطيع فعله الآن", "Tell me what happened with the assembly and I will see what I can do now",
                           "تبدأ من تجربته وتلتزم بخطوة", "You start from his experience and commit to a step", correct=True),
                    option("التركيب تتولاه شركة متعاقدة وليس نحن", "Assembly is done by a contractor not by us",
                           "العميل يرى شركة واحدة", "The customer sees one company"),
                    option("هل قرأت دليل التركيب المرفق", "Did you read the assembly guide in the box",
                           "سؤال يحمله المسؤولية قبل أن تفهم ما حدث", "A question that puts the blame on him before you understand what happened"),
                ], situation=S("يتصل عميل بقسم المبيعات ويقول إن فني التركيب ترك السرير غير مثبت", "A customer calls sales and says the fitter left the bed loose"),
                   attempts=2),
                question(T("اختر الرد الذي يعكس الاستماع النشط", "Choose the reply that shows active listening"), [
                    option("فهمت أنك تحتاجين مكتبا صغيرا لغرفة ابنتك يتسع لحاسب وأن المساحة بجانب النافذة ضيقة صحيح", "So you need a small desk for your daughter to use with a computer and the space by the window is narrow is that right",
                           "تعيد ما فهمته وتتأكد", "You give back what you understood and check", correct=True),
                    option("عندنا مكاتب كثيرة تفضلي", "We have lots of desks have a look", "لا يظهر أنك سمعت التفاصيل", "It does not show you heard the details"),
                    option("أنصحك بالمكتب الأكثر مبيعا", "I suggest our best selling desk", "نصيحة قبل التأكد من الفهم", "Advice before checking you understood"),
                    option("نعم نعم", "Yes yes", "رد قصير لا يشعرها بأنها مفهومة", "A short reply that does not leave her feeling understood"),
                ], situation=S("تقول عميلة إنها تريد مكتبا لغرفة ابنتها لاستخدام الحاسب وإن المكان المتاح بجانب نافذة ضيق",
                               "A customer wants a desk for her daughter to use with a computer and says the space by the window is narrow"), attempts=2),
                question(T("اختر الجانب الذي يحتاج إلى معالجة", "Choose the side that needs attention"), [
                    option("النتيجة", "The outcome", "حصلت على الاسترداد كاملا", "She got the full refund"),
                    option("الإجراء", "The procedure", "استلمت المبلغ في المدة المعلنة", "She was refunded within the stated time"),
                    option("المعاملة", "The treatment", "التعليق الساخر والتلميح بالاتهام مشكلة في المعاملة", "The sarcastic remark and the hint of blame are a treatment problem", correct=True),
                    option("لا شيء لأنها استعادت مالها", "Nothing since she got her money back", "النتيجة وحدها لا تكفي", "The outcome alone is not enough"),
                ], situation=S("استردت عميلة مبلغها كاملا في الموعد المعلن\nلكن الموظف علق ساخرا بأنها تعيد كثيرا ولمح إلى أنها أتلفت القطعة",
                               "A customer got her full refund on time\nBut the employee remarked sarcastically that she returns a lot and hinted she had damaged the item"), attempts=2),
                question(T("اختر الرد الأصدق", "Choose the most honest reply"), [
                    option("سيصلك غدا", "It will arrive tomorrow", "وعد لا تملكه", "A promise you do not control"),
                    option("لا أعرف", "I do not know", "صادق لكنه بلا خطوة تالية", "Honest but with no next step"),
                    option("لا أعرف الموعد الآن\nسأتحقق من المستودع وأرد عليك في هذه المحادثة خلال ساعة", "I do not know the date right now\nI will check with the warehouse and reply in this chat within the hour",
                           "صادق ويحدد متى ستعود بالجواب", "Honest and says when you will come back with the answer", correct=True),
                    option("عادة يصل خلال أيام", "It usually comes within days", "عام وقد يفهم على أنه وعد", "Vague and may be taken as a promise"),
                ], situation=S("يسأل عميل في المحادثة الفورية عن موعد وصول طلبه\nالنظام لا يظهر موعدا بعد", "In chat a customer asks when the order will arrive\nThe system shows no date yet"),
                   attempts=2),
                question(T("اختر الرد المناسب", "Choose the suitable reply"), [
                    option("العرض ينتهي اليوم فاغتنمه", "The offer ends today so grab it", "إذا لم يكن صحيحا فهو ضغط مخترع", "If it is not true it is invented pressure"),
                    option("بالتأكيد خذ وقتك\nهذه بطاقة بالسعر الإجمالي ومدة التوصيل وشروط الإرجاع", "Of course take your time\nHere is a card with the total price and the delivery time and the return terms",
                           "يحترم قراره ويعطيه المعلومة كاملة", "It respects his decision and gives him the full picture", correct=True),
                    option("لو كنت مكانك لاشتريته الآن", "If I were you I would buy it now", "ضغط على عميل طلب وقتا", "Pressure on a customer who asked for time"),
                    option("أستطيع أن أحجزه لك إن دفعت عربونا الآن", "I can hold it for you if you pay a deposit now", "يحول طلب الوقت إلى التزام مالي", "It turns a request for time into a payment"),
                ], situation=S("قال عميل إنه أعجب بالكرسي لكنه يريد أن يستشير زوجته أولا", "A customer says he likes the armchair but wants to talk to his wife first"), attempts=2),
                question(T("اختر الرد المكتوب الأنسب", "Choose the best written reply"), [
                    option("تم استلام شكواك", "Your complaint has been received", "لا يعتذر ولا يقول ماذا سيحدث", "No apology and nothing about what happens next"),
                    option("نعتذر عن الخدش في الطاولة\nسيصلك فني يوم الاثنين بين العاشرة والواحدة لإصلاحه أو استبدال اللوح\nسأتصل بك مساء الأحد لتأكيد الموعد",
                           "We are sorry about the scratch on the table\nA technician will come on Monday between ten and one to repair it or replace the top\nI will call you on Sunday evening to confirm",
                           "اعتذار واضح وخطوة محددة وموعد ومتابعة", "A clear apology and a specific step and a time and a follow up", correct=True),
                    option("الخدوش البسيطة طبيعية في الخشب الطبيعي", "Small scratches are normal in natural wood", "تبرير يقلل من شكواه", "An excuse that dismisses the complaint"),
                    option("نعتذر عن أي إزعاج وسنتواصل معك قريبا", "We apologise for any inconvenience and will be in touch soon", "عام ولا يحدد شيئا", "Generic and specifies nothing"),
                ], situation=S("كتب عميل أن طاولته الجديدة وصلت بخدش واضح وأرفق صورة", "A customer writes that the new table arrived with a clear scratch and attaches a photo"),
                   attempts=2),
                question(T("اختر العبارة الأدق", "Choose the most accurate statement"), [
                    option("الخطأ مع معالجة ممتازة يجعل العميل أكثر ولاء دائما", "A mistake with excellent recovery always makes a customer more loyal",
                           "وجد التحليل أثرا على الرضا لا على نية الشراء مرة أخرى", "The analysis found an effect on satisfaction but not on intention to buy again"),
                    option("المعالجة الجيدة للخطأ ترفع الرضا لكن منع الخطأ أفضل", "Good recovery lifts satisfaction but preventing the mistake is better",
                           "هذا ما تدعمه نتائج التحليل", "This is what the analysis supports", correct=True),
                    option("معالجة الخطأ لا تؤثر في شيء", "Recovery makes no difference at all", "أثرها على الرضا إيجابي", "Its effect on satisfaction is positive"),
                    option("التجربة الجيدة السابقة تعوض المعالجة السيئة بالكامل", "A good earlier experience fully makes up for poor handling",
                           "وجد تاكس وزملاؤه أنها تعوضها جزئيا فقط", "Tax and colleagues found it only partly makes up for it"),
                ], attempts=2),
                question(T("اختر ما تفعله", "Choose what you do"), [
                    option("أعده بخصم 20 بالمئة لأهدئه", "Promise a 20 percent discount to calm him", "خصم لا تملك صلاحيته وعد قد لا يتحقق", "A discount you are not authorised to give is a promise that may fail"),
                    option("أعتذر وأشرح ما سأفعله الآن ومتى وأرفع طلب التعويض إلى صاحب الصلاحية ثم أتابع معه",
                           "Apologise and explain what I will do now and when and pass the compensation request to the person authorised and then follow up with him",
                           "اعتراف وخطوة واضحة وتصعيد صحيح ومتابعة", "Acknowledgement and a clear step and a proper escalation and a follow up", correct=True),
                    option("أخبره أن التعويض غير ممكن", "Tell him compensation is not possible", "قرار لا تملكه أنت أيضا", "That is not your decision either"),
                    option("أطلب منه أن يكتب شكوى رسمية ثم أنهي المكالمة", "Ask him to write a formal complaint and end the call",
                           "ينقل العبء إليه ولا يعالج شيئا الآن", "It shifts the work to him and fixes nothing now"),
                ], situation=S("يطلب عميل تعويضا بعد تأخير طويل في التوصيل\nلا تملك صلاحية تحديد التعويض", "A customer asks for compensation after a long delivery delay\nYou are not authorised to set compensation"),
                   attempts=2),
            ),
        ),
    ],
}
