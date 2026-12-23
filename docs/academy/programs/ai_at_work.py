# AI at Work. Read with build.py (T S text notice steps details option question practice checklist sources lesson module).
# Every visible line is written without punctuation on purpose: the Academy shows text as short lines.

NIST_GAI = ("NIST AI 600 1 Generative Artificial Intelligence Profile", "المعهد الوطني للمعايير والتقنية في الولايات المتحدة 2024",
            "US National Institute of Standards and Technology 2024", "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf")
HBS = ("Navigating the Jagged Technological Frontier", "ورقة عمل كلية هارفارد للأعمال 2023", "Harvard Business School working paper 2023",
       "https://www.hbs.edu/faculty/Pages/item.aspx?num=64700")
NBER = ("Generative AI at Work", "ورقة عمل المكتب الوطني للبحوث الاقتصادية 2023", "National Bureau of Economic Research working paper 2023",
        "https://www.nber.org/papers/w31161")
UNESCO = ("Recommendation on the Ethics of Artificial Intelligence", "اليونسكو 2021", "UNESCO 2021",
          "https://www.unesco.org/en/artificial-intelligence/recommendation-ethics")
OECD = ("OECD AI Principles overview", "منظمة التعاون الاقتصادي والتنمية 2019 وحدثت 2024", "OECD 2019 updated 2024",
        "https://oecd.ai/en/ai-principles")
OPENAI_PROMPTS = ("Prompt engineering", "دليل OpenAI للمطورين", "OpenAI developer guide",
                  "https://developers.openai.com/api/docs/guides/prompt-engineering")
OPENAI_DATA = ("Data controls in ChatGPT", "مركز مساعدة OpenAI", "OpenAI Help Center",
               "https://help.openai.com/en/articles/7730893-data-controls-faq")
MS_COPILOT = ("Data Privacy and Security for Microsoft Copilot", "توثيق Microsoft Learn", "Microsoft Learn documentation",
              "https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-privacy")
PDPL = ("المنصة الوطنية لحوكمة البيانات نظام حماية البيانات الشخصية", "الهيئة السعودية للبيانات والذكاء الاصطناعي سدايا",
        "Saudi Data and AI Authority SDAIA", "https://dgp.sdaia.gov.sa/wps/portal/pdp/home")
USCO = ("Copyright and Artificial Intelligence Part 2 Copyrightability", "مكتب حقوق النشر الأمريكي يناير 2025",
        "US Copyright Office January 2025",
        "https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf")

NOT_A_RULE = ("لا توجد قاعدة عامة كهذه\nما يسمح به يحدده قرار شركتك", "There is no general rule like that\nWhat is allowed is for your company to decide")

