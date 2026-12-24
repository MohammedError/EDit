# Responsible marketing basics. Read with build.py. Written from official sources read on 23 December 2026 (docs/academy/24).
# Nothing here is a marketing strategy or a policy of EVES ARTS: where a decision is the company's it says so.

SBA_RESEARCH = ("Market research and competitive analysis", "إدارة المشروعات الصغيرة الأمريكية SBA", "US Small Business Administration SBA",
                "https://www.sba.gov/business-guide/plan-your-business/market-research-competitive-analysis")
SBA_PLAN = ("Marketing and sales Make a marketing plan", "إدارة المشروعات الصغيرة الأمريكية SBA", "US Small Business Administration SBA",
            "https://www.sba.gov/business-guide/manage-your-business/marketing-sales")
FTC_HUB = ("Advertising and Marketing", "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC",
           "https://www.ftc.gov/business-guidance/advertising-marketing")
FTC_FAQ = ("Advertising FAQs A Guide for Small Business", "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC",
           "https://www.ftc.gov/business-guidance/resources/advertising-faqs-guide-small-business")
FTC_ENDORSE = ("FTC Endorsement Guides What People Are Asking", "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC",
               "https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking")
ASA_MISLEADING = ("CAP Code 03 Misleading advertising", "هيئة معايير الإعلان البريطانية ASA", "UK Advertising Standards Authority ASA",
                  "https://www.asa.org.uk/type/non_broadcast/code_section/03.html")
ASA_DATA = ("CAP Code 10 Use of data for marketing", "هيئة معايير الإعلان البريطانية ASA", "UK Advertising Standards Authority ASA",
            "https://www.asa.org.uk/type/non_broadcast/code_section/10.html")
SDAIA = ("منصة حوكمة البيانات الوطنية نظام حماية البيانات الشخصية", "الهيئة السعودية للبيانات والذكاء الاصطناعي سدايا", "Saudi Data and AI Authority SDAIA",
         "https://dgp.sdaia.gov.sa/wps/portal/pdp/home")

