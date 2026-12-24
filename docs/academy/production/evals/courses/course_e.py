# Security awareness and checking before acting. Read with build.py. For employees with no technical background.
# Every visible line is written without punctuation on purpose. Sources were read on 23 December 2026 (docs/academy/24).

NCSC_SPOT = ("How to spot a scam email text message or call", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
             "https://www.ncsc.gov.uk/collection/phishing-scams/spot-scams", "روجع 5 سبتمبر 2022 واطلع عليه 23 ديسمبر 2026", "Reviewed 5 September 2022 and accessed 23 December 2026")
NCSC_PHISHING = ("Phishing scams how to spot and report them", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                 "https://www.ncsc.gov.uk/collection/phishing-scams", "روجع 5 سبتمبر 2022 واطلع عليه 23 ديسمبر 2026", "Reviewed 5 September 2022 and accessed 23 December 2026")
CISA_PHISHING = ("Know how to spot phishing", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
                 "https://www.cisa.gov/secure-our-world/recognize-and-report-phishing")
NIST = ("Phishing", "المعهد الوطني للمعايير والتقنية الأمريكي NIST", "US National Institute of Standards and Technology NIST",
        "https://www.nist.gov/itl/smallbusinesscyber/guidance-topic/phishing", "آخر تحديث 16 أكتوبر 2026 واطلع عليه 23 ديسمبر 2026", "Updated 16 October 2026 and accessed 23 December 2026")
NCSC_WORDS = ("Three random words or thinkrandom", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
              "https://www.ncsc.gov.uk/blog-post/three-random-words-or-thinkrandom-0", "عدل 22 يونيو 2026 واطلع عليه 23 ديسمبر 2026", "Updated 22 June 2026 and accessed 23 December 2026")
CISA_PASSWORDS = ("Use strong passwords", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
                  "https://www.cisa.gov/secure-our-world/use-strong-passwords")
CISA_MFA = ("Protect your accounts with MFA", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
            "https://www.cisa.gov/secure-our-world/turn-mfa")
NCSC_TIPS = ("Top tips for staying secure online", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
             "https://www.ncsc.gov.uk/collection/top-tips-for-staying-secure-online", "نشر 1 ديسمبر 2026 واطلع عليه 23 ديسمبر 2026", "Published 1 December 2026 and accessed 23 December 2026")
CISA_UPDATES = ("Keep your devices up to date", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
                "https://www.cisa.gov/secure-our-world/update-software")

