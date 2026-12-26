# Security awareness, version 3: the next version of the published course of the same title (the Arabic title must not
# change: build.py finds the live course by it). Rewritten on 25 December 2026 from security_awareness_v2.py for the
# creative refoundation: each lesson has a personality chosen from its objective, the learner commits before the lesson
# explains (practice questions followed by reveals, and two branching scenarios), and each lesson ends on an idea worth
# keeping with its rule as the last paragraph of the closing notice (the pause and check card reads that paragraph).
# Design, claims and scored changes: docs/academy/production/security-awareness-v3/.
# Every visible line is written without punctuation on purpose. Facts come from the evidence pack in
# docs/academy/production/security-awareness-v2/sources.md. Company facts that have no approved document (reporting
# channel, approved tools, who manages updates, payment checks) are never invented: the course says "the way your company
# approves" and gives the employee a question for a manager.
# The nine scored questions keep their situations, options, right answers, wrong-option feedback, explanations, cues,
# single attempt and the pass mark of v2; only some stems and the right-option feedback were rewritten (scored-changes.md).

SEEN_AR_V2, SEEN_EN_V2 = "اطلع عليه 24 ديسمبر 2026", "Accessed 24 December 2026"

NCSC_SPOT = ("How to spot a scam email text message or call", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
             "https://www.ncsc.gov.uk/collection/phishing-scams/spot-scams", "نشر 26 نوفمبر 2021 وروجع 5 سبتمبر 2022 واطلع عليه 24 ديسمبر 2026", "Published 26 November 2021 and reviewed 5 September 2022 and accessed 24 December 2026")
NCSC_PHISHING = ("Phishing scams how to spot and report them", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                 "https://www.ncsc.gov.uk/collection/phishing-scams", "نشر 26 نوفمبر 2021 وروجع 5 سبتمبر 2022 واطلع عليه 24 ديسمبر 2026", "Published 26 November 2021 and reviewed 5 September 2022 and accessed 24 December 2026")
CISA_PHISHING = ("Know how to spot phishing", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
                 "https://www.cisa.gov/secure-our-world/recognize-and-report-phishing", SEEN_AR_V2, SEEN_EN_V2)
NIST = ("Phishing", "المعهد الوطني للمعايير والتقنية الأمريكي NIST", "US National Institute of Standards and Technology NIST",
        "https://www.nist.gov/itl/smallbusinesscyber/guidance-topic/phishing", "أنشئ 22 أكتوبر 2021 وحدث 16 أكتوبر 2026 واطلع عليه 24 ديسمبر 2026", "Created 22 October 2021 and updated 16 October 2026 and accessed 24 December 2026")
NCSC_WORDS = ("Three random words or thinkrandom", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
              "https://www.ncsc.gov.uk/blog-post/three-random-words-or-thinkrandom-0", "نشر 27 أكتوبر 2016 واطلع عليه 24 ديسمبر 2026", "Published 27 October 2016 and accessed 24 December 2026")
CISA_PASSWORDS = ("Use strong passwords", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
                  "https://www.cisa.gov/secure-our-world/use-strong-passwords", SEEN_AR_V2, SEEN_EN_V2)
CISA_MFA = ("Protect your accounts with MFA", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
            "https://www.cisa.gov/secure-our-world/turn-mfa", SEEN_AR_V2, SEEN_EN_V2)
NCSC_TIPS = ("Top tips for staying secure online", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
             "https://www.ncsc.gov.uk/collection/top-tips-for-staying-secure-online", "نشر 1 ديسمبر 2026 واطلع عليه 24 ديسمبر 2026", "Published 1 December 2026 and accessed 24 December 2026")
CISA_UPDATES = ("Keep your devices up to date", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
                "https://www.cisa.gov/secure-our-world/update-software", SEEN_AR_V2, SEEN_EN_V2)
NCSC_ACCOUNTS = ("Top tips for staying secure online Protect your accounts", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                 "https://www.ncsc.gov.uk/collection/top-tips-for-staying-secure-online/protect-your-accounts", "نشر وروجع 1 ديسمبر 2026 واطلع عليه 24 ديسمبر 2026", "Published and reviewed 1 December 2026 and accessed 24 December 2026")
NCSC_SHARED = ("Phishing scams If you have shared sensitive information", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
               "https://www.ncsc.gov.uk/collection/phishing-scams/what-to-do", "نشر 26 نوفمبر 2021 وروجع 5 سبتمبر 2022 واطلع عليه 24 ديسمبر 2026", "Published 26 November 2021 and reviewed 5 September 2022 and accessed 24 December 2026")
NCSC_PAYMENT = ("Business payment fraud", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                "https://www.ncsc.gov.uk/section/respond-recover/business-payment-fraud", "دون تاريخ ظاهر واطلع عليه 24 ديسمبر 2026", "No date shown and accessed 24 December 2026")
FTC_CODE = ("Got a call about fraud activity on your bank account It could be a scammer", "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC",
            "https://consumer.ftc.gov/consumer-alerts/2024/06/got-call-about-fraud-activity-your-bank-account-it-could-be-scammer", "نشر 8 يوليو 2024 واطلع عليه 24 ديسمبر 2026", "Published 8 July 2024 and accessed 24 December 2026")
FTC_TECH = ("How To Spot Avoid and Report Tech Support Scams", "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC",
            "https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams", "سبتمبر 2025 واطلع عليه 24 ديسمبر 2026", "September 2025 and accessed 24 December 2026")
IC3_BEC = ("Business E mail Compromise E mail Account Compromise The 5 Billion Dollar Scam", "مركز شكاوى جرائم الإنترنت في مكتب التحقيقات الفيدرالي الأمريكي FBI IC3", "US FBI Internet Crime Complaint Center IC3",
           "https://www.ic3.gov/PSA/2017/PSA170504", "نشر 4 مايو 2017 واطلع عليه 24 ديسمبر 2026", "Published 4 May 2017 and accessed 24 December 2026")
IC3_BEC_2024 = ("Business Email Compromise The 55 Billion Dollar Scam", "مركز شكاوى جرائم الإنترنت في مكتب التحقيقات الفيدرالي الأمريكي FBI IC3", "US FBI Internet Crime Complaint Center IC3",
                "https://www.ic3.gov/PSA/2024/PSA240911", "نشر 11 سبتمبر 2024 واطلع عليه 25 ديسمبر 2026", "Published 11 September 2024 and accessed 25 December 2026")
CISA_SPIDER = ("Scattered Spider advisory AA23 320A", "وكالة الأمن السيبراني وأمن البنية التحتية الأمريكية CISA", "US Cybersecurity and Infrastructure Security Agency CISA",
               "https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-320a", "صدر 16 نوفمبر 2023 وروجع 29 يوليو 2025 واطلع عليه 24 ديسمبر 2026", "Released 16 November 2023 and revised 29 July 2025 and accessed 24 December 2026")
NCSC_END_USERS = ("Advice for end users", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                  "https://www.ncsc.gov.uk/guidance/end-user-devices-advice-end-users", "نشر وروجع 24 سبتمبر 2016 واطلع عليه 24 ديسمبر 2026", "Published and reviewed 24 September 2016 and accessed 24 December 2026")
NCSC_RECOVER = ("Recovering a hacked account", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                "https://www.ncsc.gov.uk/guidance/recovering-a-hacked-account", "نشر 17 ديسمبر 2018 وروجع 24 أغسطس 2022 واطلع عليه 24 ديسمبر 2026", "Published 17 December 2018 and reviewed 24 August 2022 and accessed 24 December 2026")
NCSC_BREACHES = ("Data breaches guidance for individuals and families", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                 "https://www.ncsc.gov.uk/guidance/data-breaches", "نشر وروجع 28 يناير 2021 واطلع عليه 24 ديسمبر 2026", "Published and reviewed 28 January 2021 and accessed 24 December 2026")
NCSC_IMPOSTER = ("How to spot scammers claiming to be from the NCSC", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
                 "https://www.ncsc.gov.uk/guidance/how-to-spot-scammers-claiming-to-be-from-the-ncsc", "نشر 30 يونيو 2023 وروجع 29 مايو 2024 واطلع عليه 24 ديسمبر 2026", "Published 30 June 2023 and reviewed 29 May 2024 and accessed 24 December 2026")
NCSC_ORG = ("Phishing attacks defending your organisation", "المركز الوطني للأمن السيبراني البريطاني NCSC", "UK National Cyber Security Centre NCSC",
            "https://www.ncsc.gov.uk/guidance/phishing", "نشر 5 فبراير 2018 وروجع 13 فبراير 2024 واطلع عليه 24 ديسمبر 2026", "Published 5 February 2018 and reviewed 13 February 2024 and accessed 24 December 2026")
FTC_PHISHING = ("How To Recognize and Avoid Phishing Scams", "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC",
                "https://consumer.ftc.gov/articles/how-recognize-and-avoid-phishing-scams", "سبتمبر 2022 واطلع عليه 24 ديسمبر 2026", "September 2022 and accessed 24 December 2026")
FTC_SMALL = ("Scams and Your Small Business A Guide for Business", "لجنة التجارة الفيدرالية الأمريكية FTC", "US Federal Trade Commission FTC",
             "https://www.ftc.gov/business-guidance/resources/scams-your-small-business-guide-business", "يوليو 2023 واطلع عليه 24 ديسمبر 2026", "July 2023 and accessed 24 December 2026")

