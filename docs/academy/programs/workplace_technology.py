# Professional Use and Care of Workplace Technology. Read with build.py.
# Only what manufacturers and public bodies publish. Where one maker says something, the lesson names that maker.

APPLE_CLEAN = ("How to clean your Apple products", "دعم Apple", "Apple Support", "https://support.apple.com/en-us/103258")
APPLE_BATTERY = ("Maximizing Battery Life and Lifespan", "Apple", "Apple", "https://www.apple.com/batteries/maximizing-performance/")
APPLE_KEYS = ("Mac keyboard shortcuts", "دعم Apple", "Apple Support", "https://support.apple.com/en-us/102650")
DELL_CARE = ("How to Clean and Maintain Your Dell Laptop for Longevity", "قاعدة معرفة Dell تحديث أبريل 2026",
             "Dell knowledge base updated April 2026", "https://www.dell.com/support/kbdoc/en-us/000124304/notebook-best-practices-for-care-and-use")
MS_PERF = ("Tips to improve PC performance in Windows", "دعم Microsoft", "Microsoft Support",
           "https://support.microsoft.com/en-us/windows/tips-to-improve-pc-performance-in-windows-b3b3ef5b-5953-fb6a-2528-4bbed82fba96")
MS_KEYS = ("Keyboard shortcuts in Windows", "دعم Microsoft", "Microsoft Support",
           "https://support.microsoft.com/en-us/windows/keyboard-shortcuts-in-windows-dcc61a57-8ff0-cffe-9796-cb9706c75eec")
NCSC_UPDATES = ("Keeping devices and software up to date", "المركز الوطني للأمن السيبراني في المملكة المتحدة 2025",
                "UK National Cyber Security Centre 2025",
                "https://www.ncsc.gov.uk/collection/device-security-guidance/managing-deployed-devices/keeping-devices-and-software-up-to-date")
NCSC_PHISH = ("Phishing attacks defending your organisation", "المركز الوطني للأمن السيبراني في المملكة المتحدة",
              "UK National Cyber Security Centre", "https://www.ncsc.gov.uk/guidance/phishing")
CISA_USB = ("Using Caution with USB Drives", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية 2021 محتوى مؤرشف",
            "US Cybersecurity and Infrastructure Security Agency 2021 archived", "https://www.cisa.gov/news-events/news/using-caution-usb-drives")
HP_JAM_INK = ("HP OfficeJet Pro 9110 9120 and 9130 Paper Jam error", "دعم HP", "HP Support",
              "https://support.hp.com/id-en/document/ish_8674255-8674709-16")
HP_JAM_LASER = ("HP Color Laser 150 Paper Jam error", "دعم HP", "HP Support", "https://support.hp.com/us-en/document/c06214665")

