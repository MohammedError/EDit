# Professional use and care of work devices. Read with build.py. Brand neutral: nothing here depends on one maker.
# Every visible line is written without punctuation on purpose. Sources were read on 23 December 2026 (docs/academy/24).

HSE_DSE = ("Working safely with display screen equipment", "هيئة الصحة والسلامة البريطانية HSE", "UK Health and Safety Executive HSE",
           "https://www.hse.gov.uk/msd/dse/", "آخر تحديث 20 مارس 2025 واطلع عليه 23 ديسمبر 2026", "Updated 20 March 2025 and accessed 23 December 2026")
HSE_POSTURE = ("Good posture when using display screen equipment", "هيئة الصحة والسلامة البريطانية HSE", "UK Health and Safety Executive HSE",
               "https://www.hse.gov.uk/msd/dse/good-posture.htm", "آخر تحديث 20 مارس 2025 واطلع عليه 23 ديسمبر 2026", "Updated 20 March 2025 and accessed 23 December 2026")
HSE_BREAKS = ("Work routine and breaks", "هيئة الصحة والسلامة البريطانية HSE", "UK Health and Safety Executive HSE",
              "https://www.hse.gov.uk/msd/dse/work-routine.htm", "آخر تحديث 20 مارس 2025 واطلع عليه 23 ديسمبر 2026", "Updated 20 March 2025 and accessed 23 December 2026")
OSHA = ("Computer Workstations eTool Good Working Positions", "إدارة السلامة والصحة المهنية الأمريكية OSHA", "US Occupational Safety and Health Administration OSHA",
        "https://www.osha.gov/etools/computer-workstations/positions")
LFB = ("Batteries and chargers", "فرق الإطفاء في لندن", "London Fire Brigade",
       "https://www.london-fire.gov.uk/safety/the-home/electrical-items/batteries-and-chargers/")
CISA_PHYSICAL = ("Protect the Physical Security of Your Digital Devices", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA",
                 "US Cybersecurity and Infrastructure Security Agency CISA",
                 "https://www.cisa.gov/resources-tools/training/protect-physical-security-your-digital-devices")
CISA_UPDATES = ("Keep your devices up to date", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
                "https://www.cisa.gov/secure-our-world/update-software")
NCSC_DEVICES = ("Protect your devices", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                "https://www.ncsc.gov.uk/collection/top-tips-for-staying-secure-online/protect-your-devices",
                "نشر 1 ديسمبر 2026 واطلع عليه 23 ديسمبر 2026", "Published 1 December 2026 and accessed 23 December 2026")
NCSC_END_USERS = ("Advice for end users", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                  "https://www.ncsc.gov.uk/guidance/end-user-devices-advice-end-users", "نشر وروجع 24 سبتمبر 2016 واطلع عليه 24 ديسمبر 2026", "Published and reviewed 24 September 2016 and accessed 24 December 2026")
NCSC_TIPS = ("Top tips for staying secure online", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
             "https://www.ncsc.gov.uk/collection/top-tips-for-staying-secure-online",
             "نشر 1 ديسمبر 2026 واطلع عليه 23 ديسمبر 2026", "Published 1 December 2026 and accessed 23 December 2026")

