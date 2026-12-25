# Marketing basics, new version: the next version of the published course of the same title, produced through the
# course production pipeline (docs/academy/production/marketing-basics-v2). Built with NEXT_VERSION=1 into the published
# course as its next draft; the published versions and everyone's progress stay as they are.
# Every visible line is written without punctuation on purpose. Facts come from the evidence pack in sources.md.
# Saudi law is the reference where it was read; the new Consumer Protection Law is always presented as published and
# taking effect 180 days after publication, never as already in force. Foreign rules appear only as labelled examples.
# Company facts with no approved document (content approval, consent records, influencer rules) are never invented.

NO_DATE_AR, NO_DATE_EN = "دون تاريخ ظاهر واطلع عليه 24 ديسمبر 2026", "No date shown and accessed 24 December 2026"
UQN_AR, UQN_EN = "جريدة أم القرى", "Umm Al Qura official gazette"
FTC_AR, FTC_EN = "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC"
SBA_AR, SBA_EN = "إدارة المشروعات الصغيرة الأمريكية SBA", "US Small Business Administration SBA"

PDPL = ("نظام حماية البيانات الشخصية", UQN_AR, UQN_EN, "https://www.uqn.gov.sa/details?p=18347",
        "نشر في 24 سبتمبر 2021 واطلع عليه 24 ديسمبر 2026", "Published 24 September 2021 and accessed 24 December 2026")
PDPL_REGULATION = ("اللائحة التنفيذية لنظام حماية البيانات الشخصية", UQN_AR, UQN_EN, "https://uqn.gov.sa/details?p=23595",
                   "نشرت في 7 سبتمبر 2023 واطلع عليها 24 ديسمبر 2026", "Published 7 September 2023 and accessed 24 December 2026")
CONSUMER_LAW = ("نظام حماية المستهلك", UQN_AR, UQN_EN, "https://www.uqn.gov.sa/decisions-and-regulations/4002491",
                "نشر في 27 نوفمبر 2026 ويعمل به بعد 180 يوما من نشره واطلع عليه 24 ديسمبر 2026",
                "Published 27 November 2026 and in force 180 days after publication and accessed 24 December 2026")
MEDIA_AUTHORITY = ("تنظيم الهيئة العامة لتنظيم الإعلام", UQN_AR, UQN_EN, "https://www.uqn.gov.sa/details?p=23698",
                   "نشر في 15 سبتمبر 2023 واطلع عليه 24 ديسمبر 2026", "Published 15 September 2023 and accessed 24 December 2026")
MAWTHOOQ = ("What Is the Mawthooq License", "الموسوعة السعودية", "Saudipedia", "https://saudipedia.com/en/what-is-the-mawthooq-license",
            "نشر في 18 يونيو 2023 واطلع عليه 24 ديسمبر 2026", "Published 18 June 2023 and accessed 24 December 2026")
SBA_RESEARCH = ("Market research and competitive analysis", SBA_AR, SBA_EN,
                "https://www.sba.gov/business-guide/plan-your-business/market-research-competitive-analysis", NO_DATE_AR, NO_DATE_EN)
SBA_MARKETING = ("Marketing and sales", SBA_AR, SBA_EN, "https://www.sba.gov/business-guide/manage-your-business/marketing-sales",
                 NO_DATE_AR, NO_DATE_EN)
FTC_ADVERTISING = ("Advertising and Marketing", FTC_AR, FTC_EN, "https://www.ftc.gov/business-guidance/advertising-marketing",
                   NO_DATE_AR, NO_DATE_EN)
FTC_FAQ = ("Advertising FAQs A Guide for Small Business", FTC_AR, FTC_EN,
           "https://www.ftc.gov/business-guidance/resources/advertising-faqs-guide-small-business",
           "أبريل 2001 وحرر يناير 2025 واطلع عليه 24 ديسمبر 2026", "April 2001 and edited January 2025 and accessed 24 December 2026")
FTC_ENDORSEMENTS = ("FTC Endorsement Guides What People Are Asking", FTC_AR, FTC_EN,
                    "https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking", NO_DATE_AR, NO_DATE_EN)