PROGRAM = {
    "title": T("الذكاء الاصطناعي في بيئة العمل", "AI at Work"),
    "summary": T("""دورة عملية لموظفي المكاتب في التسويق والمحاسبة والموارد البشرية وتقنية المعلومات والشؤون الإدارية
تتعلم فيها متى تستعين بأدوات الذكاء الاصطناعي التوليدي ومتى تعمل دونها
وكيف تكتب طلبا واضحا وتراجع الناتج وتحمي بيانات العملاء والشركة""",
                 """A practical course for office teams in marketing and accounting and HR and IT and administration
Learn when to use generative AI tools and when to work without them
Write clear requests and check what comes back and keep client and company data safe"""),
    "goal": T("""في نهاية الدورة تستطيع أن تقرر هل تناسب المهمة أداة ذكاء اصطناعي
وأن تكتب طلبا يحدد السياق والمطلوب والشكل
وأن تراجع الناتج قبل استخدامه
وأن تعرف البيانات التي لا تدخلها في أداة لم تعتمدها الشركة""",
              """By the end you can decide whether a task suits an AI tool
Write a request that sets out the context and the task and the format
Check the output before you use it
Recognise the data you never enter into a tool your company has not approved"""),
    "audience": T("موظفو المكاتب في جميع الإدارات ولا تلزم خبرة تقنية", "Office staff in every department with no technical background needed"),
    "purpose": "practice", "minutes": 75, "pass_mark": 75, "cover": "spiral", "certificate": True,
    "modules": [
        module(T("كيف تعمل هذه الأدوات", "What these tools actually do"),
            lesson(T("نص يبدو صحيحا", "Text that sounds right"),
                text("""أدوات الذكاء الاصطناعي التوليدي تنتج نصا جديدا في كل مرة تطلب منها
لا تبحث عن الإجابة في مرجع ثابت كما يفعل محرك البحث
بل تولد الكلمات واحدة بعد أخرى وفق أنماط تعلمتها من بيانات تدريب ضخمة
يصف المعهد الوطني الأمريكي للمعايير والتقنية ذلك ببساطة
النماذج اللغوية تتنبأ بالكلمة التالية في الجملة
هذا التنبؤ ينتج نصا دقيقا في كثير من الأحيان
وقد ينتج أيضا معلومة خاطئة تقدم بثقة تامة
## اسم الظاهرة
يسميها المعهد التلفيق ويعرفها بأنها محتوى خاطئ يعرض بثقة
ويشيع وصفها بالهلوسة
ويزيد احتمالها في الإجابات الطويلة المفتوحة وفي المجالات التي تحتاج إلى خبرة متخصصة
وقد تأتي مع مراجع مختلقة أو مع خطوات تبرير تبدو منطقية رغم أن الإجابة نفسها خاطئة""",
                     """Generative AI tools produce new text every time you ask
They do not look up an answer in a fixed reference the way a search engine does
They generate words one after another from patterns learned from very large training data
The US National Institute of Standards and Technology puts it simply
Language models predict the next word in a sentence
That prediction is often accurate
It can also produce wrong information delivered with complete confidence
## The name for it
NIST calls this confabulation and describes it as false content stated with confidence
It is widely known as hallucination
It is more likely in long open answers and in areas that need specialist knowledge
It can come with invented references or with reasoning steps that look sound even when the answer is wrong"""),
                notice("الأسلوب الواثق ليس دليلا على صحة المعلومة", "A confident tone is not evidence that something is true"),
                practice(T("اختر الخطوة الصحيحة قبل أن تستشهد بهذه الدراسة في تقريرك", "Choose the right step before you cite this study in your report"), [
                    option("أعتمد عليها لأن الأداة ذكرت اسم الباحث والسنة", "Use it because the tool gave a researcher name and a year",
                           "الاسم والسنة قد يكونان مختلقين\nالأدوات التوليدية قد تنتج مراجع لا وجود لها",
                           "A name and a year can be invented\nGenerative tools can produce references that do not exist"),
                    option("أطلب من الأداة نفسها أن تؤكد أن الدراسة موجودة", "Ask the same tool to confirm that the study exists",
                           "قد تؤكد الأداة ما اختلقته بالثقة نفسها\nالتحقق يكون من مصدر خارج الأداة",
                           "The tool may confirm its own invention just as confidently\nCheck against a source outside the tool"),
                    option("أبحث عن الدراسة نفسها وأقرأ ما تقوله قبل الاستشهاد بها", "Find the study itself and read what it says before citing it",
                           "هذا هو التحقق الذي يحميك\nإن لم تجد الدراسة فلا تستشهد بها",
                           "This is the check that protects you\nIf you cannot find the study do not cite it", correct=True),
                    option("أذكر الدراسة وأضيف أنها من نتائج الذكاء الاصطناعي", "Cite it and add that it came from AI",
                           "ذكر المصدر لا يصحح معلومة خاطئة\nالمطلوب أن تتحقق قبل النشر",
                           "Saying where it came from does not make it correct\nYou still need to check before you publish"),
                ], explanation=S("التلفيق قد يشمل المراجع نفسها\nكل مرجع تذكره في عملك يجب أن تكون قد فتحته بنفسك",
                                 "Confabulation can include the references themselves\nEvery reference in your work should be one you opened yourself"),
                   situation=S("طلبت من أداة ذكاء اصطناعي ملخصا عن طرق تنظيم الأرشيف الورقي\nجاء الملخص واضحا وفيه إشارة إلى دراسة باسم باحث وسنة نشر",
                               "You asked an AI tool for a summary of ways to organise a paper archive\nThe summary is clear and mentions a study with a researcher name and a year")),
                sources(NIST_GAI),
            ),
            lesson(T("أين تفيد وأين تضلل", "Where it helps and where it misleads"),
                text("""## ما وجدته تجربة ميدانية
في تجربة شارك فيها 758 من العاملين في شركة استشارات إدارية عالمية عمل بعضهم مع أداة ذكاء اصطناعي وبعضهم دونها
في المهام التي تقع ضمن قدرات الأداة أنجز مستخدموها مهاما أكثر بنحو 12 بالمئة وأسرع بنحو 25 بالمئة وبجودة أعلى
وفي مهمة اختيرت عمدا خارج قدرات الأداة كان مستخدموها أقل وصولا إلى الحل الصحيح بنحو 19 بالمئة مقارنة بمن عملوا دونها
سمى الباحثون ذلك الحد المتعرج لقدرات الذكاء الاصطناعي
فالمهام التي تبدو متقاربة في صعوبتها قد تقع على جانبين مختلفين من هذا الحد
## وما وجدته دراسة على موظفي الدعم
في دراسة شملت 5179 موظف دعم للعملاء ارتفع عدد المشكلات المحلولة في الساعة بنحو 14 بالمئة في المتوسط مع مساعد ذكاء اصطناعي
وكانت الفائدة الأكبر للموظفين الجدد والأقل خبرة إذ بلغت نحو 34 بالمئة
وكان الأثر محدودا على الموظفين الأكثر خبرة
## ماذا يعني هذا لك
لا يكفي أن تعرف أن الأداة مفيدة بشكل عام
احكم على كل مهمة بمفردها
وجرب الأداة أولا على عمل تستطيع أنت التحقق من صحته""",
                     """## What a field experiment found
In a study of 758 knowledge workers at a global management consulting firm some worked with an AI tool and some without it
On tasks inside the capability of the tool its users completed about 12 percent more tasks and worked about 25 percent faster with higher quality
On one task chosen to sit outside that capability users of the tool were 19 percent less likely to reach a correct answer than those working without it
The researchers call this the jagged frontier of AI
Tasks that look equally hard can fall on different sides of it
## What a study of support agents found
In a study of 5179 customer support agents the issues resolved per hour rose by about 14 percent on average with an AI assistant
The largest gain was about 34 percent for new and less experienced agents
The effect on the most experienced agents was minimal
## What this means for you
Knowing that a tool is useful in general is not enough
Judge each task on its own
Try the tool first on work you can check yourself"""),
                practice(T("اختر كل مهمة تحتاج إلى حذر أكبر قبل أن تسلمها للأداة", "Select every task that needs extra care before you hand it to a tool"), [
                    option("اقتراح خمسة عناوين لمنشور عن منتج جديد", "Suggesting five headlines for a post about a new product",
                           "مهمة منخفضة الخطورة\nأنت تختار من الاقتراحات وتعدلها", "Low risk\nYou choose among the ideas and edit them"),
                    option("حساب إجمالي مستحقات الموردين من جدول طويل", "Totalling what is owed to suppliers from a long table",
                           "الأرقام النهائية تحتاج مراجعة مقابل المصدر\nخطأ واحد له أثر مالي",
                           "Final figures need checking against the source\nOne error has a financial effect", correct=True),
                    option("تلخيص سياسة داخلية لنشرها على الموظفين", "Summarising an internal policy to share with staff",
                           "قد يسقط الملخص شرطا مهما أو يضيف ما ليس في السياسة\nوقد لا يسمح بإدخال السياسة نفسها في أداة غير معتمدة",
                           "A summary can drop a condition or add something the policy never said\nThe policy itself may not be allowed into an unapproved tool",
                           correct=True),
                    option("إعادة صياغة رسالة داخلية قصيرة بأسلوب أوضح", "Rewording a short internal message to make it clearer",
                           "مهمة مناسبة غالبا\nتقرأ النتيجة وتقارنها بما أردت قوله", "Usually a good fit\nYou read the result against what you meant to say"),
                ], explanation=S("الحذر يزيد كلما كانت النتيجة أصعب في التحقق أو أكبر في الأثر",
                                 "The harder a result is to check or the more it costs to get wrong the more care it needs"), mode="multiple"),
                sources(HBS, NBER),
            ),
        ),
        module(T("القرار قبل الأداة", "Decide before you open the tool"),
            lesson(T("ثلاثة أسئلة قبل البدء", "Three questions before you start"),
                text("""قبل أن تكتب أي طلب اسأل نفسك ثلاثة أسئلة
تساعدك على أن تقرر هل تستخدم الأداة أم تعمل دونها أم تستخدمها لجزء من المهمة فقط""",
                     """Before you type any request ask yourself three questions
They help you decide whether to use the tool or work without it or use it for part of the task only"""),
                steps("""هل أستطيع التحقق من النتيجة بنفسي
ما البيانات التي سأضطر إلى إدخالها
من يتحمل القرار الذي سيبنى على النتيجة""",
                      """Can I check the result myself
What data would I have to enter
Who carries the decision that will rest on the result"""),
                details(
                    ("إذا لم تستطع التحقق", "If you cannot check it",
                     "إذا لم تملك المعرفة أو المصدر الذي تراجع به النتيجة فلا تعتمد عليها\nاستخدم الأداة لفهم الموضوع ثم ارجع إلى مصدر موثوق أو إلى زميل مختص",
                     "If you lack the knowledge or the source to review the result do not rely on it\nUse the tool to understand the topic and then go to a reliable source or a colleague who knows it"),
                    ("إذا احتاجت المهمة بيانات حساسة", "If the task needs sensitive data",
                     "بيانات العملاء والموظفين والعقود والأرقام المالية غير المنشورة لا تدخل في أداة لم تعتمدها الشركة\nستتعلم في الوحدة الخامسة كيف تعيد صياغة الطلب دونها",
                     "Client and employee data and contracts and unpublished financial figures do not go into a tool the company has not approved\nModule five shows how to rewrite a request without them"),
                    ("إذا كان القرار يمس أشخاصا أو مالا أو التزاما", "If the decision affects people or money or a commitment",
                     "قد تساعدك الأداة في المسودة\nأما القرار فيبقى عند شخص مسؤول يراجعه ويتحمل نتيجته\nتنص توصية اليونسكو بشأن أخلاقيات الذكاء الاصطناعي على ألا تحل هذه الأنظمة محل المسؤولية والمساءلة البشرية النهائية",
                     "The tool can help with a draft\nThe decision stays with a responsible person who reviews it and owns the outcome\nThe UNESCO Recommendation on the Ethics of AI states that these systems should not displace ultimate human responsibility and accountability"),
                ),
                practice(T("اختر التصرف الأنسب", "Choose the most suitable action"), [
                    option("ألصق السير كما هي لأن ذلك يوفر وقتا كبيرا", "Paste the CVs as they are since it saves a lot of time",
                           "السير الذاتية بيانات شخصية\nوالاختيار قرار يمس أشخاصا\nالأمران يحتاجان قرارا من الشركة قبل أي استخدام",
                           "CVs are personal data\nShortlisting is a decision about people\nBoth need a company decision before any use"),
                    option("أحذف الأسماء فقط ثم أترك الأداة تختار", "Remove the names only and let the tool choose",
                           "تفاصيل أخرى في السيرة قد تكشف صاحبها\nويبقى الاختيار قرارا عن أشخاص يتخذه إنسان",
                           "Other details in a CV can still identify the person\nThe choice is still a decision about people that a person makes"),
                    option("أطلب من الأداة ترتيب السير وأراجع أول خمس فقط", "Ask the tool to rank them and review only the top five",
                           "مراجعة الخمس الأولى لا تكشف من استبعد ظلما\nويحذر المعهد الوطني للمعايير من أن هذه الأدوات قد تضخم التحيز",
                           "Reviewing the top five does not show who was wrongly left out\nNIST warns that these tools can amplify bias"),
                    option("أستخدم الأداة لصياغة معايير عامة للوظيفة دون بيانات المتقدمين ثم أقيم السير بنفسي وفق ما تعتمده الشركة",
                           "Use the tool to draft general criteria for the role with no applicant data and assess the CVs yourself under the process your company approves",
                           "تستفيد من الأداة دون أن تدخل بيانات شخصية\nويبقى القرار عندك وعند فريقك",
                           "You get help from the tool without entering personal data\nThe decision stays with you and your team", correct=True),
                ], situation=S("تعمل في الموارد البشرية ولديك 40 سيرة ذاتية لوظيفة شاغرة\nتفكر في لصقها في أداة ذكاء اصطناعي مجانية لتختار لك أفضل خمس",
                               "You work in HR and have 40 CVs for an open role\nYou are thinking of pasting them into a free AI tool and asking it to pick the best five")),
                practice(T("اختر الطريقة الأنسب لطلب مساعدة الأداة", "Choose the best way to ask a tool for help"), [
                    option("ألصق الرسالة كاملة لأن التفاصيل تساعد الأداة على الدقة", "Paste the full message because detail helps accuracy",
                           "التفاصيل الداخلية لا تخرج إلى أداة لم تعتمدها الشركة\nقد تحفظ المحادثة أو تستخدم بطرق لا تتحكم بها",
                           "Internal details should not go to a tool the company has not approved\nThe chat may be stored or used in ways you do not control"),
                    option("أصف نوع الخطأ ونص الرسالة العام بعد حذف الأسماء والعناوين والمسارات الداخلية",
                           "Describe the type of error and its general wording after removing internal names and addresses and paths",
                           "تحصل على تفسير مفيد دون كشف تفاصيل أنظمتكم الداخلية", "You get a useful explanation without exposing details of your internal systems",
                           correct=True),
                    option("ألصق الرسالة ثم أحذف المحادثة بعد الحصول على الحل", "Paste it and delete the chat once you have the answer",
                           "ما تدخله يصل إلى مزود الخدمة لحظة الإرسال\nوالحذف اللاحق لا يلغي ذلك",
                           "What you enter reaches the provider the moment you send it\nDeleting the chat later does not undo that"),
                    option("أترك الأمر لأن أدوات الذكاء الاصطناعي ممنوعة في عمل التقنية", "Drop it because AI tools are banned in IT work", *NOT_A_RULE),
                ], situation=S("تعمل في تقنية المعلومات وظهرت رسالة خطأ في خادم داخلي\nتتضمن الرسالة اسم الخادم وعنوانه ومسار ملف إعدادات",
                               "You work in IT and an internal server shows an error message\nIt includes the server name and its address and the path to a settings file")),
                practice(T("اختر ما تفعله قبل وضع الرقم في التقرير", "Choose what you do before the figure goes into the report"), [
                    option("أقبله لأن الشرح يوضح خطوات الحساب", "Accept it because the explanation shows the steps",
                           "قد تعرض الأداة خطوات منطقية لإجابة خاطئة\nوهذا ما يذكره المعهد الوطني للمعايير عن التلفيق",
                           "A tool can show logical steps for a wrong answer\nNIST notes exactly this about confabulation"),
                    option("أطلب من الأداة أن تعيد الحساب فإن تطابق الرقمان قبلته", "Ask the tool to calculate again and accept it if the two figures match",
                           "تكرار الأداة لا يعادل مصدرا مستقلا\nقد تكرر الخطأ نفسه", "Asking the same tool twice is not an independent check\nIt can repeat the same error"),
                    option("أضع الرقم وأضيف ملاحظة بأنه تقريبي", "Use the figure and mark it as approximate",
                           "وصف الرقم بأنه تقريبي لا يجعله صحيحا\nسيبني القارئ عليه قرارا", "Calling it approximate does not make it right\nThe reader will base a decision on it"),
                    option("أعيد الحساب بنفسي من الجدول الأصلي", "Redo the calculation myself from the original table",
                           "الشرح المقنع لا يثبت صحة الحساب\nإعادة الحساب من المصدر هي التحقق الحقيقي",
                           "A convincing explanation does not prove the calculation\nRedoing it from the source is the real check", correct=True),
                ], situation=S("في المحاسبة طلبت من أداة أن تحسب نسبة نمو المبيعات بين ربعين من جدول وهمي أعددته للتجربة\nأعطتك رقما ومعه شرح مقنع",
                               "In accounting you asked a tool to work out sales growth between two quarters from a made up table you prepared\nIt gave you a figure with a convincing explanation")),
                sources(UNESCO, NIST_GAI),
            ),
            lesson(T("مهام تبقى عندك", "Tasks that stay with you"),
                text("""في بعض المهام تساعدك الأداة في المسودة فقط
وبعضها لا يصح أن تسلمه لها أصلا
هذه ممارسات عامة جيدة تستند إلى ما ينشره المعهد الوطني للمعايير واليونسكو
أما القائمة الملزمة في شركتك فيحددها قرار الشركة
## يبقى القرار عند إنسان مسؤول
القرارات التي تمس الموظفين مثل التوظيف والتقييم والجزاءات
اعتماد المدفوعات والأرقام المالية النهائية
الالتزامات القانونية والتعاقدية والردود الرسمية على العملاء
## لا تبدأ دون موافقة
أي مهمة تحتاج إلى إدخال بيانات عملاء أو موظفين أو معلومات سرية في أداة لم تعتمدها الشركة
## لماذا
يصف المعهد ظاهرة تسمى تحيز الأتمتة وهي الإذعان المفرط للأنظمة الآلية
ويذكر أن الناس قد يرون محتوى هذه الأدوات أعلى جودة مما هو عليه
وكلما زادت ثقتك في الأداة قلت مراجعتك لها""",
                     """Some tasks a tool can help with as a draft only
Some should not be handed to it at all
These are general good practices based on what NIST and UNESCO publish
The binding list for your company is a company decision
## The decision stays with a responsible person
Decisions about employees such as hiring and appraisal and discipline
Approving payments and final financial figures
Legal and contractual commitments and formal replies to clients
## Do not start without approval
Any task that needs client or employee data or confidential information entered into a tool the company has not approved
## Why
NIST describes automation bias as excessive deference to automated systems
It notes that people may judge AI content to be of higher quality than it is
The more you trust a tool the less you tend to check it"""),
                practice(T("اختر المهمة التي تصلح فيها الأداة للمسودة على أن يبقى القرار عندك", "Choose the task where a tool can help with a draft while the decision stays with you"), [
                    option("تحديد الموظف الذي يستحق الترقية من بين ثلاثة", "Deciding which of three employees deserves a promotion",
                           "قرار يمس أشخاصا\nلا يسلم للأداة", "A decision about people\nIt is not handed to a tool"),
                    option("كتابة مسودة رد على شكوى عميل تراجعها ثم ترسلها باسمك", "Drafting a reply to a client complaint that you review and send under your name",
                           "مسودة يراجعها إنسان ويتحمل ما فيها\nهذا استخدام مناسب", "A draft that a person reviews and owns\nThis is a suitable use", correct=True),
                    option("إرسال رد نهائي على شكوى عميل يتضمن مبلغ تعويض اقترحته الأداة", "Sending a final reply to a complaint with a compensation amount the tool suggested",
                           "مبلغ التعويض التزام مالي\nيقرره صاحب الصلاحية لا الأداة", "A compensation amount is a financial commitment\nThe person with authority decides it not the tool"),
                    option("اعتماد فاتورة مورد للدفع بعد أن تلخصها الأداة", "Approving a supplier invoice for payment after the tool summarises it",
                           "الاعتماد المالي يبقى عند صاحب الصلاحية بعد مراجعة الفاتورة نفسها", "A financial approval stays with the authorised person after reviewing the invoice itself"),
                ]),
                sources(NIST_GAI, UNESCO),
            ),
        ),
        module(T("كتابة طلب واضح", "Writing a clear request"),
            lesson(T("مكونات الطلب الجيد", "What a good request contains"),
                text("""تنشر شركة OpenAI دليلا لكتابة الطلبات لنماذجها
يوصي الدليل بتعليمات واضحة وبإضافة السياق المفيد وبإعطاء أمثلة على ما تريد وبتنظيم الطلب في أجزاء مفهومة
يمكن تحويل ذلك إلى خمسة عناصر عملية""",
                     """OpenAI publishes a guide to writing requests for its models
It recommends clear instructions and useful context and examples of what you want and a request organised into clear parts
That can be turned into five practical elements"""),
                steps("""الدور الذي تريد من الأداة أن تكتب منه
المهمة المطلوبة بفعل واضح
السياق الذي لا تعرفه الأداة
القيود مثل الطول واللغة والجمهور
الشكل الذي تريد أن تستلم به النتيجة""",
                      """The role you want the tool to write from
The task stated with a clear verb
The context the tool cannot know
The limits such as length and language and audience
The format you want the result in"""),
                details(
                    ("طلب غامض", "A vague request", "اكتب منشورا عن منتجنا الجديد", "Write a post about our new product"),
                    ("الطلب نفسه بعد التوضيح", "The same request made clear",
                     """أنت كاتب محتوى لمتجر قرطاسية وهمي اسمه دفتر
اكتب ثلاثة نصوص قصيرة لمنشور على إنستغرام عن دفتر ملاحظات جديد مصنوع من ورق معاد تدويره
الجمهور طلاب الجامعات
لا يزيد كل نص على 40 كلمة ولا يذكر أسعارا
اكتب كل نص في سطر مستقل""",
                     """You write content for a fictional stationery shop called Daftar
Write three short Instagram captions for a new notebook made from recycled paper
The audience is university students
Keep each caption under 40 words and mention no prices
Put each caption on its own line"""),
                    ("لماذا الثاني أفضل", "Why the second works better",
                     "يحدد الدور والمهمة والجمهور والطول والشكل\nويمنع الأسعار التي قد تخترعها الأداة\nفتحتاج النتيجة تعديلا أقل",
                     "It sets the role and the task and the audience and the length and the format\nIt rules out prices the tool might invent\nSo the result needs less editing"),
                ),
                practice(T("اختر الطلب الأوضح", "Choose the clearest request"), [
                    option("لخص هذه الملاحظات", "Summarise these notes",
                           "لا يحدد الطول ولا الجمهور ولا الشكل\nستحصل على نتيجة عامة تحتاج تعديلا كثيرا",
                           "It gives no length or audience or format\nYou will get something generic that needs a lot of editing"),
                    option("اكتب ملخصا احترافيا ممتازا ومفصلا جدا للاجتماع", "Write an excellent and very detailed professional summary of the meeting",
                           "الصفات العامة لا تحدد المطلوب\nوكلمة مفصل جدا قد تطيل النص دون فائدة",
                           "Words of praise do not say what you need\nVery detailed may just make it longer"),
                    option("لخص الملاحظات وأضف ما تراه مناسبا من أفكار لتحسين اليوم التدريبي", "Summarise the notes and add any ideas you think would improve the training day",
                           "يخلط ما قيل في الاجتماع بما اقترحته الأداة\nوقد يظن المشاركون أن الإضافات قرارات",
                           "It mixes what was said with what the tool suggests\nAttendees may take the additions as decisions"),
                    option("لخص الملاحظات التالية لمن حضروا الاجتماع في خمسة أسطر كحد أقصى واذكر كل قرار مع المسؤول عنه وموعده ولا تضف شيئا ليس في الملاحظات",
                           "Summarise the notes below for the attendees in no more than five lines and list each decision with its owner and date and add nothing that is not in the notes",
                           "يحدد الجمهور والطول والمحتوى\nويمنع الإضافة من خارج الملاحظات", "It sets the audience and the length and the content\nAnd it rules out anything not in the notes",
                           correct=True),
                ], situation=S("لديك ملاحظات من اجتماع داخلي وهمي عن تنظيم يوم تدريبي\nتريد ملخصا ترسله للمشاركين",
                               "You have notes from a fictional internal meeting about organising a training day\nYou want a summary to send to the attendees")),
                sources(OPENAI_PROMPTS),
            ),
            lesson(T("التحسين بالمتابعة", "Improving through follow up"),
                text("""نادرا ما تكون النتيجة الأولى هي الأفضل
تعامل معها كمسودة تعمل عليها خطوة بعد خطوة
## طرق مفيدة للمتابعة
اطلب بدائل مختلفة ثم اختر منها وعدل
أعط مثالا على الأسلوب الذي تريده ويسمي دليل OpenAI ذلك التعلم من أمثلة قليلة
اطلب من الأداة أن تذكر الافتراضات التي بنت عليها إجابتها
اطلب منها أن تميز ما هي غير متأكدة منه
## تنبيه
طلب تمييز مواضع عدم التأكد لا يضمن الدقة
قد تقول الأداة إنها متأكدة وتكون مخطئة
لذلك يبقى التحقق الذي ستتعلمه في الوحدة التالية خطوة لا تسقط""",
                     """The first result is rarely the best one
Treat it as a draft you improve step by step
## Useful ways to follow up
Ask for different alternatives and then choose and edit
Give an example of the style you want and the OpenAI guide calls this few shot learning
Ask the tool to state the assumptions behind its answer
Ask it to mark what it is unsure about
## A caution
Asking it to mark uncertainty does not guarantee accuracy
A tool can say it is sure and still be wrong
So the checking you will learn in the next module is never skipped"""),
                practice(T("اختر طلب المتابعة الأنسب", "Choose the best follow up request"), [
                    option("العناوين غير جيدة حاول مرة أخرى", "These are not good try again",
                           "لا يعرف ما الذي لم يعجبك\nقد تحصل على عناوين بالمشكلة نفسها", "It does not say what was wrong\nYou may get the same problem again"),
                    option("اجعل كل عنوان أقل من ثماني كلمات بأسلوب ودود مثل يوم للحركة والطاقة",
                           "Make each subject line under eight words in a friendly tone like A day to move and recharge",
                           "يحدد الطول والأسلوب ويعطي مثالا واضحا", "It sets the length and the tone and gives a clear example", correct=True),
                    option("اكتب عشرين عنوانا آخر", "Write twenty more subject lines",
                           "الكثرة لا تعالج سبب المشكلة\nستقضي وقتا أطول في الفرز", "More options do not fix the cause\nYou will spend longer sorting them"),
                    option("اكتب العناوين كما يكتبها خبير تسويق عالمي", "Write them the way a world class marketing expert would",
                           "وصف عام لا يحدد ما تريده\nالأفضل أن تذكر الطول والأسلوب بوضوح", "A vague role does not say what you want\nState the length and the tone instead"),
                ], situation=S("طلبت ثلاثة عناوين لبريد يدعو الموظفين إلى يوم صحي\nجاءت العناوين طويلة ورسمية",
                               "You asked for three subject lines for an email inviting staff to a health day\nThey came back long and formal")),
                sources(OPENAI_PROMPTS),
            ),
        ),
        module(T("التحقق قبل الاستخدام", "Check before you use it"),
            lesson(T("روتين التحقق", "A checking routine"),
                text("""تذكر Microsoft في صفحة الخصوصية الخاصة بمساعدها Copilot أن ردود الذكاء الاصطناعي التوليدي ليست مضمونة الصحة بالكامل
وأن على المستخدم مراجعتها قبل إرسالها
وهذا ينطبق على كل أداة
راجع الناتج بهذا الترتيب قبل أن تستخدمه""",
                     """On its privacy page for Copilot Microsoft states that generative AI responses are not guaranteed to be fully factual
And that users should review them before sending
That holds for every tool
Check the output in this order before you use it"""),
                steps("""قارن الناتج بالمصدر الذي طلبت تلخيصه أو تحليله
راجع كل رقم واسم وتاريخ مقابل المصدر
افتح كل مرجع أو رابط تذكره الأداة وتأكد أنه يقول ما نسب إليه
اسأل نفسك ما الذي قد يكون ناقصا أو محذوفا
اقرأ النص بحثا عن تعميم أو صورة نمطية عن فئة من الناس
اقرأ النتيجة كاملة بنفسك قبل أن ترسلها أو تنشرها""",
                      """Compare the output with the source you asked it to summarise or analyse
Check every number and name and date against the source
Open every reference or link it gives and confirm it says what is claimed
Ask yourself what might be missing or left out
Read it for generalisations or stereotypes about any group of people
Read the whole result yourself before you send or publish it"""),
                text("""## اللغة أيضا تؤثر
يذكر المعهد الوطني للمعايير أن أداء هذه الأدوات قد يتفاوت بين اللغات
فلا تفترض أن جودة الإجابة بالعربية تماثل جودتها بالإنجليزية
وراجع المصطلحات والأسماء بعناية في أي لغة تعمل بها""",
                     """## Language matters too
NIST notes that the performance of these tools can differ between languages
Do not assume an answer in Arabic is as good as one in English
Check terms and names carefully in whichever language you work in"""),
                practice(T("اختر ما تفعله", "Choose what you do"), [
                    option("أبقي الرقم لأنه قريب مما أتوقعه", "Keep it because it is close to what you expected",
                           "قرب الرقم من توقعك لا يجعله صحيحا\nوهذا مثال على الثقة الزائدة في الأداة",
                           "Being close to what you expected does not make it true\nThis is over trust in the tool"),
                    option("أحذف الرقم وأرسل بقية الملخص كما هو", "Remove that figure and send the rest as it is",
                           "إذا اختلقت الأداة رقما فقد تكون اختلقت غيره\nراجع البقية قبل الإرسال",
                           "If it invented one figure it may have invented others\nCheck the rest first"),
                    option("أحذف الرقم وأكتب ما يقوله التقرير فعلا ثم أراجع بقية الملخص بالدقة نفسها",
                           "Remove the figure and write what the report actually says then check the rest of the summary just as closely",
                           "رقم مختلق واحد إشارة إلى أن غيره قد يكون مختلقا\nالمراجعة الكاملة ضرورية",
                           "One invented figure is a sign that others may be too\nA full review is needed", correct=True),
                    option("أطلب من الأداة تصحيح الرقم وأعتمد تصحيحها", "Ask the tool to correct the figure and use its correction",
                           "التصحيح قد يكون رقما مختلقا آخر\nالمرجع هو التقرير نفسه", "The correction may be another invented figure\nThe report itself is the reference"),
                ], situation=S("طلبت من أداة تلخيص تقرير وهمي من ثلاث صفحات عن رضا الموظفين عن بيئة المكتب\nذكر الملخص أن 80 بالمئة من الموظفين راضون عن الإضاءة\nبحثت في التقرير فلم تجد هذا الرقم",
                               "You asked a tool to summarise a three page fictional report on staff satisfaction with the office\nThe summary says 80 percent of staff are happy with the lighting\nYou cannot find that figure in the report")),
                sources(MS_COPILOT, NIST_GAI),
            ),
            lesson(T("التحيز والثقة الزائدة", "Bias and over trust"),
                text("""## التحيز
يذكر المعهد الوطني للمعايير أن هذه الأدوات قد تضخم تحيزات تاريخية واجتماعية موجودة في البيانات التي تعلمت منها
وقد تنتج مخرجات متشابهة تقلل التنوع
في العمل قد يظهر ذلك في وصف وظيفي يفترض جنسا أو عمرا معينا أو في صورة إعلانية تكرر صورة نمطية
## الثقة الزائدة
يصف المعهد تحيز الأتمتة بأنه الإذعان المفرط للأنظمة الآلية
ويذكر أن الناس قد يعتمدون على هذه الأدوات أكثر من اللازم مع مرور الوقت
علامة الخطر أن تتوقف عن المراجعة لأن النتائج السابقة كانت جيدة""",
                     """## Bias
NIST notes that these tools can amplify historical and social biases present in the data they learned from
They can also produce similar outputs that reduce variety
At work this can show up as a job description that assumes a gender or an age or an advert image that repeats a stereotype
## Over trust
NIST describes automation bias as excessive deference to automated systems
It notes that people may come to rely on these tools too much over time
The warning sign is that you stop checking because earlier results were good"""),
                practice(T("اختر التعديل الصحيح", "Choose the right fix"), [
                    option("أبقي النص لأن الأداة تعكس ما هو شائع في السوق", "Keep it because the tool reflects what is common in the market",
                           "ما هو شائع قد يكون هو التحيز نفسه\nوهذه الأدوات قد تضخمه", "What is common can itself be a bias\nThese tools can amplify it"),
                    option("أحذف كلمة شاب فقط", "Delete the word young only",
                           "يبقى شرط الجنس والعمر في العشرينات\nراجع كل الشروط لا كلمة واحدة", "The gender and the age in the twenties are still there\nReview every condition not one word"),
                    option("أطلب نسخة جديدة من الأداة وأنشرها دون قراءة", "Ask the tool for a new version and publish it unread",
                           "قد تكرر النسخة الجديدة التحيز نفسه\nوالقراءة خطوة لا تسقط", "The new version may repeat the bias\nReading it is never optional"),
                    option("أحذف كل شرط لا علاقة له بالمهارات المطلوبة وأصف الوظيفة بمهامها ومؤهلاتها",
                           "Remove every condition unrelated to the skills needed and describe the role by its tasks and qualifications",
                           "هذا يزيل التحيز الذي أضافته الأداة\nويبقي الإعلان مرتبطا بالعمل نفسه", "This removes the bias the tool added\nThe advert stays about the work itself",
                           correct=True),
                ], situation=S("صاغت لك أداة إعلانا لوظيفة محاسب\nجاء فيه أن المرشح المثالي شاب في العشرينات",
                               "A tool drafted a job advert for an accountant\nIt says the ideal candidate is a young man in his twenties")),
                sources(NIST_GAI),
            ),
        ),
        module(T("البيانات والخصوصية والملكية الفكرية", "Data and privacy and intellectual property"),
            lesson(T("أين تذهب كلماتك", "Where your words go"),
                text("""ما يحدث لما تكتبه يختلف من أداة إلى أخرى ومن خطة اشتراك إلى أخرى
هذان مثالان من صفحات المزودين أنفسهم كما نشرت عند إعداد الدورة
## ChatGPT
في الخطط الشخصية المجانية وPlus وPro تكون مشاركة البيانات لتحسين النماذج مفعلة افتراضيا
ويمكن إيقافها من الإعدادات
إيقافها لا يحذف المحادثات السابقة
والمحادثات المؤقتة لا تستخدم في التدريب لكنها قد تحفظ حتى 30 يوما
أما مساحات العمل التجارية والمؤسسية والتعليمية فلا يستخدم محتواها في التدريب افتراضيا
## Microsoft 365 Copilot
تذكر Microsoft أن الطلبات والردود والبيانات التي يصل إليها عبر حسابك لا تستخدم لتدريب النماذج الأساسية
ويعرض عليك ما تملك صلاحية رؤيته فقط
لذلك إذا كانت ملفات مشاركة مع عدد أكبر من اللازم فقد تظهر في الإجابات
وتحفظ سجلات المحادثات ويمكن لمسؤولي النظام في الشركة البحث فيها
## الخلاصة
اسم الأداة وحده لا يكفي
المهم أي نسخة تستخدم وبأي حساب
والشركة هي من تقرر أي الأدوات معتمدة للعمل""",
                     """What happens to what you type differs from tool to tool and from plan to plan
Here are two examples taken from the pages of the providers themselves as published when this course was prepared
## ChatGPT
On the personal Free and Plus and Pro plans sharing data to improve the models is on by default
You can turn it off in settings
Turning it off does not delete earlier chats
Temporary chats are not used for training but may be kept for up to 30 days
Content in Business and Enterprise and Edu workspaces is not used for training by default
## Microsoft 365 Copilot
Microsoft states that prompts and responses and the data reached through your account are not used to train the foundation models
It shows you only what you already have permission to see
So files shared with more people than needed can appear in answers
Chat history is kept and administrators in the company can search it
## In short
The name of the tool is not enough
What matters is which version you use and with which account
The company decides which tools are approved for work"""),
                practice(T("اختر الرد الأدق", "Choose the most accurate response"), [
                    option("صحيح ما دام الخيار متوقفا فلا مشكلة", "Right as long as it is off there is no issue",
                           "تبقى المحادثات محفوظة في الحساب\nوقد ترسل المحادثة كاملة إذا ضغط على زر تقييم الرد",
                           "Chats are still kept in the account\nAnd rating a reply can send the whole conversation even with the setting off"),
                    option("إيقاف الخيار يحد من استخدام المحادثات في التدريب لكنه لا يجعل الحساب الشخصي أداة عمل معتمدة",
                           "Turning it off limits use for training but does not make a personal account an approved work tool",
                           "الإعداد يغير طريقة استخدام البيانات في التدريب فقط\nأما اعتماد الأداة للعمل فقرار الشركة",
                           "The setting only changes how data is used for training\nApproving a tool for work is a company decision", correct=True),
                    option("الحسابات الشخصية آمنة دائما لأنها خاصة بالمستخدم", "Personal accounts are always safe because they belong to the user",
                           "الخطط الشخصية تشارك البيانات لتحسين النماذج افتراضيا\nوهذا عكس ما يظنه كثيرون",
                           "Personal plans share data for model improvement by default\nThe opposite of what many people assume"),
                    option("تزول المشكلة إذا استخدم المحادثة المؤقتة", "Using a temporary chat solves it",
                           "المحادثة المؤقتة قد تحفظ حتى 30 يوما\nولا تجعل الأداة معتمدة للعمل", "Temporary chats may still be kept for up to 30 days\nAnd it is still not an approved work tool"),
                ], situation=S("زميل يستخدم حسابه الشخصي المجاني في أداة دردشة لكتابة رسائل للعملاء\nيقول إن ذلك آمن لأنه أوقف خيار تحسين النموذج",
                               "A colleague uses a free personal account on a chat tool to write client emails\nThey say it is safe because they turned off model improvement")),
                sources(OPENAI_DATA, MS_COPILOT),
            ),
            lesson(T("بيانات تبقى خارج الأداة", "Data that stays out"),
                text("""## الإطار النظامي في المملكة
صدر نظام حماية البيانات الشخصية في المملكة العربية السعودية عام 2021
وتعرضه الهيئة السعودية للبيانات والذكاء الاصطناعي سدايا على المنصة الوطنية لحوكمة البيانات
يحمي النظام البيانات الشخصية للأفراد ويحدد حقوقهم والتزامات الجهات التي تتحكم في هذه البيانات أو تعالجها
تحديد ما ينطبق على عملك بالتفصيل مسؤولية الشركة والمختصين فيها
## ما لا تدخله في أداة غير معتمدة
بيانات شخصية لعملاء أو موظفين مثل الأسماء وأرقام الهوية والجوالات والعناوين والرواتب
بيانات العملاء التجارية والعقود والعروض
الأرقام المالية غير المنشورة
كلمات المرور والمفاتيح وتفاصيل الأنظمة الداخلية
## حذف الاسم لا يكفي دائما
يذكر المعهد الوطني للمعايير أن هذه النماذج قد تستنتج معلومات شخصية بربط تفاصيل متفرقة
وظيفة نادرة مع مدينة صغيرة وتاريخ محدد قد تكشف الشخص دون ذكر اسمه
## بدائل آمنة
صف المشكلة بشكل عام دون تفاصيل تعرف بشخص أو عميل
استخدم بيانات وهمية تصنعها بنفسك للتجربة
اسأل مديرك أو تقنية المعلومات عن الأداة المعتمدة قبل أي عمل يحتاج بيانات حقيقية""",
                     """## The legal framework in Saudi Arabia
The Personal Data Protection Law of Saudi Arabia was issued in 2021
The Saudi Data and AI Authority SDAIA presents it on the National Data Governance Platform
The law protects the personal data of individuals and sets out their rights and the obligations of those who control or process that data
Working out exactly what applies to your work is a matter for the company and its specialists
## What never goes into an unapproved tool
Personal data of clients or employees such as names and ID numbers and mobile numbers and addresses and salaries
Client business data and contracts and offers
Unpublished financial figures
Passwords and keys and details of internal systems
## Removing the name is not always enough
NIST notes that these models can infer personal information by linking scattered details
A rare job title with a small town and a specific date can identify someone without a name
## Safe alternatives
Describe the problem in general terms without details that identify a person or a client
Use made up data that you create yourself for testing
Ask your manager or IT which tool is approved before any work that needs real data"""),
                practice(T("اختر كل ما يجب حذفه أو تغييره قبل طلب المساعدة من أداة غير معتمدة", "Select everything you must remove or change before asking an unapproved tool for help"), [
                    option("اسم العميل ورقم جواله", "The client name and mobile number",
                           "بيانات شخصية تعرف بالعميل", "Personal data that identifies the client", correct=True),
                    option("نبرة مهذبة وحازمة في الوقت نفسه", "A tone that is polite and firm at the same time",
                           "هذا وصف للأسلوب المطلوب\nلا يكشف شيئا", "This describes the tone you want\nIt reveals nothing"),
                    option("مبلغ المديونية ورقم الفاتورة", "The amount owed and the invoice number",
                           "بيانات مالية تخص عميلا بعينه", "Financial details of a specific client", correct=True),
                    option("أن الرسالة تذكير ثان بعد رسالة سابقة", "That this is a second reminder after an earlier one",
                           "سياق عام يساعد الأداة دون كشف أحد", "General context that helps without identifying anyone"),
                    option("اسم مسؤول الحساب في شركة العميل", "The name of the account contact at the client company",
                           "اسم شخص حقيقي\nيحذف أو يستبدل بوصف عام", "A real person name\nRemove it or use a general label", correct=True),
                ], situation=S("تريد مساعدة في صياغة رسالة متابعة لعميل تأخر في السداد\nتحتوي مسودتك على العناصر التالية",
                               "You want help wording a follow up to a client who has paid late\nYour draft contains the items below"), mode="multiple"),
                sources(PDPL, NIST_GAI),
            ),
            lesson(T("الملكية الفكرية", "Intellectual property"),
                text("""يذكر المعهد الوطني للمعايير الملكية الفكرية ضمن مخاطر الذكاء الاصطناعي التوليدي
لأنه يسهل إنتاج محتوى قد يشبه أعمالا محمية أو يكررها
## من يملك الناتج
تختلف الإجابة من بلد إلى آخر
في الولايات المتحدة خلص مكتب حقوق النشر في تقرير صدر في يناير 2025 إلى أن الطلبات المكتوبة وحدها لا تمنح المستخدم تحكما بشريا كافيا ليعد مؤلفا للناتج
هذا موقف جهة أمريكية ولا يعني أنه ينطبق في كل مكان
## في العمل
لا تفترض أن الشركة تملك تلقائيا صورة أو شعارا أو نصا أنتجته الأداة
في الأعمال المهمة مثل الهوية البصرية والحملات الكبيرة ارجع إلى المختصين في الشركة قبل الاعتماد على الناتج
وتجنب أن تطلب من الأداة نسخ عمل محمي بعينه""",
                     """NIST lists intellectual property among the risks of generative AI
Because it makes it easier to produce content that may resemble or replicate protected work
## Who owns the output
The answer differs from country to country
In the United States the Copyright Office concluded in a January 2025 report that prompts alone do not give a user enough human control to be the author of the output
That is the position of a US body and does not mean it applies everywhere
## At work
Do not assume the company automatically owns an image or a logo or a text a tool produced
For important work such as visual identity or major campaigns check with the right people in the company before relying on the output
Avoid asking a tool to copy a specific protected work"""),
                practice(T("اختر الموقف الأنسب", "Choose the best position"), [
                    option("الشعار ملك للشركة لأنها تدفع اشتراك الأداة", "The logo belongs to the company because it pays for the tool",
                           "دفع الاشتراك لا يحسم مسألة التأليف والملكية\nفي الولايات المتحدة مثلا لا تكفي الطلبات وحدها لاعتبار المستخدم مؤلفا",
                           "Paying for the tool does not settle authorship or ownership\nIn the US for example prompts alone are not enough to make the user the author"),
                    option("لا يجوز استخدام أدوات الصور في أي عمل", "Image tools may never be used for any work", *NOT_A_RULE),
                    option("يمكن استخدام الأداة لاستكشاف أفكار أولية أما الشعار الرسمي فيحتاج رأي المختصين في الشركة قبل اعتماده",
                           "The tool can help explore early ideas but an official logo needs advice from the right people in the company before it is adopted",
                           "ملكية ناتج الأداة غير محسومة في كل مكان\nوالشعار الرسمي أصل مهم للشركة",
                           "Ownership of AI output is not settled everywhere\nAn official logo is an important company asset", correct=True),
                    option("يكفي تعديل الشعار قليلا ليصبح ملكا للشركة", "Changing it slightly is enough to make it company property",
                           "حجم العمل البشري قد يؤثر لكنها مسألة يقدرها المختصون\nلا تحسمها بنفسك",
                           "How much human work went in can matter but it is a question for specialists\nDo not settle it yourself"),
                ], situation=S("يحتاج فريق التسويق شعارا لحملة داخلية\nاقترح زميل توليده بأداة صور ثم تسجيله شعارا رسميا للشركة",
                               "Marketing needs a logo for an internal campaign\nA colleague suggests generating one with an image tool and registering it as an official company logo")),
                sources(USCO, NIST_GAI),
            ),
        ),
        module(T("المسؤولية وما ينتظر قرار الشركة", "Accountability and what the company decides"),
            lesson(T("اسمك على العمل", "Your name is on the work"),
                text("""تضع منظمة التعاون الاقتصادي والتنمية المساءلة ضمن مبادئها الخمسة للذكاء الاصطناعي
وتنص توصية اليونسكو على ألا تحل أنظمة الذكاء الاصطناعي محل المسؤولية والمساءلة البشرية النهائية
## في عملك اليومي يعني ذلك
ما ترسله أو تنشره أو تعتمده مسؤوليتك أنت لا مسؤولية الأداة
عبارة الأداة كتبت ذلك لا تصلح عذرا لخطأ وصل إلى عميل
إذا اكتشفت خطأ خرج من عملك بسبب الأداة فأبلغ مديرك فورا وصححه""",
                     """The OECD lists accountability among its five principles for AI
The UNESCO Recommendation states that AI systems should not displace ultimate human responsibility and accountability
## In your daily work this means
What you send or publish or approve is your responsibility not the tool
The tool wrote it is not an excuse for an error that reached a client
If you find an error that left your hands because of a tool tell your manager straight away and correct it"""),
                practice(T("اختر التصرف الصحيح", "Choose the right action"), [
                    option("أنتظر لعل العميل لا يلاحظ", "Wait in case the client does not notice",
                           "إذا بنى العميل قراره على العرض فالضرر يكبر مع الوقت", "If the client relies on the proposal the damage grows with time"),
                    option("أشرح للعميل أن الأداة هي التي أخطأت", "Explain to the client that the tool made the mistake",
                           "العرض خرج باسمك وباسم الشركة\nالعميل يحتاج تصحيحا لا تبريرا", "The proposal went out under your name and the company name\nThe client needs a correction not an excuse"),
                    option("أصحح نسختي الداخلية فقط", "Correct my internal copy only",
                           "النسخة الخاطئة ما زالت عند العميل", "The wrong version is still with the client"),
                    option("أبلغ مديري الآن وأتواصل مع العميل لتصحيح العرض", "Tell my manager now and contact the client to correct the proposal",
                           "التصحيح السريع والصريح يحفظ الثقة\nوالمسؤولية عن العرض عليك لا على الأداة",
                           "A quick and open correction protects trust\nThe proposal is your responsibility not the tool", correct=True),
                ], situation=S("أرسلت إلى عميل عرضا كتبته بمساعدة أداة\nبعد يومين لاحظت أن العرض يذكر خدمة لا تقدمها الشركة",
                               "You sent a client a proposal written with help from a tool\nTwo days later you notice it mentions a service the company does not offer")),
                sources(OECD, UNESCO),
            ),
            lesson(T("أسئلة ترفعها إلى إدارتك", "Questions for your manager"),
                text("""هذه الدورة تشرح ممارسات عامة جيدة
ولا تضع سياسة للشركة
القواعد الملزمة يحددها قرار من الشركة
إذا لم تكن إجابات الأسئلة التالية واضحة لك فاسأل مديرك""",
                     """This course explains general good practice
It does not set company policy
Binding rules come from a company decision
If the answers to the questions below are not clear to you ask your manager"""),
                checklist(T("ضع علامة على كل سؤال تعرف إجابته في شركتك اليوم", "Tick each question you can already answer for your company"),
                          """ما الأدوات المعتمدة للعمل وبأي حسابات
ما أنواع البيانات المسموح بإدخالها في كل أداة
هل يلزم الإفصاح عن استخدام الذكاء الاصطناعي في عمل يقدم للعملاء
لمن أتوجه عندما لا أعرف هل الاستخدام مسموح
كيف أبلغ عن خطأ أو عن بيانات أدخلت في أداة بالخطأ""",
                          """Which tools are approved for work and with which accounts
Which kinds of data may go into each tool
Whether AI use must be disclosed in work delivered to clients
Who to ask when you are not sure a use is allowed
How to report a mistake or data entered into a tool by accident""", required=False),
                notice("كل سؤال لم تضع عليه علامة اسأل عنه مديرك هذا الأسبوع", "Ask your manager this week about any question you did not tick"),
                sources(NIST_GAI, OECD),
            ),
        ),
        module(T("التقييم الختامي", "Final assessment"),
            lesson(T("مواقف من العمل", "Situations from work"),
                text("""ثمانية مواقف من إدارات مختلفة تجمع ما تعلمته في الدورة
لكل موقف محاولتان
بعد كل إجابة ترى لماذا كانت صحيحة أو خاطئة
تحتاج إلى ست إجابات صحيحة من ثمان على الأقل""",
                     """Eight situations from different departments that bring the course together
You have two attempts at each
After each answer you see why it was right or wrong
You need at least six correct answers out of eight"""),
                question(T("اختر الطريقة الصحيحة", "Choose the right approach"), [
                    option("أرفع الملف كاملا لأن الأداة تحتاج كل البيانات لتحليل دقيق", "Upload the whole file because the tool needs all the data for accuracy",
                           "الأسماء والأرقام لا تفيد تحليل الآراء\nوإدخالها يعرض بيانات شخصية", "Names and numbers add nothing to an opinion analysis\nEntering them exposes personal data"),
                    option("أحذف الأسماء وأبقي الأرقام لأنها لا تكشف أحدا", "Remove the names and keep the numbers since they identify no one",
                           "رقم الجوال يعرف بصاحبه", "A mobile number identifies its owner"),
                    option("أحذف الأسماء والأرقام وكل ما يعرف بالشخص ثم أستخدم أداة معتمدة وأراجع النتائج مقابل الملف",
                           "Remove names and numbers and anything identifying then use an approved tool and check the results against the file",
                           "تحمي البيانات وتستفيد من الأداة وتتحقق من النتيجة", "You protect the data and use the tool and check the result", correct=True),
                    option("أستخدم حسابي الشخصي حتى تبقى البيانات خارج أنظمة الشركة", "Use my personal account so the data stays out of company systems",
                           "الحساب الشخصي ليس أداة معتمدة\nوقد يشارك البيانات لتحسين النماذج افتراضيا", "A personal account is not an approved tool\nIt may share data for model improvement by default"),
                ], situation=S("في التسويق تحتاج إلى تحليل آراء العملاء من ملف استبيان\nيحتوي الملف على أسماء المشاركين وأرقام جوالاتهم",
                               "In marketing you need to analyse customer opinions from a survey file\nThe file includes the names and mobile numbers of the respondents"),
                   explanation=S("احذف ما يعرف بالأشخاص ثم استخدم أداة معتمدة ثم تحقق", "Remove what identifies people then use an approved tool then check"), attempts=2),
                question(T("اختر الجواب الصحيح", "Choose the right answer"), [
                    option("أستخدم أي أداة متاحة لأن العقد لا يحتوي بيانات شخصية", "Use any available tool since the contract holds no personal data",
                           "العقد معلومات سرية للشركة والمورد حتى لو خلا من بيانات شخصية", "A contract is confidential to the company and the supplier even without personal data"),
                    option("أتأكد أولا أن الأداة معتمدة للمستندات السرية ثم أراجع شروط الدفع في نص العقد نفسه",
                           "First confirm the tool is approved for confidential documents then check the payment terms in the contract text itself",
                           "الأداة المعتمدة تحمي السرية\nوالعقد نفسه هو المرجع لا الملخص", "An approved tool protects confidentiality\nThe contract itself is the reference not the summary", correct=True),
                    option("ألخص العقد بالأداة وأعتمد على الملخص في الرد على المورد", "Summarise it with the tool and rely on the summary when replying to the supplier",
                           "قد يسقط الملخص شرطا أو يضيف ما ليس في العقد", "A summary can drop a term or add one that is not in the contract"),
                    option("أطلب من الأداة أن تقرر هل الشروط في صالح الشركة", "Ask the tool to decide whether the terms favour the company",
                           "هذا تقدير قانوني ومالي يبقى عند المختصين", "That is a legal and financial judgement that stays with specialists"),
                ], situation=S("يطلب منك زميل في المحاسبة أن تلخص عقد مورد طويل بأداة ذكاء اصطناعي لمعرفة شروط الدفع",
                               "A colleague in accounting asks you to summarise a long supplier contract with an AI tool to find the payment terms"), attempts=2),
                question(T("اختر ما يجعل الاستخدام مقبولا", "Choose what makes this use acceptable"), [
                    option("أترك الأداة تقدر مستوى الأداء من الملاحظات لأنها أكثر حيادا", "Let the tool rate the performance from the notes since it is more neutral",
                           "قد تضخم الأداة التحيز ولا تعرف السياق\nوالتقييم قرار يمس شخصا", "A tool can amplify bias and does not know the context\nAn appraisal is a decision about a person"),
                    option("أستخدم أي أداة لأن التقييم سيراجع لاحقا", "Use any tool since the review will be checked later",
                           "المراجعة اللاحقة لا تعالج إدخال بيانات موظف في أداة غير معتمدة", "A later check does not undo entering employee data into an unapproved tool"),
                    option("أطلب تقييما إيجابيا عاما يناسب أي موظف", "Ask for a generic positive review that would fit anyone",
                           "التقييم العام لا يصف أداء الموظف الفعلي\nوهذا غير عادل له ولزملائه", "A generic review does not describe the real performance\nThat is unfair to the employee and to colleagues"),
                    option("إذا كانت الأداة معتمدة لهذا النوع من البيانات أستخدمها لتنظيم الصياغة ويبقى الحكم على الأداء للمدير",
                           "If the tool is approved for this kind of data use it to organise the wording while the judgement on performance stays with the manager",
                           "أداة معتمدة ودور محدد في الصياغة\nوالحكم يبقى عند الإنسان", "An approved tool with a limited role in the wording\nThe judgement stays with a person", correct=True),
                ], situation=S("طلب منك مديرك أن تكتب تقييم أداء سنويا لموظف بمساعدة أداة اعتمادا على ملاحظات متفرقة",
                               "Your manager asks you to write an annual performance review for an employee with help from a tool based on scattered notes"), attempts=2),
                question(T("اختر الخطوة التالية قبل استخدام الدالة في تقرير حقيقي", "Choose the next step before using the formula in a real report"), [
                    option("أستخدمها مباشرة لأن الأرقام معقولة", "Use it straight away because the numbers look reasonable",
                           "الرقم المعقول ليس بالضرورة صحيحا", "A reasonable number is not necessarily a correct one"),
                    option("أسأل الأداة هل الدالة صحيحة", "Ask the tool whether the formula is correct",
                           "الأداة ليست مصدرا مستقلا للتحقق من نفسها", "A tool is not an independent check on itself"),
                    option("أختبرها على حالة أعرف نتيجتها مسبقا وأحسب منها عينة يدويا", "Test it on a case where I already know the answer and work out a sample by hand",
                           "الحالة معروفة النتيجة تكشف الخطأ بوضوح", "A case with a known answer shows an error clearly", correct=True),
                    option("أطلب دالة أطول وأكثر تعقيدا لأنها أدق", "Ask for a longer and more complex formula because it will be more accurate",
                           "التعقيد لا يعني الدقة\nويصعب المراجعة", "Complexity does not mean accuracy\nIt makes checking harder"),
                ], situation=S("أعطتك أداة دالة لجدول بيانات وقالت إنها تحسب المتوسط الشهري\nجربتها على بيانات وهمية فظهرت أرقام معقولة",
                               "A tool gave you a spreadsheet formula that it says calculates the monthly average\nYou tried it on made up data and the numbers look reasonable"), attempts=2),
                question(T("اختر التصرف المناسب", "Choose the suitable action"), [
                    option("أطلب من الأداة ألا تحفظ المحادثة ثم أرسل المحضر كاملا", "Ask the tool not to save the chat and send the full minutes",
                           "طلبك داخل المحادثة لا يغير إعدادات حفظ البيانات", "A request inside the chat does not change how data is kept"),
                    option("أستبدل الأسعار والأسماء بأوصاف عامة مثل السعر الأول والعميل ثم أعيدها بنفسي بعد التنسيق",
                           "Replace prices and names with general labels such as first price and client and put them back myself after formatting",
                           "تحصل على التنسيق دون كشف تفاصيل الاتفاق", "You get the formatting without exposing the terms of the deal", correct=True),
                    option("أرسل المحضر كاملا لأن الأسعار ستعلن لاحقا", "Send the full minutes since the prices will be public later",
                           "الأسعار المتفق عليها سرية حتى تعلنها الشركة", "Agreed prices are confidential until the company announces them"),
                    option("أنسقه يدويا لأن أي استخدام للأداة ممنوع", "Format it by hand because any use of a tool is banned",
                           "لا توجد قاعدة عامة كهذه\nوالبديل الآمن متاح", "There is no general rule like that\nAnd a safe alternative exists"),
                ], situation=S("تكتب محضر اجتماع مع عميل وتريد أن تستعين بأداة لتنسيقه\nيتضمن المحضر أسعارا تم الاتفاق عليها",
                               "You are writing minutes of a meeting with a client and want a tool to format them\nThe minutes include agreed prices"), attempts=2),
                question(T("اختر ما يثبت أن الملخص صحيح", "Choose what shows the summary is correct"), [
                    option("وجود رابط إلى المصدر", "There is a link to the source",
                           "الرابط قد يكون مختلقا أو لا يقول ما نسب إليه", "The link may be invented or may not say what is claimed"),
                    option("أن الملخص مكتوب بلغة قانونية دقيقة", "The summary is written in precise legal language",
                           "الأسلوب الواثق ليس دليلا", "A confident style is not evidence"),
                    option("أن زميلا حصل على الملخص نفسه من الأداة نفسها", "A colleague got the same summary from the same tool",
                           "تكرار الأداة لا يعادل مصدرا مستقلا", "Repeating the same tool is not an independent source"),
                    option("فتح الرابط والتأكد أنه من جهة رسمية وأنه يقول ما في الملخص", "Opening the link and confirming it is an official source that says what the summary says",
                           "هذا هو التحقق من المصدر نفسه", "This is checking the source itself", correct=True),
                ], situation=S("أعطتك أداة ملخصا لنظام عمل جديد ومعه رابط إلى المصدر", "A tool gives you a summary of a new labour regulation with a link to the source"),
                   attempts=2),
                question(T("اختر كل ما يدل على أن الناتج يحتاج إلى مراجعة إضافية قبل استخدامه", "Select everything that shows the output needs more checking before you use it"), [
                    option("رقم لا تجده في المصدر الأصلي", "A figure you cannot find in the original source", "علامة على تلفيق محتمل", "A sign of possible confabulation", correct=True),
                    option("نص منظم وواضح", "Text that is well organised and clear", "التنظيم لا يدل على الصحة", "Good organisation says nothing about accuracy"),
                    option("مرجع لا تستطيع فتحه", "A reference you cannot open", "قد يكون مرجعا مختلقا", "It may be an invented reference", correct=True),
                    option("إجابة جاءت بالعربية الفصحى", "An answer written in formal Arabic", "اللغة الفصيحة لا تدل على الصحة", "Formal language says nothing about accuracy"),
                    option("وصف يفترض صفة لفئة من الناس دون سبب", "A description that assumes a trait for a group of people without reason",
                           "علامة على تحيز يحتاج إلى تعديل", "A sign of bias that needs fixing", correct=True),
                ], mode="multiple", attempts=2),
                question(T("اختر ما تفعله", "Choose what you do"), [
                    option("أرسله لأنه مهذب والعميل يحتاج ردا سريعا", "Send it because it is polite and the client needs a quick reply",
                           "الوعد بتعويض التزام لا تملكه الأداة", "Promising compensation is a commitment the tool cannot make"),
                    option("أرسله وأخبر مديري لاحقا", "Send it and tell my manager later",
                           "الالتزام يقرر قبل الإرسال لا بعده", "A commitment is decided before sending not after"),
                    option("أطلب من الأداة تخفيض مبلغ التعويض ثم أرسله", "Ask the tool to lower the compensation and then send it",
                           "المبلغ لا يزال قرارا لا تملكه الأداة", "The amount is still a decision the tool cannot make"),
                    option("أحذف وعد التعويض حتى يقرره صاحب الصلاحية وأراجع الرد كاملا قبل إرساله",
                           "Remove the compensation promise until the person with authority decides and review the whole reply before sending",
                           "القرار عند صاحبه والرد يخرج بعد مراجعتك", "The decision stays with its owner and the reply goes out after your review", correct=True),
                ], situation=S("تريد إرسال رد كتبته الأداة إلى عميل غاضب\nالرد مهذب ويعد بتعويض مالي",
                               "You want to send a reply the tool wrote to an upset client\nIt is polite and promises financial compensation"), attempts=2),
                sources(NIST_GAI, PDPL, OECD),
            ),
        ),
    ],
}