PROGRAM = {
    "title": T("الاستخدام المهني لأجهزة العمل والعناية بها", "Using and Caring for Work Devices"),
    "summary": T("""كيف تجهز مكان عملك أمام الشاشة وتوزع فترات الراحة
وكيف تشحن أجهزتك بأمان وتحميها وتحمي بيانات العمل عليها""",
                 """How to set up your workstation and spread your breaks
How to charge your devices safely and protect them and the work data on them"""),
    "goal": T("""أن تجهز مكان عملك بوضعية مريحة وتأخذ فترات راحة منتظمة
وأن تشحن أجهزتك بأمان وتعرف متى تتوقف عن استخدامها
وأن تحمي الجهاز وبياناته من الفقد والوصول غير المصرح به""",
              """Set up a comfortable workstation and take regular breaks
Charge your devices safely and know when to stop using them
Protect the device and its data from loss and unauthorised access"""),
    "audience": T("كل موظف يستخدم جهاز عمل مثل الحاسوب أو الجهاز اللوحي أو الهاتف", "Every employee who uses a work computer or tablet or phone"),
    "purpose": "", "minutes": None, "pass_mark": 75, "cover": "compass", "certificate": True,
    "modules": [
        module(T("مكان العمل والجلسة", "Your workstation"),
            lesson(T("تجهيز مكان العمل أمام الشاشة", "Setting up your workstation"),
                text("""من يستخدم الشاشة يوميا لساعة متواصلة أو أكثر يحتاج إلى مكان عمل مجهز بعناية
الاستخدام غير السليم للشاشة أو مكان العمل غير المناسب قد يسبب ألما في الرقبة والكتفين والظهر والذراعين والمعصمين واليدين إضافة إلى التعب وإجهاد العينين
وتشمل هذه الإرشادات الحاسوب المكتبي والمحمول والجهاز اللوحي والهاتف""",
                     """If you use a screen every day for an hour or more at a time your workstation needs care
Poor screen use or a badly arranged workstation can cause pain in the neck and shoulders and back and arms and wrists and hands as well as tiredness and eye strain
This applies to desktop computers and laptops and tablets and phones"""),
                steps("""اجعل أعلى الشاشة في مستوى عينيك وعلى بعد طول ذراع تقريبا
أرخ كتفيك واضبط الارتفاع بحيث لا تحتاج إلى رفعهما
ضع لوحة المفاتيح أدنى قليلا من مستوى المرفقين
اجعل المقعد يدعم فخذيك وأسفل ظهرك
اترك مسافة تقارب 2 إلى 3 سنتيمترات بين حافة المقعد وخلف الركبة
ضع الشاشة ولوحة المفاتيح أمامك مباشرة حتى لا تلتف بظهرك
اجعل الفأرة على خط واحد مع مرفقك""",
                      """Have the top of the screen level with your eyes and about an arm length away
Relax your shoulders and set the height so you do not need to raise them
Place the keyboard just below elbow height
Let the seat support your thighs and your lower back
Leave a gap of about 2 to 3 centimetres between the front of the seat and the back of your knee
Keep the screen and keyboard straight in front of you so you do not twist
Keep the mouse in line with your elbow"""),
                notice("""مع الحاسوب المحمول استخدم لوحة مفاتيح وفأرة منفصلتين حتى ترفع الشاشة إلى مستوى عينيك
ولا توجد وضعية واحدة تناسب الجميع فالمهم أن تبقى المفاصل في وضعها الطبيعي""",
                       """With a laptop use a separate keyboard and mouse so the screen can be raised to eye level
There is no single posture that suits everyone and what matters is keeping your joints in a natural position"""),
                practice(T("ما التصرف الذي توصي به الإرشادات", "What does the guidance recommend"), [
                    option("أستخدم لوحة مفاتيح وفأرة منفصلتين وأرفع الشاشة", "Use a separate keyboard and mouse and raise the screen",
                           "هذا ما توصي به الإرشادات مع الحاسوب المحمول", "That is what the guidance recommends for laptops", correct=True),
                    option("أقرب الشاشة من وجهي", "Bring the screen closer to my face",
                           "المسافة الموصى بها طول ذراع تقريبا", "The recommended distance is about an arm length"),
                    option("أبقي الوضع كما هو وأحرك رأسي من وقت لآخر", "Leave it and move my head now and then",
                           "ميل الرأس الدائم إلى الأسفل لا يبقي الرقبة في وضعها الطبيعي", "Looking down all day keeps the neck out of its natural position"),
                ], situation=S("تعمل على حاسوب محمول طوال اليوم والشاشة أدنى من مستوى عينيك بكثير",
                               "You work on a laptop all day and the screen sits well below eye level")),
                sources(HSE_POSTURE, HSE_DSE, OSHA),
            ),
            lesson(T("فترات الراحة وتغيير الوضعية", "Breaks and changing position"),
                text("""البقاء في الوضعية نفسها أو الجلوس دون حركة لفترات طويلة ليس صحيا
ولا يوجد طول محدد لفترة الراحة لكن الفترات القصيرة المتكررة أفضل من الطويلة المتباعدة
فخمس إلى عشر دقائق كل ساعة أفضل من عشرين دقيقة كل ساعتين
والاجتماعات والمكالمات تعد تغييرا في النشاط يريح من العمل أمام الشاشة""",
                     """Staying in one position or sitting still for long periods is not healthy
There is no set length for a break but short frequent breaks are better than long occasional ones
Five to ten minutes every hour is better than twenty minutes every two hours
Meetings and phone calls count as a change of activity away from the screen"""),
                steps("""قم وتحرك في فترات الراحة أو تمدد على الأقل وغير وضعيتك
غير جلستك بتعديلات صغيرة في المقعد أو مسند الظهر
قف وامش بضع دقائق وأنجز بعض المهام وقوفا إن أمكن""",
                      """Get up and move during breaks or at least stretch and change position
Make small adjustments to your chair or backrest through the day
Stand and walk for a few minutes and do some tasks standing if you can"""),
                practice(T("أي توزيع أقرب إلى ما توصي به الإرشادات", "Which pattern is closest to the guidance"), [
                    option("خمس إلى عشر دقائق كل ساعة", "Five to ten minutes every hour",
                           "الفترات القصيرة المتكررة أفضل", "Short frequent breaks are better", correct=True),
                    option("عشرون دقيقة كل ساعتين", "Twenty minutes every two hours",
                           "الإرشادات تفضل الفترات الأقصر الأكثر تكرارا", "The guidance prefers shorter more frequent breaks"),
                    option("لا حاجة إلى راحة ما دمت لا أشعر بتعب", "No breaks while I do not feel tired",
                           "البقاء طويلا في الوضعية نفسها ليس صحيا", "Staying in one position for long is not healthy"),
                ], situation=S("أمامك يوم عمل طويل أمام الشاشة", "You have a long day of screen work ahead")),
                sources(HSE_BREAKS, OSHA),
            ),
        ),
        module(T("الشحن والبطاريات", "Charging and batteries"),
            lesson(T("الشحن الآمن للأجهزة", "Charging safely"),
                text("""بطاريات الليثيوم القابلة لإعادة الشحن تشغل الهواتف والحواسيب المحمولة وكثيرا من الأجهزة
وهي آمنة عند استخدامها بالطريقة الصحيحة لكنها قد تصبح خطرا للحريق إذا شحنت أكثر من اللازم أو حدث فيها قصر كهربائي أو غمرت بالماء أو تضررت""",
                     """Rechargeable lithium batteries power phones and laptops and many other devices
They are safe when used properly but can become a fire risk when overcharged or short circuited or soaked in water or damaged"""),
                steps("""استخدم الشاحن الذي جاء مع الجهاز
إذا احتجت إلى بديل فاختر منتجا أصليا من مورد تثق به
تجنب تخزين البطاريات أو استخدامها أو شحنها في حرارة مرتفعة جدا أو منخفضة جدا
احم البطاريات من السحق والثقب والماء
لا تترك الجهاز على الشاحن باستمرار بعد اكتمال الشحن
لا تغط الشاحن أو الجهاز أثناء الشحن
لا تحمل المقبس الكهربائي أكثر من طاقته""",
                      """Use the charger that came with the device
If you need a replacement choose a genuine product from a supplier you trust
Avoid storing or using or charging batteries in very high or very low temperatures
Protect batteries from being crushed or punctured or soaked
Do not leave a device on charge after charging has finished
Never cover a charger or a device that is charging
Do not overload sockets"""),
                practice(T("ما الخيار الآمن", "What is the safe choice"), [
                    option("أستخدم الشاحن الأصلي أو بديلا أصليا من مورد موثوق", "Use the original charger or a genuine one from a trusted supplier",
                           "هذا ما توصي به إرشادات السلامة من الحريق", "That is what the fire safety guidance recommends", correct=True),
                    option("أستخدم شاحنا رخيصا مجهول المصدر مؤقتا", "Use a cheap charger of unknown origin for now",
                           "الشواحن المقلدة يصعب تمييزها وقد لا تكون آمنة", "Fake chargers are hard to spot and may not be safe"),
                    option("أترك الجهاز على الشاحن طوال الليل", "Leave the device charging all night",
                           "لا تترك الجهاز على الشاحن بعد اكتمال الشحن", "Do not leave a device on charge once it is full"),
                ], situation=S("فقدت شاحن جهاز العمل", "You have lost the charger for your work device")),
                sources(LFB),
            ),
            lesson(T("إذا انتفخت البطارية", "If a battery swells"),
                text("""انتفاخ البطارية أو تمددها علامة لا تتجاهلها
اتبع الخطوات التالية بالترتيب""",
                     """A battery that swells or expands is a warning you should not ignore
Follow these steps in order"""),
                steps("""أوقف الشحن فورا
أطفئ الجهاز
لا تفتح غلاف الجهاز ولا تعبث به
تواصل مع الشركة المصنعة أو فني معتمد""",
                      """Stop charging straight away
Turn the device off
Do not open the casing or tamper with it
Contact the manufacturer or a certified technician"""),
                practice(T("ما أول ما تفعله", "What do you do first"), [
                    option("أوقف الشحن فورا ثم أطفئ الجهاز", "Stop charging straight away and turn the device off",
                           "هذه أول خطوتين في إرشادات السلامة", "Those are the first two steps in the safety guidance", correct=True),
                    option("أفتح الغطاء لأرى البطارية", "Open the casing to look at the battery",
                           "الإرشادات تنص على عدم فتح الغلاف", "The guidance says not to open the casing"),
                    option("أكمل عملي حتى نهاية اليوم", "Carry on until the end of the day",
                           "الانتفاخ يستدعي إيقاف الشحن فورا", "Swelling calls for charging to stop at once"),
                ], situation=S("لاحظت أن غطاء الحاسوب المحمول بدأ يرتفع بسبب انتفاخ البطارية وهو موصول بالشاحن",
                               "You notice the laptop casing lifting because the battery is swelling while it charges")),
                sources(LFB),
            ),
        ),
        module(T("حماية الجهاز وبيانات العمل", "Protecting the device and work data"),
            lesson(T("قفل الشاشة وعدم ترك الجهاز", "Lock the screen and keep the device with you"),
                text("""من يصل إلى جهازك بيده يستطيع نسخ الملفات أو تثبيت برامج ضارة دون أن تعلم
وفقد الجهاز قد يعني فقد ما عليه من بيانات وتسربها""",
                     """Anyone who gets their hands on your device can copy files or install harmful software without you knowing
Losing a device can mean losing the data on it and having it exposed"""),
                checklist(T("عادات تحمي جهازك وبيانات العمل", "Habits that protect your device and work data"),
                          """أقفل الشاشة كلما ابتعدت عن الجهاز ولو لدقائق
أضبط الجهاز ليقفل الشاشة تلقائيا إذا بقي دون استخدام أكثر من خمس عشرة دقيقة
لا أترك الجهاز دون مراقبة في الأماكن العامة وآخذه معي حين أبتعد
لا أترك الجهاز في السيارة أو غرفة الفندق
أنتبه لمن يستطيع رؤية شاشتي في الأماكن العامة
لا أوصل بجهازي وحدة تخزين مجهولة وجدتها""",
                          """I lock the screen whenever I step away even for a few minutes
I set the device to lock itself after fifteen minutes without use
I do not leave the device unattended in public and take it with me when I step away
I do not leave the device in a car or a hotel room
I watch who can see my screen in public places
I never plug in a storage device I found"""),
                practice(T("ما التصرف الصحيح", "What is the right thing to do"), [
                    option("آخذ الجهاز معي", "Take the device with me",
                           "هذا ما توصي به الإرشادات في الأماكن العامة", "That is the guidance for public places", correct=True),
                    option("أقفل الشاشة وأتركه على الطاولة", "Lock the screen and leave it on the table",
                           "قفل الشاشة مهم لكن الجهاز نفسه قد يسرق", "Locking matters but the device itself can be stolen"),
                    option("أطلب من شخص لا أعرفه أن ينتبه له", "Ask a stranger to keep an eye on it",
                           "لا تعط أحدا فرصة الوصول إلى جهازك", "Do not give anyone the chance to reach your device"),
                ], situation=S("تعمل في مقهى وتحتاج إلى الابتعاد عن الطاولة دقيقتين", "You are working in a cafe and need to leave the table for two minutes")),
                sources(CISA_PHYSICAL),
            ),
            lesson(T("تحديث الجهاز والبرامج", "Keeping the device updated"),
                text("""كثير من التحديثات تعالج ثغرات أمنية إضافة إلى إصلاح الأخطاء وتحسين الأداء
وكثير من الناس يختارون التذكير لاحقا حين يظهر إشعار التحديث فتبقى الثغرة مفتوحة""",
                     """Many updates fix security weaknesses as well as bugs and performance
Many people choose remind me later when an update appears and the weakness stays open"""),
                steps("""ثبت تحديثات النظام والبرامج والتطبيقات حين تتاح
فعل التحديث التلقائي حيث يمكن
انتبه إلى أن الأجهزة القديمة تتوقف عن تلقي التحديثات الأمنية""",
                      """Install system and software and app updates when they are available
Turn on automatic updates where you can
Keep in mind that older devices stop receiving security updates"""),
                practice(T("ما الأفضل", "What is best"), [
                    option("أثبت التحديث في أقرب وقت ممكن", "Install it as soon as I can",
                           "التحديثات تعالج ثغرات أمنية", "Updates fix security weaknesses", correct=True),
                    option("أختار التذكير لاحقا دائما", "Always choose remind me later",
                           "تأجيل التحديث يبقي الثغرة مفتوحة", "Putting it off leaves the weakness open"),
                    option("أتجاهل التحديثات ما دام الجهاز يعمل", "Ignore updates while the device works",
                           "الجهاز قد يعمل وفيه ثغرة", "A device can work and still have a weakness"),
                ], situation=S("ظهر على جهاز العمل إشعار بتحديث أمني أثناء انشغالك", "A security update notice appears on your work device while you are busy")),
                sources(CISA_UPDATES, NCSC_DEVICES),
            ),
            lesson(T("إذا فقد الجهاز أو سرق", "If a device is lost or stolen"),
                text("""الاستعداد قبل الفقد يقلل الضرر بعده
النسخ الاحتياطي المنتظم يحفظ بيانات العمل
وميزات قفل الجهاز أو مسحه عن بعد تحمي ما عليه""",
                     """Being prepared before a loss limits the harm after it
Regular backups mean work data is not lost with the device
Features to lock or erase a device remotely protect what is on it"""),
                steps("""انسخ بيانات العمل احتياطيا بانتظام بالطريقة التي تعتمدها شركتك
تأكد أن ميزة تحديد موقع جهاز العمل وقفله ومسحه عن بعد تعمل بالطريقة التي تعتمدها شركتك
اعرف الآن كيف تبلغ شركتك عن فقد جهاز العمل
إن لم تعرف شيئا من ذلك فاسأل مديرك
احتفظ بقائمة الحسابات المفتوحة على الجهاز تلقائيا مثل البريد وتطبيقات الرسائل
إذا فقد الجهاز فغير كلمات مرور تلك الحسابات فورا
أبلغ شركتك بفقد الجهاز فورا بالطريقة التي تعتمدها""",
                      """Back up work data regularly in the way your company approves
Check that finding and locking and erasing your work device remotely works in the way your company approves
Find out now how to report a lost work device to your company
If you do not know any of this ask your manager
Keep a list of the accounts that stay signed in on the device such as email and messaging
If the device is lost change the passwords of those accounts straight away
Report the lost device to your company straight away in the way it approves"""),
                practice(T("ما الخطوة العاجلة", "What is the urgent step"), [
                    option("أغير كلمات مرور الحسابات المفتوحة فورا وأبلغ شركتي", "Change the passwords of the signed in accounts at once and tell my company",
                           "تغيير كلمات المرور يساعد على منع من يجد الهاتف من دخول حساباتك كما أن إبلاغ شركتك سريعا يتيح لها أن تفعل أكثر لحماية بيانات العمل", "Changing the passwords helps keep whoever finds the phone out of your accounts while telling your company quickly lets it do more to protect work data", correct=True),
                    option("أنتظر يوما لعل الهاتف يعود", "Wait a day in case it turns up",
                           "الانتظار يعطي فرصة للوصول إلى البيانات", "Waiting gives someone time to reach the data"),
                    option("لا أفعل شيئا لأن الهاتف مقفل", "Do nothing because the phone is locked",
                           "قد ينجح شخص في تجاوز القفل", "Someone may get past the lock"),
                ], situation=S("اكتشفت أن هاتف العمل فقد وعليه بريدك مفتوح", "You find your work phone is lost and your email is signed in on it")),
                sources(CISA_PHYSICAL, NCSC_DEVICES, NCSC_TIPS, NCSC_END_USERS),
            ),
        ),
        module(T("التقييم الختامي", "Final assessment"),
            lesson(T("مواقف من يوم العمل", "Situations from the working day"),
                text("""أربعة مواقف من الدروس السابقة
تحتاج إلى ثلاث إجابات صحيحة للنجاح في الدورة""",
                     """Four situations from the lessons
You need three right answers to pass the course"""),
                question(T("أين يكون أعلى الشاشة", "Where should the top of the screen be"), [
                    option("في مستوى العينين", "Level with your eyes", "هذا ما توصي به الإرشادات مع مسافة طول ذراع تقريبا", "That is the guidance with about an arm length of distance", correct=True),
                    option("أعلى من الرأس", "Above your head", "الشاشة المرتفعة ترفع الرأس وتجهد الرقبة", "A screen that high tilts your head back and strains the neck"),
                    option("في مستوى لوحة المفاتيح", "Level with the keyboard", "الشاشة المنخفضة تميل الرأس إلى الأسفل", "A screen that low tips your head down"),
                ], explanation=S("توصي الإرشادات بأن يكون أعلى الشاشة في مستوى العينين وعلى بعد طول ذراع تقريبا",
                                 "The guidance puts the top of the screen level with the eyes and about an arm length away"), attempts=2),
                question(T("ما أول خطوة عند انتفاخ البطارية", "What is the first step when a battery swells"), [
                    option("إيقاف الشحن فورا", "Stop charging straight away", "هذه أول خطوة ثم أطفئ الجهاز", "That comes first and then turn the device off", correct=True),
                    option("فتح الغلاف للتحقق", "Open the casing to check", "لا تفتح الغلاف ولا تعبث بالجهاز", "Do not open the casing or tamper with the device"),
                    option("تغطية الجهاز حتى يبرد", "Cover the device until it cools", "لا تغط الجهاز أو الشاحن أبدا", "Never cover a device or a charger"),
                ], explanation=S("أوقف الشحن ثم أطفئ الجهاز ولا تفتح الغلاف وتواصل مع الشركة المصنعة أو فني معتمد",
                                 "Stop charging and turn the device off and do not open the casing and contact the maker or a certified technician"), attempts=2),
                question(T("متى تقفل الشاشة", "When do you lock the screen"), [
                    option("كلما ابتعدت عن الجهاز ولو لدقائق", "Whenever I step away even for a few minutes", "ولو كان الابتعاد لدقائق", "Even when you step away for only a few minutes", correct=True),
                    option("فقط في نهاية اليوم", "Only at the end of the day", "الجهاز يبقى مفتوحا لمن يمر به طوال اليوم", "The device stays open to anyone passing all day"),
                    option("فقط في الأماكن العامة", "Only in public places", "قفل الشاشة مطلوب في المكتب أيضا", "Locking matters in the office too"),
                ], explanation=S("توصي الإرشادات بقفل الشاشة عند الابتعاد ولو لدقائق", "The guidance is to lock the screen whenever you step away even briefly"), attempts=2),
                question(T("أي فترات راحة أفضل", "Which breaks are better"), [
                    option("قصيرة ومتكررة", "Short and frequent", "الفترات القصيرة المتكررة أفضل", "Short frequent breaks are better", correct=True),
                    option("طويلة ومتباعدة", "Long and occasional", "الإرشادات تفضل الأقصر والأكثر تكرارا", "The guidance prefers shorter and more frequent"),
                    option("لا حاجة إليها", "None are needed", "البقاء طويلا في الوضعية نفسها ليس صحيا", "Staying in one position for long is not healthy"),
                ], explanation=S("الفترات القصيرة المتكررة أفضل من الطويلة المتباعدة", "Short frequent breaks are better than long occasional ones"), attempts=2),
                sources(HSE_POSTURE, HSE_BREAKS, LFB, CISA_PHYSICAL),
            ),
        ),
    ],
}