PROGRAM = {
    "title": T("أساسيات التسويق", "Marketing Basics"),
    "summary": T("""أنت الزميل الذي تمر عليه المسودات قبل أن تخرج باسم الشركة
لمن كتبت وماذا تقول وهل يحق لها أن تصل وكيف تعرف أنها نجحت""",
                 """You are the colleague who sees the drafts before they go out in the name of the company
Who they are for and what they claim and whether they may be sent and how you will know they worked"""),
    "goal": T("""أن تحدد لمن الرسالة وما حاجته قبل أن تكتب
وأن تذكر ميزة للعرض تستطيع أن تثبتها بدل الصفات العامة
وألا تنشر ادعاء دون دليل عندك ولا تخفي ما يغير فهم العميل للعرض مثل الرسوم الإضافية
وأن تفصح عن العلاقة في التوصيات والمحتوى الترويجي وألا تكتب تقييمات زائفة ولا تكلف أحدا بكتابتها ولا تحرف تقييمات العملاء
وأن ترسل الرسائل الدعائية لمن وافق فقط وتجعل التوقف سهلا وتوقف الإرسال فور الطلب وتسأل مديرك إن لم تعرف هل وافق
وأن تحدد قبل الإطلاق هدفا واحدا تقيس به النتيجة وتراجعها بعده""",
              """Decide who the message is for and what they need before you write
State an advantage of the offer you can prove instead of general praise
Publish no claim without evidence in hand and hide nothing that changes how the customer understands the offer such as extra fees
Disclose the relationship in endorsements and promotional content and never write fake reviews or get anyone to write them or distort the reviews of customers
Send promotional messages only to people who agreed and make stopping easy and stop at once when asked and ask your manager if you do not know whether someone agreed
Set one measurable goal before launch and review the result afterwards"""),
    "audience": T("كل موظف يكتب أو يراجع أو ينشر أو يرسل محتوى تسويقيا باسم الشركة دون أن يكون متخصصا في التسويق",
                  "Every employee who writes or reviews or posts or sends marketing content in the name of the company without being a marketing specialist"),
    "purpose": "", "minutes": None, "pass_mark": 75, "cover": "horizon", "certificate": True,
    "modules": [
        module(T("قبل أن تكتب", "Before you write"),
            lesson(T("لمن هذه الرسالة", "Who is this message for"),
                practice(T("ما أنفع تعديل قبل النشر", "What is the most useful change before posting"), [
                    option("نحدد لمن العرض وما الذي يحتاجه منه", "Say who the offer is for and what they need from it",
                           "الرسالة التي تكتب لكل الناس لا تخاطب أحدا بعينه", "A message written for everyone speaks to no one in particular", correct=True),
                    option("نضيف تفاصيل كل الخدمات حتى يجد كل قارئ ما يهمه", "Add the details of every service so every reader finds something",
                           "إضافة كل شيء تجعل الرسالة لكل أحد ولا تخاطب أحدا", "Adding everything makes the message for everyone and for no one"),
                    option("ننشره في كل المنصات في الوقت نفسه", "Post it on every platform at the same time",
                           "الوصول إلى عدد أكبر لا ينفع رسالة لا تعرف لمن هي", "Reaching more people does not help a message that does not know who it is for"),
                ], situation=S("""مسودة منشور تقول
عرض لكل الناس خصم على كل خدماتنا هذا الأسبوع""",
                               """A draft post says
An offer for everyone with a discount on all our services this week"""), cue=S("عرض لكل الناس\nخصم على كل خدماتنا", "An offer for everyone\na discount on all our services")),
                text("""قبل أن تكتب حدد عميلا بعينه
من هو وما الذي يحتاجه وأين تصل إليه رسالتك
وتنصح إدارة المشروعات الصغيرة الأمريكية بأن تكون محددا حين تسمي من تستهدفه وأن تصف جمهورك بالتفصيل""",
                     """Before you write pick a particular customer
Who they are and what they need and where your message reaches them
The US Small Business Administration advises being specific about who you target and describing your audience in detail"""),
                practice(T("أي وصف أنفع لكتابة الرسالة", "Which description helps most in writing the message"), [
                    option("كل من يملك سيارة في المدينة", "Everyone in the city who owns a car",
                           "وصف واسع لا يقول ما الذي يحتاجه العميل", "A broad description that does not say what the customer needs"),
                    option("أصحاب السيارات الذين يريدون غسيلا لا يأخذ من وقت عملهم", "Car owners who want a wash that does not take time from their work",
                           "عميل محدد بحاجة محددة تعرف كيف تخاطبها", "A particular customer with a particular need you know how to address", correct=True),
                    option("الشباب والعائلات والشركات وكل من يحب العناية بسيارته دائما", "Young people and families and companies and everyone who always cares for their car",
                           "جمع فئات مختلفة لا يجعل الرسالة لأحد", "Putting different groups together makes the message for nobody"),
                ], situation=S("تكتب رسالة لعرض غسيل سيارات يأتي إلى العميل حيث يكون", "You are writing a message for a car wash that comes to the customer wherever they are"), cue=S("يأتي إلى العميل حيث يكون", "comes to the customer wherever they are")),
                sources(SBA_RESEARCH, SBA_MARKETING),
            ),
            lesson(T("ما الذي يميز العرض فعلا", "What really sets the offer apart"),
                practice(T("أي صياغة تختار", "Which wording do you choose"), [
                    option("أفضل خدمة صيانة في المدينة كلها", "The best maintenance service in the whole city",
                           "صفة عامة لا يستطيع العميل التحقق منها", "General praise the customer cannot check"),
                    option("نصل خلال ساعتين من الطلب داخل الحي", "We arrive within two hours of the order inside the neighbourhood",
                           "ميزة محددة يستطيع العميل أن يتحقق منها", "A specific advantage the customer can check", correct=True),
                    option("أسرع وأرخص وأفضل من منافسنا المعروف", "Faster and cheaper and better than our well known rival",
                           "مقارنة عامة بمنافس لا يستطيع العميل التحقق منها", "A general comparison with a rival the customer cannot check"),
                ], situation=S("""مسودة تقول الأفضل في المدينة
وأنت تعرف أن الفريق يصل فعلا خلال ساعتين داخل الحي""",
                               """A draft says the best in the city
And you know the team really does arrive within two hours inside the neighbourhood"""), cue=S("الأفضل في المدينة\nيصل فعلا خلال ساعتين داخل الحي", "the best in the city\narrive within two hours inside the neighbourhood")),
                text("""ما يميز العرض يكون شيئا حقيقيا تستطيع أن تثبته
وتنصح إدارة المشروعات الصغيرة الأمريكية بأن تصف ما يعطي منتجك أو خدمتك أفضلية على المنافسين
ونظام حماية المستهلك الجديد نشر في 27 نوفمبر 2026 ويعمل به بعد 180 يوما من نشره
وفيه أن تكون المقارنة بمنافس في ميزة رئيسة أو أكثر يمكن للمستهلك التحقق منها
وألا تسيء إلى المنافس أو تشوه سمعته
وأن ذكر جوائز أو شهادات أو علامات جودة على خلاف الحقيقة تضليل""",
                     """What sets the offer apart is something real you can prove
The US Small Business Administration advises describing what gives your product or service an advantage over competitors
The new Consumer Protection Law was published on 27 November 2026 and takes effect 180 days after publication
Under it a comparison with a rival must be about one or more main features the consumer can check
It must not insult a rival or damage its reputation
And claiming awards or certificates or quality marks that are not true is misleading"""),
                notice("""قبل أن تكتب ما يميز العرض اسأل سؤالين
هل أستطيع أن أثبته
وهل يستطيع العميل أن يتحقق منه""",
                       """Before you write what sets the offer apart ask two questions
Can I prove it
Can the customer check it"""),
                practice(T("ماذا تقول لزميلك", "What do you tell your colleague"), [
                    option("أن يكتب أنها حائزة على جائزة الجودة كما يفعل غيرنا", "To write that it won a quality award as others do",
                           "ذكر جائزة لم تحصل عليها الخدمة يضلل العميل", "Claiming an award the service did not win misleads the customer"),
                    option("أن يذكر الجائزة فقط إن حصلنا عليها فعلا", "To mention the award only if we really won it",
                           "الجائزة الحقيقية ميزة تثبتها والمخترعة تضليل", "A real award is an advantage you can prove and an invented one is misleading", correct=True),
                    option("أن يكتب أنها من أفضل الخدمات المعتمدة في المملكة", "To write that it is one of the best approved services in the Kingdom",
                           "عبارة توحي باعتماد غير موجود فتضلل العميل", "Wording that suggests an approval that does not exist misleads the customer"),
                ], situation=S("زميلك يقترح أن يضيف إلى الإعلان أن الخدمة حائزة على جائزة جودة ليقوي الرسالة", "A colleague suggests adding to the ad that the service won a quality award to make the message stronger"), cue=S("حائزة على جائزة جودة", "won a quality award")),
                sources(SBA_MARKETING, SBA_RESEARCH, CONSUMER_LAW),
            ),
        ),
        module(T("وأنت تكتب", "While you write"),
            lesson(T("كل ادعاء يحتاج دليلا", "Every claim needs evidence"),
                text("""نظام حماية المستهلك الجديد نشر في 27 نوفمبر 2026 ويعمل به بعد 180 يوما من نشره
وفيه تحظر الممارسات المضللة
مثل المعلومات الزائفة وإخفاء معلومة ذات صلة أو عرضها بشكل غير واضح
ومن أمثلته أن تضلل في السعر وما يضاف إليه من مبالغ أو تعلن تخفيضا ليس حقيقيا
والأسلم أن يكون الدليل عندك قبل أن تنشر
فلجنة التجارة الفيدرالية الأمريكية مثلا تطلب الدليل قبل نشر الإعلان
وتنظر إلى ما يقوله الادعاء وإلى ما يفهم منه ضمنا""",
                     """The new Consumer Protection Law was published on 27 November 2026 and takes effect 180 days after publication
It bans misleading practices
Such as false information and hiding relevant information or showing it in an unclear way
Among its examples are misleading about the price and any amounts added to it or announcing a discount that is not real
It is safest to have the evidence in hand before you publish
The US Federal Trade Commission for example requires proof before an ad runs
And it looks at what a claim says and at what it implies"""),
                practice(T("أي هذه تحتاج دليلا قبل النشر", "Which of these need evidence before posting"), [
                    option("يخفض فاتورة الكهرباء إلى النصف", "It cuts the electricity bill by half",
                           "رقم يصدقه العميل ويبني عليه قراره", "A figure the customer believes and acts on", correct=True),
                    option("الأكثر مبيعا في المملكة", "The best selling in the Kingdom",
                           "ادعاء عن السوق يحتاج بيانات تثبته", "A claim about the market needs data to prove it", correct=True),
                    option("خصم 50 بالمئة هذا الأسبوع", "50 percent off this week",
                           "تخفيض ليس حقيقيا يضلل العميل فهو ادعاء يحتاج دليلا", "A discount that is not real misleads the customer so it is a claim that needs evidence", correct=True),
                    option("صورة فني بزي الصيانة يحمل شهادة بجانب المكيف", "A picture of a technician in uniform holding a certificate next to the unit",
                           "الصورة توحي بشهادة أو اعتماد فهي ادعاء ضمني يحتاج دليلا", "The picture suggests a certificate or approval so it is an implied claim that needs evidence", correct=True),
                    option("تواصل معنا لمعرفة التفاصيل", "Contact us for details",
                           "دعوة لا تدعي شيئا", "An invitation that claims nothing"),
                ], explanation=S("كل ما يصدقه العميل ويبني عليه قراره صريحا كان أو ضمنيا يحتاج دليلا عندك قبل النشر", "Anything the customer believes and acts on whether stated or implied needs evidence in hand before posting"),
                   situation=S("""مسودة إعلان لمكيف جديد فيها
يخفض فاتورة الكهرباء إلى النصف
الأكثر مبيعا في المملكة
خصم 50 بالمئة هذا الأسبوع
صورة فني بزي الصيانة يحمل شهادة بجانب المكيف
تواصل معنا لمعرفة التفاصيل""",
                               """A draft ad for a new air conditioner has
It cuts the electricity bill by half
The best selling in the Kingdom
50 percent off this week
A picture of a technician in uniform holding a certificate next to the unit
Contact us for details"""), mode="multiple"),
                steps("""اقرأ المسودة واكتب كل ادعاء فيها صريحا كان أو مفهوما ضمنا
اطلب دليل كل ادعاء قبل النشر
احذف ما لا دليل عليه أو أعد صياغته بما تستطيع إثباته
اذكر السعر كاملا بما فيه أي رسوم إضافية""",
                      """Read the draft and list every claim in it whether stated or implied
Ask for the evidence for each claim before posting
Remove what has no evidence or rewrite it as something you can prove
Show the full price including any extra fees"""),
                practice(T("أي صياغة تختار", "Which wording do you choose"), [
                    option("توصيل مجاني وتضاف رسوم خدمة عند الدفع", "Free delivery with a service fee added at checkout",
                           "الرسوم مذكورة دون مبلغها فلا يعرف العميل السعر كاملا إلا عند الدفع", "The fee is mentioned without its amount so the customer learns the full price only at checkout"),
                    option("نذكر رسوم الخدمة 15 ريالا بوضوح بجانب السعر", "Show the 15 riyal service fee clearly beside the price",
                           "السعر كامل أمام العميل قبل أن يقرر", "The full price is in front of the customer before deciding", correct=True),
                    option("أسعار لا تقاوم والتفاصيل في الشروط والأحكام", "Prices you cannot resist with details in the terms and conditions",
                           "إحالة الرسوم إلى الشروط عرض غير واضح لمعلومة ذات صلة", "Pushing the fee into the terms shows relevant information in an unclear way"),
                ], situation=S("""مسودة تقول بلا رسوم
وكل طلب تضاف إليه رسوم خدمة 15 ريالا عند الدفع""",
                               """A draft says no fees
And every order gets a 15 riyal service fee at checkout"""), cue=S("بلا رسوم\nرسوم خدمة 15 ريالا عند الدفع", "no fees\na 15 riyal service fee at checkout")),
                sources(CONSUMER_LAW, FTC_FAQ, FTC_ADVERTISING),
            ),
            lesson(T("التوصيات والمراجعات", "Endorsements and reviews"),
                practice(T("ماذا يلزم قبل النشر", "What is needed before posting"), [
                    option("أن يذكر بوضوح أن المنشور إعلان", "That the post clearly says it is an advertisement",
                           "المحتوى الترويجي يذكر بوضوح أنه إعلان", "Promotional content says clearly that it is advertising", correct=True),
                    option("أن يحذف اسم الشركة حتى يبدو رأيا شخصيا", "That the company name is removed so it looks like a personal opinion",
                           "إخفاء العلاقة يجعل الإعلان يبدو رأيا مستقلا وهذا هو التضليل", "Hiding the relationship makes an ad look like an independent opinion and that is the misleading part"),
                    option("أن يكتفي بشكر الشركة في آخر المنشور", "That a thank you to the company at the end is enough",
                           "الشكر لا يقول للقارئ بوضوح إن المنشور إعلان مدفوع", "A thank you does not clearly tell the reader the post is paid advertising"),
                ], situation=S("""صانعة محتوى اتفقت معها الشركة على منشور عن عرضها مقابل مبلغ
ومسودة المنشور تتحدث عن العرض كأنها تجربة شخصية ولا تقول إنه إعلان""",
                               """A content creator agreed with the company to post about its offer for a fee
The draft post talks about the offer as a personal experience and does not say it is an ad"""), cue=S("مقابل مبلغ\nولا تقول إنه إعلان", "to post about its offer for a fee\ndoes not say it is an ad")),
                text("""نظام حماية المستهلك الجديد نشر في 27 نوفمبر 2026 ويعمل به بعد 180 يوما من نشره
وفيه أن نشر محتوى يروج لمنتج بطلب من صاحبه دون أن يقال بوضوح إنه إعلان ممارسة مجحفة
وكذلك التعليقات والآراء الزائفة وتحريف آراء المستهلكين للترويج لمنتج أو تكليف غيرك بذلك
وبحسب ما نشر عام 2023 يحتاج الإعلان من الأفراد رخصة موثوق ويذكر فيه أنه مادة إعلانية مدفوعة كانت أو غير مدفوعة""",
                     """The new Consumer Protection Law was published on 27 November 2026 and takes effect 180 days after publication
Under it publishing content that promotes a product at the request of its owner without clearly saying it is an ad is an unfair practice
So are false comments and opinions and distorting the opinions of consumers to promote a product or getting others to do so
According to what was published in 2023 advertising by individuals needs a Mawthooq licence and must say it is advertising whether paid or unpaid"""),
                steps("""اطلب أن يذكر كل منشور ترويجي بوضوح أنه إعلان
اسأل مديرك عن قواعد شركتك مع صناع المحتوى وعما يجوز نشره من حسابك الشخصي
إن كتبت عن منتج لشركتك فاذكر أنك تعمل فيها
لا تكتب تقييمات زائفة ولا تكلف أحدا بكتابتها
لا تؤخر نشر التقييمات السلبية وحدها ولا تخفها""",
                      """Ask that every promotional post says clearly that it is an ad
Ask your manager about company rules for content creators and what you may post from your personal account
If you write about a product of your company say that you work there
Do not write fake reviews or get anyone to write them
Do not delay only the negative reviews and do not hide them"""),
                practice(T("ماذا تقول", "What do you say"), [
                    option("نكتبها بأسمائنا ونذكر أننا نعمل في الشركة", "We write them under our names and say we work for the company",
                           "تقييمات يكتبها من لم يجرب المنتج ليست آراء حقيقية ولو ذكرنا أننا نعمل في الشركة", "Reviews written by people who have not tried the product are not real opinions even if we say we work here"),
                    option("لا نكتبها ونترك التقييم لمن جرب المنتج من العملاء", "We do not write them and leave the reviews to customers who tried the product",
                           "رفضت تقييمات لا تقوم على تجربة حقيقية", "You turned down reviews that rest on no real experience", correct=True),
                    option("نكتبها بأسماء مستعارة حتى تبدو من عملاء", "We write them under made up names so they look like customers",
                           "التعليقات الزائفة تضلل من يقرؤها ولو كانت المنتجات جيدة ويمنعها النظام الجديد حين يعمل به", "Fake comments mislead the people who read them even if the products are good and the new law bans them once it takes effect"),
                ], situation=S("زميل يقترح أن يكتب الفريق تقييمات بخمس نجوم لمنتجات الشركة الجديدة على صفحة المتجر قبل أن يجربها أحد", "A colleague suggests the team write five star reviews for the new company products on the store page before anyone has tried them"), cue=S("تقييمات بخمس نجوم\nقبل أن يجربها أحد", "write five star reviews\nbefore anyone has tried them")),
                sources(CONSUMER_LAW, FTC_ENDORSEMENTS, MEDIA_AUTHORITY, MAWTHOOQ),
            ),
        ),
        module(T("قبل أن ترسل", "Before you send"),
            lesson(T("هل وافق", "Did they agree"),
                practice(T("ماذا تفعل بالقائمة", "What do you do with the list"), [
                    option("أرسل لهم العرض فقد سجلوا أرقامهم بأنفسهم", "Send them the offer since they wrote down their numbers themselves",
                           "تسجيل الرقم للسحب ليس موافقة على تلقي الرسائل الدعائية", "Giving a number for a draw is not consent to promotional messages"),
                    option("أرسل رسالة واحدة فقط وأضع فيها طريقة للتوقف", "Send just one message and include a way to stop",
                           "الموافقة تسبق الإرسال وطريقة التوقف لا تغني عنها", "Consent comes before sending and a way to stop does not replace it"),
                    option("لا أرسل وأسأل مديري هل لدينا موافقتهم", "Do not send and ask my manager whether we have their consent",
                           "المواد الدعائية لا ترسل إلا بموافقة المتلقي", "Promotional material is sent only with the consent of the recipient", correct=True),
                ], situation=S("""عندك قائمة أرقام جمعها الفريق في معرض لسحب على جائزة
ولم يسأل أحد من سجل هل يريد تلقي العروض""",
                               """You have a list of numbers the team collected at an exhibition for a prize draw
Nobody asked the people who signed up whether they wanted offers"""), cue=S("لسحب على جائزة\nولم يسأل أحد من سجل هل يريد تلقي العروض", "for a prize draw\nNobody asked the people who signed up whether they wanted offers")),
                text("""نظام حماية البيانات الشخصية نافذ اليوم
ولا يجيز استعمال أرقام الناس وعناوينهم لإرسال مواد دعائية إلا بموافقتهم
ومع طريقة واضحة يطلبون بها التوقف
وتضيف لائحته التنفيذية
أن تكون الموافقة بإرادة حرة ودون طرق مضللة وأن يحفظ ما يثبتها
وأن يذكر اسم الجهة المرسلة بوضوح
وأن يكون التوقف سهلا مثل الموافقة أو أسهل ودون مقابل
وأن يتوقف الإرسال فور طلب المتلقي
ونظام حماية المستهلك الجديد يطلب موافقة مسبقة وصريحة للإعلان الإلكتروني المباشر حين يعمل به""",
                     """The Personal Data Protection Law is in force today
It allows the phone numbers and addresses of people to be used for promotional material only with their consent
And with a clear way for them to ask to stop
Its implementing regulation adds
That consent is freely given without misleading methods and proof of it is kept
That the sender is named clearly
That stopping is as easy as consenting or easier and free of charge
And that sending stops as soon as the recipient asks
The new Consumer Protection Law will require prior and explicit consent for direct electronic advertising once it takes effect"""),
                steps("""تأكد أن موافقة المتلقي مسجلة بالطريقة التي تعتمدها شركتك
اذكر في الرسالة اسم الشركة وأنها عرض
ضع فيها طريقة سهلة للتوقف
أوقف الإرسال فورا لمن يطلب ذلك
إن لم تعرف هل وافق العميل فاسأل مديرك قبل الإرسال""",
                      """Check that the consent of the recipient is recorded the way your company approves
Name the company in the message and say it is an offer
Include an easy way to stop
Stop sending at once to anyone who asks
If you do not know whether the customer agreed ask your manager before sending"""),
                practice(T("ماذا تفعل", "What do you do"), [
                    option("أوقف الإرسال إليه فورا", "Stop sending to him at once",
                           "التوقف فور طلب المتلقي التزام في اللائحة", "Stopping as soon as the recipient asks is required by the regulation", correct=True),
                    option("أرسل له عرضا أخيرا ثم أوقف", "Send him one last offer and then stop",
                           "الطلب يعني التوقف الآن لا بعد رسالة أخرى", "The request means stop now and not after one more message"),
                    option("أنقله إلى قائمة عروض أخرى أقل تكرارا", "Move him to another offers list that sends less often",
                           "أراد أن تتوقف الرسائل لا أن تقل", "He wanted the messages to stop and not to become fewer"),
                ], situation=S("رد عميل على رسالة عرض بكلمتين أوقفوا رسائلكم", "A customer replied to an offer message with two words stop messaging"), cue=S("أوقفوا رسائلكم", "stop messaging")),
                sources(PDPL, PDPL_REGULATION, CONSUMER_LAW),
            ),
        ),
        module(T("قبل الإطلاق وبعده", "Before launch and after"),
            lesson(T("كيف تعرف أنها نجحت", "How you know it worked"),
                steps("""حدد قبل الإطلاق هدفا واحدا تقيسه مثل عدد المشتركين أو الحجوزات
اكتب كيف ستعرف الرقم ومتى ستنظر إليه
قارن تكلفة الحملة بما جاءت به من إيراد
راجع النتيجة بعدها وعدل ما لم ينجح""",
                      """Before launch set one goal you can measure such as subscribers or bookings
Write down how you will get the number and when you will look at it
Compare the cost of the campaign with the revenue it brought in
Review the result afterwards and change what did not work"""),
                text("""تذكر إدارة المشروعات الصغيرة الأمريكية أهدافا شائعة مثل زيادة المشتركين في البريد أو الحصة في السوق
وتقول إن قياس العائد يبين أي جزء من الخطة ينجح وأي جزء يحتاج تعديلا""",
                     """The US Small Business Administration lists common goals such as growing email subscribers or market share
It says measuring the return shows which part of the plan works and which part needs changing"""),
                practice(T("أي هدف يصلح للقياس", "Which goal can be measured"), [
                    option("أن يعرفنا الناس أكثر في الحي", "That more people in the neighbourhood know us",
                           "هدف لا تعرف كيف تقيسه ولا متى تحكم عليه", "A goal you do not know how to measure or when to judge"),
                    option("مئة حجز جديد عبر رابط الحملة خلال أسبوعين", "One hundred new bookings through the campaign link within two weeks",
                           "رقم واحد ومصدر واضح ومدة محددة", "One number and a clear source and a set period", correct=True),
                    option("أن ينتشر المنشور ويتحدث عنه الجميع", "That the post spreads and everyone talks about it",
                           "الانتشار وحده لا يقول هل جاءت الحملة بما أردت", "Spread alone does not say whether the campaign brought what you wanted"),
                ], situation=S("""فريقك يطلق حملة على وسائل التواصل لخدمة حجز جديدة في عيادة أسنان
ومديرك يسألك ماذا نريد منها""",
                               """Your team is launching a social media campaign for a new booking service at a dental clinic
Your manager asks what the team wants from it""")),
                sources(SBA_MARKETING),
            ),
        ),
        module(T("مكتب المسودات", "The draft desk"),
            lesson(T("مراجعة مختلطة", "Mixed review"),
                practice(T("ماذا تقول له", "What do you tell him"), [
                    option("أن يضع رابط العرض فقط دون أي تعليق منه على العرض", "To post only the link to the offer without any comment of his own",
                           "حذف التعليق لا يقول للقارئ إن الناشر يعمل في الشركة", "Dropping the comment does not tell readers the poster works for the company"),
                    option("أن يذكر أنه يعمل في الشركة ويسأل مديره", "To say he works for the company and ask his manager",
                           "ذكر العلاقة وسؤال المدير عن القواعد", "Stating the relationship and asking the manager about the rules", correct=True),
                    option("أن يكتب في آخره أن هذا رأيه الشخصي", "To add at the end that this is his personal opinion",
                           "الرأي الشخصي لا يكشف أنه يعمل في الشركة صاحبة العرض", "Calling it personal opinion does not reveal he works for the company behind the offer"),
                ], situation=S("زميلك كتب على حسابه الشخصي منشورا يمدح عرضا للشركة ولم يذكر أنه يعمل فيها", "A colleague wrote a post on his personal account praising a company offer and did not say he works there"), cue=S("ولم يذكر أنه يعمل فيها", "did not say he works there")),
                practice(T("ماذا تقول عن الحملة", "What do you say about the campaign"), [
                    option("أقول إنها نجحت بآلاف الإعجابات", "Say it worked with thousands of likes",
                           "الإعجاب لا يقول هل جاءت الحملة بما أرادته الشركة", "Likes do not say whether the campaign brought what the company wanted"),
                    option("أقترح أن نكرر الحملة نفسها الشهر القادم", "Suggest running the same campaign again next month",
                           "التكرار يفترض أنها نجحت قبل أن تعرف ما جاءت به", "Repeating it assumes it worked before you know what it brought in"),
                    option("أقول إن الإعجابات لا تكفي ونقارن تكلفتها بالحجوزات التي جاءت بها", "Say likes are not enough and compare its cost with the bookings it brought in",
                           "قارنت التكلفة بما جاءت به الحملة بدل عدد الإعجابات", "You judged it by its cost against what it brought in and not by the number of likes", correct=True),
                ], situation=S("""مديرك يقول إن حملة الشهر الماضي نجحت
فالمنشور حصل على آلاف الإعجابات
وتكلفتها معروفة وكذلك الحجوزات التي جاءت عبر رابطها""",
                               """Your manager says last month campaign worked
The post got thousands of likes
Its cost is known and so are the bookings that came through its link"""), cue=S("حصل على آلاف الإعجابات\nوتكلفتها معروفة وكذلك الحجوزات", "thousands of likes\nIts cost is known and so are the bookings")),
                practice(T("ماذا تكتب", "What do you write"), [
                    option("يثق بنا الآلاف", "Thousands trust us",
                           "رقم لا تستطيع أن تثبته فهو ادعاء دون دليل", "A number you cannot prove is a claim without evidence"),
                    option("يثق بنا أكثر من أربعمئة عميل", "More than four hundred customers trust us",
                           "رقم تعرفه وتستطيع أن تثبته", "A number you know and can prove", correct=True),
                    option("الخيار الأول لكل عملائنا في كل مرة", "The first choice of all our customers every time",
                           "صفة عامة لا يستطيع العميل التحقق منها", "General praise the customer cannot check"),
                ], situation=S("""مسودة تقول يثق بنا الآلاف
وسجل الفريق يقول إن عدد العملاء نحو أربعمئة وخمسين""",
                               """A draft says thousands trust us
And the team records say there are about four hundred and fifty customers"""), cue=S("يثق بنا الآلاف\nنحو أربعمئة وخمسين", "thousands trust us\nabout four hundred and fifty customers")),
                practice(T("ماذا تقترح", "What do you suggest"), [
                    option("أوافق على الاتصال بخدمة العملاء في ساعات الدوام", "Agree to calling customer service in working hours",
                           "الاتصال في ساعات الدوام أصعب من علامة في الموقع", "A call in working hours is harder than ticking a box on the website"),
                    option("أوافق وأضيف أن التوقف مجاني", "Agree and add that stopping is free",
                           "التوقف المجاني مطلوب لكن الاتصال في ساعات الدوام ما زال أصعب من الموافقة", "Free stopping is required but a call in working hours is still harder than consenting"),
                    option("أقترح أن يكون التوقف برد مجاني على الرسالة نفسها", "Suggest that stopping is a free reply to the message itself",
                           "التوقف صار سهلا مثل الموافقة أو أسهل", "Stopping is now as easy as consenting or easier", correct=True),
                ], situation=S("""مسودة رسالة عروض لعملاء وافقوا عليها بعلامة في موقعنا
وزميلك يريد أن يكون التوقف بالاتصال بخدمة العملاء في ساعات الدوام""",
                               """A draft offers message for customers who agreed to it by ticking a box on our website
A colleague wants stopping to be by calling customer service in working hours"""), cue=S("وافقوا عليها بعلامة في موقعنا\nبالاتصال بخدمة العملاء في ساعات الدوام", "ticking a box on our website\ncalling customer service in working hours")),
                notice("""قبل أن تخرج رسالة باسم الشركة اسأل
لمن كتبتها وما حاجته
ما الميزة التي أستطيع أن أثبتها
ما دليل كل ادعاء وهل السعر كامل
هل فيها علاقة يجب أن تذكر
هل وافق من ستصل إليه
وكيف سأقيس نجاحها""",
                       """Before a message goes out in the name of the company ask
Who it is for and what they need
What advantage I can prove
What backs up each claim and whether the price is complete
Whether there is a relationship that must be stated
Whether the people it reaches agreed
And how I will measure its success"""),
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
                    option("ضماننا أطول من ضمان أغلب المنافسين في السوق", "Our warranty is longer than that of most rivals on the market",
                           "لا يعرف العميل أي منافسين تقصد", "The customer cannot tell which rivals you mean"),
                    option("ضماننا سنتان وضمان منافسنا سنة واحدة", "Our warranty is two years and the warranty of our rival is one year",
                           "مقارنة في ميزة رئيسة يستطيع العميل التحقق منها", "A comparison on a main feature the customer can check", correct=True),
                    option("جهازنا يتفوق على جهاز منافسنا في الجودة والضمان", "Our appliance beats the rival appliance on quality and warranty",
                           "الجودة كلمة عامة لا تذكر ميزة بعينها", "Quality is a general word that names no particular feature"),
                ], explanation=S("قارن بمنافس معروف في ميزة رئيسة يستطيع العميل التحقق منها", "Compare with a known rival on a main feature the customer can check"),
                   situation=S("""زميلك يريد إعلانا يقارن جهازكم بجهاز منافس معروف في المتاجر نفسها
وضمان جهازكم سنتان وضمان جهاز المنافس سنة كما في موقعيهما""",
                               """A colleague wants an ad comparing your appliance with a well known rival sold in the same stores
Your warranty is two years and the rival warranty is one year as both websites show"""), attempts=1, cue=S("بجهاز منافس معروف في المتاجر نفسها\nكما في موقعيهما", "a well known rival sold in the same stores\nas both websites show")),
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
                    option("أطلب أن يذكر الإعلان مبلغ التجديد وشرط الإلغاء بجانب الريال", "Ask that the ad state the renewal amount and the cancelling condition next to the one riyal",
                           "السعر وشرط الإلغاء أمام العميل قبل أن يشترك", "The price and the cancelling condition are in front of the customer before signing up", correct=True),
                    option("أطلب أن يضاف إلى الإعلان رابط واضح إلى صفحة الشروط", "Ask that a clear link to the terms page be added to the ad",
                           "الرابط يبقي المبلغ خارج الإعلان الذي يقرؤه العميل", "A link keeps the amount outside the ad the customer reads"),
                    option("أطلب أن يكتب أسفل الإعلان بخط صغير 49 ريالا شهريا بعد الشهر الأول", "Ask that 49 riyals a month after the first month goes at the bottom of the ad in small print",
                           "الخط الصغير يعرض المبلغ بشكل غير واضح", "Small print shows the amount in an unclear way"),
                ], explanation=S("اذكر في الإعلان نفسه وبوضوح السعر كاملا بما فيه مبلغ التجديد وشروط الاشتراك التي تغير قرار العميل", "State clearly in the ad itself the full price including the renewal amount and the subscription terms that change the customer decision"),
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
                    option("أضيف من وافق منهم وأرسل العروض باسم المندوب دون اسم الشركة", "Add those who agreed and send the offers under the sales rep name without the company name",
                           "رسالة باسم المندوب لا تقول للعميل أي جهة أرسلتها", "A message under the rep name does not tell the customer which company sent it"),
                    option("أسأل مديري هل يجوز إرسال العروض إليهم قبل أن أضيفهم", "Ask my manager whether we may send them offers before adding them",
                           "لم تعرف هل يجوز الإرسال إليهم فسألت قبل أن تضيفهم", "You did not know whether they may get offers so you asked before adding them", correct=True),
                ], explanation=S("إن لم تعرف هل يجوز إرسال العروض إلى أحد فاسأل مديرك قبل أن ترسل واذكر اسم الجهة المرسلة بوضوح", "If you do not know whether someone may be sent offers ask your manager before sending and name the sender clearly"),
                   situation=S("زميلك يريد أن يضيف إلى قائمة رسائل العروض عملاء أعطونا أرقامهم لإشعارات التوصيل", "A colleague wants to add to the offers list customers who gave us their numbers for delivery updates"), attempts=1, cue=S("أعطونا أرقامهم لإشعارات التوصيل", "gave us their numbers for delivery updates")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أسجل طلبه وأوقف الإرسال إليه بعد نهاية الحملة الحالية", "Note his request and stop sending to him after the current campaign ends",
                           "أسبوع الحملة رسائل لم يعد يريدها", "The campaign week means messages he no longer wants"),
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
