# Marketing Basics, version 3 of the program: the next version of the published course of the same title, rewritten for
# the creative refoundation (docs/academy/production/marketing-basics-v3). Built with NEXT_VERSION=1 into the published
# course as its next draft; the published versions and everyone's progress stay as they are.
# Every visible line is written without punctuation on purpose. Facts come from the evidence pack in
# docs/academy/production/marketing-basics-v2/sources.md, mapped line by line in marketing-basics-v3/claims.md.
# The lessons follow one message on the draft desk, an offer of the company that is never named or described, so that no
# product, result or incident of the company is invented. Saudi law is the reference where it was read; the new Consumer
# Protection Law is always published on 27 November 2026 and in force 180 days later, never already in force. Duties of
# the Personal Data Protection Law fall on the company. The law and foreign examples sit in details blocks and sources.
# The assessment lesson keeps every scored item of version 2; English-only wording changes are listed in scored-changes.md.

NO_DATE_AR, NO_DATE_EN = "دون تاريخ ظاهر واطلع عليه 25 ديسمبر 2026", "No date shown and accessed 25 December 2026"
NO_DATE_OLD_AR, NO_DATE_OLD_EN = "دون تاريخ ظاهر واطلع عليه 24 ديسمبر 2026", "No date shown and accessed 24 December 2026"
UQN_AR, UQN_EN = "جريدة أم القرى", "Umm Al Qura official gazette"
FTC_AR, FTC_EN = "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC"
SBA_AR, SBA_EN = "إدارة المشروعات الصغيرة الأمريكية SBA", "US Small Business Administration SBA"

PDPL = ("نظام حماية البيانات الشخصية", UQN_AR, UQN_EN, "https://www.uqn.gov.sa/details?p=18347",
        "نشر في 24 سبتمبر 2021 واطلع عليه 24 ديسمبر 2026", "Published 24 September 2021 and accessed 24 December 2026")
PDPL_REGULATION = ("اللائحة التنفيذية لنظام حماية البيانات الشخصية", UQN_AR, UQN_EN, "https://uqn.gov.sa/details?p=23595",
                   "نشرت في 7 سبتمبر 2023 واطلع عليها 25 ديسمبر 2026", "Published 7 September 2023 and accessed 25 December 2026")
CONSUMER_LAW = ("نظام حماية المستهلك", UQN_AR, UQN_EN, "https://www.uqn.gov.sa/decisions-and-regulations/4002491",
                "نشر في 27 نوفمبر 2026 ويعمل به بعد 180 يوما من نشره واطلع عليه 25 ديسمبر 2026",
                "Published 27 November 2026 and in force 180 days after publication and accessed 25 December 2026")
MEDIA_AUTHORITY = ("تنظيم الهيئة العامة لتنظيم الإعلام", UQN_AR, UQN_EN, "https://www.uqn.gov.sa/details?p=23698",
                   "نشر في 15 سبتمبر 2023 واطلع عليه 24 ديسمبر 2026", "Published 15 September 2023 and accessed 24 December 2026")
MAWTHOOQ = ("What Is the Mawthooq License", "الموسوعة السعودية", "Saudipedia", "https://saudipedia.com/en/what-is-the-mawthooq-license",
            "نشر في 18 يونيو 2023 واطلع عليه 25 ديسمبر 2026", "Published 18 June 2023 and accessed 25 December 2026")
SBA_RESEARCH = ("Market research and competitive analysis", SBA_AR, SBA_EN,
                "https://www.sba.gov/business-guide/plan-your-business/market-research-competitive-analysis", NO_DATE_AR, NO_DATE_EN)
SBA_MARKETING = ("Marketing and sales", SBA_AR, SBA_EN, "https://www.sba.gov/business-guide/manage-your-business/marketing-sales",
                 NO_DATE_AR, NO_DATE_EN)
FTC_ADVERTISING = ("Advertising and Marketing", FTC_AR, FTC_EN, "https://www.ftc.gov/business-guidance/advertising-marketing",
                   NO_DATE_OLD_AR, NO_DATE_OLD_EN)
FTC_FAQ = ("Advertising FAQs A Guide for Small Business", FTC_AR, FTC_EN,
           "https://www.ftc.gov/business-guidance/resources/advertising-faqs-guide-small-business",
           "أبريل 2001 وحرر يناير 2025 واطلع عليه 25 ديسمبر 2026", "April 2001 and edited January 2025 and accessed 25 December 2026")
FTC_ENDORSEMENTS = ("FTC Endorsement Guides What People Are Asking", FTC_AR, FTC_EN,
                    "https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking", NO_DATE_AR, NO_DATE_EN)