PROGRAM = {
    "title": T("الاستخدام المهني لأجهزة العمل والعناية بها", "Professional Use and Care of Workplace Technology"),
    "summary": T("""دورة قصيرة وعملية عن العناية بالحاسب والشاشة والطابعة وملحقاتها
مبنية على إرشادات الشركات المصنعة نفسها
تتعلم فيها ما تفعله بنفسك بأمان ومتى تتوقف وتطلب الدعم التقني""",
                 """A short practical course on caring for computers and screens and printers and their accessories
Built on guidance from the manufacturers themselves
Learn what you can safely do yourself and when to stop and ask IT"""),
    "goal": T("""في نهاية الدورة تستطيع أن تنظف جهازك بالطريقة التي يسمح بها مصنعه
وأن تحميه من الحرارة والسوائل وسوء النقل
وأن تتعامل مع البطء وانحشار الورق دون أن تسبب ضررا
وأن تعرف العلامات التي توجب التوقف وطلب الدعم""",
              """By the end you can clean your device the way its maker allows
Protect it from heat and liquids and careless handling
Deal with slowness and paper jams without causing damage
Recognise the signs that mean stop and ask for support"""),
    "audience": T("كل موظف يستخدم أجهزة الشركة", "Every employee who uses company devices"),
    "purpose": "procedure", "minutes": 50, "pass_mark": 80, "cover": "bridge", "certificate": True,
    "modules": [
        module(T("قاعدتان قبل أي شيء", "Two rules before anything else"),
            lesson(T("دليل الطراز هو المرجع", "The guide for your model comes first"),
                text("""تختلف تعليمات العناية من جهاز إلى آخر ومن طراز إلى آخر
تفصل Apple مثلا تعليمات التنظيف لكل نوع من أجهزتها على حدة
وتنشر HP خطوات إزالة الورق العالق لكل طراز طابعة في صفحة مستقلة
ما تتعلمه هنا هو ما تتفق عليه إرشادات الشركات المصنعة
وحين نذكر تعليمة تخص شركة واحدة نقول ذلك صراحة
## القاعدة الأولى
قبل أي خطوة تخص جهازا بعينه ارجع إلى دليل طرازه أو إلى فريق الدعم التقني
## القاعدة الثانية
لا تفتح الجهاز ولا تحاول إصلاح ما بداخله
الصيانة الداخلية والأعطال الكهربائية من عمل المختصين""",
                     """Care instructions differ from device to device and from model to model
Apple for example gives separate cleaning instructions for each kind of product
HP publishes the steps for clearing a paper jam on a separate page for each printer model
What you learn here is where the manufacturers agree
When an instruction comes from one maker only the lesson says so
## Rule one
Before any step that is specific to a device check the guide for its model or ask IT
## Rule two
Do not open a device and do not try to repair anything inside it
Internal maintenance and electrical faults are work for specialists"""),
                practice(T("اختر التصرف الأنسب", "Choose the most suitable action"), [
                    option("أتبع المقطع لأن طريقته تبدو بسيطة", "Follow the video because it looks simple",
                           "قد يخص المقطع طرازا آخر\nوخلع الأجزاء قد يتلف الجهاز", "The video may be about another model\nRemoving parts can damage the device"),
                    option("أخلع زرا واحدا للتجربة", "Remove one key as a test",
                           "التجربة على جهاز العمل قد تسبب تلفا يصعب إصلاحه", "Experimenting on a work device can cause damage that is hard to fix"),
                    option("أرجع إلى دليل طراز جهازي أو أسأل الدعم التقني قبل أي خطوة", "Check the guide for my model or ask IT before any step",
                           "دليل الطراز يحدد ما يسمح به المصنع لجهازك تحديدا", "The model guide says what the maker allows for your device", correct=True),
                    option("أستخدم سكينا رفيعة بدلا من الأداة التي في المقطع", "Use a thin knife instead of the tool in the video",
                           "الأدوات الحادة قد تخدش الجهاز أو تؤذيك\nوالمشكلة نفسها باقية", "Sharp tools can scratch the device or hurt you\nAnd the real problem remains"),
                ], situation=S("وجدت على الإنترنت مقطعا يشرح تنظيف لوحة مفاتيح الحاسب المحمول بخلع أزرارها",
                               "You found a video online showing how to clean a laptop keyboard by removing its keys")),
                sources(APPLE_CLEAN, HP_JAM_INK),
            ),
            lesson(T("متى تتوقف", "When to stop"),
                text("""بعض المواقف لا تحتمل المحاولة الذاتية
إذا ظهر أحدها فتوقف عن استخدام الجهاز وأبلغ الدعم التقني
## دخول سائل إلى الجهاز
توصي Apple بطلب المساعدة من مزود خدمة معتمد في أقرب وقت إذا دخل سائل إلى منتجها
## علامات خطر مادي
دخان أو رائحة احتراق أو شرر أو حرارة غير معتادة أو كابل أو قابس تالف
في هذه الحالات لا تكمل العمل ولا تحاول الإصلاح
افصل الطاقة فقط إذا كان ذلك آمنا لك
## ما يحتاج إلى قرار تقني
رسالة تطلب تثبيت برنامج لا تعرفه أو تغيير إعدادات النظام
جهاز لا يبدأ التشغيل أو يعيد التشغيل بلا توقف""",
                     """Some situations are not for trying it yourself
If one of them happens stop using the device and tell IT
## Liquid inside the device
Apple advises getting help from an authorised service provider as soon as possible if liquid gets inside its products
## Signs of physical danger
Smoke or a burning smell or sparks or unusual heat or a damaged cable or plug
In these cases do not carry on working and do not try to fix it
Disconnect the power only if it is safe for you to do so
## Things that need an IT decision
A message asking you to install software you do not know or to change system settings
A device that will not start or keeps restarting"""),
                practice(T("اختر كل موقف يوجب التوقف وإبلاغ الدعم التقني", "Select every situation where you should stop and tell IT"), [
                    option("انسكبت قهوة على لوحة المفاتيح وتسربت إلى داخلها", "Coffee spilled on the keyboard and ran inside",
                           "السائل داخل الجهاز يحتاج مختصا في أقرب وقت", "Liquid inside a device needs a specialist as soon as possible", correct=True),
                    option("الحاسب أبطأ من المعتاد بعد يوم عمل طويل", "The computer is slower than usual after a long working day",
                           "جرب أولا إغلاق البرامج وإعادة التشغيل", "First try closing programs and restarting"),
                    option("رائحة احتراق تخرج من الشاحن", "A burning smell is coming from the charger",
                           "علامة خطر مادي\nتوقف وأبلغ", "A sign of physical danger\nStop and report it", correct=True),
                    option("الطابعة تعرض رسالة ورق عالق", "The printer shows a paper jam message",
                           "يمكنك اتباع التعليمات على شاشة الطابعة ودليل طرازها", "You can follow the instructions on the printer screen and in its model guide"),
                    option("رسالة تطلب منك تثبيت برنامج لا تعرفه لتسريع الجهاز", "A message asks you to install unknown software to speed up the device",
                           "تثبيت برامج مجهولة قرار تقني\nأبلغ ولا تثبت", "Installing unknown software is an IT decision\nReport it and do not install", correct=True),
                ], mode="multiple"),
                sources(APPLE_CLEAN),
            ),
        ),
        module(T("العناية اليومية", "Everyday care"),
            lesson(T("المكان والتهوية والحرارة", "Placement and airflow and heat"),
                text("""تنشر Dell إرشادات للعناية بحواسبها المحمولة وكثير منها مفيد لأي حاسب
## الهواء يحتاج إلى طريق
لا تضع الحاسب المحمول وهو يعمل على سطح لين مثل السرير أو الوسادة أو السجاد
فهذه الأسطح تسد فتحات التهوية في أسفله أو جوانبه
لا تغط محول الطاقة بالأوراق ولا تشغله داخل حقيبة الحمل
## الحرارة وتقلبها
لا تترك الحاسب في السيارة ولا في صندوقها ولا تحت الشمس المباشرة مدة طويلة
وإذا نقلته من مكان بارد جدا إلى مكان دافئ أو العكس فاتركه حتى يعتاد حرارة المكان قبل تشغيله
تقول Dell إن ذلك يسمح بتبخر أي تكاثف تكون على الجهاز
## مثال من Apple
تذكر Apple أن حواسب MacBook تعمل على أفضل وجه في درجة حرارة محيطة بين 10 و35 درجة مئوية
هذه أرقام Apple لأجهزتها فارجع إلى دليل جهازك لمعرفة أرقامه
## الطعام والشراب
توصي Dell بإبعاد الطعام والمشروبات عن الحاسب""",
                     """Dell publishes care guidance for its laptops and much of it is useful for any computer
## Air needs a way through
Do not run a laptop on a soft surface such as a bed or a pillow or a carpet
These surfaces block the vents underneath or on the sides
Do not cover the power adapter with papers and do not use it inside a carrying case
## Heat and sudden changes
Do not leave the laptop in a car or its boot or in direct sunlight for long
If you move it from a very cold place to a warm one or the other way let it adjust to the room before turning it on
Dell says this lets any condensation evaporate
## An example from Apple
Apple states that MacBook computers work best at an ambient temperature between 10 and 35 degrees Celsius
Those are Apple figures for Apple devices so check the guide for your own device
## Food and drink
Dell advises keeping food and drinks away from the laptop"""),
                practice(T("اختر أفضل تصرف", "Choose the best action"), [
                    option("أضعه على الأريكة وأخفض سطوع الشاشة", "Put it on the sofa and lower the screen brightness",
                           "خفض السطوع لا يحل انسداد التهوية", "Lowering brightness does not unblock the vents"),
                    option("أضعه على سطح صلب مثل طاولة صغيرة وأترك فتحات التهوية مكشوفة", "Put it on a hard surface such as a small table and keep the vents clear",
                           "السطح الصلب يترك للهواء طريقا", "A hard surface leaves the air a way through", correct=True),
                    option("أضعه على الأريكة وأغطي المحول بحقيبتي حتى لا يتعثر به أحد", "Put it on the sofa and cover the adapter with my bag so nobody trips",
                           "تغطية المحول تقلل تبريده\nوالأريكة تسد التهوية", "Covering the adapter reduces its cooling\nAnd the sofa blocks the vents"),
                    option("أضعه على وسادة لأنها أثبت من الأريكة", "Put it on a cushion since it is steadier than the sofa",
                           "الوسادة سطح لين يسد التهوية أيضا", "A cushion is a soft surface that blocks the vents too"),
                ], situation=S("تعمل في غرفة استراحة وتريد إكمال عرض على الحاسب المحمول\nالمكان الوحيد المتاح أريكة لينة وبجانبها طاولة صغيرة",
                               "You are in a break room and want to finish a presentation on your laptop\nThe only seat is a soft sofa with a small table beside it")),
                sources(DELL_CARE, APPLE_BATTERY),
            ),
            lesson(T("التنظيف الآمن", "Cleaning safely"),
                text("""تتفق إرشادات Apple وDell على أساسيات التنظيف
ثم يختلف التفصيل حسب الجهاز ومادته""",
                     """Apple and Dell agree on the basics of cleaning
The details then depend on the device and what it is made of"""),
                steps("""أطفئ الجهاز وافصل الطاقة وكل الكابلات والأجهزة المتصلة
استخدم قطعة قماش ناعمة لا تترك وبرا مثل قماش الألياف الدقيقة
لا ترش أي سائل أو منظف على الجهاز مباشرة
إن احتجت إلى ترطيب فرطب القماش قليلا ثم امسح
لا تدع الرطوبة تدخل أي فتحة
امسح بلطف دون ضغط أو فرك مفرط""",
                      """Turn the device off and disconnect the power and every cable and connected device
Use a soft lint free cloth such as microfibre
Never spray liquid or cleaner straight onto the device
If you need moisture dampen the cloth lightly and then wipe
Keep moisture out of every opening
Wipe gently without pressing or rubbing too much"""),
                text("""## ما تحذر منه الشركتان
تحذر Apple من البخاخات والمبيضات والمواد الكاشطة ومن المناشف الورقية
وتنصح Dell بعدم استخدام منظف الزجاج أو المنظفات المنزلية على الشاشة وباستخدام منظف مخصص للشاشات
## المطهرات
تسمح Apple بمناديل كحول الأيزوبروبيل بتركيز 70 بالمئة على الأسطح الصلبة غير المسامية لمنتجاتها مع المسح بلطف
ولا تسمح بها على القماش أو الجلد ولا على بعض أجهزتها
هذه تعليمات Apple لمنتجاتها وليست قاعدة لكل جهاز
## فتحات التهوية
تقترح Dell الهواء المضغوط لإزالة الغبار من فتحات تهوية حواسبها
في أجهزة الشركة اسأل الدعم التقني قبل ذلك""",
                     """## What both companies warn against
Apple warns against aerosol sprays and bleach and abrasives and paper towels
Dell advises against glass cleaner or household cleaners on the screen and suggests a cleaner made for screens
## Disinfectants
Apple allows 70 percent isopropyl alcohol wipes on the hard non porous surfaces of its products if you wipe gently
It does not allow them on fabric or leather or on some of its devices
These are Apple instructions for Apple products and not a rule for every device
## Vents
Dell suggests compressed air to clear dust from the vents of its laptops
On company devices ask IT first"""),
                practice(T("اختر الطريقة الصحيحة", "Choose the right way"), [
                    option("أرش منظف الزجاج على الشاشة وأمسحها بالمنديل", "Spray the glass cleaner on the screen and wipe it with the paper towel",
                           "تنصح Dell بعدم استخدام منظف الزجاج على الشاشة\nوتحذر Apple من رش المنظف مباشرة ومن المناشف الورقية",
                           "Dell advises against glass cleaner on screens\nApple warns against spraying cleaner directly and against paper towels"),
                    option("أرش منظف الزجاج على المنديل بدلا من الشاشة", "Spray the glass cleaner onto the paper towel instead of the screen",
                           "المنظف نفسه غير مناسب للشاشة\nوتضع Apple المناشف الورقية ضمن ما يجب تجنبه",
                           "The cleaner itself is wrong for the screen\nApple lists paper towels among things to avoid"),
                    option("أطفئ الجهاز وأفصله ثم أمسح الشاشة بقماش ناعم جاف أو مرطب قليلا بحسب دليل الجهاز",
                           "Turn the device off and unplug it then wipe the screen with a soft cloth that is dry or lightly damp as its guide says",
                           "هذا ما تتفق عليه الشركتان", "This is what both companies agree on", correct=True),
                    option("أمسح الشاشة والجهاز يعمل حتى أرى البصمات بوضوح", "Wipe the screen with the device on so the smudges are easy to see",
                           "توصي الشركتان بإطفاء الجهاز وفصله قبل التنظيف", "Both companies advise turning the device off and unplugging it before cleaning"),
                ], situation=S("تريد تنظيف شاشة حاسبك من بصمات الأصابع\nأمامك منظف زجاج منزلي ومنشفة ورقية",
                               "You want to clean fingerprints off your screen\nYou have a household glass cleaner and a paper towel")),
                sources(APPLE_CLEAN, DELL_CARE),
            ),
            lesson(T("الكهرباء والشواحن والبطاريات", "Power and chargers and batteries"),
                text("""## الشاحن والكابلات
توصي Dell باستخدام محول الطاقة المعتمد لجهازك فقط
عند فصل الكابل من المقبس اسحب القابس نفسه لا السلك
لا تسحب الحاسب أو تلفه والكابلات متصلة به
انتبه لمسار الكابل حتى لا يتعثر به أحد
وتنصح باستخدام واقي من تقلبات التيار حين يكون ذلك ممكنا
## البطارية
تختلف توصيات البطارية بين الشركات المصنعة
تقترح Dell لحواسبها المحمولة فصل المحول بعد اكتمال الشحن وإعادة توصيله حين تنخفض البطارية عن 50 بالمئة
وتوصي Apple عند تخزين جهاز مدة طويلة بشحنه إلى نحو النصف ثم إطفائه
وإذا ارتفعت حرارة جهاز Apple أثناء الشحن فهي تنصح بنزع غطائه
اتبع توصية الشركة المصنعة لجهازك ولا تنقل توصية شركة إلى جهاز شركة أخرى""",
                     """## Chargers and cables
Dell advises using only the power adapter approved for your device
When you unplug from the wall pull the plug itself and not the cable
Do not pull or twist the laptop while cables are attached
Watch where the cable runs so nobody trips on it
Dell also suggests a surge protector where possible
## Batteries
Battery advice differs between manufacturers
For its laptops Dell suggests unplugging once the battery is full and plugging in again when it drops below 50 percent
For long storage Apple advises charging a device to about half and then turning it off
If an Apple device gets hot while charging Apple suggests taking it out of its case
Follow the advice of the maker of your device and do not apply advice from one maker to a device from another"""),
                practice(T("اختر ما تفعله", "Choose what you do"), [
                    option("أشحنه إلى 100 بالمئة حتى لا تفرغ البطارية", "Charge it to 100 percent so the battery does not run down",
                           "توصي Apple بعدم التخزين بشحن كامل", "Apple advises against storing it fully charged"),
                    option("أتركه يفرغ تماما ثم أخزنه", "Let it run flat and then store it",
                           "توصي Apple أيضا بعدم التخزين ببطارية فارغة تماما", "Apple also advises against storing it completely flat"),
                    option("أتركه موصولا بالشاحن طوال المدة", "Leave it plugged in the whole time",
                           "توصية Apple للتخزين الطويل هي نصف الشحن مع إطفاء الجهاز", "Apple advice for long storage is about half charge with the device off"),
                    option("أشحنه إلى نحو النصف ثم أطفئه", "Charge it to about half and turn it off",
                           "هذا ما توصي به Apple لأجهزتها عند التخزين الطويل", "This is what Apple advises for its devices in long storage", correct=True),
                ], situation=S("ستغيب ثلاثة أشهر وستترك حاسب MacBook الخاص بالعمل في خزانة المكتب", "You will be away for three months and will leave your work MacBook in an office cupboard")),
                practice(T("اختر الطريقة الصحيحة", "Choose the right way"), [
                    option("يسحب القابس نفسه من المقبس", "Pull the plug itself out of the socket",
                           "هكذا يبقى السلك سليما", "That keeps the cable intact", correct=True),
                    option("يشد السلك بسرعة حتى ينفصل", "Tug the cable quickly until it comes out",
                           "تذكر Dell أن شد السلك قد يفصله عن القابس", "Dell notes that pulling the cable can break it away from the plug"),
                    option("يستخدم أي شاحن متوفر في المكتب ما دام القابس مناسبا", "Use any charger in the office as long as the plug fits",
                           "توصي Dell باستخدام المحول المعتمد لجهازك فقط", "Dell advises using only the adapter approved for your device"),
                    option("يسحب الحاسب بعيدا حتى ينفصل الكابل وحده", "Pull the laptop away until the cable comes out by itself",
                           "تحذر Dell من سحب الحاسب والكابلات متصلة به", "Dell warns against pulling the laptop while cables are attached"),
                ], situation=S("تريد فصل شاحن الحاسب من مقبس الجدار", "You want to unplug a laptop charger from the wall socket")),
                sources(DELL_CARE, APPLE_BATTERY),
            ),
            lesson(T("النقل والتخزين", "Carrying and storing"),
                text("""توصي Dell بما يلي عند نقل الحاسب المحمول
أطفئه تماما قبل حمله أو نقله
افصل الأجهزة المتصلة به مثل ذاكرة USB والشاحن لأن الصدمة قد تتلف المنافذ
لا تحمله من الشاشة أو من زاوية مسند اليدين
أغلق الشاشة قبل نقله
استخدم غلافا أو حقيبة مبطنة ولا تحشر في الحقيبة أغراضا تضغط عليه
## عند الإغلاق والتخزين
لا تترك قلما أو أوراقا على لوحة المفاتيح قبل إغلاق الشاشة
أغلق الشاشة بلطف من منتصف حافتها العلوية
لا تضع كتبا أو أغراضا ثقيلة فوق الحاسب ولا ترص الحواسب فوق بعضها""",
                     """Dell advises the following when you carry a laptop
Turn it off completely before you carry or move it
Unplug anything attached such as a USB drive or the charger because a knock can damage the ports
Do not pick it up by the screen or by a corner of the palm rest
Close the lid before you move it
Use a padded sleeve or bag and do not pack things that press against it
## Closing and storing
Do not leave a pen or papers on the keyboard before closing the lid
Close the lid gently from the middle of its top edge
Do not put books or heavy things on top and do not stack laptops on each other"""),
                practice(T("اختر كل ما تفعله قبل وضع الحاسب في الحقيبة", "Select everything you do before the laptop goes in the bag"), [
                    option("أطفئه تماما", "Turn it off completely", "توصي Dell بالإطفاء الكامل قبل النقل", "Dell advises turning it fully off before moving it", correct=True),
                    option("أفصل ذاكرة USB والشاحن", "Unplug the USB drive and the charger",
                           "الصدمة قد تتلف المنافذ والأجهزة المتصلة", "A knock can damage the ports and what is plugged in", correct=True),
                    option("أغلقه والقلم على لوحة المفاتيح حتى لا أنساه", "Close it with the pen on the keyboard so I do not forget it",
                           "تحذر Dell من ترك أي شيء على لوحة المفاتيح قبل الإغلاق", "Dell warns against leaving anything on the keyboard before closing"),
                    option("أضعه في حقيبة مبطنة دون أغراض تضغط عليه", "Put it in a padded bag with nothing pressing on it",
                           "هذا ما توصي به Dell", "This is what Dell advises", correct=True),
                    option("أحمله من الشاشة لأنها أسهل في الإمساك", "Carry it by the screen because it is easier to hold",
                           "تحذر Dell من حمل الحاسب من الشاشة", "Dell warns against picking it up by the screen"),
                ], situation=S("ستذهب إلى اجتماع خارج المكتب ومعك الحاسب المحمول", "You are going to a meeting outside the office with your laptop"), mode="multiple"),
                sources(DELL_CARE),
            ),
        ),
        module(T("الأداء والتحديثات", "Performance and updates"),
            lesson(T("عندما يبطؤ الجهاز", "When the device slows down"),
                text("""تنشر Microsoft خطوات لتحسين أداء Windows 11 وWindows 10
ابدأ بالأبسط ثم انتقل إلى ما بعده""",
                     """Microsoft publishes steps to improve performance in Windows 11 and Windows 10
Start with the simplest and move on from there"""),
                steps("""أغلق البرامج وعلامات تبويب المتصفح التي لا تحتاجها
أعد تشغيل الجهاز إذا بقي بطيئا
ثبت التحديثات المتاحة
راجع البرامج التي تبدأ مع تشغيل الجهاز
أفرغ مساحة التخزين من الملفات المؤقتة وما لا تحتاجه""",
                      """Close programs and browser tabs you do not need
Restart the device if it stays slow
Install the available updates
Review the apps that start with the device
Free up storage by removing temporary files and things you do not need"""),
                text("""## على جهاز تديره الشركة
قد يتحكم فريق الدعم التقني في بعض هذه الإعدادات
إذا لم تكن متأكدا من برنامج فلا تحذفه واسأل الدعم التقني
وإذا استمر البطء بعد الخطوات البسيطة فأبلغه
## وضع الأداء الأعلى
تذكر Microsoft أن وضع الطاقة الأعلى أداء يستهلك بطارية الحاسب المحمول أسرع ويرفع حرارته
فاستخدمه عند الحاجة فقط""",
                     """## On a company managed device
IT may control some of these settings
If you are not sure about a program do not remove it and ask IT
If the device is still slow after the simple steps tell IT
## The best performance power mode
Microsoft notes that the highest performance power mode drains a laptop battery faster and makes it run warmer
So use it only when you need it"""),
                practice(T("اختر الخطوة الأولى الأنسب", "Choose the best first step"), [
                    option("أحذف برامج لا أعرفها من قائمة البرامج", "Remove programs I do not recognise from the list",
                           "قد تكون برامج يحتاجها الجهاز أو تديرها الشركة\nاسأل الدعم التقني", "They may be needed by the device or managed by the company\nAsk IT"),
                    option("أبحث عن برنامج تسريع مجاني على الإنترنت وأثبته", "Find a free speed up program online and install it",
                           "تثبيت برامج غير معروفة على جهاز العمل قرار تقني وقد يكون خطرا", "Installing unknown software on a work device is an IT decision and can be risky"),
                    option("أغلق ما لا أحتاجه من التبويبات والبرامج ثم أعيد التشغيل ليكتمل التحديث",
                           "Close the tabs and programs I do not need and then restart so the update completes",
                           "هذه أول خطوات Microsoft وتثبت التحديث المعلق أيضا", "These are the first Microsoft steps and they also install the pending update", correct=True),
                    option("أؤجل التحديث أسبوعا لأنه يبطئ الجهاز", "Put off the update for a week because it slows the device",
                           "يوصي المركز الوطني للأمن السيبراني في المملكة المتحدة بتثبيت التحديثات سريعا", "The UK National Cyber Security Centre advises installing updates promptly"),
                ], situation=S("الحاسب بطيء منذ الصباح\nفي المتصفح 30 علامة تبويب مفتوحة وهناك تنبيه بتحديث ينتظر إعادة التشغيل",
                               "The computer has been slow all morning\nThere are 30 browser tabs open and a notice about an update waiting for a restart")),
                sources(MS_PERF, NCSC_UPDATES),
            ),
            lesson(T("التحديثات والمساحة والنسخ الاحتياطي", "Updates and storage and backups"),
                text("""يوصي المركز الوطني للأمن السيبراني في المملكة المتحدة بتفعيل التحديثات التلقائية حيثما أمكن وبخاصة لنظام التشغيل والمتصفح وبرامج المكتب
وبتثبيت التحديثات سريعا ويفضل خلال أيام قليلة
ويذكر أن امتلاء مساحة التخزين قد يوقف التحديثات التلقائية دون أن تلاحظ
وينصح بأخذ نسخة احتياطية قبل التحديث
## لا تستمر على جهاز انتهى دعمه
يوصي المركز بعدم الاستمرار في استخدام برامج أو أجهزة توقف مصنعها عن دعمها
تذكر Microsoft مثلا أن دعم Windows 10 انتهى في 14 أكتوبر 2025
إذا كان جهازك لا يزال يعمل بنظام انتهى دعمه فأبلغ الدعم التقني""",
                     """The UK National Cyber Security Centre advises turning on automatic updates wherever possible especially for the operating system and the browser and office software
And installing updates promptly ideally within a few days
It notes that a full disk can stop automatic updates without you noticing
And it advises making a backup before updating
## Do not stay on a device that is no longer supported
The centre advises against continuing to use software or devices that their maker no longer supports
Microsoft for example states that support for Windows 10 ended on 14 October 2025
If your device still runs a system that is out of support tell IT"""),
                practice(T("اختر التصرف الأنسب", "Choose the most suitable action"), [
                    option("أتجاهل الإشعار لأن الجهاز ما زال يعمل", "Ignore the notice because the device still works",
                           "امتلاء المساحة قد يوقف التحديثات كما يذكر المركز الوطني", "A full disk can stop updates as the national centre notes"),
                    option("أحذف مجلدات النظام الكبيرة لتوفير المساحة", "Delete large system folders to free space",
                           "ملفات النظام قد يحتاجها الجهاز ليعمل\nلا تحذفها", "The device may need system files to work\nDo not delete them"),
                    option("أوقف التحديثات التلقائية حتى لا يظهر الإشعار", "Turn off automatic updates so the notice goes away",
                           "يوصي المركز بإبقاء التحديثات التلقائية مفعلة", "The centre advises keeping automatic updates on"),
                    option("أنقل ملفات العمل إلى المكان الذي تحدده الشركة وأحذف المؤقت وما لا أحتاجه ثم أكمل التحديث",
                           "Move work files to the place the company specifies and remove temporary files and things I do not need then finish the update",
                           "تحرر المساحة دون أن تفقد عملك ويكتمل التحديث", "You free the space without losing work and the update completes", correct=True),
                ], situation=S("ظهر إشعار بأن مساحة القرص شبه ممتلئة وأن التحديث لم يكتمل", "A notice says the disk is almost full and the update did not finish")),
                sources(NCSC_UPDATES, MS_PERF),
            ),
        ),
        module(T("الطابعات والورق", "Printers and paper"),
            lesson(T("انحشار الورق", "Paper jams"),
                text("""الخطوات الدقيقة تختلف من طابعة إلى أخرى
تنشر HP صفحة مستقلة لكل طراز وتذكر أن رسالة انحشار الورق قد تظهر أحيانا دون وجود ورق عالق
الخطوات التالية من صفحات HP لطابعتين مختلفتين
ابدأ دائما بالتعليمات التي تعرضها شاشة الطابعة ودليل طرازها""",
                     """The exact steps differ from printer to printer
HP publishes a separate page for each model and notes that a paper jam message can sometimes appear when no paper is stuck
The steps below come from HP pages for two different printers
Always start with the instructions on the printer screen and in its model guide"""),
                steps("""افصل سلك الطاقة قبل أن تمد يدك داخل الطابعة
في الطابعة الليزرية انتظر حتى تبرد وحدة التثبيت الحرارية فهي ساخنة
اسحب الورقة العالقة بكلتا يديك بثبات ومن المكان الذي يحدده دليل الطابعة
لا تستخدم أدوات حادة مثل الملقط
أخرج كل القطع الممزقة الصغيرة لأن بقاءها يسبب انحشارا جديدا""",
                      """Unplug the power cord before you reach inside the printer
In a laser printer wait until the fuser unit has cooled because it is hot
Pull the stuck sheet out steadily with both hands from the place the printer guide shows
Do not use sharp tools such as tweezers
Remove every small torn piece because leftovers cause new jams"""),
                text("""## منع الانحشار
ضع الورق مستويا دون أطراف مثنية أو ممزقة
اضبط موجه الورق ليلامس حافة الرزمة
لا تملأ الدرج أكثر من اللازم
لا تخلط مقاسات أو أنواعا مختلفة من الورق في الدرج نفسه
لا تضف ورقا أثناء الطباعة
أخرج الأوراق المطبوعة من درج الإخراج باستمرار
## إذا تكررت المشكلة
إذا تكرر الانحشار بعد هذه الخطوات فأبلغ الدعم التقني أو الجهة المسؤولة عن الطابعات""",
                     """## Preventing jams
Load paper flat with no bent or torn edges
Slide the paper guide until it touches the edge of the stack
Do not overfill the tray
Do not mix paper sizes or types in the same tray
Do not add paper while the printer is printing
Take printed pages out of the output tray regularly
## If it keeps happening
If jams keep happening after these steps tell IT or whoever looks after the printers"""),
                practice(T("اختر الخطوة الأولى الصحيحة", "Choose the right first step"), [
                    option("أسحب الورقة بسرعة من الأمام لأنها ظاهرة", "Pull the sheet out quickly from the front because it is visible",
                           "تحذر HP من سحب الورق العالق من الأمام لأنه قد يتمزق ويترك قطعا في الداخل",
                           "HP warns against pulling jammed paper from the front because it can tear and leave pieces inside"),
                    option("أستخدم مقصا لقص الجزء الظاهر من الورقة", "Use scissors to cut off the visible part of the sheet",
                           "تحذر HP من استخدام الأدوات الحادة", "HP warns against using sharp tools"),
                    option("أتبع تعليمات شاشة الطابعة وأفصل الطاقة وأنتظر حتى تبرد قبل أن أمد يدي إلى الداخل",
                           "Follow the printer screen and unplug it and wait for it to cool before reaching inside",
                           "هذا ما تذكره HP للطابعات الليزرية\nوحدة التثبيت ساخنة بعد الطباعة", "This is what HP says for laser printers\nThe fuser is hot after printing",
                           correct=True),
                    option("أمد يدي فورا لأنني سأنتهي بسرعة", "Reach in straight away because it will only take a moment",
                           "تذكر HP أن وحدة التثبيت ساخنة وأن عليك فصل الطاقة قبل مد يدك", "HP says the fuser is hot and that you must unplug before reaching in"),
                ], situation=S("توقفت الطابعة الليزرية المشتركة وظهرت رسالة ورق عالق قرب الباب الخلفي\nكانت الطابعة تعمل قبل دقائق",
                               "The shared laser printer has stopped with a paper jam message near the rear door\nIt was printing a few minutes ago")),
                sources(HP_JAM_INK, HP_JAM_LASER),
            ),
        ),
        module(T("حماية الجهاز والبيانات", "Protecting the device and its data"),
            lesson(T("اقفل الشاشة", "Lock your screen"),
                text("""حين تترك مكتبك ولو لدقائق يستطيع أي شخص يمر أن يرى ما على الشاشة أو يتصرف باسمك
قفل الشاشة يمنع ذلك ولا يغلق ما تعمل عليه
## على Windows
اضغط مفتاح شعار Windows مع حرف L
## على Mac
اضغط Control مع Command مع Q
هذه الاختصارات من صفحات Microsoft وApple الرسمية""",
                     """When you leave your desk even for a few minutes anyone passing can see your screen or act in your name
Locking the screen prevents that and does not close your work
## On Windows
Press the Windows logo key together with L
## On a Mac
Press Control and Command and Q together
These shortcuts come from the official Microsoft and Apple pages"""),
                practice(T("اختر ما تفعله بالحاسب", "Choose what you do with the computer"), [
                    option("أترك الشاشة مفتوحة لأن الغياب قصير", "Leave the screen unlocked since it is only a short break",
                           "دقائق قليلة تكفي ليرى أحد ما على الشاشة أو يستخدمها", "A few minutes is enough for someone to see or use your screen"),
                    option("أخفض سطوع الشاشة إلى الحد الأدنى", "Turn the screen brightness all the way down",
                           "الشاشة الخافتة ما زالت مفتوحة لمن يقترب", "A dim screen is still open to anyone who comes close"),
                    option("أقفل الشاشة بالاختصار", "Lock the screen with the shortcut",
                           "يحمي ما على الشاشة ويبقي عملك مفتوحا", "It protects the screen and keeps your work open", correct=True),
                    option("أغلق كل البرامج وأطفئ الجهاز", "Close every program and shut the device down",
                           "يحمي الجهاز لكنه يضيع وقتك\nقفل الشاشة يكفي", "It protects the device but wastes your time\nLocking the screen is enough"),
                ], situation=S("ستذهب لإحضار قهوة وتغيب خمس دقائق", "You are going to get a coffee and will be away for five minutes")),
                sources(MS_KEYS, APPLE_KEYS),
            ),
            lesson(T("الروابط والمرفقات وذاكرة USB", "Links and attachments and USB drives"),
                text("""## الرسائل المزيفة
يعرف المركز الوطني للأمن السيبراني في المملكة المتحدة التصيد بأنه رسائل بريد أو نصوص احتيالية فيها روابط إلى مواقع ضارة أو طلبات لكلمات مرور أو لتحويل أموال
إذا وصلك طلب مهم بالبريد مثل تغيير حساب بنكي أو دفعة عاجلة فتحقق منه بقناة أخرى مثل اتصال برقم تعرفه
## إذا ضغطت على رابط مشبوه
يوصي المركز بالإبلاغ حتى لو كنت قد ضغطت بالفعل
ويذكر أن الإبلاغ عن الأخطاء لا ينبغي أن يقابل بالعقاب
أبلغ عبر القناة التي تحددها شركتك وإن لم تعرفها فأبلغ مديرك أو الدعم التقني فورا
## ذاكرة USB
توصي وكالة الأمن السيبراني الأمريكية بعدم توصيل ذاكرة USB مجهولة بحاسبك
سلمها إلى الدعم التقني دون أن تفتحها لتعرف صاحبها
ولا تستخدم ذاكرة شخصية في حاسب العمل ولا ذاكرة العمل في حاسبك الشخصي""",
                     """## Fake messages
The UK National Cyber Security Centre describes phishing as scam emails or texts with links to harmful sites or requests for passwords or money
If an important request arrives by email such as a change of bank details or an urgent payment check it through another channel such as a call to a number you know
## If you clicked a suspicious link
The centre advises reporting it even if you have already clicked
It says people should not be punished for reporting mistakes
Report it through the channel your company sets and if you do not know it tell your manager or IT straight away
## USB drives
The US Cybersecurity and Infrastructure Security Agency advises against plugging an unknown USB drive into your computer
Hand it to IT without opening it to find the owner
Do not use a personal drive on a work computer or a work drive on your personal computer"""),
                practice(T("اختر التصرف الصحيح", "Choose the right action"), [
                    option("أوصلها بحاسبي لأعرف صاحبها وأعيدها إليه", "Plug it into my computer to find the owner and return it",
                           "توصي الوكالة بعدم فتحها لمعرفة صاحبها", "The agency advises against opening it to find the owner"),
                    option("أسلمها إلى الدعم التقني دون توصيلها بأي جهاز", "Hand it to IT without plugging it into anything",
                           "هذا ما توصي به الوكالة", "This is what the agency advises", correct=True),
                    option("أوصلها بحاسبي الشخصي في البيت حتى لا أعرض جهاز العمل للخطر", "Plug it into my personal computer at home so the work device is safe",
                           "حاسبك الشخصي معرض أيضا\nوالتوصية أن تسلمها دون توصيل", "Your personal computer is exposed too\nThe advice is to hand it over unplugged"),
                    option("أرميها في سلة المهملات", "Throw it in the bin",
                           "إذا كانت تحتوي بيانات حقيقية فرميها لا يحميها\nسلمها إلى الدعم التقني", "If it holds real data throwing it away does not protect it\nHand it to IT"),
                ], situation=S("وجدت ذاكرة USB في موقف السيارات وعليها ملصق مكتوب عليه رواتب", "You found a USB drive in the car park with a label that says salaries")),
                practice(T("اختر الخطوة الصحيحة", "Choose the right step"), [
                    option("أرد على الرسالة نفسها وأسأل هل الطلب صحيح", "Reply to the same email and ask whether the request is genuine",
                           "إذا كانت الرسالة مزيفة فالرد يصل إلى المحتال نفسه\nالتحقق يكون بقناة أخرى", "If the email is fake your reply goes to the fraudster\nCheck through another channel"),
                    option("أحول المبلغ لأن الطلب من المدير وعاجل", "Make the transfer because it is from the manager and urgent",
                           "العجلة وتغيير الحساب علامتان تستحقان التحقق قبل أي تحويل", "Urgency and a changed account are both reasons to check before any transfer"),
                    option("أتصل بمديري على رقمه المعروف للتأكد قبل أي إجراء", "Call my manager on the number I know to confirm before doing anything",
                           "هذا هو التحقق بقناة أخرى الذي يوصي به المركز الوطني", "This is the check through another channel that the national centre advises", correct=True),
                    option("أحذف الرسالة وأنسى الأمر", "Delete the email and forget about it",
                           "الحذف دون إبلاغ يترك زملاءك معرضين للرسالة نفسها\nأبلغ عنها", "Deleting without reporting leaves colleagues exposed to the same email\nReport it"),
                ], situation=S("وصلتك رسالة تبدو من مديرك تطلب تحويل دفعة عاجلة لمورد جديد إلى حساب مختلف عن المعتاد",
                               "You receive an email that looks like it is from your manager asking for an urgent payment to a new supplier at a different account from usual")),
                sources(NCSC_PHISH, CISA_USB),
            ),
        ),
        module(T("التقييم الختامي", "Final assessment"),
            lesson(T("مواقف من يوم العمل", "Situations from a working day"),
                text("""عشرة مواقف تجمع ما تعلمته
لكل موقف ثلاث محاولات
تحتاج إلى ثماني إجابات صحيحة من عشر على الأقل""",
                     """Ten situations that bring the course together
You have three attempts at each
You need at least eight correct answers out of ten"""),
                question(T("اختر الطريقة المناسبة", "Choose the suitable way"), [
                    option("أرش المنظف عليها مباشرة", "Spray cleaner straight onto it", "لا ترش أي سائل على الجهاز مباشرة", "Never spray liquid straight onto a device"),
                    option("أطفئه وأفصله ثم أمسحها بقماش ناعم", "Turn it off and unplug it then wipe it with a soft cloth",
                           "هذا ما تتفق عليه Apple وDell", "This is what Apple and Dell agree on", correct=True),
                    option("أمسحها والجهاز يعمل", "Wipe it with the device on", "أطفئ الجهاز وافصله أولا", "Turn the device off and unplug it first"),
                    option("أستخدم منشفة ورقية مبللة جيدا", "Use a well soaked paper towel",
                           "المناشف الورقية مما تحذر منه Apple\nوالبلل الزائد قد يدخل الفتحات", "Apple lists paper towels among things to avoid\nAnd too much moisture can get into openings"),
                ], situation=S("تريد تنظيف لوحة مفاتيح حاسبك المحمول", "You want to clean your laptop keyboard"), attempts=3),
                question(T("اختر ما تفعله", "Choose what you do"), [
                    option("أتركه في صندوق السيارة لأنه مخفي", "Leave it in the boot because it is out of sight",
                           "تذكر Dell السيارة وصندوقها بالاسم\nالحرارة تؤذي الجهاز والحقيبة تغري اللصوص", "Dell names the car and its boot\nHeat harms the device and the bag tempts thieves"),
                    option("آخذه معي ولا أتركه في السيارة", "Take it with me and not leave it in the car",
                           "هكذا تحميه من الحرارة ومن السرقة", "That protects it from heat and from theft", correct=True),
                    option("أتركه على المقعد مغطى بسترة", "Leave it on the seat under a jacket",
                           "الغطاء لا يمنع الحرارة داخل السيارة", "A cover does not keep the heat out inside the car"),
                    option("أتركه يعمل في السيارة ليكمل التحديث", "Leave it running in the car to finish an update",
                           "التشغيل في سيارة حارة يزيد الحرارة", "Running it in a hot car adds even more heat"),
                ], situation=S("أنت في طريقك بالسيارة إلى اجتماع وستتوقف لتناول الغداء ساعة\nالجو حار", "You are driving to a meeting and will stop for lunch for an hour\nThe weather is hot"),
                   attempts=3),
                question(T("اختر الخطوة الصحيحة", "Choose the right step"), [
                    option("أشغله فورا لأنه كان مطفأ", "Turn it on at once because it was off", "التكاثف قد يكون تكون عليه", "Condensation may have formed on it"),
                    option("أضعه أمام مكيف الهواء ليبرد أسرع", "Put it in front of the air conditioning to cool it faster",
                           "التغير السريع في الحرارة هو ما تحذر منه Dell", "A sudden change in temperature is exactly what Dell warns about"),
                    option("أتركه حتى يعتاد حرارة المكتب ثم أشغله", "Let it adjust to the office temperature and then turn it on",
                           "يسمح ذلك بتبخر أي تكاثف كما تذكر Dell", "That lets any condensation evaporate as Dell says", correct=True),
                    option("أشغله وأضعه على السجاد حتى يدفأ", "Turn it on and put it on the carpet to warm up",
                           "التشغيل المبكر خطر والسجاد يسد التهوية", "Turning it on early is the risk and the carpet blocks the vents"),
                ], situation=S("وصلت إلى المكتب البارد بعد ساعات في مكان خارجي شديد الحرارة والحاسب في حقيبتك",
                               "You arrive at a cold office after hours outdoors in strong heat with the laptop in your bag"), attempts=3),
                question(T("اختر كل ممارسة صحيحة مع الشاحن", "Select every correct practice with the charger"), [
                    option("استخدام المحول المعتمد للجهاز", "Using the adapter approved for the device", "توصية Dell", "Dell advice", correct=True),
                    option("تشغيل المحول داخل حقيبة الحمل", "Running the adapter inside the carrying case", "تحذر Dell من ذلك لأنه يقلل التبريد", "Dell warns against it because it reduces cooling"),
                    option("سحب القابس لا السلك عند الفصل", "Pulling the plug and not the cable when unplugging", "يحمي السلك من الانقطاع", "It keeps the cable from breaking", correct=True),
                    option("إبعاد الكابل عن ممر الناس", "Keeping the cable out of walkways", "يمنع التعثر", "It prevents trips", correct=True),
                    option("تغطية المحول بالأوراق لحمايته من الغبار", "Covering the adapter with papers to keep dust off", "التغطية تقلل التبريد", "Covering it reduces cooling"),
                ], mode="multiple", attempts=3),
                question(T("اختر النصيحة الصحيحة", "Choose the right advice"), [
                    option("يطبقها لأن البطاريات كلها متشابهة", "Apply it because all batteries are the same",
                           "توصيات البطارية تختلف بين الشركات", "Battery advice differs between makers"),
                    option("يرجع إلى توصية الشركة المصنعة لهاتفه", "Check the advice of the maker of the phone",
                           "كل شركة أعلم بأجهزتها", "Each maker knows its own devices", correct=True),
                    option("يطبق توصية Apple لأنها الأشهر", "Apply the Apple advice because it is the best known",
                           "الشهرة لا تجعل التوصية مناسبة لجهاز شركة أخرى", "Being well known does not make the advice right for a device from another maker"),
                    option("يترك الهاتف موصولا بالشاحن دائما", "Keep the phone on the charger all the time",
                           "هذه ليست توصية من أي من المصدرين", "Neither source recommends this"),
                ], situation=S("قرأ زميل توصية Dell لحواسبها المحمولة بإعادة التوصيل عند 50 بالمئة\nويريد تطبيقها على هاتفه من شركة أخرى",
                               "A colleague read the Dell laptop advice to plug in again at 50 percent\nThey want to apply it to a phone from another maker"), attempts=3),
                question(T("اختر الخطوة التي تبدأ بها", "Choose where you start"), [
                    option("تثبيت برنامج تسريع من الإنترنت", "Installing a speed up program from the internet", "قرار تقني وقد يكون خطرا", "An IT decision and possibly risky"),
                    option("حذف ملفات من مجلد النظام", "Deleting files from the system folder", "قد يتوقف الجهاز عن العمل", "The device may stop working"),
                    option("إغلاق البرامج والتبويبات غير المستخدمة ثم إعادة التشغيل", "Closing unused programs and tabs and then restarting",
                           "أبسط خطوات Microsoft وأولها", "The simplest and first Microsoft steps", correct=True),
                    option("طلب جهاز جديد فورا", "Asking for a new device straight away", "ابدأ بالخطوات البسيطة أولا", "Start with the simple steps first"),
                ], situation=S("الحاسب بطيء ولا تعرف السبب", "The computer is slow and you do not know why"), attempts=3),
                question(T("اختر التصرف المناسب", "Choose the suitable action"), [
                    option("أؤجله إلى الشهر القادم", "Put it off until next month", "يوصي المركز الوطني بالتثبيت خلال أيام قليلة", "The national centre advises installing within a few days"),
                    option("أكمل عملي ثم أعيد تشغيل المتصفح اليوم ليثبت التحديث", "Finish my work and restart the browser today so the update installs",
                           "تثبيت سريع دون تعطيل العمل", "A prompt install without disrupting work", correct=True),
                    option("أوقف التحديثات التلقائية", "Turn off automatic updates", "يوصي المركز بإبقائها مفعلة", "The centre advises keeping them on"),
                    option("أتجاهله لأن المتصفح يعمل جيدا", "Ignore it because the browser works fine",
                           "التحديثات تصلح مشكلات قد لا تراها", "Updates fix problems you may not see"),
                ], situation=S("ظهر إشعار بتحديث للمتصفح وأنت في منتصف يوم مزدحم", "A browser update notice appears in the middle of a busy day"), attempts=3),
                question(T("اختر الخطوة الصحيحة", "Choose the right step"), [
                    option("أفك غطاء الطابعة بمفك لأبحث في الداخل", "Unscrew the printer cover to look inside",
                           "لا تفتح الجهاز\nهذا عمل المختصين", "Do not open the device\nThat is work for specialists"),
                    option("أضيف ورقا أكثر في الدرج", "Add more paper to the tray", "الامتلاء الزائد قد يسبب انحشارا", "Overfilling can cause jams"),
                    option("أتبع خطوات شاشة الطابعة ودليل طرازها فقد يكون الانحشار وهميا ويحله إعادة الضبط",
                           "Follow the printer screen and its model guide since the jam may be false and a reset may clear it",
                           "تذكر HP أن الانحشار قد يكون وهميا وتشرح إعادة الضبط في صفحة كل طراز", "HP notes a jam can be false and explains the reset on each model page",
                           correct=True),
                    option("أهز الطابعة بلطف ليتحرك الورق", "Shake the printer gently to move the paper", "قد يتلف الطابعة ولا يحل شيئا", "It can damage the printer and solves nothing"),
                ], situation=S("الطابعة تعرض رسالة انحشار ورق لكنك لا ترى أي ورقة عالقة", "The printer shows a paper jam message but you cannot see any stuck paper"),
                   attempts=3),
                question(T("اختر اختصار قفل الشاشة في Windows", "Choose the shortcut that locks the screen in Windows"), [
                    option("مفتاح Windows مع D", "The Windows key with D", "يعرض سطح المكتب ويخفيه ولا يقفل الجهاز", "It shows and hides the desktop and does not lock"),
                    option("Alt مع F4", "Alt with F4", "يغلق التطبيق النشط", "It closes the active app"),
                    option("Ctrl مع Shift مع Esc", "Ctrl with Shift with Esc", "يفتح مدير المهام", "It opens Task Manager"),
                    option("مفتاح Windows مع L", "The Windows key with L", "يقفل الجهاز كما تذكر Microsoft", "It locks the PC as Microsoft states", correct=True),
                ], attempts=3),
                question(T("اختر ما تفعله الآن", "Choose what you do now"), [
                    option("أسكت حتى لا ألام", "Say nothing so I do not get blamed",
                           "يوصي المركز الوطني بالإبلاغ ويذكر أن الإبلاغ لا ينبغي أن يقابل بالعقاب", "The national centre advises reporting and says reporting should not be punished"),
                    option("أبلغ فورا عبر القناة المعتمدة أو الدعم التقني وأذكر ما فعلت", "Report it straight away through the agreed channel or IT and say what I did",
                           "الإبلاغ السريع يحمي جهازك وزملاءك", "A quick report protects your device and your colleagues", correct=True),
                    option("أحذف الرسالة وأكمل عملي", "Delete the email and carry on", "المشكلة قد تبقى دون أن تراها", "The problem may remain without you seeing it"),
                    option("أغير كلمة المرور ولا أخبر أحدا", "Change my password and tell no one",
                           "قد يساعد التغيير لكن الدعم التقني يحتاج أن يعرف ليحمي الآخرين", "Changing it may help but IT needs to know to protect others"),
                ], situation=S("ضغطت على رابط في رسالة ثم شككت في أنها مزيفة", "You clicked a link in an email and then suspected it was fake"), attempts=3),
            ),
        ),
    ],
}