PROGRAM = {
    "title": T("الوعي الأمني", "Security Awareness"),
    "summary": T("""لن تكشف كل رسالة احتيالية من شكلها
لكنك تستطيع أن تتحقق منها بطريق لا يتحكم فيه المحتال
وأن تعرف ماذا تفعل حين يطلب أحد رمزك أو كلمة مرورك
وماذا تفعل في الدقائق الأولى بعد الخطأ""",
                 """You will not spot every scam by how it looks
But you can check it through a route the scammer does not control
And you will know what to do when someone asks for your code or your password
And what to do in the first minutes after a mistake"""),
    "goal": T("""أن تتحقق من أي طلب غير معتاد لمال أو بيانات أو تصرف عاجل عبر قناة تعرفها أنت لا ببيانات الرسالة ولو بدا من مدير أو جهة رسمية
وألا تضغط روابط الرسالة المريبة ولا تفتح مرفقاتها ولا ترد عليها بل تبلغ عنها وتحذفها
وألا تعطي رمز تحقق أو كلمة مرور لأحد بمكالمة أو رسالة أو وجها لوجه ولو كان زميلا تعرفه
وأن تحمي حساباتك بكلمة مرور طويلة مختلفة لكل حساب مهم والتحقق متعدد العوامل حيث يتاح وفي حسابات العمل في حدود ما تعتمده شركتك
وإن وقع الخطأ أن تغير كلمة مرور الحساب المتأثر فورا وتبلغ فورا بالطريقة المعتمدة في شركتك وأن تسأل عن تلك الطريقة قبل أن تحتاجها
وأن تثبت التحديثات الأمنية في أقرب وقت وخاصة الحرجة منها وفي جهاز العمل كما تديره شركتك""",
              """Check any unusual request for money or data or urgent action through a channel you already know and not with the details in the message even when it seems to come from a manager or an official body
Do not open links or attachments in a suspicious message or reply to it but report it and delete it
Never give a verification code or a password to anyone by call or message or in person even a colleague you know
Protect your accounts with a long password that is different for each important account and with multi factor authentication where it is offered and for work accounts within what your company approves
If something goes wrong change the password of the affected account at once and report it straight away the way your company approves and ask how to report before you need to
Install security updates as soon as you can especially critical ones and on a work device follow how your company manages them"""),
    "audience": T("كل موظف يستخدم البريد أو الهاتف أو حسابات العمل دون حاجة إلى خلفية تقنية",
                  "Every employee who uses email or a phone or work accounts with no technical background needed"),
    "purpose": "", "minutes": None, "pass_mark": 75, "cover": "relay", "certificate": True,
    "modules": [
        module(T("توقف قبل أن تتصرف", "Pause before you act"),
            # Lesson 1, the discovery sequence: the belief that a scam gives itself away by its mistakes is replaced,
            # case by case, with the principle that a polished scam works through borrowed trust and pressure.
            lesson(T("لماذا تبدو الرسالة مقنعة", "Why a scam feels real"),
                text("""كان كشف الرسالة الاحتيالية أسهل من قبل
كنت تلتقطها من خطأ في الإملاء أو عنوان غريب أو تصميم لا يبدو صحيحا
لكن هذه الرسائل صارت أذكى
وبعضها يخدع حتى أهل الخبرة""",
                     """Scams used to be easier to spot
You could catch them by a spelling mistake or an odd address or a design that felt wrong
But scams have got smarter
Some even fool the experts"""),
                text("""فلم يعد البحث عن الأخطاء يكفي
لكن الرسالة الاحتيالية كثيرا ما تطلب منك أن تفعل شيئا
فانظر فيما تطلبه منك الرسالة وكيف تطلبه
جرب قبل أن تقرأ الشرح
فأسئلة التدريب لا تحسب والخطأ فيها متوقع""",
                     """So looking for mistakes is no longer enough
But a scam often asks you to do something
So look at what a message asks of you and how it asks
Try before you read on
Practice questions do not count and mistakes in them are expected"""),
                practice(T("ما الذي في هذه الرسالة يدعوك إلى التوقف", "What in this message should make you stop"), [
                    option("أنها تهدد بإيقاف حسابك اليوم", "It threatens to suspend your account today",
                           "نعم هذا ضغط الوقت\nمهلة تنتهي اليوم تدفعك إلى التصرف قبل أن تسأل أحدا", "Yes this is time pressure\nA deadline of today pushes you to act before you ask anyone", correct=True),
                    option("أنها تطلب تأكيد بياناتك عبر رابط", "It asks you to confirm your details through a link",
                           "نعم وهذا ما تريده الرسالة كلها\nطلب البيانات الشخصية أو المالية عبر رابط من علامات الاحتيال", "Yes and this is what the whole message is for\nA request for personal or financial details through a link is a sign of a scam", correct=True),
                    option("أنها موقعة باسم إدارة الموارد البشرية", "It is signed by human resources",
                           "نعم فالاسم مستعار من جهة تثق بها\nوالمحتال كثيرا ما يتظاهر بشخص أو جهة تعرفها", "Yes the name is borrowed from a department you trust\nScammers often pretend to be someone you know", correct=True),
                    option("أنها خالية من الأخطاء الإملائية", "It has no spelling mistakes",
                           "هذه ليست علامة في أي اتجاه\nالرسالة السليمة اللغة قد تكون احتيالا وقد تكون حقيقية", "This is not a sign either way\nA well written message can be a scam or genuine"),
                ], situation=S("""رسالة بريد عنوانها تنبيه عاجل
تقول إن حسابك في نظام الرواتب سيوقف اليوم ما لم تؤكد بياناتك
فيها رابط وتوقيع باسم إدارة الموارد البشرية ولغتها سليمة""",
                               """An email titled urgent notice
It says your payroll account will be suspended today unless you confirm your details
It has a link and is signed by human resources and the language is correct"""), mode="multiple", cue=S("سيوقف اليوم\nما لم تؤكد بياناتك\nباسم إدارة الموارد البشرية", "will be suspended today\nunless you confirm your details\nsigned by human resources")),
                text("""الرسالة تستعير اسم إدارة تثق بها فلا تسأل من أرسلها
وتمهلك إلى نهاية اليوم فلا تجد وقتا لتسأل أحدا
ثم تضع بين يديك الرابط الذي تتصرف منه
ولا شيء من ذلك خطأ في الإملاء
وهذه الحيل تتكرر في الاحتيال كثيرا
والأسئلة التالية تساعدك على التقاطها في أي رسالة""",
                     """The message borrows the name of a department you trust so you do not ask who sent it
It gives you until the end of today so there is no time to ask anyone
Then it hands you the link to act through
None of this is a spelling mistake
Scams use these tricks often
The questions below help you catch them in any message""", reveal=True),
                details(("هل تتكلم باسم جهة رسمية أو شخص كبير", "Does it speak for an official body or someone senior",
                         "المحتال كثيرا ما يتظاهر بجهة رسمية أو بشخص في موقع مسؤولية ليجعلك تفعل ما يريد", "Scammers often pretend to be an official body or someone senior so that you do what they want"),
                        ("هل تستعجلك", "Does it rush you",
                         "مهلة قصيرة مثل خلال 24 ساعة أو فورا تدفعك إلى التصرف قبل أن تفكر", "A short deadline such as within 24 hours or immediately pushes you to act before you think"),
                        ("هل تحرك فيك شعورا قويا", "Does it stir a strong feeling",
                         "الخوف والقلق والأمل والفضول مشاعر تستعملها الرسائل الاحتيالية", "Fear and worry and hope and curiosity are all feelings that scams use"),
                        ("هل تعرض شيئا نادرا", "Does it offer something scarce",
                         "شيء محدود أو فرصة تقول إنها لن تتكرر", "Something in short supply or a chance it says will not come again"),
                        ("هل يجعلها توقيتها تبدو متوقعة", "Does its timing make it seem expected",
                         "المحتال يستغل الأخبار والمناسبات وأوقاتا معينة من السنة ليبدو طلبه في وقته", "Scammers use news and big events and certain times of year to make a request seem timely"),
                        ("ماذا عن الرابط والعنوان", "What about the link and the address",
                         "رابط مختصر لا تثق به\nأو عنوان يختلف حرفا عن العنوان الصحيح", "A shortened link you cannot trust\nOr an address one letter away from the real one")),
                practice(T("أي الرسالتين أحق بأن تتوقف عندها", "Which of the two messages should make you stop"), [
                    option("الأولى لأنها تستعجلك وتطلب دفعا عبر رابط", "The first because it rushes you and asks for a payment through a link",
                           "الأولى تستعجلك بمهلة ساعتين وتطلب منك أن تدفع عبر رابط\nفتوقف وتابع الشحنة من موقع شركة التوصيل نفسها", "The first one gives you two hours and asks you to pay through a link\nSo stop and track the parcel on the delivery company website itself", correct=True),
                    option("الثانية لأن رسائل الزملاء أسهل ما ينتحله المحتال", "The second because messages from colleagues are the easiest for a scammer to fake",
                           "قد يتظاهر المحتال بزميل\nلكنك تنتظر هذا الملف وهو لا يطلب مالا ولا بيانات ولا يستعجلك", "A scammer may pretend to be a colleague\nBut you were expecting this file and it asks for no money or details and does not rush you"),
                    option("لا هذه ولا تلك فكلتاهما مكتوبة بلغة سليمة", "Neither because both are well written",
                           "اللغة السليمة لم تعد دليلا على الأمان\nوالفرق بين الرسالتين فيما تطلبه كل منهما", "Good writing no longer shows that a message is safe\nThe difference between the two is in what each one asks of you"),
                ], situation=S("""وصلتك رسالتان في الصباح نفسه
الأولى من شركة توصيل تقول إن شحنتك متوقفة وتطلب دفع رسوم صغيرة خلال ساعتين عبر رابط
الثانية من زميلك فيها رابط لملف مشترك بعنوان جدول الاجتماع وكنت تنتظره""",
                               """Two messages arrive the same morning
The first is from a delivery company saying your parcel is held and asking for a small fee within two hours through a link
The second is from a colleague with a link to a shared file called meeting schedule that you were expecting"""), cue=S("خلال ساعتين عبر رابط\nوكنت تنتظره", "within two hours through a link\nthat you were expecting")),
                notice("""المحتال يستطيع أن ينسخ الاسم والشعار وأن يكتب دون خطأ واحد
لكنه يحتاج أن تتصرف قبل أن تفكر
الضغط والاستعجال سبب للتوقف لا للسرعة""",
                       """A scammer can copy a name and a logo and write without a single mistake
What they need is for you to act before you think
Pressure and urgency are a reason to stop not to hurry"""),
                sources(NCSC_SPOT, NCSC_IMPOSTER, CISA_PHISHING, FTC_PHISHING),
            ),
            # Lesson 2, the decision path: the right move competes with two checks that look careful, and the branching
            # scenario lets the false check fail visibly before the lesson names the difference.
            lesson(T("التحقق الحقيقي والتحقق الشكلي", "A check that protects and one that only looks careful"),
                text("""يصلك بريد من مورد تتعامل معه منذ سنوات
يشبه رسائله السابقة كلها
إلا أنه يطلب هذه المرة أن تذهب الدفعة إلى حساب بنكي جديد""",
                     """An email arrives from a supplier you have worked with for years
It reads like all their others
Except that this time it asks for the payment to go to a new bank account"""),
                text("""وهذا احتيال معروف بين الشركات
ينتحل فيه المجرم جهة تتراسل معها بانتظام ثم يطلب الدفع إلى حساب آخر
افترض أن الدفع لهذا المورد جزء من عملك
وأنك قررت أن تتحقق قبل أن تحول""",
                     """This is a known fraud against businesses
The criminal poses as someone you write to regularly and then asks you to pay into a different account
Say that paying this supplier is part of your job
And you decide to check before you pay"""),
                scenario(
                    scene("start", """وصل البريد من عنوان المورد كما تعرفه وبتوقيعه المعتاد
وفي آخره رقم هاتف للتأكيد
كيف تتحقق""",
                          """The email comes from what looks like the usual supplier address and carries their usual signature
At the end there is a phone number for confirmation
How do you check""", choices=(
                        choice("أتصل بالرقم المكتوب في آخر البريد", "Call the number at the end of the email",
                               "تتصل فيرد عليك أحد من أول رنة", "You dial and someone answers on the first ring", to="footer"),
                        choice("أرد على البريد وأطلب تأكيدا مكتوبا", "Reply and ask for written confirmation",
                               "ترسل ردك وتنتظر", "You send your reply and wait", to="reply"),
                        choice("أتصل بالمورد على رقمه المحفوظ عندنا", "Call the supplier on the number we already have",
                               "تبحث عن رقم المورد في سجلاتكم وتتصل", "You look up the supplier number in your own records and call", to="saved"),
                    )),
                    scene("footer", """يرد عليك صوت مهذب ويؤكد الحساب الجديد
ويذكر رقم الفاتورة كما ورد في البريد
ماذا تفعل الآن""",
                          """A polite voice answers and confirms the new account
It even quotes the invoice number from the email
What do you do now""", choices=(
                        choice("أحول الدفعة فقد تأكدت بالهاتف", "Pay since I checked by phone",
                               "ترسل الدفعة إلى الحساب الجديد", "You send the payment to the new account", to="paid"),
                        choice("أتصل بالمورد على رقمه المحفوظ قبل أن أحول", "Call the supplier on the number we already have before paying",
                               "تغلق الخط وتبحث عن رقم المورد في سجلاتكم", "You hang up and look up the supplier number in your own records", to="saved"),
                    )),
                    scene("reply", """بعد دقائق يصلك رد من العنوان نفسه
يؤكد الحساب الجديد ومعه خطاب يحمل شعار المورد
ماذا تفعل الآن""",
                          """Within minutes a reply comes from the same address
It confirms the new account and attaches a letter with the supplier logo
What do you do now""", choices=(
                        choice("أحول الدفعة فالتأكيد مكتوب", "Pay since the confirmation is in writing",
                               "ترسل الدفعة إلى الحساب الجديد", "You send the payment to the new account", to="paid"),
                        choice("أتصل بالمورد على رقمه المحفوظ قبل أن أحول", "Call the supplier on the number we already have before paying",
                               "تترك الرد جانبا وتتصل بالرقم الذي في سجلاتكم", "You put the reply aside and call the number in your own records", to="saved"),
                    )),
                    scene("saved", """يرد عليك الشخص الذي تتعامل معه عند المورد
يقول إنهم لم يغيروا حسابهم ولم يرسلوا هذا البريد
فربما صنع أحد عنوانا يشبه عنوانهم أو دخل إلى بريدهم
ماذا تفعل بالبريد""",
                          """The person you usually deal with at the supplier answers
They have not changed their account and did not send that email
Someone may have made an address that looks like theirs or got into their email
What do you do with the email""", choices=(
                        choice("أبلغ عنه بالطريقة التي تعتمدها شركتي", "Report it the way my company approves",
                               "يصل البلاغ إلى من يستطيع أن يتصرف", "The report reaches someone who can act on it", to="good"),
                        choice("أحذفه وأكمل عملي فالمال لم يخرج", "Delete it and carry on since no money has left",
                               "يختفي البريد من صندوقك", "The email disappears from your inbox", to="kept"),
                    )),
                    scene("good", """لم تخرج الدفعة إلا إلى حسابها الصحيح
ومن يتابع البلاغات يعرف الآن أن أحدا ينتحل هذا المورد
تحققت برقم كان عندك قبل البريد فوصلت إلى المورد نفسه""",
                          """The payment goes only to the right account
Whoever handles reports now knows someone is posing as this supplier
You checked on a number you had before the email so you reached the supplier itself""", ending="good"),
                    scene("paid", """ذهبت الدفعة إلى الحساب الجديد
والمورد الحقيقي ما زال ينتظرها
الرقم الذي في البريد والرد عليه يصلان كلاهما إلى من أرسله
فلم تتحقق إلا منه""",
                          """The payment went to the new account
The real supplier is still waiting for it
The number in the email and a reply to it both reach whoever sent it
So the only one you checked with was them""", ending="poor"),
                    scene("kept", """الدفعة في أمان هذه المرة
لكن من يستطيع أن يتصرف في هذا البريد لا يعلم بوجوده""",
                          """The payment is safe this time
But no one who could act on the email knows it exists""", ending="poor"),
                ),
                text("""الفرق بين الطرق الثلاثة في القناة لا في الحرص
الرقم الذي في البريد جزء منه فإن كان البريد مزيفا كان الرقم مزيفا معه
والرد يذهب إلى من أرسل البريد نفسه فإن كان مزيفا جاءك التأكيد ممن زيفه
أما الرقم الذي كان عندك قبل البريد أو الموقع الرسمي للجهة فلا يتحكم فيه المرسل
وكثيرا ما تجد بيانات الاتصال الرسمية على بطاقة أو كشف حساب ورقي من الجهة
وفي طلبات الدفع اتبع الإجراء الذي تعتمده شركتك وإن لم تعرفه فاسأل مديرك""",
                     """What separates the three paths is the channel and not how careful you were
The number in the email is part of it so if the email is fake the number is fake too
A reply goes to whoever sent the email so if it is fake the confirmation comes from whoever faked it
The sender does not control a number you had before the email or the official website of the organisation
Official contact details are often on a card or a paper statement from the organisation
For payment requests follow the procedure your company approves and ask your manager if you do not know it"""),
                practice(T("كيف تتصرف", "How do you handle it"), [
                    option("أرد على البريد وأسأله عن أمر لا يعرفه إلا مديري", "Reply and ask about something only my manager would know",
                           "المحتال قد يجد عنك وعن مديرك معلومات منشورة\nوسؤالك يصل إليه هو لا إلى مديرك", "A scammer may find information about you and your manager online\nAnd your question reaches the scammer and not your manager"),
                    option("أشتريها وأحتفظ بالإيصال حتى أتأكد منه لاحقا", "Buy them and keep the receipt to check with him later",
                           "الإيصال لا يعيد المال إن كان الطلب مزيفا\nوالتحقق ينفع قبل الشراء لا بعده", "A receipt does not bring the money back if the request is fake\nChecking helps before you buy and not after"),
                    option("أتواصل مع مديري برقمه المحفوظ عندي", "Contact my manager on the number I already have",
                           "إن كان الطلب منه فسيؤكده لك بنفسه\nوإن لم يكن فقد انكشف البريد قبل أن تدفع شيئا", "If the request is his he will confirm it himself\nIf it is not the email is exposed before you pay anything", correct=True),
                ], situation=S("""وصلك بريد من عنوان يشبه عنوان مديرك
يطلب شراء بطاقات هدايا لعملاء مهمين قبل الظهر وإرسال أرقامها في الرد
ويقول إنه في اجتماع ولا يستطيع الرد على الهاتف""",
                               """An email arrives from an address very like the one your manager uses
It asks you to buy gift cards for important clients before noon and send the card numbers in a reply
It says he is in a meeting and cannot answer the phone"""), cue=S("عنوان يشبه عنوان مديرك\nوإرسال أرقامها في الرد\nلا يستطيع الرد على الهاتف", "very like the one your manager uses\nsend the card numbers in a reply\ncannot answer the phone")),
                text("""عد إلى السطر الأخير في البريد
يقول إنه لا يستطيع الرد على الهاتف
هذا السطر يغلق أمامك الطريق الذي يكشف الطلب
فإن لم تصل إلى مديرك من قناة تعرفها فالطلب ينتظر حتى تصل إليه""",
                     """Go back to the last line of the email
It says he cannot answer the phone
That line is there to stop the check that would expose the request
If you cannot reach your manager through a channel you know the request waits until you can""", reveal=True),
                notice("""الحرص لا يحميك إن عاد تحققك إلى المحتال نفسه
تحقق من قناة تعرفها أنت لا من بيانات الرسالة""",
                       """Care does not protect you if your check goes back to the scammer
Check through a channel you already know not with the details in the message"""),
                sources(NCSC_PAYMENT, IC3_BEC_2024, IC3_BEC, NIST, NCSC_SPOT, NCSC_PHISHING, CISA_PHISHING),
            ),
        ),
        module(T("ما تحمي به نفسك كل يوم", "What protects you every day"),
            # Lesson 3, the investigation: three messages from one week that look alike and need three different moves,
            # so the boundary between checking outside a message and reporting it is the spine of the lesson.
            lesson(T("الرابط والمرفق", "Links and attachments"),
                text("""في الرسالة المريبة لا تضغط حتى رابط إلغاء الاشتراك
فأي رابط فيها قد يفتح صفحة ضارة أو صفحة تحفظ ما تكتبه فيها""",
                     """In a suspicious message do not open even the unsubscribe link
Any link in it may open a harmful page or a page that keeps whatever you type into it"""),
                text("""لكن ليست كل رسالة فيها رابط رسالة احتيال
ولا تحتاج كل رسالة مريبة التصرف نفسه
هذه ثلاث رسائل قد تصلك في أسبوع واحد
ولكل واحدة منها تصرف يناسبها""",
                     """But not every message with a link is a scam
And not every suspicious message needs the same move
Here are three messages that could reach you in one week
Each one has its own right move"""),
                practice(T("ماذا تفعل بالرابط", "What do you do about the link"), [
                    option("أضغط الرابط لأرى هل الشحنة شحنتي ثم أقرر", "Open the link to see whether the parcel is mine and then decide",
                           "إن كانت الرسالة مزيفة فقد فتحت ما أرادت أن تفتحه\nوالتحقق لا يكون من داخل الرابط المريب نفسه", "If the text is fake you have opened exactly what it wanted\nA check never happens inside the suspicious link itself"),
                    option("أرد على الرسالة بكلمة توقف حتى تتوقف الرسائل", "Reply with the word stop so the messages stop",
                           "الرد تفاعل مع رسالة لم تتحقق منها\nفلا ترد عليها ولا تضغط حتى رابط إلغاء الاشتراك", "Replying engages with a message you have not checked\nSo do not reply or open even an unsubscribe link"),
                    option("أتابع الشحنة من موقع شركة التوصيل الرسمي", "Track the parcel on the official website of the delivery company",
                           "إن كانت هناك رسوم فعلا فستجدها في موقع الشركة نفسها\nوالرسالة لم تلمسها", "If there really is a fee you will find it on the website of the company itself\nAnd you never touched the text", correct=True),
                ], situation=S("""وصلتك رسالة نصية مثل رسالة الشحنة في الدرس الأول وفيها رابط لدفع رسوم التوصيل
لكنك هذه المرة تنتظر شحنة فعلا هذا الأسبوع""",
                               """A text like the parcel message in the first lesson gives a link to pay a delivery fee
But this time you really are expecting a parcel this week"""), cue=S("رابط لدفع رسوم التوصيل\nتنتظر شحنة فعلا", "a link to pay a delivery fee\nyou really are expecting a parcel")),
                text("""الرابط في الرسالة والموقع الرسمي قد يوصلانك إلى الشحنة نفسها
لكنك تعرف من صنع واحدا منهما فقط""",
                     """The link in the text and the official website may lead to the same parcel
But you only know who made one of them""", reveal=True),
                practice(T("وهذه ماذا تفعل بها", "And what do you do with this one"), [
                    option("أحذفها فورا ولا أفعل شيئا آخر", "Delete it at once and do nothing else",
                           "الحذف يريحك منها\nلكن لا أحد غيرك يعلم بها", "Deleting gets rid of it for you\nBut no one else learns about it"),
                    option("أبلغ عنها من خيار الإبلاغ ثم أحذفها", "Report it with the report option and then delete it",
                           "بلاغك يحميك ويحمي غيرك\nثم يزيلها الحذف من طريقك", "Your report protects you and others\nThen deleting it gets it out of your way", correct=True),
                    option("أرد عليها بأنني عرفت أنها احتيال", "Reply to say I know it is a scam",
                           "الرد يفتح حديثا مع المحتال نفسه\nوهذا ما تتجنبه مع أي رسالة مريبة", "A reply opens a conversation with the scammer\nThat is what you avoid with any suspicious message"),
                ], situation=S("""وصلتك رسالة بريد تطلب تحديث بياناتك البنكية عبر رابط
وأنت متأكد أنها احتيالية""",
                               """An email asks you to update your bank details through a link
You are sure it is a scam"""), cue=S("وأنت متأكد أنها احتيالية", "You are sure it is a scam")),
                steps("""لا ترد عليها ولا تضغط أي رابط أو مرفق فيها
أبلغ عنها من خيار الإبلاغ الذي تجده عادة قرب عنوان المرسل أو من زر الإبلاغ عن الرسائل غير المرغوب فيها
وفي بريد العمل أبلغ أيضا بالطريقة التي تعتمدها شركتك
احذفها بعد الإبلاغ""",
                      """Do not reply to it or open any link or attachment in it
Report it with the report option usually found near the sender address or with the report spam button
In work email also report it the way your company approves
Delete it after reporting it"""),
                practice(T("ماذا تفعل بالمرفق", "What do you do with the attachment"), [
                    option("أفتحه لأنه من زميل أعرفه وأعمل معه يوميا", "Open it because it is from a colleague I know and work with every day",
                           "الاسم المعروف لا يكفي فالمحتال يتظاهر بشخص تثق به\nوالمرفق قد يحمل برنامجا ضارا", "A familiar name is not enough because scammers pretend to be someone you trust\nAnd an attachment may carry harmful software"),
                    option("أتصل به على رقمه المعروف قبل أن أفتحه", "Call him on his known number before opening it",
                           "زميلك يعرف هل أرسله أم لا\nوسؤاله على رقم تعرفه لا يمر عبر البريد المريب", "Your colleague knows whether he sent it\nAnd asking on a number you know does not go through the suspicious email", correct=True),
                    option("أرد على البريد نفسه وأسأله هل أرسله فعلا", "Reply to the same email and ask whether he really sent it",
                           "الرد يمر عبر البريد نفسه\nفإن كان منتحلا جاءك الجواب ممن انتحله", "A reply goes through the same email\nIf it is faked the answer comes from whoever faked it"),
                ], situation=S("""وصلك بريد باسم زميل تعرفه فيه مرفق بعنوان جدول المكافآت
لم تكن تنتظر منه شيئا وأسلوب البريد لا يشبه أسلوبه""",
                               """An email in the name of a colleague you know has an attachment called bonus table
You were not expecting anything from him and the email does not sound like him"""), cue=S("لم تكن تنتظر منه شيئا\nأسلوب البريد لا يشبه أسلوبه", "You were not expecting anything from him\nthe email does not sound like him")),
                text("""مكالمة قصيرة لزميلك تحسم في دقيقة هل أرسل الجدول
وإن لم يرسله صار البريد رسالة مريبة تعرف ما تفعل بها""",
                     """A short call to your colleague settles in a minute whether he sent the table
If he did not the email is a suspicious message and you know what to do with it""", reveal=True),
                notice("""إن كانت الرسالة قد تكون حقيقية فتحقق منها خارجها
وإن عرفت أنها مزيفة فلا تفعل بها إلا أن تبلغ عنها
وفي الحالين لا تتصرف من داخلها
في الرسالة المريبة لا تضغط روابطها ولا تفتح مرفقاتها ولا ترد بل أبلغ واحذف""",
                       """If a message might be genuine check it outside the message
If you know it is fake the only thing you do with it is report it
Either way you never act from inside it
With a suspicious message do not open its links or attachments or reply but report and delete it"""),
                sources(CISA_PHISHING, NIST, NCSC_SPOT, FTC_PHISHING, NCSC_BREACHES),
            ),
            # Lesson 4, the story in frames: a documented case, then the call itself set apart as a document, paused at
            # the request; the reveal continues the story with why the caller needed the code.
            lesson(T("حين يطلب أحد الرمز", "When someone asks for the code"),
                text("""جماعة إجرامية وصفتها وكالة الأمن السيبراني الأمريكية كانت تتصل بالموظفين هاتفيا وبالرسائل
تقول إنها الدعم التقني في شركتهم
ثم تطلب منهم رمز الدخول الذي يستعمل مرة واحدة
فلماذا يريد أحد رمزا من أرقام قليلة""",
                     """One criminal group described by the US cyber security agency CISA reached employees by phone and text
It said it was the IT help desk of their own company
Then it asked them for their one time sign in code
So why would anyone want a code of a few digits"""),
                practice(T("ما الذي تفعله الآن", "What do you do now"), [
                    option("أقرأ له الرمز فهو يعرف اسمي ويريد أن يحمي حسابي", "Read him the code since he knows my name and wants to protect my account",
                           "لو قرأته لدخل حسابك باسمك\nواسمك ليس سرا يصعب على المحتال أن يعرفه", "Had you read it he could sign in to your account as you\nYour name is no secret to a scammer"),
                    option("أطلب منه أن يذكر رقمي الوظيفي ليثبت أنه من الشركة", "Ask him to state my employee number to prove he is from the company",
                           "رقمك الوظيفي قد يكون عنده من قبل\nفمثل هذه الأرقام قد تتسرب أو تنشر", "He may already have your employee number\nNumbers like that can leak or be published"),
                    option("أنهي المكالمة وأتحقق من الطلب عبر قناة أعرفها", "Hang up and check the request through a channel I know",
                           "انتهت المكالمة والرمز معك\nوإن كانت في حسابك مشكلة فعلا فستعرفها من الدعم عبر قناة تعرفها", "The call is over and the code is still yours\nIf there really is a problem with your account support will tell you through a channel you know", correct=True),
                ], situation=S("""افترض أن هاتفك رن صباح اليوم
المتصل يقول إنه من الدعم التقني في شركتك ويناديك باسمك
ويقول إن أحدا يحاول الدخول إلى حسابك الآن وإنه يريد أن يوقفه
ثم يقول إنه أرسل إلى هاتفك رمزا ليتأكد أنك أنت ويطلب أن تقرأه له
والرمز على شاشة هاتفك الآن""",
                               """Say your phone rings this morning
The caller says he is from IT support at your company and uses your name
He says someone is trying to get into your account right now and he wants to stop it
Then he says he has sent a code to your phone to make sure it is you and asks you to read it out
The code is on your screen now"""), cue=S("أرسل إلى هاتفك رمزا\nويطلب أن تقرأه له", "he has sent a code to your phone\nasks you to read it out")),
                text("""هذا الرمز هو ما كان المتصل يحتاجه منذ البداية
فكلمة مرورك ربما وصلت إليه من قبل
لكن حسابك يطلب أيضا رمزا يصل إلى هاتفك
والرمز يثبت أنك أنت
فمن يأخذه منك يستطيع أن يدخل باسمك""",
                     """That code was what the caller needed from the start
He may already have your password
But your account also asks for a code sent to your phone
The code proves you are you
So whoever takes it from you can sign in as you""", reveal=True),
                text("""والطلب قد يأتي بأي وجه
قد يكون مكالمة أو رسالة أو شخصا يطلبه منك وجها لوجه
وحتى الرقم الظاهر على الشاشة قد يزيف فلا تأخذه دليلا على من يتصل
والجواب واحد في كل مرة فلا تعط الرمز لأحد
وكلمة المرور مثله فلا تعطها لأحد ولو كان مديرك أو الدعم التقني أو زميلا تعرفه""",
                     """The request can come in any form
It may be a call or a message or someone asking you face to face
Even the number on your screen can be faked so do not take it as proof of who is calling
The answer is the same every time and the code goes to no one
Your password is the same so never give it to anyone even your manager or IT support or a colleague you know"""),
                practice(T("ماذا تفعل", "What do you do"), [
                    option("أرسلها الآن ثم أغيرها حين ينتهي", "Send it now and change it once he is done",
                           "كلمة المرور لا تعطى لأحد ولو كان مديرك\nوتغييرها لاحقا لا يلغي ما فعل بها قبل ذلك", "A password is never given to anyone even your manager\nChanging it later does not undo what was done with it before"),
                    option("أرسلها في رسالة تختفي بعد قراءتها", "Send it in a message that disappears after it is read",
                           "الرسالة تختفي لكن كلمة مرورك صارت عند غيرك", "The message disappears but someone else now has your password"),
                    option("لا أرسلها وأتصل بمديري على رقمه المحفوظ", "Keep it and call my manager on the number I already have",
                           "كلمة المرور تبقى عندك ولو كان مديرك هو المرسل فعلا\nواتصالك برقمه المحفوظ يكشف هل أرسل الرسالة أصلا", "Your password stays with you even if your manager really sent the message\nA call to his saved number shows whether he sent it at all", correct=True),
                ], situation=S("""وصلتك رسالة من رقم يحمل اسم مديرك وصورته
يقول إنه في المطار ويطلب كلمة مرور بريدك ليرسل منه عرضا عاجلا لعميل""",
                               """A message arrives from a number that shows your manager by name and photo
He says he is at the airport and asks for your email password to send an urgent offer to a client from it"""), cue=S("يحمل اسم مديرك وصورته\nيطلب كلمة مرور بريدك", "shows your manager by name and photo\nasks for your email password")),
                notice("""الرمز يثبت أنك أنت ولهذا يريده المحتال
الرمز وكلمة المرور لا يعطيان لأحد""",
                       """The code proves you are you and that is exactly why a scammer wants it
Never give a code or a password to anyone"""),
                sources(CISA_SPIDER, FTC_CODE, NCSC_END_USERS, FTC_SMALL, NCSC_SPOT, NCSC_PHISHING, NCSC_BREACHES),
            ),
            # Lesson 5, the working model: three ways someone else gets into an account, and what protects you from
            # each, each part with a prediction before its reveal; it ends by explaining the call of lesson 4.
            lesson(T("حساب لا تفتحه كلمة مرور وحدها", "An account a password alone cannot open"),
                text("""كثير من حساباتك الأخرى تستعيد كلمة مرورها عن طريق بريدك
فمن يدخل بريدك قد يصل منه إلى حساباتك الأخرى""",
                     """Many of your other accounts reset their passwords through your email
So whoever gets into your email may reach your other accounts from it"""),
                text("""وهذه ثلاثة طرق يدخل بها غيرك إلى حساب
يخمن كلمة المرور أو يجربها بعد أن أخذها من حساب آخر أو يسرقها منك
ولكل طريق ما يحميك منه""",
                     """Here are three ways someone else gets into an account
They guess the password or try one taken from another account or steal it from you
Each way has something that protects you from it"""),
                practice(T("أي هذه تختار", "Which of these do you choose"), [
                    option("اسم قريب لي مع حرف كبير ورقم في آخره", "The name of a relative with a capital letter and a number at the end",
                           "اسم من عائلتك يسهل تخمينه على من يعرف عنك قليلا\nوالحرف الكبير والرقم لا يغيران ذلك", "A family name is easy to guess for anyone who knows a little about you\nA capital letter and a number do not change that"),
                    option("ثلاث كلمات عشوائية لا صلة لها بي", "Three random words with no link to me",
                           "يسهل عليك تذكرها\nولا يجد فيها من يعرفك شيئا يخمنه", "Easy for you to remember\nAnd nothing in it for someone who knows you to guess", correct=True),
                    option("كلمة مرور قوية أستعملها في حسابي البنكي", "A strong password I already use for my bank",
                           "قوية لكنها صارت مفتاحا لحسابين\nفمن يحصل عليها من أحدهما قد يجربها في الآخر", "Strong but it now opens two accounts\nWhoever gets it from one may try it on the other"),
                ], situation=S("""تختار كلمة مرور جديدة لبريد العمل
وتريدها سهلة عليك في التذكر صعبة على غيرك في التخمين""",
                               """You are choosing a new password for your work email
You want it easy for you to remember and hard for anyone else to guess""")),
                text("""الطول والعشوائية هما ما يصعب التخمين
ومن الطرق الجيدة ثلاث كلمات عشوائية لا صلة لها بك ولا ببعضها
مثل جمل قلم غيمة ولا تستعمل هذا المثال نفسه
وإن كانت شركتك تعتمد مدير كلمات مرور فهو ينشئ كلمات طويلة عشوائية ويحفظها عنك""",
                     """Length and randomness are what make a password hard to guess
One good method is three random words with no link to you or to each other
Such as camel pencil cloud but do not use this example itself
If your company approves a password manager it creates long random passwords and keeps them for you""", reveal=True),
                text("""والطريق الثاني لا يحتاج تخمينا
فمن يصل إلى حساب واحد من حساباتك قد يجرب كلمة مروره في حساباتك الأخرى
ولذلك يحتاج كل حساب مهم كلمة مرور خاصة به
وابدأ ببريدك فهو الحساب الذي تصل إليه روابط الاستعادة""",
                     """The second way needs no guessing
Whoever gets into one of your accounts may try its password on your others
That is why each important account needs a password of its own
Start with your email because that is where the reset links arrive"""),
                practice(T("بماذا ترد على زميلك", "How do you answer your colleague"), [
                    option("تحتاجه لأن كلمة المرور قد تتعرض للسرقة مهما كانت قوية", "You still need it because any password can be stolen however strong",
                           "القوة تصعب التخمين فقط\nأما الصفحة المزيفة والمتصل المحتال فيأخذانها كما هي", "Strength only makes guessing harder\nA fake page or a scam caller takes the password as it is", correct=True),
                    option("معك حق فكلمة المرور الطويلة لا يمكن تخمينها", "You are right because a long password cannot be guessed",
                           "التخمين ليس الطريق الوحيد\nفقد تؤخذ كلمة المرور بصفحة احتيالية مهما طالت", "Guessing is not the only way in\nA password can be taken through a scam page however long it is"),
                    option("يكفيك أن تغيرها كل أسبوع", "Changing it every week is enough",
                           "الجديدة قد تتعرض للسرقة كما تعرضت القديمة\nوالتغيير لا يغني عن طريقة ثانية تثبت أنك أنت", "A new password can be stolen just like the old one\nChanging it does not replace a second way to prove it is you"),
                ], situation=S("""زميلك يستخدم كلمة مرور طويلة لم يستخدمها في أي مكان آخر
ويقول إنه لا يحتاج التحقق متعدد العوامل""",
                               """A colleague uses a long password he has used nowhere else
He says he does not need multi factor authentication"""), cue=S("كلمة مرور طويلة لم يستخدمها في أي مكان آخر\nلا يحتاج التحقق متعدد العوامل", "a long password he has used nowhere else\nhe does not need multi factor authentication")),
                text("""والطريق الثالث لا يهمه طول كلمة المرور
فقد تكتبها في صفحة مزيفة أو تقرؤها لمتصل
والتحقق متعدد العوامل يطلب طريقة ثانية تثبت أنك صاحب الحساب
ويسمى أيضا التحقق بخطوتين
وقد تكون رمزا يصلك برسالة أو رمزا من تطبيق مصادقة أو بصمة إصبعك
فلا تكفي كلمة المرور وحدها لمن يسرقها ويصبح الدخول أصعب بكثير
ولهذا طلب متصل الدرس السابق الرمز ولم يكتف بكلمة المرور""",
                     """The third way does not care how long the password is
It can be typed into a fake page or read out to a caller
Multi factor authentication asks for a second way to prove the account is yours
You may also see it called two step verification
It may be a code sent by text or a code from an authenticator app or your fingerprint
So a stolen password alone is not enough and getting in becomes much harder
That is why the caller in the last lesson wanted the code and not only the password""", reveal=True),
                notice("""أي كلمة مرور قد تتعرض للسرقة مهما كانت قوية
فأضف إليها طريقة ثانية في كل حساب يتيحها وفي حسابات العمل كما تضبطها شركتك
كلمة مرور طويلة مختلفة لكل حساب مهم والتحقق متعدد العوامل حيث يتاح""",
                       """Any password can be stolen however strong it is
So add a second way in on every account that offers one and at work as your company sets it up
A long password that is different for each important account and multi factor authentication where it is offered"""),
                sources(NCSC_ACCOUNTS, NCSC_WORDS, CISA_PASSWORDS, CISA_MFA, FTC_PHISHING, CISA_SPIDER),
            ),
            # Lesson 6, the discovery sequence: the belief that a working device can wait is tested before the lesson
            # shows how a fix reaches a device, then one real trade-off (the restart in the middle of work).
            lesson(T("التحديث الذي تؤجله", "The update you keep putting off"),
                text("""يظهر الإشعار في منتصف عملك
تحديث جاهز ويحتاج إلى إعادة التشغيل
فتضغط ذكرني لاحقا كما فعلت أمس""",
                     """The notice appears in the middle of your work
An update is ready and needs a restart
So you press remind me later as you did yesterday"""),
                practice(T("ما الذي يصح قوله عن هذا التحديث", "What can you safely say about this update"), [
                    option("ما دام الحاسوب يعمل جيدا فالتحديث يستطيع أن ينتظر", "While the computer works well the update can wait",
                           "قد يعمل الحاسوب جيدا وفيه ثغرة لم يسدها التحديث بعد", "A computer can work well and still have a weakness the update has not closed yet"),
                    option("قد يسد ثغرة أمنية لا تراها", "It may close a security weakness you cannot see",
                           "كثير من التحديثات تسد ثغرات أمنية\nوقد يكون هذا منها وإن لم يقل الإشعار ذلك", "Many updates close security weaknesses\nThis one may be one of them even if the notice does not say so", correct=True),
                    option("لا يهم إلا إن أضاف ميزات تحتاجها", "It matters only if it adds features you need",
                           "كثير من التحديثات أمنية حتى إن لم تضف ميزات", "Many updates are about security even when they add no features"),
                ], situation=S("""لا يذكر الإشعار ما في التحديث
وحاسوبك يعمل كما ينبغي""",
                               """The notice does not say what the update contains
Your computer works as it should""")),
                text("""الذين يصنعون هاتفك وحاسوبك وتطبيقاتك يجدون ثغرات أمنية ويصلحونها باستمرار
ويصدرون الإصلاح في تحديث بأسرع ما يستطيعون
لكن الإصلاح لا يصل إلى جهازك حتى تثبته
وإلى ذلك الحين تبقى الثغرة فيه كما هي""",
                     """The people who make your phone and computer and apps keep finding and fixing security weaknesses
They release each fix in an update as fast as they can
But the fix does not reach your device until you install it
Until then the weakness stays where it was""", reveal=True),
                text("""فثبت التحديثات في أقرب وقت وخاصة الحرجة منها
واجعل التحديث تلقائيا حيث يمكن فيصل الإصلاح دون أن ينتظر تذكرك
وإن كانت شركتك تدير تحديثات جهاز العمل فلا تؤجل ما تطلبه منك""",
                     """So install updates as soon as you can and especially critical ones
Turn on automatic updates where you can so the fix arrives without waiting for you to remember
If your company manages the updates on your work device do not put off what it asks of you"""),
                practice(T("ماذا تفعل بتحديثات التطبيقات", "What do you do about the app updates"), [
                    option("أتركها فتحديث النظام يكفي لحماية الهاتف", "Leave them since the system update protects the phone",
                           "تحديث النظام يحمل إصلاحات النظام وحده\nوثغرات التطبيقات تبقى حتى يصلحها صانعوها في تحديثاتها", "The system update carries fixes for the system alone\nWeaknesses in the apps stay until their makers fix them in their own updates"),
                    option("أثبتها هي أيضا", "Install them too",
                           "لكل تطبيق صانع يجد ثغراته ويصلحها\nوإصلاحه لا يصل إلا بتحديث التطبيق نفسه", "Each app has a maker who finds and fixes its weaknesses\nThat fix arrives only in the update for that app", correct=True),
                    option("أثبت منها ما أستعمله كثيرا فقط", "Install only the ones I use most",
                           "التطبيق الذي تستعمله قليلا يبقى على هاتفك بثغرته\nوقلة استعماله لا تغلقها", "An app you rarely use still sits on your phone with its weakness\nUsing it less does not close it"),
                ], situation=S("""على هاتفك تحديث للنظام وتحديثات لثلاثة تطبيقات تعمل بها
فثبت تحديث النظام وتركت التطبيقات لوقت آخر""",
                               """Your phone has a system update and updates for three apps you work with
You installed the system update and left the apps for later"""), cue=S("تحديثات لثلاثة تطبيقات تعمل بها\nوتركت التطبيقات لوقت آخر", "updates for three apps you work with\nleft the apps for later")),
                notice("""الإصلاح يصنعه غيرك لكن آخر خطوة فيه بيدك
ثبت التحديثات في أقرب وقت وخاصة الحرجة منها""",
                       """Someone else makes the fix but the last step is yours
Install updates as soon as you can and especially critical ones"""),
                sources(CISA_UPDATES, NCSC_TIPS, CISA_PHISHING),
            ),
        ),
        module(T("إذا حدث شيء", "If something happens"),
            # Lesson 7, the job simulation: no lead paragraph; the lesson starts at the moment of realisation inside a
            # scenario, then the procedure is drilled and the reporting route is found before it is needed.
            lesson(T("الدقائق الأولى", "The first minutes"),
                scenario(
                    scene("start", """ضغطت رابطا في بريد وكتبت كلمة مرور حسابك في الصفحة التي فتحها
وبعد لحظة لاحظت أن عنوان الصفحة غريب
هذا يحدث وما تفعله الآن أهم من النقرة نفسها
ما أول ما تفعله""",
                          """You opened a link in an email and typed your account password on the page it opened
A moment later you notice the page address looks strange
It happens and what you do now matters more than the click
What do you do first""", choices=(
                        choice("أشغل فحص الفيروسات أولا ثم أرى", "Run a virus scan first and then see",
                               "الفحص ينظر في جهازك وكلمة المرور الآن خارجه", "The scan looks at your device and the password is now outside it", to="scan"),
                        choice("أغير كلمة المرور فورا من موقع الحساب الحقيقي", "Change the password now on the real site of that account",
                               "كلمة المرور التي كتبتها لم تعد تفتح حسابك", "The password you typed no longer opens your account", to="changed"),
                        choice("أحذف البريد وأراقب الحساب في الأيام القادمة", "Delete the email and watch the account over the next days",
                               "المراقبة تترك الحساب مفتوحا لمن أخذ كلمة المرور", "Watching leaves the account open to whoever took the password", to="open"),
                    )),
                    scene("scan", """انتهى الفحص بعد ربع ساعة ولم يجد شيئا
لكن كلمة المرور ما زالت كما كتبتها في تلك الصفحة
ماذا تفعل الآن""",
                          """The scan finishes after a quarter of an hour and finds nothing
But the password is still the one you typed on that page
What do you do now""", choices=(
                        choice("أغير كلمة المرور الآن من موقع الحساب الحقيقي", "Change the password now on the real site of that account",
                               "تأخرت ربع ساعة لكن كلمة المرور القديمة لم تعد تفتح حسابك", "A quarter of an hour late but the old password no longer opens your account", to="changed"),
                        choice("أطمئن فالفحص لم يجد شيئا", "Relax since the scan found nothing",
                               "الفحص لم ينظر في كلمة المرور التي خرجت", "The scan never looked at the password that got out", to="open"),
                    )),
                    scene("changed", """غيرت كلمة المرور من موقع الحساب نفسه لا من الرابط
فالكلمة التي كتبتها في تلك الصفحة لم تعد تفتح حسابك
وإن كنت تستعملها في حساب آخر فغيرها هناك أيضا
ما الخطوة التالية""",
                          """You changed the password on the site of the account itself and not through the link
The one you typed on that page no longer opens your account
If you use it on another account change it there too
What is the next step""", choices=(
                        choice("أبلغ شركتي الآن بالطريقة المعتمدة", "Report it to my company now the approved way",
                               "يصل بلاغك الآن لا بعد ساعات", "Your report arrives now and not hours later", to="good"),
                        choice("لا أبلغ أحدا فقد غيرتها وانتهى الأمر", "Tell no one since I changed it and that is the end of it",
                               "تغلق البريد وتعود إلى عملك", "You close the email and go back to work", to="quiet"),
                    )),
                    scene("open", """بقي الحساب مفتوحا لمن أخذ كلمة المرور
وكل ساعة تمر تعطيه وقتا أطول فيه
وتغيير كلمة المرور هو ما يغلق هذا الباب""",
                          """The account stayed open to whoever took the password
Every hour that passes gives them more time inside it
Changing the password is what shuts that door""", ending="poor"),
                    scene("good", """كلمة المرور القديمة لا تفتح حسابك الآن
وشركتك تعرف ما حدث وتستطيع أن تساعد
وكل دقيقة بين الخطأ وتغيير كلمة المرور كانت وقتا في يد من أخذها""",
                          """The old password no longer opens your account
Your company knows what happened and can help
Every minute between the mistake and the change was time in the hands of whoever took it""", ending="good"),
                    scene("quiet", """حسابك مغلق الآن أمام كلمة المرور القديمة
لكن لا أحد في شركتك يعرف أن الرسالة وصلت ولا ما حدث بعدها
وكلما عرفوا أبكر استطاعوا أن يساعدوا أبكر""",
                          """Your account is now closed to the old password
But no one at your company knows the message arrived or what happened next
The sooner they know the sooner they can help""", ending="poor"),
                ),
                steps("""غير كلمة مرور الحساب المتأثر فورا من موقعه أو تطبيقه الذي تعرفه لا من الرابط
وإن كنت تستعمل كلمة المرور نفسها في حساب آخر فغيرها هناك أيضا
إن تأثر حساب مالي فتواصل مع بنكك فورا من رقمه أو موقعه الرسمي
أبلغ عن الرسالة نفسها من خيار الإبلاغ في البريد
أبلغ شركتك فورا بالطريقة التي تعتمدها""",
                      """Change the password of the affected account at once on the site or app you know and not through the link
If you use the same password on another account change it there too
If a financial account is affected contact your bank at once on its official number or website
Report the message itself with the report option in your email
Report it to your company straight away the way it approves"""),
                text("""وفي تلك الدقائق لن تجد وقتا لتبحث عن طريقة الإبلاغ
فاعرفها الآن قبل أن تحتاجها""",
                     """In those minutes there is no time to look for how to report
So find out now before you need it"""),
                checklist(T("اعرف قبل أن تحتاج", "Know before you need it"),
                          """أعرف الطريقة المعتمدة للإبلاغ في شركتي
أعرف من يتلقى البلاغ وكيف أصل إليه
أعرف كيف يتواصل معي الدعم التقني في شركتي
إن لم أعرف أسأل مديري اليوم""",
                          """I know the approved way to report in my company
I know who receives a report and how to reach them
I know how technical support at my company contacts me
If I do not know I ask my manager today""", required=False),
                notice("""الخطأ يحدث لكن الدقائق التي بعده في يدك
إن أخطأت فسارع إلى تغيير كلمة المرور وأبلغ""",
                       """Mistakes happen but the minutes after one are yours
If something goes wrong change the password at once and report it"""),
                sources(NCSC_SHARED, NCSC_RECOVER, FTC_TECH, NCSC_PAYMENT, FTC_CODE, CISA_PHISHING),
            ),
        ),
        module(T("مراجعة ومواقف جديدة", "Review and new situations"),
            # Lesson 8, the mixed review: the card is rebuilt from memory, then four new situations mixed across lessons;
            # a reveal after the second shows that two different channels were settled by one line of the card.
            lesson(T("البطاقة كاملة", "The whole card"),
                text("""هذه بطاقة توقف وتحقق
سبعة أسطر أضاف كل درس منها سطرا
تقرؤها في أقل من دقيقة قبل أن تتصرف في أي طلب لمال أو رمز أو كلمة مرور أو بيانات أو تصرف عاجل""",
                     """This is the pause and check card
Seven lines with one added by each lesson
You can read it in under a minute before you act on any request for money or a code or a password or data or urgent action"""),
                steps("""الضغط والاستعجال سبب للتوقف لا للسرعة
تحقق من قناة تعرفها أنت لا من بيانات الرسالة
في الرسالة المريبة لا تضغط روابطها ولا تفتح مرفقاتها ولا ترد بل أبلغ واحذف
الرمز وكلمة المرور لا يعطيان لأحد
كلمة مرور طويلة مختلفة لكل حساب مهم والتحقق متعدد العوامل حيث يتاح
ثبت التحديثات في أقرب وقت وخاصة الحرجة منها
إن أخطأت فسارع إلى تغيير كلمة المرور وأبلغ""",
                      """Pressure and urgency are a reason to stop not to hurry
Check through a channel you already know not with the details in the message
With a suspicious message do not open its links or attachments or reply but report and delete it
Never give a code or a password to anyone
A long password that is different for each important account and multi factor authentication where it is offered
Install updates as soon as you can and especially critical ones
If something goes wrong change the password at once and report it"""),
                text("""جربها على أربعة مواقف جديدة
وفي كل موقف سطر من البطاقة يحسم الأمر""",
                     """Try it on four new situations
In each one a line of the card settles it"""),
                practice(T("ما الأسلم", "What is safest"), [
                    option("أدخل بياناتي ما دام الحساب يحمل شعار الجهة", "Enter my details since the account carries the official logo",
                           "قد يستعمل المحتال الشعار الحقيقي للجهة\nفوجود الشعار لا يدلك على المرسل", "A scam can use the real logo\nSo the logo is no sign of who sent it"),
                    option("أتحقق من الاسترداد في الموقع الرسمي للجهة", "Check the refund on the official website of the organisation",
                           "إن كان لك مبلغ فعلا فستجده في الموقع الرسمي للجهة\nولا تحتاج الرابط الذي في الرسالة لتعرف ذلك", "If you really are owed money you will find it on the official website\nYou do not need the link in the message to find out", correct=True),
                    option("أرسل بيانات البطاقة دون الرقم السري", "Send the card details but not the PIN",
                           "بيانات البطاقة نفسها بيانات مالية لا ترسلها عبر رسالة مريبة", "The card details themselves are financial details you do not send through a suspicious message"),
                ], situation=S("""رسالة على وسائل التواصل من حساب يحمل شعار جهة حكومية
تقول إن لك مبلغا مستردا وتطلب بيانات بطاقتك عبر رابط""",
                               """A social media message from an account with a government logo
It says you are owed a refund and asks for your card details through a link"""), cue=S("حساب يحمل شعار جهة حكومية\nتطلب بيانات بطاقتك عبر رابط", "an account with a government logo\nasks for your card details through a link")),
                practice(T("كيف ترد على المتصل", "How do you answer the caller"), [
                    option("أرسله فورا لأن مديري وافق", "Send it at once because my manager agreed",
                           "الموافقة المذكورة في المكالمة لم تتحقق منها بعد", "You have not checked the approval mentioned on the call"),
                    option("أرسله بعد أن يذكر اسم مديري", "Send it once he names my manager",
                           "اسم المدير قد يكون معروفا لمن لا يحق له هذه القائمة", "The name of your manager may be known to someone who has no right to the list"),
                    option("أتأكد من موافقة مديري بنفسي", "Confirm the approval with my manager myself",
                           "إن كان مديرك وافق فعلا فسيقول لك ذلك بنفسه\nولا يخرج رقم واحد قبل أن تعرف", "If your manager really agreed he will tell you himself\nNo phone number leaves before you know", correct=True),
                ], situation=S("""يتصل بك شخص يقول إنه زميل من قسم آخر
يطلب قائمة أرقام هواتف فريقك عاجلا ويقول إن مديرك وافق""",
                               """Someone calls saying he is a colleague from another department
He asks for the phone list for your team urgently and says your manager agreed"""), cue=S("قائمة أرقام هواتف فريقك عاجلا\nيقول إن مديرك وافق", "the phone list for your team urgently\nsays your manager agreed")),
                text("""رسالة على وسائل التواصل ومكالمة من زميل مزعوم
قناتان مختلفتان وجهتان مختلفتان
والسطر الذي يحسمهما واحد
تحقق من قناة تعرفها أنت لا من بيانات الرسالة""",
                     """A social media message and a call from someone who says he is a colleague
Two different channels and two different senders
One line of the card settles both
Check through a channel you already know not with the details in the message""", reveal=True),
                practice(T("بماذا تنصحه", "What do you advise"), [
                    option("يعيد تشغيل التحديث التلقائي ويختار وقتا يناسبه للتثبيت", "Turn automatic updates back on and choose a convenient time to install",
                           "يصل التحديث في وقته دون أن ينتظر ذاكرة زميلك\nويبقى له أن يختار وقتا لا يقاطعه", "Updates arrive on time without waiting for your colleague to remember\nAnd he can still choose a time that does not interrupt him", correct=True),
                    option("يبقيه معطلا ويثبت التحديثات حين يتذكر", "Keep it off and install updates when he remembers",
                           "التذكر يتأخر والثغرة تبقى مفتوحة إلى أن يكتمل تثبيت التحديث", "Remembering comes late and the weakness stays open until the update is installed"),
                    option("يبقيه معطلا لأن جهاز العمل محمي أصلا", "Keep it off because a work device is protected anyway",
                           "جهاز العمل يحتاج الإصلاحات نفسها التي يحتاجها أي جهاز\nولا يصل إليه الإصلاح إلا بالتحديث", "A work device needs the same fixes as any other device\nThe fix reaches it only through an update"),
                ], situation=S("""زميلك عطل التحديث التلقائي في حاسوبه
لأنه يقاطعه في أثناء العمل""",
                               """A colleague turned off automatic updates on his computer
Because they interrupt his work"""), cue=S("عطل التحديث التلقائي\nلأنه يقاطعه في أثناء العمل", "turned off automatic updates\nBecause they interrupt his work")),
                practice(T("ما أول ما تفعله", "What do you do first"), [
                    option("أتصل ببنكي فورا على رقمه الرسمي", "Call my bank at once on its official number",
                           "بنكك يعرف الآن ويستطيع أن يتصرف\nورقمه الرسمي يوصلك إليه لا إلى من اتصل بك", "Your bank knows now and can act\nIts official number reaches the bank and not whoever called you", correct=True),
                    option("أنتظر لأرى هل تظهر عملية غريبة في كشف الحساب", "Wait to see whether a strange payment appears on my statement",
                           "الانتظار يمنح المحتال وقتا", "Waiting gives the scammer time"),
                    option("أتصل بالرقم الذي اتصل منه لأسأله", "Call back the number he called from to ask him",
                           "رقم المتصل جزء من المكالمة المريبة نفسها", "The caller number is part of the suspicious call itself"),
                ], situation=S("""قبل ساعة أعطيت متصلا ادعى أنه من البنك رمزا وصل إلى هاتفك
والآن شككت في المكالمة""",
                               """An hour ago you gave a caller who said he was from the bank a code that came to your phone
Now you doubt the call"""), cue=S("رمزا وصل إلى هاتفك\nوالآن شككت في المكالمة", "a code that came to your phone\nNow you doubt the call")),
                notice("""لن تكشف كل رسالة احتيالية من شكلها
والذي يحميك أن تتوقف حين يطلب منك شيء على عجل وأن تتحقق من قناة تعرفها
انسخ البطاقة واحتفظ بها حيث تراها في عملك""",
                       """You will not spot every scam by how it looks
What protects you is to stop when something is asked of you in a hurry and to check through a channel you know
Copy the card and keep it where you can see it at work"""),
                sources(NCSC_SPOT, NCSC_ORG, CISA_PHISHING, FTC_PHISHING, CISA_UPDATES, NCSC_PAYMENT, NCSC_SHARED, FTC_CODE),
            ),
            # Lesson 9, the assessment: unchanged in design (nine new situations, one attempt, seven to pass, the
            # near-mark retake). Stems vary but stay neutral; right-option feedback names the consequence (scored-changes.md).
            lesson(T("التقييم", "Assessment"),
                text("""تسعة مواقف قد تمر بك في أسبوع عمل عادي
ولم يرد أي منها في الدروس
لكل موقف محاولة واحدة
تحتاج إلى سبع إجابات صحيحة للنجاح في الدورة
ومن نقص عن النجاح بإجابة واحدة فله بعد ثلاثة أيام محاولة أخرى في كل موقف أخطأ فيه""",
                     """Nine situations that could come up in an ordinary working week
None of them appeared in the lessons
Each has one attempt
You need seven right answers to pass the course
If you are one right answer short you get one more attempt three days later at each situation you missed"""),
                question(T("ما الذي تفعله اليوم", "What do you do today"), [
                    option("أغيرها في الحسابين إلى كلمة مرور جديدة واحدة أقوى", "Change it on both to one new stronger password",
                           "صارت كلمة المرور الجديدة نفسها في الحسابين", "The same new password is now on both accounts"),
                    option("أغيرها في الحسابين وأجعل لكل حساب كلمة مرور مختلفة", "Change it on both and give each account a different password",
                           "كلمة المرور التي تسربت من المتجر لم تعد تفتح بريد العمل\nوكل كلمة جديدة تفتح حسابها وحده", "The password that leaked from the shop no longer opens your work email\nAnd each new password opens only its own account", correct=True),
                    option("أغيرها في حساب المتجر لأن بياناته هي التي تسربت", "Change it on the shop account since that is where the leak was",
                           "بقيت كلمة المرور التي تسربت في بريد العمل", "Your work email still has the password that leaked"),
                ], explanation=S("""كل حساب مهم يحتاج كلمة مرور خاصة به
فإن تسربت كلمة مرور استعملتها في أكثر من حساب فغيرها في كل حساب استعملتها فيه""",
                                 """Every important account needs its own password
So if a password you used on more than one account leaks change it on every account where you used it"""),
                   situation=S("""تستخدم كلمة مرور واحدة قوية لبريد العمل ولحسابك في متجر إلكتروني
أعلن المتجر اليوم أن بيانات عملائه تسربت""",
                               """You use one strong password for your work email and for your account at an online shop
Today the shop announced that its customer data leaked"""), attempts=1, cue=S("لبريد العمل ولحسابك في متجر إلكتروني\nبيانات عملائه تسربت", "for your work email and for your account at an online shop\nits customer data leaked")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أطلب منه أن يرسل لي رسالة نصية من رقم الشركة أولا", "Ask him to send me a text from the company number first",
                           "قد تبدو الرسالة من الشركة وهي ليست منها", "A text can look like it is from the company when it is not"),
                    option("أؤكد بياناتي إن ذكر رقم هويتي بنفسه", "Confirm my details if he states my ID number himself",
                           "رقم هويتك قد يكون عنده من تسريب سابق", "He may already have your ID number from an earlier leak"),
                    option("أنهي المكالمة وأتصل بالشركة من رقمها الرسمي", "Hang up and call the company on its official number",
                           "لم تخرج بياناتك إلى متصل لا تعرف من هو\nوالشركة التي تتصل بها من رقمها الرسمي هي الشركة نفسها", "Your details did not go to a caller you cannot identify\nThe company you call on its official number is the real company", correct=True),
                ], explanation=S("التهديد بإيقاف الخط وطلب البيانات الشخصية من علامات الاحتيال في هذه المكالمة", "The threat to cut the line and the request for personal details are signs of a scam in this call"),
                   situation=S("""اتصل بك شخص يقول إنه من شركة الاتصالات التي تتعامل معها
يطلب أن تؤكد اسمك ورقم هويتك وتاريخ ميلادك لتحديث بيانات خطك قبل إيقافه اليوم""",
                               """Someone calls saying he is from your phone company
He asks you to confirm your name and ID number and date of birth to update your line details before it is cut off today"""), attempts=1, cue=S("تؤكد اسمك ورقم هويتك وتاريخ ميلادك\nقبل إيقافه اليوم", "confirm your name and ID number and date of birth\nbefore it is cut off today")),
                question(T("أي هذه تختار", "Which of these do you choose"), [
                    option("أنتظر يومين حتى أتأكد أن التحديث لا يسبب مشكلات", "Wait two days to be sure the update causes no problems",
                           "شكك في التحديث لا يجعله أقل حرجا", "Doubting the update does not make it any less critical"),
                    option("أثبته اليوم في أول وقت متاح بعد العرض", "Install it today at the first free moment after the presentation",
                           "جرى العرض كما خططت\nوالثغرة التي يسدها التحديث الحرج لم تبق مفتوحة إلا ساعات", "The presentation went ahead as planned\nThe weakness the critical update closes stayed open for only a few hours", correct=True),
                    option("أؤجله إلى نهاية الأسبوع مع بقية التحديثات", "Leave it until the end of the week with the other updates",
                           "التحديث الحرج لا يعامل كبقية التحديثات", "A critical update is not treated like the other updates"),
                ], explanation=S("ثبت التحديثات الأمنية في أقرب وقت ممكن وخاصة الحرجة منها", "Install security updates as soon as possible and especially critical ones"),
                   situation=S("""ظهر على حاسوب العمل إشعار بتحديث أمني حرج
وأمامك عرض تقديمي بعد ساعة""",
                               """A critical security update notice appears on your work computer
You have a presentation in an hour"""), attempts=1, cue=S("تحديث أمني حرج\nعرض تقديمي بعد ساعة", "A critical security update notice\nYou have a presentation in an hour")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أطابق الرقم الظاهر مع رقم البنك في بطاقتي ثم أقرأ الرمز", "Check the number shown against the bank number on my card and then read the code",
                           "الرقم الظاهر في المكالمة قد يزيف ليطابق رقم بنكك", "The number shown on a call can be faked to match your bank number"),
                    option("أطلب منه أن يعاود الاتصال بعد ساعة لأتأكد أنه من البنك", "Ask him to call me back in an hour so I can be sure he is from the bank",
                           "المحتال أيضا يستطيع أن يعاود الاتصال بعد ساعة", "A scammer can also call you back in an hour"),
                    option("أنهي المكالمة وأتصل بالبنك بنفسي على رقمه", "Hang up and call the bank myself on its number",
                           "الرمز بقي معك\nوالمكالمة التي تبدؤها أنت برقم البنك تصل إلى البنك لا إلى من اتصل", "The code stayed with you\nA call you start on the bank number reaches the bank and not whoever called", correct=True),
                ], explanation=S("""الرقم الظاهر في المكالمة قد يزيف فما يظهر فيها لا يثبت من المتصل
ولن يطلب منك متصل صادق رمز التحقق ولو قال إنه من البنك""",
                                 """The number shown on a call can be faked so what the call shows does not prove who is calling
No genuine caller will ask for your verification code even one who says he is from the bank"""),
                   situation=S("""يصلك اتصال يظهر فيه اسم بنكك ورقمه الذي تعرفه
يقول المتصل إن عملية مريبة على حسابك ويطلب الرمز الذي وصلك الآن ليوقفها""",
                               """A call shows the name of your bank and the number you know
The caller says there is a suspicious payment on your account and asks for the code you just received to stop it"""), attempts=1, cue=S("يظهر فيه اسم بنكك ورقمه الذي تعرفه\nيطلب الرمز الذي وصلك الآن", "shows the name of your bank and the number you know\nasks for the code you just received")),
                question(T("ما خطوتك التالية", "What is your next step"), [
                    option("أبلغ أولا وأنتظر ما يطلبه المسؤولون قبل أي تغيير", "Report it first and wait for instructions before changing anything",
                           "الإبلاغ وحده لا يغير كلمة المرور التي صارت عند غيرك", "Reporting alone does not change the password someone else now has"),
                    option("أغير كلمة المرور الآن وأبلغ فورا بالطريقة المعتمدة", "Change the password now and report it straight away the approved way",
                           "كلمة المرور التي كتبتها في الاستبيان لم تعد تفتح بريدك\nومن يتلقى البلاغ يعلم مبكرا فيستطيع أن يساعد", "The password you typed into the survey no longer opens your email\nWhoever receives the report knows early and can help", correct=True),
                    option("أغيرها في نهاية الدوام ثم أبلغ مديري", "Change it at the end of the day and then tell my manager",
                           "تأخير الإبلاغ إلى نهاية الدوام يؤخر المساعدة", "Leaving the report until the end of the day delays help"),
                ], explanation=S("إن أعطيت كلمة مرورك فغيرها فورا وأبلغ فورا بالطريقة التي تعتمدها شركتك", "If you gave your password away change it at once and report it straight away the way your company approves"),
                   situation=S("""ملأت صباحا استبيانا وصلك على تطبيق المحادثة باسم الموارد البشرية
وفي آخره طلب كلمة مرور بريد العمل فكتبتها
بعد الظهر قرأت تحذيرا من استبيانات مزيفة بهذا الاسم
ومديرك في اجتماع طويل""",
                               """This morning you filled in a survey sent by chat in the name of human resources
At the end it asked for your work email password and you typed it
This afternoon you read a warning about fake surveys with that name
Your manager is in a long meeting"""), attempts=1, cue=S("طلب كلمة مرور بريد العمل فكتبتها\nتحذيرا من استبيانات مزيفة\nومديرك في اجتماع طويل", "asked for your work email password and you typed it\na warning about fake surveys\nYour manager is in a long meeting")),
                question(T("ماذا تفعل بهذه الرسالة", "What do you do with this message"), [
                    option("أضغط الرابط وأتوقف إن طلب كلمة المرور", "Open the link and stop if it asks for my password",
                           "الرابط نفسه قد يقودك إلى صفحة ضارة قبل أن يطلب منك شيئا", "The link itself may take you to a harmful page before it asks you for anything"),
                    option("أستعمل زر الإبلاغ في البريد ثم أتخلص منه", "Use the report button in my email and then get rid of it",
                           "لم يحصل المرسل منك على شيء\nوالبلاغ يحميك ويحمي غيرك", "The sender got nothing from you\nThe report protects you and others", correct=True),
                    option("أرد عليه وأسأل هل هو حقيقي", "Reply and ask whether it is real",
                           "الجواب يأتيك من مرسل الرسالة نفسه", "The answer comes from the sender of the message himself"),
                ], explanation=S("""ادعاء جهة داخلية والاستعجال ورابط يطلب الضغط من علامات الاحتيال في هذا البريد
وفي بريد العمل أبلغ أيضا بالطريقة التي تعتمدها شركتك""",
                                 """A sender claiming to be an internal department and urgency and a link to open are signs of a scam in this email
In work email also report it the way your company approves"""),
                   situation=S("""بريد عنوانه صندوق بريدك ممتلئ تقريبا
يقول إنك ستفقد رسائلك إن لم تضغط الرابط خلال يوم والمرسل يحمل اسم قسم تقنية المعلومات""",
                               """An email titled your mailbox is almost full
It says you will lose your messages unless you open the link within a day and the sender is named IT department"""), attempts=1, cue=S("إن لم تضغط الرابط خلال يوم\nالمرسل يحمل اسم قسم تقنية المعلومات", "unless you open the link within a day\nthe sender is named IT department")),
                question(T("كيف تتعامل مع النموذج", "How do you handle the form"), [
                    option("أملأ النموذج الذي أخبرنا به مديري", "Fill in the form my manager told us about",
                           "إعلان المدير عن نموذج لا يثبت أن هذا البريد بعينه هو النموذج الذي قصده", "Your manager announcing a form does not prove that this particular email is the form he meant"),
                    option("أفتح الرابط وأتأكد أن الصفحة تحمل شعار الشركة قبل أن أملأ", "Open the link and make sure the page has the company logo before I fill it in",
                           "الشعار لا يثبت من أنشأ الصفحة فقد يستعمل المحتال الشعار الحقيقي", "A logo does not prove who made the page because a scam can use the real logo"),
                    option("أتأكد من المالية برقمها المعروف قبل أن أملأه", "Check with finance on its known number before filling it in",
                           "رقم حسابك لم يخرج قبل أن تعرف من يطلبه\nوالمالية التي تصل إليها برقمها المعروف تعرف هل أرسلت هذا النموذج", "Your account number did not leave before you knew who was asking\nFinance on its known number can tell you whether it sent this form", correct=True),
                ], explanation=S("""طلب بيانات مالية عبر رابط تتحقق منه عبر قناة تعرفها ولو كنت تتوقعه
فقد يستغل المحتال خبرا أو حدثا متوقعا ليبدو طلبه في وقته""",
                                 """A request for financial details through a link is checked through a channel you know even when you expected it
A scammer may use news or an expected event to make a request seem timely"""),
                   situation=S("""قال مديرك في اجتماع الصباح إن المالية سترسل اليوم نموذجا لتحديث بيانات الرواتب
بعد ساعة وصلك بريد باسم المالية
فيه رابط لنموذج يطلب رقم حسابك البنكي قبل نهاية اليوم""",
                               """At the morning meeting your manager said finance would send a form today to update salary details
An hour later an email arrives in the name of finance
It has a link to a form asking for your bank account number before the end of the day"""), attempts=1, cue=S("المالية سترسل اليوم نموذجا\nرابط لنموذج يطلب رقم حسابك البنكي", "finance would send a form today\na link to a form asking for your bank account number")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أكتب الرمز في جهازه بنفسي دون أن أقرأه له", "Type the code into his device myself without reading it to him",
                           "كتابته بيدك في جهازه ليست أسلم من قراءته له", "Typing it into his device yourself is no safer than reading it to him"),
                    option("أعطيه الرمز بعد أن أتأكد من مديره أنه يحتاج الدخول", "Give him the code after checking with his manager that he needs access",
                           "مديره لا رأي له في رمز وصل إلى هاتفك", "His manager has no say over a code that came to your phone"),
                    option("لا أعطيه الرمز ويحل أمر دخوله مع المسؤول عن النظام", "Keep the code and let him sort out his access with whoever runs the system",
                           "الرمز الذي وصل إلى هاتفك بقي عندك\nوأمر دخول زميلك يحله المسؤول عن النظام لا هاتفك", "The code that came to your phone stayed with you\nWhoever runs the system sorts out access for your colleague and your phone stays out of it", correct=True),
                ], explanation=S("رمز التحقق لك وحدك ولا يعطى لأحد ولو كان زميلا تعرفه", "A verification code is only for you and is never handed over even to a colleague you know"),
                   situation=S("""زميل في المكتب المجاور يقول إن رمزا وصل إلى هاتفك بالخطأ
ويقول إنه يخص حسابه في نظام العمل ويطلب أن تقرأه له""",
                               """A colleague at the next desk says a code came to your phone by mistake
He says it belongs to his account in a work system and asks you to read it to him"""), attempts=1, cue=S("رمزا وصل إلى هاتفك بالخطأ\nيطلب أن تقرأه له", "a code came to your phone by mistake\nasks you to read it to him")),
                question(T("ماذا تفعل", "What do you do"), [
                    option("أبدأ استعماله الآن في هذا النظام", "Start using it now in this system",
                           "من يسرق كلمة مرور هذا النظام سيحتاج أيضا إلى الطريقة الثانية", "Anyone who steals the password for this system will also need the second way in", correct=True),
                    option("أغير كلمة المرور إلى أقوى وأؤجل التحقق بخطوتين", "Change the password to a stronger one and leave two step verification for later",
                           "كلمة المرور القوية قد تسرق أيضا", "A strong password can be stolen too"),
                    option("أتركه هنا ما دام بريد العمل محميا به", "Leave it off here since my work email already has it",
                           "حماية بريد العمل لا تمتد إلى هذا النظام", "The protection on your work email does not reach this system"),
                ], explanation=S("""الطريقة الثانية تجعل الدخول إلى الحساب أصعب بكثير حتى بعد سرقة كلمة مروره
فاستعملها في كل حساب يتيحها""",
                                 """A second way to sign in makes getting into the account much harder even after its password is stolen
So use it on every account that offers it"""),
                   situation=S("يتيح نظام جديد في العمل التحقق بخطوتين ويتركه اختياريا", "A new system at work offers two step verification and leaves it optional"), attempts=1, cue=S("ويتركه اختياريا", "leaves it optional")),
                notice("""إن لم تعرف بعد طريقة الإبلاغ في شركتك فاسأل مديرك اليوم
فستحتاجها في الدقائق الأولى بعد أي خطأ""",
                       """If you do not yet know how to report in your company ask your manager today
You will need it in the first minutes after any mistake"""),
                sources(NCSC_SPOT, CISA_PHISHING, FTC_PHISHING, FTC_CODE, FTC_SMALL, FTC_TECH, NCSC_PAYMENT, NCSC_END_USERS, NCSC_BREACHES, NCSC_ACCOUNTS, CISA_PASSWORDS, CISA_MFA, NCSC_SHARED, CISA_UPDATES),
            ),
        ),
    ],
}