PROGRAM = {
    "title": T("أساسيات التسويق", "Marketing Basics"),
    "summary": T("""كيف تفهم العميل وتعرض ما يميز العمل بصدق ووضوح
وكيف تحترم موافقة الناس على رسائل التسويق وتقيس النتائج""",
                 """How to understand customers and present what sets the work apart honestly and clearly
How to respect people consent to marketing messages and measure the results"""),
    "goal": T("""أن تحدد العملاء المستهدفين بدقة وتعرف ما يميز العمل عن المنافسين
وألا تقدم ادعاء دون دليل وأن تفصح عن أي علاقة عند التوصية
وأن تحترم الموافقة وإلغاء الاشتراك في رسائل التسويق وتقيس العائد""",
              """Describe the target customers precisely and know what sets the work apart from competitors
Make no claim without evidence and disclose any connection when you recommend something
Respect consent and opt outs in marketing messages and measure the return"""),
    "audience": T("كل موظف يشارك في التعريف بالشركة أو منتجاتها أو خدماتها ولا يشترط أن يكون متخصصا في التسويق",
                  "Every employee who helps present the company or its products or services with no marketing background needed"),
    "purpose": "", "minutes": None, "pass_mark": 75, "cover": "horizon", "certificate": True,
    "modules": [
        module(T("العميل أولا", "Start with the customer"),
            lesson(T("من هو العميل", "Who the customer is"),
                text("""أبحاث السوق تساعد على معرفة العملاء
ولن يناسب العمل الجميع لذلك كن محددا حين تصف السوق المستهدف
وصف الجمهور بالتفصيل يشمل حجم السوق وخصائص الناس فيه وما يميزهم والاتجاهات التي تؤثر في الطلب""",
                     """Market research helps you find customers
A business will not suit everybody so be specific when you describe the target market
Describing the audience in detail covers the size of the market and the people in it and what sets them apart and the trends that affect demand"""),
                details(("بيانات موجودة", "Existing data", "تناسب الأسئلة العامة القابلة للقياس مثل اتجاهات القطاع والخصائص السكانية ودخل الأسر",
                         "Suits general measurable questions such as industry trends and demographics and household income"),
                        ("سؤال العملاء مباشرة", "Asking customers directly", "الاستبيانات والمقابلات ومجموعات النقاش تعطي فهما أدق لعملائك لكنها قد تستغرق وقتا وتكلفة",
                         "Surveys and interviews and focus groups give a closer understanding of your own customers but can take time and money"),
                        ("تاريخ الإعلان", "A history of advertising", "أول إعلان مطبوع باللغة الإنجليزية ظهر عام 1477 وكان عن كتاب صلوات",
                         "The first printed advertisement in English appeared in 1477 and promoted a prayer book")),
                practice(T("أي وصف أنفع لتحديد السوق المستهدف", "Which description helps most to define the target market"), [
                    option("وصف محدد لفئة من الناس وخصائصهم واحتياجهم", "A specific description of a group of people and their traits and needs",
                           "الإرشادات تطلب أن تكون محددا", "The guidance asks you to be specific", correct=True),
                    option("كل الناس", "Everybody", "العمل لن يناسب الجميع", "A business will not suit everybody"),
                    option("من يتابعنا اليوم فقط", "Only whoever follows us today", "هذا لا يصف السوق ولا حجمه ولا اتجاهاته", "That does not describe the market or its size or trends"),
                ], situation=S("تعمل في متجر زهور صغير في باريس وتريد الإعلان في محطات المترو", "You work in a small flower shop in Paris and want to advertise in metro stations")),
                sources(SBA_RESEARCH, SBA_PLAN),
            ),
            lesson(T("ما الذي يميز العمل", "What sets the work apart"),
                text("""تحليل المنافسين يساعد على أن يكون العمل مختلفا
ويبدأ بتسمية المنافسين حسب المنتج أو الخدمة وحسب شريحة السوق ثم النظر في حصتهم ونقاط قوتهم وضعفهم
والميزة قد تكون منتجا أفضل أو سعرا أقل أو تجربة عميل ممتازة
وتفاصيل التشغيل مثل مظهر الموظفين وطريقة إرجاع المنتج تصنع تجربة العميل أيضا""",
                     """Competitive analysis helps make the work distinct
It starts by naming competitors by product or service and by market segment then looking at their share and strengths and weaknesses
An advantage may be a better product or a lower price or an excellent customer experience
Operational details such as staff appearance or the returns process also shape the customer experience"""),
                practice(T("ما الذي يعد ميزة تنافسية بحسب الإرشادات", "Which counts as a competitive advantage in the guidance"), [
                    option("تجربة عميل ممتازة", "An excellent customer experience",
                           "تذكرها الإرشادات مع المنتج الأفضل والسعر الأقل", "The guidance lists it with a better product and a lower price", correct=True),
                    option("كثرة الإعلانات فقط", "Only advertising a lot", "كثرة الإعلان لا تصنع ميزة بذاتها", "Advertising more is not an advantage in itself"),
                    option("تقليد المنافس", "Copying a competitor", "الهدف أن يكون العمل مختلفا", "The aim is to be distinct"),
                ]),
                sources(SBA_RESEARCH, SBA_PLAN),
            ),
        ),
        module(T("رسالة صادقة", "An honest message"),
            lesson(T("كل ادعاء يحتاج دليلا", "Every claim needs evidence"),
                text("""الادعاءات في الإعلانات يجب أن تكون صادقة غير مضللة ومبنية على دليل
والدليل يجب أن يكون موجودا قبل نشر الإعلان لا بعده
وتشمل الادعاءات ما يقال صراحة وما يفهم ضمنا
والإعلان مضلل إذا قال أو أخفى شيئا يرجح أن يضلل المستهلك ويؤثر في قراره""",
                     """Claims in advertising must be truthful and not misleading and based on evidence
The evidence must exist before the ad runs not afterwards
Claims include what is said outright and what is implied
An ad misleads if it says or leaves out something likely to mislead a consumer and that matters to the decision"""),
                steps("""لا تعرض الرأي على أنه حقيقة موضوعية
لا تخف قيدا مهما والقيود يجب أن تكون واضحة ولا تناقض الادعاء
لا تستخدم كلمة مجاني إذا كان العميل سيدفع شيئا غير التكلفة التي لا مفر منها للرد أو الاستلام
المقارنة مع المنافسين مسموحة إذا كانت صادقة وتقارن ما يلبي الحاجة نفسها
رسائل العملاء الراضين وضمان استرداد المال لا تغني عن الدليل""",
                      """Do not present an opinion as an objective fact
Do not leave out a significant limitation and make any condition clear and consistent with the claim
Do not use the word free if the customer pays anything beyond the unavoidable cost of responding or collecting
Comparing with competitors is fine when it is truthful and compares things that meet the same need
Letters from satisfied customers and money back guarantees do not replace evidence"""),
                practice(T("ما الصحيح قبل النشر", "What is right before publishing"), [
                    option("أتحقق من وجود دليل على الادعاء قبل نشره", "Make sure there is evidence for the claim before it goes out",
                           "الدليل مطلوب قبل نشر الإعلان", "Evidence is needed before the ad runs", correct=True),
                    option("أنشره وأبحث عن الدليل إن سأل أحد", "Publish and look for evidence if someone asks",
                           "الدليل يجب أن يسبق النشر", "The evidence has to come first"),
                    option("أكتفي بثناء عميل راض", "Rely on praise from a satisfied customer",
                           "ثناء العملاء لا يغني عن الدليل", "Customer praise does not replace evidence"),
                ], situation=S("كتب زميل في منشور أن خدمتكم الأسرع في المدينة", "A colleague wrote in a post that your service is the fastest in the city")),
                sources(FTC_HUB, FTC_FAQ, ASA_MISLEADING),
            ),
            lesson(T("التوصيات والمراجعات", "Endorsements and reviews"),
                text("""التوصية يجب أن تعكس الرأي الصادق لصاحبها
وإذا كانت هناك علاقة قد تؤثر في نظرة الناس للتوصية مثل أجر أو منتج مجاني أو عمل في الشركة أو قرابة فيجب الإفصاح عنها بوضوح
وكل منشور جديد يحتاج إفصاحا لأن القارئ قد لا يرى المنشورات السابقة""",
                     """An endorsement must reflect the honest opinion of the person giving it
If there is a connection that could change how people see it such as payment or a free product or working for the company or a family tie it must be disclosed clearly
Each new post needs the disclosure because readers may not have seen earlier ones"""),
                steps("""إذا تحدثت عن منتجات الشركة في حساباتك فاذكر أنك تعمل فيها
لا تكتب مراجعات وهمية ولا تطلب كتابتها
وضح متى كانت المراجعة مقابل حافز
لا تنشر المراجعات الإيجابية وحدها بطريقة تضلل الصورة العامة""",
                      """If you talk about company products on your own accounts say that you work there
Do not write fake reviews or ask anyone to write them
Make it clear when a review was given in return for an incentive
Do not show only the positive reviews in a way that misleads"""),
                practice(T("ما التصرف الصحيح", "What is the right thing to do"), [
                    option("أوصي بها وأذكر أنني أعمل في الشركة", "Recommend it and say that I work for the company",
                           "العمل في الشركة علاقة يجب الإفصاح عنها", "Working for the company is a connection to disclose", correct=True),
                    option("أوصي بها دون ذكر عملي لأن رأيي صادق", "Recommend it without mentioning my job because my opinion is honest",
                           "الصدق لا يغني عن الإفصاح عن العلاقة", "Honesty does not replace disclosing the connection"),
                    option("أطلب من أقاربي كتابة مراجعات", "Ask relatives to write reviews",
                           "المراجعات يجب أن تكون حقيقية والقرابة علاقة يفصح عنها", "Reviews must be genuine and family ties must be disclosed"),
                ], situation=S("تريد أن توصي بخدمة جديدة لشركتك في حسابك الشخصي", "You want to recommend a new service of your company on your personal account")),
                sources(FTC_ENDORSE, ASA_MISLEADING),
            ),
        ),
        module(T("الرسائل والنتائج", "Messages and results"),
            lesson(T("رسائل التسويق والموافقة", "Marketing messages and consent"),
                text("""تشترط قواعد الإعلان البريطانية مثلا موافقة مسبقة قبل إرسال رسائل التسويق بالبريد أو الرسائل النصية مع استثناءات محدودة
وفي المملكة العربية السعودية يحمي نظام حماية البيانات الشخصية الصادر عام 2021 البيانات الشخصية ويضع التزامات على من يجمعها ويعالجها
وما تسمح به الشركة في رسائلها التسويقية قرار تحدده سياستها""",
                     """UK advertising rules for example require prior consent before sending marketing by email or text with limited exceptions
In Saudi Arabia the Personal Data Protection Law issued in 2021 protects personal data and places duties on those who collect and process it
What the company allows in its marketing messages is a decision for its own policy"""),
                steps("""أرسل رسائل التسويق لمن وافق على استقبالها
اجعل إلغاء الاشتراك بسيطا وفي كل رسالة
اجعل سحب الموافقة سهلا كسهولة إعطائها
عرف بالجهة المرسلة بوضوح
لا ترسل رسائل متكررة غير مرغوب فيها""",
                      """Send marketing messages only to people who agreed to receive them
Make unsubscribing simple and offer it in every message
Make withdrawing consent as easy as giving it
Say clearly who the message is from
Do not send repeated unwanted messages"""),
                practice(T("ما الصحيح", "What is right"), [
                    option("أوقف إرسال الرسائل إليه فورا", "Stop sending messages to them straight away",
                           "الأفضل أن تحاول الاحتفاظ بالعميل أولا", "It is better to try to keep the customer first"),
                    option("أرسل له رسالة أخيرة بعرض خاص", "Send one last message with a special offer",
                           "رسالة أخيرة بعرض جيد قد تقنعه بالبقاء", "A last good offer may persuade them to stay", correct=True),
                    option("أضيفه إلى قائمة أخرى", "Add them to another list", "هذا يتجاوز رغبته", "That overrides what they asked for"),
                ], situation=S("طلب عميل إلغاء اشتراكه في رسائل العروض", "A customer asked to unsubscribe from offer messages")),
                sources(ASA_DATA, SDAIA),
            ),
            lesson(T("قياس النتائج", "Measuring the results"),
                text("""الأهداف الشائعة للتسويق مثل زيادة المشتركين أو الحصة السوقية أو المبيعات بنسبة محددة
وقياس العائد يكون بمقارنة تكاليف التسويق والمبيعات بالإيرادات التي تحققها
بعض الأساليب يصعب قياسها مثل الإعلان المطبوع والتوصية الشفهية فكن ثابتا في طريقة قياسها
ويجب مراجعة خطة التسويق كل ثلاثة أشهر وإلا تراجعت المبيعات بمقدار الثلث""",
                     """Common marketing goals include growing subscribers or market share or sales by a set amount
Return is measured by comparing marketing and sales costs with the revenue they bring
Some tactics are hard to measure such as print ads and word of mouth so measure them consistently
The marketing plan must be reviewed every three months or sales fall by a third"""),
                practice(T("كيف تعرف هل الحملة مجدية", "How do you know whether a campaign is worth it"), [
                    option("أقارن تكلفتها بالإيرادات التي حققتها", "Compare its cost with the revenue it brought",
                           "هذا قياس العائد", "That is how return is measured", correct=True),
                    option("أعد الإعجابات فقط", "Count the likes only", "الإعجابات وحدها لا تقيس العائد", "Likes alone do not measure return"),
                    option("لا حاجة إلى القياس", "There is no need to measure", "القياس يبين ما يعمل وما يحتاج تعديلا", "Measuring shows what works and what needs changing"),
                ]),
                sources(SBA_PLAN),
            ),
        ),
        module(T("التقييم الختامي", "Final assessment"),
            lesson(T("مواقف من العمل", "Situations at work"),
                text("""أربعة مواقف من الدروس السابقة
تحتاج إلى ثلاث إجابات صحيحة لإكمال الدورة""",
                     """Four situations from the lessons
You need three right answers to complete the course"""),
                question(T("متى يجب أن يتوفر دليل الادعاء الإعلاني", "When must the evidence for an advertising claim exist"), [
                    option("قبل نشر الإعلان", "Before the ad runs", "الدليل يسبق النشر", "Evidence comes before publishing", correct=True),
                    option("بعد أن يسأل أحد", "After someone asks", "البحث عن الدليل بعد النشر متأخر", "Looking for evidence afterwards is too late"),
                    option("لا حاجة إليه إن كان العملاء راضين", "Never if customers are happy", "رضا العملاء لا يغني عن الدليل", "Happy customers do not replace evidence"),
                ], explanation=S("الدليل مطلوب قبل النشر ورضا العملاء لا يغني عنه", "Evidence is needed before publishing and customer satisfaction does not replace it"), attempts=2),
                question(T("توصي بمنتج شركتك في حسابك الشخصي فماذا تفعل", "You recommend your company product on your own account so what do you do"), [
                    option("أذكر أنني أعمل في الشركة", "Say that I work for the company", "إجابة صحيحة", "Correct", correct=True),
                    option("لا أذكر شيئا", "Say nothing", "إجابة خاطئة", "Wrong"),
                    option("أكتب المراجعة باسم آخر", "Write the review under another name", "إجابة خاطئة", "Wrong"),
                ], attempts=2),
                question(T("طلب عميل إلغاء اشتراكه فما الصحيح", "A customer asks to unsubscribe so what is right"), [
                    option("أحترم طلبه وأوقف الرسائل", "Respect it and stop the messages", "سحب الموافقة يجب أن يكون سهلا ومحترما", "Withdrawing consent must be easy and respected", correct=True),
                    option("أرسل رسالة أخيرة", "Send one last message", "الرسائل غير المرغوب فيها ممنوعة", "Unwanted messages are not allowed"),
                    option("أنقله إلى قائمة أخرى", "Move them to another list", "هذا يتجاوز طلبه", "That overrides their request"),
                ], explanation=S("سحب الموافقة يجب أن يكون سهلا كإعطائها والرسائل غير المرغوب فيها ممنوعة", "Withdrawing consent must be as easy as giving it and unwanted messages are not allowed"), attempts=2),
                question(T("كيف يقاس عائد التسويق", "How is marketing return measured"), [
                    option("بمقارنة التكاليف بالإيرادات", "By comparing costs with revenue", "هكذا يقاس العائد", "That is how return is measured", correct=True),
                    option("بعدد المنشورات", "By the number of posts", "عدد المنشورات لا يقيس العائد", "The number of posts does not measure return"),
                    option("بعدد الألوان في الإعلان", "By the colours in the ad", "الألوان لا علاقة لها بالعائد", "Colours have nothing to do with return"),
                ], explanation=S("مقارنة تكاليف التسويق والمبيعات بالإيرادات تبين العائد", "Comparing marketing and sales costs with revenue shows the return"), attempts=2),
                question(T("أي مما يلي ليس من شروط الادعاء الصادق", "Which of these is not a condition of an honest claim"), [
                    option("أن يستند إلى دليل", "It rests on evidence", "هذا شرط", "That is a condition"),
                    option("ألا يخفي قيدا مهما", "It hides no significant limitation", "هذا شرط", "That is a condition"),
                    option("كل ما سبق", "All of the above", "كل ما سبق شروط", "All of the above are conditions", correct=True),
                ], explanation=S("الدليل وعدم إخفاء القيود من شروط الادعاء الصادق", "Evidence and not hiding limitations are conditions of an honest claim"), attempts=2),
                sources(FTC_FAQ, FTC_ENDORSE, ASA_DATA, SBA_PLAN),
            ),
        ),
    ],
}