PROGRAM = {
    "title": T("الوعي الأمني", "Security Awareness"),
    "summary": T("""كيف تتعرف على الرسائل والطلبات المريبة وتتحقق منها قبل أن تتصرف
وكيف تحمي حساباتك وأجهزتك وماذا تفعل إذا شككت في شيء""",
                 """How to recognise suspicious messages and requests and check them before you act
How to protect your accounts and devices and what to do if something seems wrong"""),
    "goal": T("""أن تتوقف أمام الرسالة أو الطلب غير المعتاد وتتحقق منه بالطريقة الصحيحة
وأن تحمي حساباتك بكلمات مرور قوية والتحقق متعدد العوامل
وأن تعرف ما تفعله إذا شككت أنك تعرضت للاحتيال""",
              """Pause at an unusual message or request and check it the right way
Protect your accounts with strong passwords and multi factor authentication
Know what to do if you think you have been scammed"""),
    "audience": T("كل موظف يستخدم البريد أو الهاتف أو حسابات العمل دون الحاجة إلى خلفية تقنية",
                  "Every employee who uses email or a phone or work accounts with no technical background needed"),
    "purpose": "", "minutes": None, "pass_mark": 75, "cover": "relay", "certificate": True,
    "modules": [
        module(T("الرسائل والطلبات غير المعتادة", "Unusual messages and requests"),
            lesson(T("علامات الرسالة المريبة", "Signs of a suspicious message"),
                text("""المحتال يتظاهر غالبا بأنه شخص أو جهة تثق بها ويصلك بالبريد أو الرسائل النصية أو الهاتف أو وسائل التواصل
والأخطاء الإملائية لم تعد علامة يعتمد عليها لأن الرسائل الاحتيالية أصبحت أكثر إتقانا
وقد يستخدم المحتال معلومات عنك منشورة على الإنترنت ليجعل رسالته مقنعة""",
                     """Scammers usually pretend to be someone or an organisation you trust and reach you by email or text or phone or social media
Spelling mistakes are no longer a reliable sign because scams have become more polished
A scammer may use information about you that is online to make the message convincing"""),
                details(("السلطة", "Authority", "هل تدعي الرسالة أنها من جهة رسمية أو من شخص في موقع مسؤولية", "Does it claim to come from an official body or someone senior"),
                        ("الاستعجال", "Urgency", "هل يطلب منك التصرف خلال وقت قصير", "Are you told to act within a short time"),
                        ("العاطفة", "Emotion", "هل تحاول الرسالة إثارة الخوف أو القلق أو الفضول", "Does it try to make you afraid or worried or curious"),
                        ("الندرة", "Scarcity", "هل تعرض شيئا محدودا أو فرصة لن تتكرر", "Does it offer something limited or a chance that will not come again"),
                        ("الأحداث الجارية", "Current events", "هل تستغل خبرا أو مناسبة يتحدث عنها الناس الآن", "Does it use news or an event people are talking about")),
                notice("""ومن العلامات أيضا طلب معلومات شخصية أو مالية والروابط المختصرة والعناوين التي تختلف حرفا عن العنوان الصحيح""",
                       """Other signs are requests for personal or financial details and shortened links and addresses that differ by a letter from the real one"""),
                practice(T("ما العلامة الأوضح في هذه الرسالة", "What is the clearest sign in this message"), [
                    option("الاستعجال وطلب البيانات عبر رابط", "The urgency and the request for details through a link",
                           "الضغط بوقت قصير وطلب البيانات من علامات الاحتيال", "Time pressure and a request for details are signs of a scam", correct=True),
                    option("لا شيء فالرسالة مكتوبة بلغة سليمة", "Nothing because the language is correct",
                           "اللغة السليمة لم تعد دليلا على أن الرسالة آمنة", "Good language no longer shows a message is safe"),
                    option("طول الرسالة", "How long the message is",
                           "الطول ليس من العلامات المذكورة", "Length is not one of the signs"),
                ], situation=S("وصلتك رسالة تقول إن حسابك سيغلق خلال ساعة إن لم تؤكد بياناتك عبر رابط مرفق",
                               "A message says your account will close within an hour unless you confirm your details through a link")),
                sources(NCSC_SPOT, NCSC_PHISHING, CISA_PHISHING),
            ),
            lesson(T("تحقق قبل أن تتصرف", "Check before you act"),
                text("""إذا أثارت رسالة أو مكالمة شكك فتوقف واقطع التواصل وتأمل لغة الرسالة
ثم تحقق بنفسك من الجهة التي تدعي الرسالة أنها منها""",
                     """If a message or call makes you suspicious stop and break the contact and look at the language it uses
Then check for yourself with the organisation it claims to come from"""),
                steps("""لا تستخدم الأرقام أو العناوين أو الروابط الموجودة في الرسالة نفسها
تواصل مع الجهة مباشرة ببيانات تعرفها أو من موقعها الرسمي
في المكالمة المريبة أنه المكالمة واتصل بالجهة من رقمها الرسمي المطبوع على البطاقة أو كشف الحساب
إذا كان الطلب عاجلا فتوقف وتحقق منه قبل أي إجراء""",
                      """Do not use the numbers or addresses or links in the message itself
Contact the organisation directly with details you already know or from its official website
On a suspicious call hang up and call back on the official number printed on your card or statement
If a request is urgent stop and verify it before doing anything"""),
                practice(T("ما التصرف الصحيح", "What is the right thing to do"), [
                    option("أنهي المكالمة وأتصل بالبنك من رقمه الرسمي", "Hang up and call the bank on its official number",
                           "هكذا تتحقق دون الاعتماد على المتصل", "That way you check without relying on the caller", correct=True),
                    option("أعطيه الرمز لأنه يعرف اسمي", "Give the code because the caller knows my name",
                           "معرفة اسمك لا تثبت هويته", "Knowing your name does not prove who they are"),
                    option("أطلب منه رقما أعاود الاتصال عليه", "Ask the caller for a number to call back",
                           "الرقم الذي يعطيك إياه قد يكون رقمه هو", "The number they give may be their own"),
                ], situation=S("اتصل بك شخص يقول إنه من البنك ويطلب رمزا وصلك في رسالة نصية لتأكيد هويتك",
                               "Someone calls saying they are from your bank and asks for a code sent to you by text to confirm who you are")),
                sources(NCSC_SPOT, NIST),
            ),
            lesson(T("الروابط والمرفقات", "Links and attachments"),
                text("""تعامل بحذر مع كل رابط ومرفق
ولا يقتصر الاحتيال على البريد فقد يصل برسالة نصية أو مكالمة أو عبر وسائل التواصل
وإذا بدت الرسالة مريبة فالأرجح أنها احتيال""",
                     """Treat every link and attachment with care
Scams do not only come by email but also by text and phone and social media
If a message looks suspicious it is probably a scam"""),
                steps("""لا ترد على الرسالة المريبة ولا تضغط أي رابط أو مرفق فيها ولا حتى رابط إلغاء الاشتراك
أبلغ عنها من خيار الإبلاغ القريب من عنوان المرسل أو زر الإبلاغ عن الرسائل غير المرغوب فيها
احذف الرسالة بعد الإبلاغ
إن لم تكن متأكدا فتواصل مع الجهة من موقعها الرسمي أو مع الشخص بطريقة أخرى""",
                      """Do not reply to a suspicious message or open any link or attachment in it including an unsubscribe link
Report it with the report option next to the sender address or the report spam button
Delete the message after reporting it
If you are unsure contact the organisation through its official website or reach the person another way"""),
                practice(T("ما الأفضل", "What is best"), [
                    option("لا أفتح المرفق وأبلغ عن الرسالة ثم أحذفها", "Leave the attachment closed and report the message then delete it",
                           "هذا ما توصي به الإرشادات", "That is what the guidance recommends", correct=True),
                    option("أفتح المرفق لأعرف قيمة الفاتورة", "Open the attachment to see the amount",
                           "المرفق غير المتوقع قد يحمل برنامجا ضارا", "An unexpected attachment may carry harmful software"),
                    option("أرد على المرسل لأسأله", "Reply to the sender to ask",
                           "لا ترد على الرسالة المريبة", "Do not reply to a suspicious message"),
                ], situation=S("وصلتك رسالة لم تتوقعها فيها مرفق بعنوان فاتورة غير مدفوعة",
                               "You receive an unexpected message with an attachment called unpaid invoice")),
                sources(CISA_PHISHING, NIST),
            ),
        ),
        module(T("حماية حساباتك", "Protecting your accounts"),
            lesson(T("كلمات المرور", "Passwords"),
                text("""كلمة المرور السهلة مثل قفل الباب وترك المفتاح فيه
والكلمات الشائعة وأسماء أفراد العائلة والحيوانات الأليفة وتواريخ الميلاد يسهل تخمينها""",
                     """An easy password is like locking the door and leaving the key in it
Common words and the names of family members or pets and birthdays are easy to guess"""),
                steps("""استخدم كلمة مرور مختلفة لكل حساب مهم وخاصة البريد
اجعلها طويلة مثل ثلاث كلمات عشوائية أو عبارة من أربع إلى سبع كلمات لا رابط بينها
يمكنك الاستعانة بمدير كلمات مرور ينشئ كلمات قوية ويحفظها ويملؤها عنك
عندها تحتاج إلى تذكر كلمة مرور قوية واحدة هي كلمة مرور المدير نفسه""",
                      """Use a different password for each important account and especially for email
Make it long such as three random words or a phrase of four to seven unrelated words
A password manager can create strong passwords and store them and fill them in for you
Then you only need to remember one strong password for the manager itself"""),
                practice(T("أي اختيار أقوى", "Which choice is stronger"), [
                    option("ثلاث كلمات عشوائية لا علاقة لها بك", "Three random words with no link to you",
                           "هذه طريقة يوصي بها المركز البريطاني", "This is a method the UK centre recommends", correct=True),
                    option("اسم ابنك وسنة ميلاده", "Your child name and birth year",
                           "المعلومات الشخصية يسهل تخمينها", "Personal details are easy to guess"),
                    option("كلمة مرور حسابك الآخر نفسها", "The same password as another account",
                           "الأفضل كلمة مرور مختلفة لكل حساب مهم", "Use a different password for each important account"),
                ], situation=S("تريد اختيار كلمة مرور جديدة لبريد العمل", "You want a new password for your work email")),
                sources(NCSC_WORDS, CISA_PASSWORDS, NCSC_TIPS),
            ),
            lesson(T("التحقق متعدد العوامل", "Multi factor authentication"),
                text("""التحقق متعدد العوامل يطلب طريقتين أو أكثر لإثبات أنك صاحب الحساب
فلا تكفي كلمة المرور وحدها إذا سرقت
وقد يسمى التحقق بخطوتين أو المصادقة الثنائية""",
                     """Multi factor authentication asks for two or more ways to prove the account is yours
So a stolen password alone is not enough
It may be called two step verification or two factor authentication"""),
                steps("""افتح إعدادات الأمان في الحساب وابحث عن خيار التحقق بخطوتين
اختر طريقة مثل رمز يصلك برسالة أو بريد أو تطبيق مصادقة يتغير رمزه كل 30 إلى 60 ثانية أو بصمة الإصبع أو الوجه
فعله في كل حساب أو تطبيق يتيحه وخاصة البريد""",
                      """Open the account security settings and look for two step verification
Choose a method such as a code by text or email or an authenticator app whose code changes every 30 to 60 seconds or a fingerprint or face
Turn it on for every account or app that offers it and especially email"""),
                practice(T("ما الصحيح", "What is right"), [
                    option("التحقق بخطوتين يحمي الحساب حتى لو سرقت كلمة المرور", "It protects the account even if the password is stolen",
                           "هذه فائدته الأساسية", "That is its main benefit", correct=True),
                    option("كلمة المرور القوية تغني عنه", "A strong password makes it unnecessary",
                           "كلمة المرور قد تسرق مهما كانت قوية", "Any password can be stolen however strong"),
                    option("لا يفيد إلا في الحسابات البنكية", "It only helps for bank accounts",
                           "يوصى بتفعيله في كل حساب يتيحه", "Turn it on for every account that offers it"),
                ], situation=S("زميلك يقول إن كلمة مروره قوية جدا ولا حاجة إلى التحقق بخطوتين",
                               "A colleague says their password is very strong so they do not need two step verification")),
                sources(CISA_MFA, NCSC_TIPS),
            ),
        ),
        module(T("حين تشك في شيء", "When something seems wrong"),
            lesson(T("إذا شككت أنك تعرضت للاحتيال", "If you think you have been scammed"),
                text("""إذا شككت أنك تعرضت للاحتيال فتصرف فورا
والإبلاغ عن الرسالة الاحتيالية لا يستغرق إلا دقيقة""",
                     """If you think you have been scammed act straight away
Reporting a scam message only takes a minute"""),
                steps("""غير فورا كلمة مرور أي حساب تأثر
إن تأثر حساب مالي فتواصل مع قسم الاحتيال في البنك
اتبع إجراء الإبلاغ المعتمد في شركتك وأبلغ الجهة المعنية فيها
أبلغ عن الرسالة نفسها من خيار الإبلاغ في البريد""",
                      """Change the password of any affected account straight away
If a financial account is affected contact the fraud department of your bank
Follow your company approved reporting procedure and tell the people it names
Report the message itself with the report option in your email"""),
                practice(T("ما أول ما تفعله", "What do you do first"), [
                    option("أغير كلمة مرور البريد فورا ثم أبلغ وفق إجراء الشركة", "Change the email password at once then report it as the company asks",
                           "تغيير كلمة المرور والإبلاغ يحدان من الضرر", "Changing the password and reporting limit the harm", correct=True),
                    option("أحذف الرسالة وأنسى الأمر", "Delete the message and forget it",
                           "كلمة المرور أصبحت عند المحتال", "The scammer now has the password"),
                    option("أنتظر لأرى هل يحدث شيء", "Wait to see whether anything happens",
                           "التأخير يمنح المحتال وقتا", "Waiting gives the scammer time"),
                ], situation=S("ضغطت رابطا في رسالة ثم انتبهت أنها احتيالية وأدخلت فيها كلمة مرور بريدك",
                               "You clicked a link in a message then realised it was a scam after typing your email password")),
                sources(NIST, NCSC_PHISHING, CISA_PHISHING),
            ),
            lesson(T("تحديث الأجهزة جزء من الأمان", "Updates are part of security"),
                text("""التحديثات تسد ثغرات يستغلها المحتالون والبرامج الضارة
وتحديث البرامج أفضل دفاع ضد البرامج التي تسجل ما تكتبه على لوحة المفاتيح""",
                     """Updates close weaknesses that scammers and harmful software use
Keeping software up to date is the best defence against software that records what you type"""),
                steps("""ثبت جميع التحديثات وخاصة تحديثات المتصفح وبرنامج مكافحة الفيروسات
ثبتها في أقرب وقت ممكن وخاصة الحرجة منها
فعل التحديث التلقائي من إعدادات الجهاز""",
                      """Install all updates and especially those for your browser and antivirus
Install them as soon as you can and critical ones first
Turn on automatic updates in the device settings"""),
                practice(T("لماذا يهم تثبيتها", "Why does installing them matter"), [
                    option("لأن كثيرا منها يعالج ثغرات أمنية", "Because many of them fix security weaknesses",
                           "التحديثات جزء أساسي من الحماية", "Updates are a core part of protection", correct=True),
                    option("لأنها تغير الشكل فقط", "Because they only change the look",
                           "كثير من التحديثات أمنية", "Many updates are about security"),
                    option("لا يهم ما دام المتصفح يعمل", "It does not matter while the browser works",
                           "قد يعمل المتصفح وفيه ثغرة", "A browser can work and still have a weakness"),
                ], situation=S("تراكمت لديك تحديثات المتصفح لأنك تؤجلها", "Browser updates have piled up because you keep putting them off")),
                sources(CISA_UPDATES, NCSC_WORDS),
            ),
        ),
        module(T("التقييم الختامي", "Final assessment"),
            lesson(T("مواقف جديدة من العمل", "New situations at work"),
                text("""ستة مواقف لم ترد في الدروس
لكل موقف محاولة واحدة وتحتاج إلى خمس إجابات صحيحة لإكمال الدورة""",
                     """Six situations that did not appear in the lessons
Each has one attempt and you need five right answers to complete the course"""),
                question(T("ما الذي تفعله قبل أي تحويل", "What do you do before any transfer"), [
                    option("أنفذ التحويل لأن الرسالة جاءت من بريد المدير الرسمي", "Make the transfer because it came from the manager official email",
                           "عنوان البريد قد ينتحل والطلب العاجل من صاحب سلطة علامة تستدعي التحقق", "An address can be faked and an urgent request from someone senior is a reason to check"),
                    option("أتصل بالمدير على رقمه المعروف لدي", "Call the manager on the number I already have",
                           "التحقق عبر قناة تعرفها أنت يكشف الطلب المزيف قبل أن يقع الضرر", "Checking through a channel you know exposes a fake request before harm is done", correct=True),
                    option("أرد على الرسالة وأطلب تأكيدا مكتوبا", "Reply and ask for written confirmation",
                           "الرد يذهب إلى من أرسل الرسالة فإن كان محتالا أكد لك طلبه", "A reply goes to whoever sent it and a scammer will simply confirm"),
                ], explanation=S("السلطة والاستعجال من علامات الاحتيال\nوالتحقق يكون عبر قناة مستقلة عن الرسالة", "Authority and urgency are signs of a scam\nChecking uses a channel independent of the message"),
                   situation=S("وصلتك قبل نهاية الدوام رسالة من بريد مديرك يطلب تحويل مبلغ لمورد جديد اليوم ويقول إنه في اجتماع ولا يستطيع الرد على الهاتف",
                               "Just before the end of the day an email from your manager asks you to pay a new supplier today and says they are in a meeting and cannot take calls"), attempts=1),
                question(T("أي كلمة مرور تختار", "Which password do you choose"), [
                    option("كلمة مرور بريدي الحالية مع رقم جديد في آخرها", "My current email password with a new number at the end",
                           "إذا تسربت إحداهما سهل تخمين الأخرى والأفضل كلمة مختلفة لكل حساب مهم", "If one leaks the other is easy to guess and each important account needs its own"),
                    option("اسم الشركة وسنة تأسيسها", "The company name and the year it was founded",
                           "المعلومات المعروفة عن الشركة يسهل تخمينها", "Facts known about the company are easy to guess"),
                    option("ثلاث كلمات عشوائية لم أستخدمها من قبل", "Three random words I have never used",
                           "الطول والعشوائية وعدم التكرار تجعل التخمين صعبا", "Length and randomness and no reuse make guessing hard", correct=True),
                ], explanation=S("كلمة المرور القوية طويلة وعشوائية ولا تتكرر بين الحسابات المهمة", "A strong password is long and random and not reused across important accounts"),
                   situation=S("طلب منك نظام جديد في العمل إنشاء كلمة مرور لحسابك فيه", "A new system at work asks you to create a password for your account"), attempts=1),
                question(T("بماذا تنصحه", "What do you advise"), [
                    option("يفعله لأنه يحمي الحساب حتى لو سرقت كلمة المرور", "Turn it on because it protects the account even if the password is stolen",
                           "كلمة المرور وحدها لا تكفي إذا سرقت", "A password alone is not enough once stolen", correct=True),
                    option("لا داعي له ما دامت كلمة مروره طويلة", "No need while the password is long",
                           "كلمة المرور الطويلة قد تسرق أيضا", "A long password can be stolen too"),
                    option("يكفي تفعيله في بريده وحده", "Turning it on for email alone is enough",
                           "يوصى بتفعيله في كل حساب يتيحه", "Turn it on for every account that offers it"),
                ], explanation=S("التحقق متعدد العوامل يضيف طريقة ثانية لإثبات الهوية", "Multi factor authentication adds a second way to prove identity"),
                   situation=S("زميل يدير حساب الشركة في إحدى منصات التواصل ويسأل هل يفعل التحقق بخطوتين فيه", "A colleague runs the company account on a social platform and asks whether to turn on two step verification"), attempts=1),
                question(T("ما أول ما تفعله", "What do you do first"), [
                    option("أحذف الرسالة وأراقب الحساب في الأيام القادمة", "Delete the message and watch the account over the next days",
                           "المحتال يملك كلمة المرور الآن والمراقبة لا توقفه", "The scammer has the password now and watching does not stop them"),
                    option("أغير كلمة المرور فورا ثم أبلغ وفق إجراء الشركة", "Change the password at once then report it as the company asks",
                           "تغيير كلمة المرور يقطع الطريق والإبلاغ يحد من الضرر", "Changing the password shuts the door and reporting limits the harm", correct=True),
                    option("أنتظر حتى أتأكد أن شيئا حدث فعلا", "Wait until I am sure something happened",
                           "الانتظار يمنح المحتال وقتا", "Waiting gives the scammer time"),
                ], explanation=S("كل دقيقة تمر وكلمة المرور عند المحتال تزيد الضرر", "Every minute the scammer holds the password adds to the harm"),
                   situation=S("أدخلت كلمة مرور حساب العمل في صفحة وصلتك في رسالة ثم لاحظت أن عنوان الصفحة يختلف بحرف عن العنوان الصحيح", "You typed your work password into a page from a message then noticed its address differs by one letter from the real one"), attempts=1),
                question(T("ما التصرف المناسب", "What is the right thing to do"), [
                    option("أضغط الرابط لأتأكد هل الشحنة لي", "Open the link to see whether the parcel is mine",
                           "الرابط في الرسالة المريبة قد يقودك إلى صفحة احتيالية", "A link in a suspicious message may lead to a scam page"),
                    option("أرد على الرسالة وأطلب إيقاف الرسائل", "Reply and ask them to stop the messages",
                           "الرد يؤكد للمرسل أن الرقم مستخدم", "A reply confirms to the sender that the number is in use"),
                    option("لا أضغط الرابط وأبلغ عن الرسالة ثم أحذفها", "Leave the link and report the message then delete it",
                           "هذا يحميك ويساعد في إيقاف الرسائل الاحتيالية", "That protects you and helps stop scam messages", correct=True),
                ], explanation=S("الرسالة غير المتوقعة التي تطلب ضغط رابط علامة احتيال شائعة", "An unexpected message asking you to open a link is a common sign of a scam"),
                   situation=S("وصلتك على هاتف العمل رسالة نصية من رقم مجهول فيها رابط لتتبع شحنة لم تطلبها", "Your work phone gets a text from an unknown number with a link to track a parcel you did not order"), attempts=1),
                question(T("متى تثبت التحديث", "When do you install the update"), [
                    option("أؤجله إلى نهاية الشهر مع بقية التحديثات", "Leave it until the end of the month with the other updates",
                           "التحديث الحرج يسد ثغرة قد تستغل في أي وقت", "A critical update closes a weakness that can be used at any time"),
                    option("أثبته في أقرب وقت ممكن", "Install it as soon as I can",
                           "التحديثات الحرجة أولى بالتثبيت السريع", "Critical updates should be installed first and soon", correct=True),
                    option("أتجاهله لأن المتصفح يعمل جيدا", "Ignore it because the browser works fine",
                           "المتصفح قد يعمل وفيه ثغرة", "A browser can work and still have a weakness"),
                ], explanation=S("التحديثات تسد ثغرات يستغلها المحتالون", "Updates close weaknesses that scammers use"),
                   situation=S("ظهر إشعار بتحديث حرج للمتصفح وأنت تعد تقريرا مطلوبا اليوم", "A notice for a critical browser update appears while you prepare a report due today"), attempts=1),
                sources(NCSC_SPOT, NIST, CISA_PHISHING, NCSC_WORDS, CISA_MFA, CISA_UPDATES),
            ),
        ),
    ],
}