PROGRAM = {
    "title": T("أساسيات التسويق", "Marketing Basics"),
    "summary": T("""أنت الزميل الذي تمر عليه المسودات قبل أن تخرج باسم الشركة
لمن كتبت وماذا تقول وهل يحق لها أن تصل وكيف تعرف أنها نجحت
والمسودات هنا أمثلة للتدريب لا عروض حقيقية""",
                 """You are the colleague who sees the drafts before they go out in the name of the company
Who they are for and what they claim and whether they may be sent and how you will know they worked
The drafts here are examples for practice and not real offers"""),
    "goal": T("""أن تحدد لمن الرسالة وما حاجته قبل أن تكتب
وأن تذكر ميزة للعرض تستطيع أن تثبتها بدل الصفات العامة
وألا تنشر ادعاء دون دليل عندك ولا تخفي ما يغير فهم العميل للعرض مثل الرسوم الإضافية
وأن تفصح عن العلاقة في التوصيات والمحتوى الترويجي وألا تكتب تقييمات زائفة ولا تكلف أحدا بكتابتها ولا تحرف تقييمات العملاء
وأن ترسل الرسائل الدعائية لمن وافق فقط وتجعل التوقف سهلا وتوقف الإرسال فور الطلب وتسأل مديرك إن لم تعرف هل وافق
وأن تحدد قبل الإطلاق هدفا واحدا تقيس به النتيجة وتراجعها بعده""",
              """Decide who the message is for and what they need before you write
State an advantage of the offer you can prove instead of general praise
Publish no claim without evidence in hand and hide nothing that changes how the customer understands the offer such as extra fees
Disclose the relationship in endorsements and promotional content and never write fake reviews or get anyone to write them or distort what customers wrote
Send promotional messages only to people who agreed and make stopping easy and stop at once when asked and ask your manager if you do not know whether someone agreed
Set one measurable goal before launch and review the result afterwards"""),
    "audience": T("كل موظف يكتب أو يراجع أو ينشر أو يرسل محتوى تسويقيا باسم الشركة دون أن يكون متخصصا في التسويق",
                  "Every employee who writes or reviews or posts or sends marketing content in the name of the company without being a marketing specialist"),
    "purpose": "", "minutes": None, "pass_mark": 75, "cover": "horizon", "certificate": True,
    "modules": [
        module(T("قبل أن تكتب", "Before you write"),
            # Lesson 1, objective م1. The workshop: the learner rewrites the draft, then describes a reader before writing.
            lesson(T("لمن هذه الرسالة", "Who is this message for"),
                text("""لنفترض أن أول مسودة على مكتبك منشور طوله سطر واحد
عرض لكل الناس خصم على كل خدماتنا هذا الأسبوع
ليس فيه خطأ
لكنه لا يقول لأحد إن العرض له""",
                     """Say the first draft on your desk is a post just one line long
An offer for everyone with a discount on all our services this week
Nothing in it is wrong
Yet it tells no one that the offer is for them"""),
                practice(T("أي سطر يأخذ مكانه", "Which line takes its place"), [
                    option("عرض لكل الناس خصم كبير على كل خدماتنا فلا تفوته", "An offer for everyone with a big discount on all our services so do not miss it",
                           """صار السطر أعلى صوتا ولم يصر أوضح
فالقارئ الجديد يمر عليه كما مر على المسودة""",
                           """The line got louder but not clearer
A new customer scrolls past it just as they did the draft"""),
                    option("أول طلب لك عندنا بخصم هذا الأسبوع", "Your first order with us comes with a discount this week",
                           """القارئ الذي يقصده مديرك يرى نفسه في أول الكلمات
ويعرف ما الذي يحصل عليه إن جرب""",
                           """The reader your manager means sees themselves in the first words
And knows what they get if they try""", correct=True),
                    option("خصم هذا الأسبوع لعملائنا الجدد والقدامى على كل الخدمات", "A discount this week for new and old customers on every service",
                           """سمى السطر فئتين فعاد إلى الجميع
والعملاء القدامى ليسوا من يقصدهم العرض""",
                           """The line names two groups and so it is back to everyone
And the old customers are not the people the offer is meant for"""),
                ], situation=S("""مسودة المنشور تقول عرض لكل الناس خصم على كل خدماتنا هذا الأسبوع
ومديرك يقول إن العرض لمن لم يطلب منا من قبل""",
                               """The draft post says an offer for everyone with a discount on all our services this week
Your manager says the offer is for people who have never ordered from us"""),
                   cue=S("لمن لم يطلب منا من قبل", "people who have never ordered from us")),
                text("""الخصم لم يتغير بين السطرين
تغير القارئ
فالسطر الجديد يكلم شخصا بعينه لم يطلب منا من قبل
ويقول له الشيء الذي يهمه هو
أن أول تجربة ستكلفه أقل""",
                     """The discount is the same in both lines
What changed is the reader
The new line speaks to one particular person who has never ordered from us
And tells them the one thing that matters to them
Their first try will cost less""", reveal=True),
                text("""قبل أن تكتب أي مسودة أجب عن ثلاثة أسئلة
من هذا القارئ بالتحديد
وما الذي يحتاجه منك
وأين سيقرأ ما تكتب""",
                     """Before you write any draft answer three questions
Who this reader is exactly
What they need from you
And where they will read what you write"""),
                practice(T("أي وصف تكتبه", "Which description do you write"), [
                    option("كل من يتابع حسابنا ويحب العروض والخصومات", "Everyone who follows our account and likes offers and discounts",
                           """من يحب العروض هو كل الناس تقريبا
فالوصف لا يقول لك ماذا تكتب ولا لمن""",
                           """People who like offers are nearly everyone
So the line tells you neither what to write nor for whom"""),
                    option("من ينتهي دوامه متأخرا ولا يجد وقتا للطلب نهارا", "People whose work ends late and who have no time to order during the day",
                           """هذا قارئ تستطيع أن تراه وحاجته واضحة
فالمسودة تعرف من أول سطر ماذا تقول له""",
                           """This is a reader you can picture and their need is clear
So the draft knows from its first line what to say""", correct=True),
                    option("الشباب والعائلات وكل من يحب أن يطلب من البيت", "Young people and families and anyone who likes to order from home",
                           """ثلاث فئات بثلاث حاجات في سطر واحد
فلا تعرف لأي حاجة تكتب أولا""",
                           """Three groups with three needs in one line
So you cannot tell which need to write for first"""),
                ], situation=S("""لنفترض أن عرضا آخر يبدأ الشهر القادم على الطلبات التي تصل بعد الساعة 8 مساء
ومديرك يطلب منك قبل المسودة سطرا واحدا يصف القارئ""",
                               """Say another offer starts next month on orders placed after 8 in the evening
Before the draft your manager asks you for one line that describes the reader"""),
                   cue=S("بعد الساعة 8 مساء", "after 8 in the evening")),
                notice("""اكتب لقارئ واحد تستطيع أن تصفه
فإن لم تستطع أن تصفه فالمسودة لم تبدأ بعد""",
                       """Write for one reader you can describe
If you cannot describe them the draft has not started yet"""),
                sources(SBA_RESEARCH, SBA_MARKETING),
            ),
            # Lesson 2, objective م2. The investigation: three notes in a case file, only one provable.
            lesson(T("ما الذي يميز العرض فعلا", "What really sets the offer apart"),
                text("""أي شيء مما يقوله الفريق عن خدمته تستطيع أن تثبته لعميل يسألك
خذ مثالا ثلاث ملاحظات وصلت مع العنوان الجديد للمنشور وابحث فيها""",
                     """Which of the things the team says about its service could you prove to a customer who asks
Take as an example three notes that came with the new headline of the post and look through them"""),
                details(
                    ("الملاحظة الأولى", "The first note",
                     "الفريق يرى أن خدمتنا أفضل من كل ما في السوق",
                     "The team believes our service is better than anything else on the market"),
                    ("الملاحظة الثانية", "The second note",
                     "في سجل الطلبات في هذا المثال أن الفريق يصل خلال ساعتين من الطلب داخل الحي",
                     "In this example the order log shows the team arrives within two hours of an order inside the neighbourhood"),
                    ("الملاحظة الثالثة", "The third note",
                     "قال عميلان إن منافسنا المعروف أبطأ منا",
                     "Two customers said our well known rival is slower than us"),
                ),
                practice(T("بأي عنوان يخرج الإعلان", "Which headline does the ad go out with"), [
                    option("أفضل خدمة في المدينة بشهادة عملائنا", "The best service in the city as our customers say",
                           """ما زال مدحا لا يستطيع أحد أن يتحقق منه
وإضافة العملاء إليه جعلته ادعاء تحتاج أن تثبته وليس عندك إلا رأيان""",
                           """It is still praise that nobody can check
Putting customers behind it turns it into a claim you would have to prove and all you have is two opinions"""),
                    option("نصل خلال ساعتين من الطلب داخل الحي", "We arrive within two hours of your order inside the neighbourhood",
                           """هذا ما في سجل الطلبات
والعميل يستطيع أن يختبره بنفسه في أول طلب""",
                           """This is what the order log shows
And the customer can test it on their very first order""", correct=True),
                    option("أسرع من منافسنا المعروف كما يقول عملاؤنا", "Faster than our well known rival as our customers say",
                           """مقارنة بمنافس تقوم على كلام عميلين
فلا تستطيع أن تثبتها ولا يستطيع العميل أن يتحقق منها""",
                           """A comparison with a rival that rests on what two customers said
You cannot prove it and the customer cannot check it"""),
                ], situation=S("""مسودة العنوان تقول أفضل خدمة في المدينة
والملاحظات الثلاث فوق هذا السؤال فافتحها قبل أن تختار""",
                               """The draft headline says the best service in the city
The three notes are above this question so open them before you choose"""),
                   cue=S("أفضل خدمة في المدينة", "the best service in the city")),
                text("""الملاحظة الأولى رأي
والثالثة كلام عميلين عن منافس
أما الثانية فرقم من سجل تملكه
وهي الوحيدة التي يستطيع العميل أن يختبرها بنفسه
فما يميز العرض شيء حقيقي تستطيع أن تثبته ويستطيع العميل أن يتحقق منه""",
                     """The first note is an opinion
The third is two customers talking about a rival
The second is a number from a log you keep
And it is the only one a customer can test for themselves
What sets an offer apart is something real that you can prove and the customer can check""", reveal=True),
                practice(T("بماذا ترد عليه", "How do you answer him"), [
                    option("اكتبها فكل منافسينا يذكرون جوائز", "Write it in since all our rivals mention awards",
                           """ما يفعله غيرنا لا يجعل الجائزة حقيقية
وذكر جائزة لم تحصل عليها الخدمة يضلل العميل""",
                           """What others do does not make the award real
Claiming an award the service never won misleads the customer"""),
                    option("اذكرها فقط إن حصلنا عليها فعلا ومعك ما يثبتها", "Mention it only if we really won it and you have the proof",
                           """الجائزة الحقيقية ميزة تستطيع أن تثبتها
والمخترعة تضليل مهما جعلت الرسالة أقوى""",
                           """A real award is an advantage you can prove
An invented one misleads however strong it makes the message""", correct=True),
                    option("اكتب بدلها من أفضل الخدمات المعتمدة في المملكة", "Write one of the best approved services in the Kingdom instead",
                           """العبارة توحي باعتماد لا تعرف أنه موجود
فتضلل العميل كما تضلله الجائزة""",
                           """The wording suggests an approval you do not know exists
So it misleads the customer just as the award would"""),
                ], situation=S("زميلك يقترح أن يضيف إلى الإعلان أن الخدمة حائزة على جائزة جودة ليقوي الرسالة",
                               "A colleague suggests adding to the ad that the service won a quality award to make the message stronger"),
                   cue=S("حائزة على جائزة جودة", "won a quality award")),
                details(
                    ("ماذا يقول نظام حماية المستهلك الجديد عن المقارنة والجوائز", "What the new Consumer Protection Law says about comparisons and awards",
                     """نشر النظام في 27 نوفمبر 2026 ويبدأ العمل به بعد 180 يوما من نشره
وحين يعمل به تكون المقارنة بمنافس في ميزة رئيسة أو أكثر يستطيع المستهلك أن يتحقق منها
ولا تسيء المقارنة إلى المنافس ولا تشوه سمعته
ويعد من التضليل حين يعمل به ما يخص الجوائز أو الشهادات أو علامات الجودة التي حصل عليها المنتج أو الخدمة""",
                     """The law was published on 27 November 2026 and comes into force 180 days after publication
Once it is in force a comparison with a rival has to rest on one or more main features that the consumer can check
The comparison must not insult the rival or harm its reputation
Once in force misleading claims about the awards or certificates or quality marks a product or service has received also count as misleading practices"""),
                ),
                notice("""قبل أن تكتب ما يميز العرض اسأل سؤالين
هل أستطيع أن أثبته
وهل يستطيع العميل أن يتحقق منه""",
                       """Before you write what sets the offer apart ask two questions
Can I prove it
Can the customer check it"""),
                sources(SBA_MARKETING, SBA_RESEARCH, CONSUMER_LAW),
            ),
        ),
        module(T("وأنت تكتب", "While you write"),
            # Lesson 3, objective م3. The discovery sequence: the claim in a picture, then the claim hidden in what is left out.
            lesson(T("كل ادعاء يحتاج دليلا", "Every claim needs evidence"),
                text("""وصل الإعلان كاملا هذه المرة
ثلاثة أسطر وصورتان
وقبل أن يخرج عليك أن تعرف أي شيء فيه ادعاء يحتاج دليلا
وليست كل الادعاءات مكتوبة""",
                     """The full ad has arrived this time
Three lines and two pictures
Before it goes out you need to know which parts of it are claims that need evidence
Not every claim is written down"""),
                practice(T("أيها يحتاج دليلا قبل النشر", "Which of these need evidence before the ad runs"), [
                    option("الأكثر طلبا في المملكة", "The most ordered in the Kingdom",
                           """يقرؤه العميل حقيقة عن السوق كله
فيحتاج أرقام مبيعات تثبته قبل النشر""",
                           """The customer reads it as a fact about the whole market
It needs sales figures behind it before it runs""", correct=True),
                    option("خصم 50 بالمئة هذا الأسبوع", "50 percent off this week",
                           """العميل يشتري لأجل الخمسين بالمئة
فإن لم يكن السعر أعلى من قبل فالتخفيض يضلله""",
                           """The customer buys because of the 50 percent
If the price was never higher the discount misleads them""", correct=True),
                    option("يوفر نصف وقتك في كل طلب", "Saves you half your time on every order",
                           """النصف رقم سيحاسبك عليه العميل
فيحتاج اختبارا أو سجلا يثبته""",
                           """Half is a number the customer will hold you to
It needs a test or a record that shows it""", correct=True),
                    option("صورة لفريقنا وأحدهم يحمل شهادة مؤطرة", "A picture of our team with one of them holding a framed certificate",
                           """لم تقل الصورة كلمة لكنها توحي بأن الفريق معتمد
وما يفهمه العميل منها ادعاء يحتاج دليلا كأي جملة""",
                           """The picture says nothing but it suggests the team is certified
What the customer takes from it is a claim that needs evidence like any sentence""", correct=True),
                    option("صورة لهاتف على مكتب وبجانبه كوب قهوة", "A picture of a phone on a desk with a cup of coffee beside it",
                           """هذه الصورة لا تعد بشيء عن العرض
فلا يبني العميل عليها قرارا ولا تحتاج دليلا""",
                           """This picture promises nothing about the offer
The customer decides nothing because of it so it needs no evidence"""),
                ], situation=S("""في مسودة الإعلان
الأكثر طلبا في المملكة
خصم 50 بالمئة هذا الأسبوع
يوفر نصف وقتك في كل طلب
صورة لفريقنا وأحدهم يحمل شهادة مؤطرة
صورة لهاتف على مكتب وبجانبه كوب قهوة""",
                               """In the draft ad
The most ordered in the Kingdom
50 percent off this week
Saves you half your time on every order
A picture of our team with one of them holding a framed certificate
A picture of a phone on a desk with a cup of coffee beside it"""), mode="multiple"),
                text("""الصورة الأولى لم تقل إن الفريق معتمد
لكن من يراها يفهم ذلك
وهذا يكفي ليكون ادعاء
فالادعاء ما يفهمه العميل ويبني عليه قراره
مكتوبا كان أو مفهوما من صورة
والأسلم أن يكون دليله في يدك قبل أن يخرج الإعلان لا بعده""",
                     """The first picture never says the team is certified
Yet anyone who sees it understands that
That is enough to make it a claim
A claim is whatever the customer takes from the ad and acts on
Whether it is written or understood from a picture
The safe course is to have its evidence in hand before the ad goes out and not after""", reveal=True),
                practice(T("ما الذي يكتب مكانه", "What goes in its place"), [
                    option("بلا رسوم توصيل وتضاف رسوم خدمة عند الدفع", "No delivery fee with a service fee added at checkout",
                           """ظهرت الرسوم لكن مبلغها لم يظهر
فلا يعرف العميل ما سيدفعه إلا عند الدفع""",
                           """The fee now appears but its amount does not
So the customer learns what they will pay only at checkout"""),
                    option("رسوم الخدمة 15 ريالا بجانب السعر", "A 15 riyal service fee shown beside the price",
                           """السعر كله أمام العميل قبل أن يقرر
وما يقرره هو ما سيدفعه""",
                           """The whole price is in front of the customer before they decide
And what they decide on is what they pay""", correct=True),
                    option("أسعار لا تقاوم والتفاصيل في الشروط والأحكام", "Prices you cannot resist with the details in the terms and conditions",
                           """انتقلت الرسوم إلى صفحة قد لا يفتحها العميل
وهذا عرض لمعلومة تهمه بشكل غير واضح""",
                           """The fee has moved to a page the customer may never open
That is information they need shown in a way that is not clear"""),
                ], situation=S("""مسودة السطر الأخير تقول بلا رسوم
لكن كل طلب في هذا المثال تضاف إليه رسوم خدمة 15 ريالا عند الدفع""",
                               """The draft of the last line says no fees
But in this example every order has a 15 riyal service fee added at checkout"""),
                   cue=S("بلا رسوم\nرسوم خدمة 15 ريالا عند الدفع", "no fees\na 15 riyal service fee added at checkout")),
                text("""يقرأ العميل بلا رسوم ثم يدفع 15 ريالا لم يرها
فالسعر الذي قرر عليه ليس السعر الذي دفعه
فالخمسة عشر ريالا جزء من السعر الذي يقرر عليه لا مفاجأة عند الدفع""",
                     """The customer reads no fees and then pays 15 riyals they never saw
The price they decided on is not the price they paid
Those 15 riyals are part of the price they decide on and not a surprise at checkout""", reveal=True),
                steps("""اقرأ المسودة كما سيقرؤها العميل وضع علامة على كل ادعاء مكتوبا كان أو في صورة
اطلب دليل كل ادعاء قبل النشر
احذف ما لا دليل عليه أو أعد صياغته بما تستطيع إثباته
اكتب السعر كاملا بكل ما يضاف إليه حيث يراه العميل قبل أن يقرر""",
                      """Read the draft as the customer will and mark every claim whether written or in a picture
Ask for the evidence behind each claim before it runs
Cut what has no evidence or rewrite it as something you can prove
Write the full price with everything added to it where the customer sees it before deciding"""),
                details(
                    ("ماذا يقول نظام حماية المستهلك الجديد عن التضليل", "What the new Consumer Protection Law says about misleading ads",
                     """نشر النظام في 27 نوفمبر 2026 ولا يعمل به إلا بعد 180 يوما من نشره
وحين يعمل به يحظر الممارسات التجارية المضللة
ومنها ما فيه معلومات زائفة أو إخفاء لمعلومة ذات صلة أو عرض لها بشكل غير واضح
ويذكر في أمثلتها السعر بما فيه أي مبالغ إضافية والتخفيضات التي لا حقيقة لها
ويلغي حين يعمل به أنظمة قائمة منها نظام التجارة الإلكترونية ونظام مكافحة الغش التجاري""",
                     """The law was published on 27 November 2026 and is not in force until 180 days after publication
Once it is in force it bans misleading commercial practices
These include false information and hiding relevant information or showing it in a way that is not clear
Its examples include the price with any extra amounts and discounts that are not real
When it comes into force it repeals existing laws including the Electronic Commerce Law and the Law on Combating Commercial Fraud"""),
                    ("مثال من خارج المملكة عن الدليل وما توحي به الصورة", "An example from outside the Kingdom on evidence and what a picture implies",
                     """لجنة التجارة الفيدرالية الأمريكية تطلب أن يكون الدليل عند المعلن قبل أن ينشر الإعلان
وتنظر إلى ما يقوله الادعاء صراحة وإلى ما يفهم منه ضمنا
وتقرأ الإعلان كما يقرؤه الشخص العادي فتنظر في كلماته وعباراته وصوره
ولم نجد هذا بلفظه في النص السعودي فهو هنا مثال لا حكم""",
                     """The US Federal Trade Commission requires advertisers to have their proof before an ad runs
It looks both at what a claim says outright and at what it implies
And it reads an ad the way a typical person would looking at its words and phrases and pictures
We did not find this wording in the Saudi text so here it is an example and not a rule"""),
                ),
                notice("""وإن لم تجد دليلا لادعاء فاسأل ما الذي تستطيع أن تثبته منه
فرقم أصغر من سجلك أصدق من رقم كبير لا تملك دليله""",
                       """When a claim has no evidence ask which part of it you can prove
A smaller number from your own records beats a big one you cannot back up"""),
                sources(CONSUMER_LAW, FTC_FAQ, FTC_ADVERTISING),
            ),
            # Lesson 4, objective م4. The decision path: a colleague proposes reviews; a branching scenario, then a creator draft.
            lesson(T("التوصيات والمراجعات", "Endorsements and reviews"),
                text("""لنفترض أن زميلك كتب لك قبل الإطلاق بيومين
صفحة العرض الجديد فارغة من التقييمات ولم يجرب العرض أحد بعد
فيقترح أن يكتب الفريق الليلة عشرة تقييمات بخمس نجوم
ويقول إن العرض جيد فلن يتضرر أحد""",
                     """Say that two days before launch a colleague writes to you
The page for the new offer has no reviews and nobody has tried the offer yet
So he suggests the team writes ten five star reviews tonight
He says the offer is good so nobody gets hurt"""),
                scenario(
                    scene("start", "الإطلاق بعد يومين وزميلك ينتظر ردك قبل أن يبدأ الفريق الكتابة",
                          "Launch is two days away and your colleague is waiting for your answer before the team starts writing",
                          choices=(
                              choice("نكتبها بأسماء مستعارة حتى تبدو من عملاء", "We write them under made up names so they look like customers",
                                     """امتلأت الصفحة في ساعة
وكل نجمة فيها كتبها موظف باسم ليس اسمه""",
                                     """The page filled up within an hour
Every star on it was written by an employee under a name that is not theirs""", to="fake"),
                              choice("نكتبها بأسمائنا ونذكر أننا نعمل في الشركة", "We write them under our own names and say we work for the company",
                                     """ذكرتم العلاقة وهذا صدق
لكن كل تقييم يقول إن صاحبه جرب العرض ورضي""",
                                     """You stated the relationship and that part is honest
But every review says its writer tried the offer and liked it""", to="staff"),
                              choice("لا نكتبها ونترك التقييم لمن يجرب العرض", "We do not write them and leave reviews to people who try the offer",
                                     """تبقى الصفحة فارغة أياما
وزميلك غير راض عن ذلك""",
                                     """The page stays empty for a few days
Your colleague is not happy about that""", to="wait"),
                          )),
                    scene("fake", """من يقرأ الصفحة يظن أن عشرة عملاء جربوا العرض ورضوا
ولم يجربه أحد منهم
فالتقييم الزائف يضلل من يقرؤه ولو كان العرض جيدا
وحين يبدأ العمل بنظام حماية المستهلك الجديد يعد كتابته أو تكليف أحد بها ممارسة مجحفة""",
                          """Anyone reading the page believes ten customers tried the offer and liked it
None of them tried it
A fake review misleads its reader even when the offer is good
And once the new Consumer Protection Law is in force writing one or getting someone else to write it is an unfair practice""",
                          ending="poor"),
                    scene("staff", """التقييمات تحمل أسماءكم وتذكر أنكم من الفريق
لكن أحدا منكم لم يجرب العرض
فكل تقييم يصف تجربة لم تحدث""",
                          """The reviews carry your names and say you are on the team
But none of you has tried the offer
So each review describes an experience that never happened""",
                          choices=(
                              choice("نحذفها وننتظر من يجرب العرض", "We take them down and wait for people who try the offer",
                                     """ذكر العلاقة كان صحيحا
لكنه لا يصلح تقييما لم يقم على تجربة""",
                                     """Stating the relationship was right
But it cannot fix a review that rests on no experience""", to="wait"),
                              choice("نبقيها فقد ذكرنا أننا من الفريق", "We keep them since we said we are on the team",
                                     """الإفصاح يقول من كتب
ولا يجعل ما كتبه حقيقيا""",
                                     """Disclosure says who wrote it
It does not make what they wrote true""", to="staffend"),
                          )),
                    scene("staffend", """تبقى على الصفحة عشرة تقييمات من موظفين لم يجربوا ما يمدحونه
والقارئ يعرف أنكم من الفريق لكنه يظن أنكم جربتم""",
                          """Ten reviews stay on the page from employees who never tried what they praise
Readers know you are on the team but they believe you tried it""",
                          ending="poor"),
                    scene("wait", """بعد أسبوع وصلت أول التقييمات ممن طلبوا فعلا
ليست كلها خمس نجوم
لكن كل واحد منها كتبه شخص جرب العرض
وهذا ما تعد به صفحة التقييمات من يقرؤها""",
                          """A week later the first reviews arrive from people who really ordered
Not all of them give five stars
But each one was written by someone who tried the offer
That is what a review page promises the people who read it""",
                          ending="good"),
                ),
                practice(T("أي صيغة تنشر", "Which version goes out"), [
                    option("إعلان مدفوع جربت العرض بنفسي وأنصحكم به", "Paid ad I tried the offer myself and I recommend it",
                           """يعرف المتابع من أول كلمتين أن المنشور إعلان
ثم يقرأ التجربة وهو يعرف من يقف خلفها""",
                           """The follower knows from the first two words that this is an ad
Then reads the experience knowing who is behind it""", correct=True),
                    option("جربت العرض بنفسي وأنصحكم به وشكرا للشركة", "I tried the offer myself and I recommend it with thanks to the company",
                           """الشكر لا يقول بالضرورة إن صاحبة المنشور حصلت على شيء من الشركة
فيبقى المتابع يظنه رأيا مستقلا""",
                           """A thank you does not necessarily tell the follower that the creator got something from the company
So the follower still takes it as an independent opinion"""),
                    option("جربت العرض بنفسي وأنصحكم به وهذا رأيي وحدي", "I tried the offer myself and I recommend it and this is my own opinion",
                           """السطر يعد المتابع برأي مستقل
والمنشور مدفوع فالوعد نفسه يضلله""",
                           """The line promises the follower an independent opinion
The post is paid so that promise itself misleads"""),
                ], situation=S("""مسودة المنشور تقول جربت العرض بنفسي وأنصحكم به
وفي هذا المثال كتبتها صانعة محتوى اتفقت معها الشركة على المنشور مقابل مبلغ""",
                               """The draft post says I tried the offer myself and I recommend it
In this example a content creator wrote it under a paid agreement with the company"""),
                   cue=S("مقابل مبلغ", "under a paid agreement")),
                text("""المتابع يقرأ جربت وأنصحكم فيظنها نصيحة لا يدفع لها أحد
وحين يكون وراء المنشور اتفاق مع الشركة فمن حقه أن يعرف ذلك بوضوح
وقبل أن يقتنع
مدفوعا كان المنشور أو غير مدفوع""",
                     """A follower reads I tried it and I recommend it and takes it as advice nobody paid for
When there is an agreement with the company behind the post they have a right to know it clearly
And before they are convinced
Whether the post was paid or not""", reveal=True),
                details(
                    ("ما يقوله نظام حماية المستهلك الجديد", "What the new Consumer Protection Law says",
                     """نشر في 27 نوفمبر 2026 ويبدأ العمل به بعد 180 يوما من نشره
وحين يعمل به يعد ممارسة مجحفة أن ينشر محتوى بطلب من الشركة صاحبة المنتج للترويج له دون أن يشار بوضوح إلى أنه مادة إعلانية
ومثله تقديم تعليقات أو آراء زائفة أو تحريف تعليقات المستهلكين وآرائهم للترويج أو تكليف شخص آخر بذلك""",
                     """It was published on 27 November 2026 and comes into force 180 days after publication
Once in force it counts as an unfair practice to publish content at the request of a business to promote its product or service without clearly saying it is advertising
The same goes for false comments or opinions or distorting what consumers wrote in order to promote something or getting someone else to do it"""),
                    ("رخصة موثوق", "The Mawthooq licence",
                     """بحسب ملخص نشر عام 2023 يحتاج الأفراد إلى رخصة موثوق ليعلنوا
وعلى صاحب الرخصة أن يذكر بوضوح أن المحتوى إعلان مدفوعا كان أو غير مدفوع
ومن مهام الهيئة العامة لتنظيم الإعلام تنظيم نشاط الإعلانات ومراقبته
فاسأل مديرك عن الشروط المعمول بها اليوم""",
                     """According to a summary published in 2023 individuals need a Mawthooq licence to advertise
A licence holder must say clearly that the content is an ad whether it is paid or not
Regulating and monitoring advertising is among the tasks of the General Authority for Media Regulation
So ask your manager which conditions apply today"""),
                    ("مثال من خارج المملكة", "An example from outside the Kingdom",
                     """لجنة التجارة الفيدرالية الأمريكية تقول إن العلاقة بين صاحب التوصية والشركة تذكر بوضوح وبشكل ظاهر
وإن من يكتب تقييما لمنتج الشركة التي يعمل فيها يذكر أنه يعمل فيها
وإن تأخير نشر التقييمات السلبية وحدها ولو أياما قد يرسم صورة متحيزة عن المنتج""",
                     """The US Federal Trade Commission says a connection between the person recommending and the business should be disclosed clearly and conspicuously
Someone who reviews a product of the company they work for should say they work there
And holding back only the negative reviews even for a few days could create a biased picture of a product"""),
                ),
                steps("""اطلب أن يذكر كل منشور ترويجي بوضوح أنه إعلان
اسأل مديرك عن قواعد شركتك مع صناع المحتوى وعما يجوز نشره من حسابك الشخصي
إن كتبت عن منتج لشركتك فاذكر أنك تعمل فيها
لا تكتب تقييمات زائفة ولا تكلف أحدا بكتابتها
لا تؤخر نشر التقييمات السلبية وحدها ولا تخفها""",
                      """Ask that every promotional post says clearly that it is an ad
Ask your manager about company rules for content creators and what you may post from your own account
If you write about a product of your company say that you work there
Do not write fake reviews or get anyone else to write them
Do not hold back only the negative reviews and do not hide them"""),
                notice("""من يقرأ التوصية يحتاج أن يعرف العلاقة بين صاحبها والشركة ليحكم عليها
فإن كانت له مصلحة فمن حق القارئ أن يعرفها قبل أن يثق""",
                       """Anyone weighing a recommendation needs to know about a connection between its writer and the business
When there is something to gain the reader has a right to know before trusting it"""),
                sources(CONSUMER_LAW, FTC_ENDORSEMENTS, MEDIA_AUTHORITY, MAWTHOOQ),
            ),
        ),
        module(T("قبل أن ترسل", "Before you send"),
            # Lesson 5, objective م5. The discovery sequence again but on one list: three moments, each a prediction then a reveal.
            lesson(T("هل وافق", "Did they agree"),
                text("""لنفترض أن مسابقة على حساب الشركة انتهت وفي الجدول ثلاثمئة رقم جديد
كل رقم كتبه صاحبه بيده ليدخل السحب
ورسالة العرض جاهزة للإرسال الليلة""",
                     """Say a competition on the company account has just ended and the sheet holds three hundred new numbers
Each one typed in by its owner to enter the draw
The offer message is ready to go out tonight"""),
                practice(T("ماذا تفعل بالجدول", "What do you do with the sheet"), [
                    option("أرسل العرض فقد كتبوا أرقامهم بأنفسهم", "Send the offer since they typed their numbers themselves",
                           """كتبوا الرقم ليدخلوا السحب
ولم يسألهم أحد هل يريدون العروض فالرقم ليس موافقة""",
                           """They typed the number to enter a draw
Nobody asked whether they wanted offers so the number is not consent"""),
                    option("أرسل رسالة واحدة فيها طريقة للتوقف", "Send just one message with a way to stop",
                           """طريقة التوقف تأتي مع الموافقة لا بدلا منها
والرسالة الأولى نفسها تحتاج موافقة قبلها""",
                           """A way to stop comes with consent and not in place of it
The very first message needs consent before it"""),
                    option("لا أرسل وأسأل مديري هل عندنا موافقتهم", "Hold it and ask my manager whether we have their consent",
                           """الجدول لا يقول إن أحدا وافق
فالسؤال يسبق الرسالة لا يلحقها""",
                           """Nothing in the sheet says anyone agreed
So the question comes before the message and not after it""", correct=True),
                ], situation=S("""في الجدول اسم كل مشارك ورقمه فقط
ورسالة العرض تنتظر أن ترسلها""",
                               """The sheet holds only the name and number of each entrant
The offer message is waiting for you to send it"""),
                   cue=S("اسم كل مشارك ورقمه فقط", "only the name and number of each entrant")),
                text("""الرقم وصل إليك لغرض واحد هو السحب
أما رسائل العروض فتحتاج موافقة غيرها
يعطيها صاحبها باختياره قبل الرسالة الأولى ولا يخدعه أحد ليعطيها
والشركة تحفظ ما يثبتها
والجدول لا يقول شيئا من ذلك""",
                     """The number reached you for one purpose and that was the draw
Offer messages need a different consent
Its owner gives it by choice before the first message and nobody tricks them into it
The company keeps proof of it
And the sheet shows none of that""", reveal=True),
                practice(T("أي هذه يجب أن يكون في الرسالة", "Which of these must be in the message"), [
                    option("اسم الشركة بوضوح", "The name of the company stated clearly",
                           """لا يحتار من تصله الرسالة فيمن أرسلها
ويعرف ممن يطلب التوقف إن أراد""",
                           """Whoever receives it is in no doubt about who sent it
And knows whom to ask if they want it to stop""", correct=True),
                    option("طريقة سهلة ومجانية للتوقف", "An easy way to stop that costs nothing",
                           """من وافق اليوم قد يغير رأيه غدا
والتوقف يكون سهلا مثل الموافقة أو أسهل ودون أن يدفع شيئا""",
                           """Someone who agreed today may change their mind tomorrow
Stopping has to be as easy as agreeing or easier and cost them nothing""", correct=True),
                    option("رابط للتوقف يطلب تسجيل الدخول أولا", "A link to stop that asks them to sign in first",
                           """صار التوقف أصعب من الموافقة
فمن نسي كلمة المرور لا يستطيع أن يتوقف""",
                           """Stopping is now harder than agreeing was
Anyone who forgot their password cannot stop at all"""),
                    option("اسم المشارك في أول الرسالة", "The name of the entrant at the start of the message",
                           """قد يجعل الرسالة أقرب إلى قارئها
لكن القواعد التي في هذا الدرس لا تطلبه""",
                           """It may make the message feel closer to its reader
But the rules in this lesson do not ask for it"""),
                ], situation=S("""مديرك يؤكد أن عندكم موافقة مئة منهم
ومسودة الرسالة إليهم تقول خصم 20 بالمئة على طلبك القادم""",
                               """Your manager confirms you have consent from a hundred of them
The draft message to them says 20 percent off your next order"""), mode="multiple"),
                text("""من تصله الرسالة يعرف من أرسلها
ويستطيع أن يتوقف بخطوة لا تزيد على خطوة الموافقة ولا تكلفه شيئا
ونظام حماية المستهلك الجديد يضيف إلى ذلك حين يبدأ العمل به
فيذكر الإعلان الإلكتروني أنه إعلان ومن أرسله وكيف يتوقف عنه""",
                     """Whoever receives the message knows who sent it
They can stop with a step no harder than agreeing was and it costs them nothing
The new Consumer Protection Law adds to this once it is in force
An electronic ad will then say that it is an ad and who sent it and how to stop it""", reveal=True),
                practice(T("ما الذي تفعله برقمه", "What do you do with his number"), [
                    option("أوقف الإرسال إليه الآن", "Stop sending to him now",
                           """وصل طلب التوقف فيتوقف الإرسال فورا
وكلمتان تكفيان ليكون الطلب واضحا""",
                           """The request has arrived so sending stops at once
Two words are enough to make it clear""", correct=True),
                    option("أرسل له عرضا أخيرا ثم أوقف", "Send him one last offer and then stop",
                           """العرض الأخير رسالة لم يعد يريدها
والطلب يعني التوقف الآن لا بعد رسالة أخرى""",
                           """That last offer is a message he no longer wants
The request means stop now and not after one more"""),
                    option("أنقله إلى قائمة عروض أقل تكرارا", "Move him to an offers list that sends less often",
                           "طلب أن تتوقف الرسائل لا أن تقل",
                           "He asked for the messages to stop and not to come less often"),
                ], situation=S("بعد ساعة من الإرسال رد أحدهم بكلمتين أوقفوا رسائلكم",
                               "An hour after sending one of them replies with two words stop your messages"),
                   cue=S("أوقفوا رسائلكم", "stop your messages")),
                details(
                    ("ما يطلبه نظام حماية البيانات الشخصية ولائحته", "What the Personal Data Protection Law and its regulation ask",
                     """الواجبات في هذا الدرس تقع على الشركة التي ترسل
يطلب منها نظام حماية البيانات الشخصية ولائحته التنفيذية أن تأخذ موافقة المتلقي قبل أن ترسل
موافقة حرة لا تأتي من طريقة مضللة وتوثقها الشركة بما يمكن التحقق منه
ثم يظهر اسم الجهة المرسلة بوضوح دون إخفاء
ويكون التوقف سهلا مثل الموافقة أو أسهل ولا يدفع صاحبه شيئا
فإذا طلبه توقف الإرسال فورا""",
                     """The duties in this lesson sit with the company that sends
The Personal Data Protection Law and its implementing regulation ask it to get consent before sending
Consent given freely and not through any misleading method and recorded by the company so that it can be checked later
The sender is named clearly with nothing hidden
Stopping is as easy as consenting or easier and costs nothing
When someone asks to stop the sending stops at once"""),
                    ("نظام حماية المستهلك الجديد والإعلان الإلكتروني", "The new Consumer Protection Law and electronic ads",
                     """نشر في 27 نوفمبر 2026 ولم يبدأ العمل به بعد فهو يعمل به بعد 180 يوما من نشره
وحين يعمل به يحتاج الإعلان الإلكتروني المباشر إلى بريد المستهلك أو وسيلة اتصاله الخاصة موافقة مسبقة وصريحة منه
ويذكر الإعلان بوضوح أنه مادة إعلانية ومن المعلن وكيف يوقف المستهلك تلقي الإعلانات""",
                     """It was published on 27 November 2026 and is not in force yet since it applies 180 days after publication
Once in force a direct electronic ad sent to a consumer by email or another private channel needs their prior and explicit consent
And the ad says clearly that it is advertising and who the advertiser is and how the consumer can stop receiving ads"""),
                ),
                text("""دورك أن تعرف كيف تأخذ شركتك الموافقة وكيف توقف الرسائل
وإن لم تعرف فاسأل مديرك قبل أن تخرج أي رسالة""",
                     """Your part is to know how your company gets consent and how it stops messages
If you do not know ask your manager before any message goes out"""),
                sources(PDPL, PDPL_REGULATION, CONSUMER_LAW),
            ),
        ),
        module(T("قبل الإطلاق وبعده", "Before launch and after"),
            # Lesson 6, objective م6. The story in frames: a hypothetical meeting nobody can settle, paused at the turn.
            lesson(T("كيف تعرف أنها نجحت", "How you know it worked"),
                text("""تخيل حملة انتهت يوم الخميس
في اجتماع الأحد قال أحدهم إنها نجحت فقد رأى المنشور عشرون ألفا
وقال آخر إن الطلبات لم تتغير
ثم سأل المدير سؤالا لم يجب عنه أحد
ماذا أردنا منها""",
                     """Picture a campaign that ended on Thursday
At the Sunday meeting someone says it worked because twenty thousand people saw the post
Someone else says orders did not change
Then the manager asks a question nobody can answer
What did we want from it"""),
                practice(T("ما الذي يحسم خلاف الأحد", "What settles the Sunday argument"), [
                    option("رقم واحد نريده ومن أين نعرفه ومتى", "One number we want and where we will get it and when",
                           """لو كتب هذا قبل الإطلاق لعرف الجميع يوم الأحد بأي رقم يحكمون
ولانتهى الاجتماع بجواب""",
                           """Had this been written before launch everyone would know on Sunday which number to judge by
And the meeting would end with an answer""", correct=True),
                    option("تقرير بكل أرقام الحملة بعد نهايتها", "A report with every number from the campaign once it ends",
                           """الأرقام الكثيرة تعطي كل واحد رقما آخر يدافع به عن رأيه
والتقرير لا يقول أي رقم هو الهدف""",
                           """More numbers give each person another number to defend their view
A report does not say which number is the goal"""),
                    option("منشور أقوى يصل إلى عدد أكبر من الناس", "A stronger post that reaches more people",
                           """الوصول كان كبيرا أصلا
والخلاف لم يكن على عدد من رأى بل على ما أرادته الحملة""",
                           """Reach was already large
The argument was never about how many saw it but about what the campaign was for"""),
                ], situation=S("الفريق يعود إلى يوم الإطلاق ويستطيع أن يضيف إلى الخطة شيئا واحدا",
                               "The team goes back to launch day and can add one thing to the plan")),
                text("""الرقمان صحيحان
عشرون ألفا رأوا المنشور والطلبات لم تتغير
لكن أحدا لم يقل قبل الإطلاق أي الرقمين هو الهدف
فاختار كل واحد الرقم الذي يناسب رأيه""",
                     """Both numbers are true
Twenty thousand people saw the post and orders did not change
But nobody said before launch which of the two was the goal
So each person picked the number that suited their view""", reveal=True),
                steps("""حدد قبل الإطلاق هدفا واحدا تقيسه مثل عدد المشتركين أو الطلبات
اكتب من أين ستعرف الرقم ومتى ستنظر إليه
قارن تكلفة الحملة بما جاءت به من إيراد
راجع النتيجة بعدها وغير ما لم ينجح""",
                      """Before launch set one goal you can measure such as subscribers or orders
Write down where the number will come from and when you will look at it
Compare what the campaign cost with the revenue it brought in
Review the result afterwards and change what did not work"""),
                text("""المقارنة بالتكلفة هي التي تقول هل عاد على الحملة أكثر مما صرف عليها
فحملة جاءت بطلبات كثيرة قد تكون كلفت أكثر مما جاءت به
وقياس العائد يبين أي جزء من الخطة ينجح وأي جزء يحتاج أن يتغير
لكن بعض الوسائل يصعب قياسها مثل الإعلان المطبوع وكلام الناس
فاتفق مع فريقك على طريقة واحدة تقيسون بها والتزموا بها""",
                     """Comparing against the cost is what tells you whether the campaign brought back more than it spent
A campaign that brought many orders may still have cost more than it brought in
Measuring the return shows which part of the plan is working and which part needs to change
Some channels are harder to measure such as print ads or word of mouth
So agree with your team on one way to measure and keep to it"""),
                practice(T("أي هدف تكتب", "Which goal do you write down"), [
                    option("أن يعرفنا الناس أكثر في المدينة", "That more people in the city know us",
                           """لا تعرف كيف تقيس هذا ولا متى تحكم عليه
فيعود خلاف الأحد بعد الحملة""",
                           """You do not know how to measure this or when to judge it
So the Sunday argument comes back after the campaign"""),
                    option("مئة طلب جديد عبر رابط الحملة خلال أسبوعين", "One hundred new orders through the campaign link within two weeks",
                           """بعد أسبوعين يعرف الجميع هل وصلت الحملة إليه
ولا يحتاج أحد أن يختار رقما يناسب رأيه""",
                           """In two weeks everyone will know whether the campaign reached it
Nobody needs to pick a number that suits their view""", correct=True),
                    option("أن ينتشر المنشور ويتحدث عنه الجميع", "That the post spreads and everyone talks about it",
                           """الانتشار هو الرقم الذي دافع به أحدهم يوم الأحد
ولا يقول هل جاءت الحملة بالطلبات""",
                           """Spread is the number someone defended on Sunday
It does not say whether the campaign brought orders"""),
                ], situation=S("""لنفترض أن حملتك القادمة تبدأ بعد أسبوعين على وسائل التواصل
ولها رابط خاص يطلب منه العميل
ومديرك يسأل ماذا نكتب هدفا لها""",
                               """Say your next campaign starts on social media in two weeks
It has its own link that customers order through
Your manager asks what to write down as its goal"""),
                   cue=S("ولها رابط خاص يطلب منه العميل", "It has its own link that customers order through")),
                notice("""اكتب الهدف قبل أن تبدأ
رقما واحدا ومن أين ستعرفه ومتى
فهذا ما يجعل اجتماع ما بعد الحملة قصيرا""",
                       """Write the goal down before you start
One number and where you will get it and when
That is what keeps the meeting after the campaign short"""),
                sources(SBA_MARKETING),
            ),
        ),
        module(T("مكتب المسودات", "The draft desk"),
            # Lesson 7, objectives م2 to م6. The mixed review: the seven questions come first as the tool, then four drafts.
            lesson(T("مراجعة مختلطة", "Mixed review"),
                notice("""قبل أن تخرج رسالة باسم الشركة اسأل سبعة أسئلة
لمن كتبتها وما الذي يحتاجه
ما الميزة التي أستطيع أن أثبتها
ما دليل كل ادعاء فيها مكتوبا كان أو في صورة
هل السعر كامل بكل ما يضاف إليه
هل فيها علاقة يجب أن تذكر
هل وافق كل من ستصل إليه وهل التوقف سهل
كيف سأعرف أنها نجحت""",
                       """Before a message goes out in the name of the company ask seven questions
Who it is for and what they need
What advantage I can prove
What backs up each claim whether written or in a picture
Whether the price is complete with everything added to it
Whether there is a relationship that must be stated
Whether everyone it reaches agreed and whether stopping is easy
How I will know it worked"""),
                text("""لنفترض أن أربع مسودات وصلتك في ساعة واحدة
كل واحدة منها تسقط عند سؤال من السبعة
ابحث عنه قبل أن تقرر""",
                     """Say four drafts reach you within one hour
Each of them fails at one of the seven questions
Find which one before you decide"""),
                practice(T("ماذا تقول له", "What do you tell him"), [
                    option("أن يحذف المدح ويضع رابط العرض وحده دون تعليق", "To drop the praise and post only the link to the offer",
                           """حذف المدح لا يقول للقارئ إن الناشر يعمل في الشركة
والمنشور ما زال يروج للعرض""",
                           """Dropping the praise still does not tell readers the poster works for the company
And the post still promotes the offer"""),
                    option("أن يذكر في المنشور أنه يعمل في الشركة", "To say in the post that he works for the company",
                           """القارئ يعرف الآن من يمدح العرض
وهذا سؤال العلاقة من الأسئلة السبعة
ويبقى أن يسأل مديره عما تسمح به الشركة من الحساب الشخصي""",
                           """Readers now know who is praising the offer
This is the relationship question among the seven
He should still ask his manager what the company allows from a personal account""", correct=True),
                    option("لا شيء فصفحة حسابه تذكر أنه يعمل فيها", "Nothing since his profile page says he works there",
                           """من يقرأ المنشور وحده لا يرى صفحة الحساب
فالعلاقة تذكر في المنشور نفسه حيث يقرؤه الناس""",
                           """Readers who see only the post never see the profile page
So the relationship belongs in the post itself where people read it"""),
                ], situation=S("زميلك كتب على حسابه الشخصي منشورا يمدح عرضا للشركة ولم يذكر في المنشور أنه يعمل فيها",
                               "A colleague wrote a post on his personal account praising a company offer and the post does not say he works there"),
                   cue=S("ولم يذكر في المنشور أنه يعمل فيها", "the post does not say he works there")),
                practice(T("ماذا تقول عن الحملة", "What do you say about the campaign"), [
                    option("أقول إنها نجحت بآلاف الإعجابات", "Say it worked with thousands of likes",
                           "الإعجاب لا يقول هل جاءت الحملة بما أرادته الشركة",
                           "Likes do not say whether the campaign brought what the company wanted"),
                    option("أقترح أن نكرر الحملة نفسها الشهر القادم", "Suggest running the same campaign again next month",
                           "التكرار يفترض أنها نجحت قبل أن تعرف ما جاءت به",
                           "Running it again assumes it worked before you know what it brought in"),
                    option("أقترح أن نقارن تكلفتها بالطلبات التي جاءت بها", "Suggest comparing its cost with the orders it brought in",
                           """التكلفة والطلبات معروفتان
والمقارنة بينهما تقول هل جاءت الحملة بأكثر مما كلفت وهذا سؤال القياس من السبعة""",
                           """The cost and the orders are both known
Comparing them tells you whether the campaign brought in more than it cost and that is the measuring question among the seven""", correct=True),
                ], situation=S("""مديرك يقول إن حملة الشهر الماضي نجحت
فالمنشور حصل على آلاف الإعجابات
وتكلفتها معروفة وكذلك الطلبات التي جاءت عبر رابطها""",
                               """Your manager says the campaign last month worked
The post got thousands of likes
Its cost is known and so are the orders that came through its link"""),
                   cue=S("حصل على آلاف الإعجابات\nوتكلفتها معروفة وكذلك الطلبات", "thousands of likes\nIts cost is known and so are the orders")),
                practice(T("ماذا تكتب مكانها", "What do you write instead"), [
                    option("يثق بنا آلاف العملاء في المملكة", "Thousands of customers across the Kingdom trust us",
                           """الرقم ما زال أكبر مما في سجلك
فهو ادعاء لا تستطيع أن تثبته""",
                           """The number is still bigger than your records show
So it is a claim you cannot prove"""),
                    option("يثق بنا أكثر من أربعمئة عميل", "More than four hundred customers trust us",
                           """رقم من سجلك تستطيع أن تثبته
أصغر من الآلاف لكنه لا يحتاج أن تدافع عنه""",
                           """A number from your own records that you can prove
Smaller than thousands and it needs no defending""", correct=True),
                    option("الخيار الأول لكل عملائنا في كل مرة", "The first choice of all our customers every time",
                           """صفة عامة لا يستطيع أحد أن يتحقق منها
وهي أبعد عن السجل من الرقم نفسه""",
                           """General praise that nobody can check
And it is further from the records than the number was"""),
                ], situation=S("""مسودة تقول يثق بنا الآلاف
والسجل في هذا المثال يقول إن عدد العملاء نحو أربعمئة وخمسين""",
                               """The draft says thousands trust us
In this example the records show about four hundred and fifty customers"""),
                   cue=S("يثق بنا الآلاف\nنحو أربعمئة وخمسين", "thousands trust us\nabout four hundred and fifty customers")),
                practice(T("ماذا تقترح", "What do you suggest"), [
                    option("أوافق على الاتصال بخدمة العملاء في ساعات الدوام", "Agree to calling customer service during working hours",
                           "الاتصال في ساعات الدوام أصعب من علامة في الموقع",
                           "A call during working hours is harder than ticking a box on the website"),
                    option("أوافق وأضيف أن التوقف مجاني", "Agree and add that stopping is free",
                           "التوقف المجاني مطلوب لكن الاتصال في ساعات الدوام ما زال أصعب من الموافقة",
                           "Free stopping is required but a call during working hours is still harder than consenting was"),
                    option("أقترح أن يكون التوقف برد مجاني على الرسالة", "Suggest that stopping is a free reply to the message",
                           """صار التوقف بخطوة لا تزيد على خطوة الموافقة ولا تكلف شيئا
وهذا سؤال الموافقة والتوقف من السبعة""",
                           """Stopping now takes a step no harder than the one that gave consent and it costs nothing
That is the consent and stopping question among the seven""", correct=True),
                ], situation=S("""عملاء وافقوا على رسائل العروض بعلامة في موقعنا
وزميلك يكتب في مسودة الرسالة أن التوقف بالاتصال بخدمة العملاء في ساعات الدوام""",
                               """Customers agreed to offer messages by ticking a box on our website
A colleague writes in the draft message that stopping is by calling customer service during working hours"""),
                   cue=S("بعلامة في موقعنا\nبالاتصال بخدمة العملاء في ساعات الدوام", "ticking a box on our website\ncalling customer service during working hours")),
                text("""احفظ الأسئلة السبعة حيث تكتب
وإن وجدت سؤالا منها لا تعرف جوابه فهو سؤال لمديرك قبل الإرسال""",
                     """Keep the seven questions where you write
Any of them you cannot answer is a question for your manager before anything goes out"""),
                sources(SBA_RESEARCH, SBA_MARKETING, FTC_FAQ, FTC_ENDORSEMENTS, PDPL, PDPL_REGULATION),
            ),
            lesson(T("التقييم", "Assessment"),
                text("""على مكتبك الآن تسع مسودات ومواقف جديدة عليك
تقرر في كل منها مرة واحدة
سبع إجابات صحيحة تكفي للنجاح في الدورة
وإن نقصتك إجابة واحدة عاد إليك ما أخطأت فيه بعد ثلاثة أيام لتقرر فيه مرة أخرى""",
                     """Nine new drafts and situations are now on your desk
You decide on each of them once
Seven right answers are enough to pass the course
If you are one right answer short the ones you got wrong come back after three days for a second decision"""),
                question(T("ماذا تكتب", "What do you write"), [
                    option("رسالة واحدة تذكر المواعيد الثابتة والسعر الأقل معا", "One message that gives the fixed times and the lower price together",
                           "رسالة واحدة تخاطب فئتين مختلفتين في وقت واحد", "One message speaks to two different groups at once"),
                    option("رسالة للشركات عن المواعيد وأخرى للأفراد عن السعر", "One message to companies about the times and another to individuals about the price",
                           "كل فئة تقرأ ما يهمها من الخدمة", "Each group reads what matters to it in the service", correct=True),
                    option("رسالة للشركات عن المواعيد وأخرى تقول للأفراد إنها أرخص توصيل في المدينة", "One message to companies about the times and another telling individuals it is the cheapest delivery in the city",
                           "أرخص توصيل في المدينة ادعاء لا دليل عليه عندك", "Cheapest delivery in the city is a claim you have no evidence for"),
                ], explanation=S("حدد لمن الرسالة وما حاجته قبل أن تكتبها واذكر فيها ميزة تستطيع أن تثبتها", "Decide who the message is for and what they need before writing it and state in it an advantage you can prove"),
                   situation=S("""مديرك يطلب أن تكتب إلى كل عملائنا عن خدمة توصيل جديدة مواعيدها ثابتة وسعرها أقل من خدمتنا الحالية
ونصف عملائنا شركات تطلب التوصيل كل يوم في وقت محدد
والنصف الآخر أفراد يطلبون أحيانا ويقارنون الأسعار""",
                               """Your manager asks you to write to all our customers about a new delivery service with fixed times and a lower price than our current one
Half our customers are companies that order delivery every day at a set time
The other half are individuals who order now and then and compare prices"""), attempts=1, cue=S("شركات تطلب التوصيل كل يوم في وقت محدد\nأفراد يطلبون أحيانا ويقارنون الأسعار", "companies that order delivery every day at a set time\nindividuals who order now and then and compare prices")),
                question(T("أي صياغة تختار", "Which wording do you choose"), [
                    option("ضماننا أطول من ضمان أغلب المنافسين في السوق", "Our warranty is longer than what most rivals on the market offer",
                           "لا يعرف العميل أي منافسين تقصد", "The customer cannot tell which rivals you mean"),
                    option("ضماننا سنتان وضمان منافسنا سنة واحدة", "Our warranty is two years and our rival gives one year",
                           "مقارنة في ميزة رئيسة يستطيع العميل التحقق منها", "A comparison on a main feature the customer can check", correct=True),
                    option("جهازنا يتفوق على جهاز منافسنا في الجودة والضمان", "Our appliance beats the rival appliance on quality and warranty",
                           "الجودة كلمة عامة لا تذكر ميزة بعينها", "Quality is a general word that names no particular feature"),
                ], explanation=S("قارن بمنافس معروف في ميزة رئيسة يستطيع العميل التحقق منها", "Compare with a known rival on a main feature the customer can check"),
                   situation=S("""زميلك يريد إعلانا يقارن جهازكم بجهاز منافس معروف في المتاجر نفسها
وضمان جهازكم سنتان وضمان جهاز المنافس سنة كما في موقعيهما""",
                               """A colleague wants an ad comparing your appliance with a well known rival sold in the same stores
Your appliance has a two year warranty and the rival has one year as both websites show"""), attempts=1, cue=S("بجهاز منافس معروف في المتاجر نفسها\nكما في موقعيهما", "a well known rival sold in the same stores\nas both websites show")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أنشرها الآن وأطلب من المورد تقرير الاختبار", "Post it now and ask the supplier for the test report",
                           "التقرير يصل بعد أن يقرأ العملاء الرقم", "The report arrives after customers have read the figure"),
                    option("أكتب يقضي على أغلب الجراثيم بدل الرقم", "Write it kills most germs instead of the figure",
                           "أغلب الجراثيم ادعاء يصدقه العملاء كما يصدقون الرقم", "Most germs is a claim customers believe just as they believe the figure"),
                    option("أوقف العبارة حتى يصل تقرير يثبتها", "Hold the phrase until a report arrives that proves it",
                           "انتظرت الدليل قبل أن يقرأ العملاء الرقم", "You waited for the evidence before customers read the figure", correct=True),
                ], explanation=S("الادعاء الذي يصدقه العميل يحتاج دليلا عندك قبل النشر", "A claim the customer believes needs evidence in hand before posting"),
                   situation=S("""مسودة لمنظف جديد تقول يقضي على 99 بالمئة من الجراثيم
ولا يوجد عندكم تقرير اختبار""",
                               """A draft for a new cleaner says it kills 99 percent of germs
And you have no test report"""), attempts=1, cue=S("يقضي على 99 بالمئة من الجراثيم\nولا يوجد عندكم تقرير اختبار", "kills 99 percent of germs\nyou have no test report")),
                question(T("ماذا تقول لزميلك", "What do you tell your colleague"), [
                    option("أطلب أن يذكر الإعلان مبلغ التجديد وشرط الإلغاء بجانب الريال", "Ask that the ad show the renewal amount and the notice period next to the one riyal",
                           "السعر وشرط الإلغاء أمام العميل قبل أن يشترك", "The price and the notice period are in front of the customer before they sign up", correct=True),
                    option("أطلب أن يضاف إلى الإعلان رابط واضح إلى صفحة الشروط", "Ask that a clear link to the terms page be added to the ad",
                           "الرابط يبقي المبلغ خارج الإعلان الذي يقرؤه العميل", "A link keeps the amount outside the ad the customer reads"),
                    option("أطلب أن يكتب أسفل الإعلان بخط صغير 49 ريالا شهريا بعد الشهر الأول", "Ask that 49 riyals a month after the first month go at the bottom of the ad in small print",
                           "الخط الصغير يعرض المبلغ بشكل غير واضح", "Small print shows the amount in an unclear way"),
                ], explanation=S("اذكر في الإعلان نفسه وبوضوح السعر كاملا بما فيه مبلغ التجديد وشروط الاشتراك التي تغير قرار العميل", "State clearly in the ad itself the full price including the renewal amount and the subscription terms that would change what the customer decides"),
                   situation=S("""مسودة إعلان تقول اشترك بريال واحد
والاشتراك يتجدد تلقائيا بعد شهر بمبلغ 49 ريالا والإلغاء يحتاج إشعارا قبل شهر
وزميلك يقول إن ذلك كله مكتوب في صفحة الشروط""",
                               """A draft ad says subscribe for one riyal
The subscription renews automatically after a month at 49 riyals and cancelling needs a month of notice
A colleague says all of that is written on the terms page"""), attempts=1, cue=S("يتجدد تلقائيا بعد شهر بمبلغ 49 ريالا\nوالإلغاء يحتاج إشعارا قبل شهر\nمكتوب في صفحة الشروط", "renews automatically after a month at 49 riyals\ncancelling needs a month of notice\nwritten on the terms page")),
                question(T("ماذا تطلب", "What do you ask for"), [
                    option("أن يذكر في تعليق تحت المنشور أنه هدية وأن المنشور ترويجي", "That he says in a comment under the post that it was a gift and the post is promotional",
                           "التعليق تحت المنشور قد لا يراه القارئ", "A comment under the post may go unseen"),
                    option("أن يذكر في المنشور أن المنتج هدية من الشركة", "That he says in the post that the product was a gift from the company",
                           "ذكر الهدية لا يقول إن المنشور ترويجي", "Mentioning the gift does not say the post is promotional"),
                    option("أن يكتب في أول المنشور أنه إعلان لمنتج وصله هدية", "That he writes at the start of the post that it is an ad for a product he got as a gift",
                           "ذكرت بوضوح أنه إعلان وأن المنتج هدية", "You said clearly that it is an ad and that the product was a gift", correct=True),
                ], explanation=S("المحتوى الترويجي يذكر بوضوح أنه إعلان مدفوعا كان أو هدية", "Promotional content says clearly that it is advertising whether it was paid or a gift"),
                   situation=S("""أرسلت الشركة منتجا مجانا إلى صانع محتوى ليجربه ويكتب عنه
ومسودة منشوره تمدح المنتج ولا تذكر أنه وصله من الشركة""",
                               """The company sent a product free to a content creator to try and write about
His draft post praises the product and does not say it came from the company"""), attempts=1, cue=S("منتجا مجانا إلى صانع محتوى\nولا تذكر أنه وصله من الشركة", "sent a product free to a content creator\ndoes not say it came from the company")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أطلب من الموظفين الذين اشتروه أن يكتبوا تجربتهم كأي عميل", "Ask the staff who bought it to write about their experience like any customer",
                           "تقييم الموظف يذكر أنه يعمل في الشركة", "A review from a staff member says that they work for the company"),
                    option("أنشر الإيجابية أولا وأؤجل السلبية أسبوعا", "Post the positive ones first and hold the negative ones for a week",
                           "تأخير السلبي وحده قد يرسم صورة متحيزة", "Delaying only the negative ones could paint a biased picture"),
                    option("أبقيها كلها وأرد على السلبية بما فعلناه لحل مشكلتها", "Keep them all and reply to the negative ones with what we did to fix the problem",
                           "لم تحرف آراء العملاء ورددت بما حدث", "You did not distort customer opinion and replied with what happened", correct=True),
                ], explanation=S("لا تحرف تعليقات العملاء ولا تنتق منها ما يرسم صورة غير حقيقية ومن يعمل في الشركة يذكر ذلك حين يقيم منتجها", "Do not distort customer comments or pick from them what paints an untrue picture and anyone who works for the company says so when reviewing its product"),
                   situation=S("""صفحة المتجر فيها تقييمات سلبية لمنتج عالجتم مشكلته
ويطلب منك تحسين صورة الصفحة قبل حملة""",
                               """The store page has negative reviews of a product whose problem you have fixed
You are asked to make the page look better before a campaign"""), attempts=1, cue=S("تقييمات سلبية لمنتج عالجتم مشكلته\nتحسين صورة الصفحة قبل حملة", "negative reviews of a product whose problem you have fixed\nmake the page look better before a campaign")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أضيف من قبل منهم شروط الخدمة عند الطلب", "Add those of them who accepted the service terms when ordering",
                           "قبول شروط الخدمة لا يعني بالضرورة الموافقة على العروض", "Accepting the service terms does not necessarily mean agreeing to offers"),
                    option("أضيف من وافق منهم وأرسل العروض باسم المندوب دون اسم الشركة", "Add those who agreed and send the offers signed by the sales rep with no company name",
                           "رسالة باسم المندوب لا تقول للعميل أي جهة أرسلتها", "A message signed by the rep does not tell the customer which company sent it"),
                    option("أسأل مديري هل يجوز إرسال العروض إليهم قبل أن أضيفهم", "Ask my manager whether we may send them offers before adding them",
                           "لم تعرف هل يجوز الإرسال إليهم فسألت قبل أن تضيفهم", "You did not know whether they may get offers so you asked before adding them", correct=True),
                ], explanation=S("إن لم تعرف هل يجوز إرسال العروض إلى أحد فاسأل مديرك قبل أن ترسل واذكر اسم الجهة المرسلة بوضوح", "If you do not know whether someone may be sent offers ask your manager before sending and name the sender clearly"),
                   situation=S("زميلك يريد أن يضيف إلى قائمة رسائل العروض عملاء أعطونا أرقامهم لإشعارات التوصيل", "A colleague wants to add to the offers list customers who gave us their numbers for delivery updates"), attempts=1, cue=S("أعطونا أرقامهم لإشعارات التوصيل", "gave us their numbers for delivery updates")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أسجل طلبه وأوقف الإرسال إليه بعد نهاية الحملة الحالية", "Note his request and stop sending to him after the current campaign ends",
                           "أسبوع الحملة رسائل لم يعد يريدها", "That is a week of messages he no longer wants"),
                    option("أنقل طلبه الآن إلى من يدير القائمة ليتوقف الإرسال فورا", "Pass his request now to whoever runs the list so sending stops at once",
                           "اللائحة توجب التوقف فور طلب المتلقي فلا تنتظر أن يكرره", "The regulation requires stopping as soon as the recipient asks so do not wait for him to repeat it", correct=True),
                    option("أعطيه رقم خدمة العملاء ليطلب الإيقاف بنفسه", "Give him the customer service number so he can ask to stop himself",
                           "تطلب منه أن يعيد طلبا قاله لك فيصعب عليه التوقف", "You ask him to repeat a request he already made to you which makes stopping harder for him"),
                ], explanation=S("أوقف الرسائل الدعائية فور طلب المتلقي واجعل التوقف سهلا مثل الموافقة أو أسهل", "Stop promotional messages as soon as the recipient asks and keep stopping as easy as consenting or easier"),
                   situation=S("""عميل قال لك في المعرض إنه لا يريد رسائل العروض بعد اليوم
والحملة الحالية تنتهي بعد أسبوع""",
                               """A customer told you at the exhibition that he does not want offer messages any more
The current campaign ends in a week"""), attempts=1, cue=S("لا يريد رسائل العروض بعد اليوم\nوالحملة الحالية تنتهي بعد أسبوع", "does not want offer messages any more\nThe current campaign ends in a week")),
                question(T("أي خطة تختار", "Which plan do you choose"), [
                    option("نحدد قبل الإطلاق رقما لزيارات صفحة العرض ونحكم به في آخر الشهر", "Set a target number of visits to the offer page before launch and judge by it at the end of the month",
                           "الزيارة لا تعني أن الزائر طلب شيئا", "A visit does not mean the visitor ordered anything"),
                    option("نطلق العرض ونحدد الهدف بعد أسبوع حين نرى أول الأرقام", "Launch the offer and set the goal after a week once we see the first numbers",
                           "الهدف الذي يحدد بعد النتائج لا يقيسها", "A goal set after the results does not measure them"),
                    option("نحدد قبل الإطلاق رقما نريده ونقارن التكلفة بما جاء به العرض", "Set a target number before launch and compare the cost with what the offer brought in",
                           "هدف قابل للقياس قبل الإطلاق ومقارنة بعده", "A measurable goal before launch and a comparison after", correct=True),
                ], explanation=S("حدد قبل الإطلاق هدفا تقيسه وقارن التكلفة بالنتيجة بعده", "Set a measurable goal before launch and compare the cost with the result after"),
                   situation=S("""فريقك يطلق عرضا موسميا لمدة شهر على وجبات الإفطار في رمضان
ومديرك يريد أن يعرف بعدها هل كان يستحق""",
                               """Your team is launching a one month seasonal offer on iftar meals in Ramadan
Your manager wants to know afterwards whether it was worth it"""), attempts=1, cue=S("ومديرك يريد أن يعرف بعدها هل كان يستحق", "wants to know afterwards whether it was worth it")),
                sources(SBA_RESEARCH, SBA_MARKETING, CONSUMER_LAW, FTC_FAQ, FTC_ENDORSEMENTS, MAWTHOOQ, PDPL, PDPL_REGULATION),
            ),
        ),
    ],
}
