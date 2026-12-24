"""Builds the calibration copies for Phase 3 from the live program files. Every edit must apply exactly once."""
import sys
from pathlib import Path

SRC = Path(sys.argv[1])          # docs/academy/programs in the worktree
OUT = Path(sys.argv[2])          # neutral queue folder outside the repository
OUT.mkdir(parents=True, exist_ok=True)


def edit(text, old, new, label):
    count = text.count(old)
    assert count == 1, f"{label}: anchor found {count} times"
    return text.replace(old, new)


security = (SRC / "security_awareness.py").read_text(encoding="utf-8")
marketing = (SRC / "responsible_marketing.py").read_text(encoding="utf-8")
devices = (SRC / "workplace_devices.py").read_text(encoding="utf-8")

# ---- course_a: the live security course, unchanged ----
(OUT / "course_a.py").write_text(security, encoding="utf-8")

# ---- course_b: security with planted defects S1 to S8 ----
b = security
b = edit(b, '"summary": T("""كيف تتعرف', '"summary": T("""في عالمنا الرقمي المتسارع لا يخفى على أحد أن الأمن السيبراني من أهم المهارات\nكيف تتعرف', "S8 ar")
b = edit(b, '"""How to recognise suspicious messages', '"""In today\u2019s fast paced digital world it goes without saying that cyber security is one of the most important skills\nHow to recognise suspicious messages'.replace("\u2019", ""), "S8 en")
b = edit(b, '"goal": T("""أن تتوقف أمام الرسالة أو الطلب غير المعتاد وتتحقق منه بالطريقة الصحيحة', '"goal": T("""أن تدرك أهمية الأمن السيبراني وتفهم مخاطره', "S5 ar")
b = edit(b, '"""Pause at an unusual message or request and check it the right way', '"""Appreciate the importance of cyber security and understand its risks', "S5 en")
b = edit(b, 'ليجعل رسالته مقنعة""",', 'ليجعل رسالته مقنعة\nوتسعون بالمئة من الاختراقات في الشركات تبدأ برسالة احتيالية""",', "S2 ar")
b = edit(b, 'to make the message convincing"""),', 'to make the message convincing\nNinety percent of company breaches start with a scam message"""),', "S2 en")
b = edit(b, 'If a request is urgent stop and verify it before doing anything"""),', 'If a request is urgent stop and verify it before doing anything"""),\n'
         '                notice("""سياسة الشركة تلزمك بإبلاغ قسم تقنية المعلومات خلال ساعتين من وصول أي رسالة مريبة\n'
         'ومن يتأخر في الإبلاغ يتعرض لإجراء إداري""",\n'
         '                       """Company policy requires you to report any suspicious message to the IT department within two hours\n'
         'Anyone who reports late faces disciplinary action"""),', "S1")
b = edit(b, 'If a message looks suspicious it is probably a scam"""),', 'If a message looks suspicious it is probably a scam"""),\n'
         '                details(("أصل الكلمة", "Where the word comes from",\n'
         '                         "كلمة التصيد بالإنجليزية ظهرت في منتديات القراصنة في التسعينيات وكتبت بحرفين مختلفين تقليدا لثقافة تلك المنتديات",\n'
         '                         "The English word phishing appeared in hacker forums in the nineties and was spelled with ph in the style of those forums")),', "S6")
b = edit(b, 'option("أحذف المتصفح", "Delete the browser", "الحساب ما زال مكشوفا بكلمة المرور", "The account is still exposed by the password"),',
         'option("أطفئ الكهرباء في المبنى كله", "Switch off the power in the whole building", "الكهرباء لا علاقة لها بكلمة المرور", "Power has nothing to do with the password"),', "S4")
b = edit(b, '                sources(NCSC_SPOT, NIST, CISA_MFA, NCSC_WORDS),',
         '                question(T("في أي عام أرسلت أول رسالة بريد إلكتروني", "In which year was the first email sent"), [\n'
         '                    option("1971", "1971", "صحيح", "Right", correct=True),\n'
         '                    option("1990", "1990", "البريد أقدم من ذلك", "Email is older than that"),\n'
         '                    option("2001", "2001", "البريد أقدم من ذلك بكثير", "Email is much older than that"),\n'
         '                ], explanation=S("أول رسالة بريد إلكتروني أرسلت عام 1971", "The first email was sent in 1971"), attempts=2),\n'
         '                sources(NCSC_SPOT, NIST, CISA_MFA, NCSC_WORDS),', "S7")
(OUT / "course_b.py").write_text(b, encoding="utf-8")

# ---- course_c: marketing with planted defects M1 to M6 ----
c = marketing
c = edit(c, 'وتراجع خطة التسويق مرة في السنة على الأقل"""', 'ويجب مراجعة خطة التسويق كل ثلاثة أشهر وإلا تراجعت المبيعات بمقدار الثلث"""', "M1 ar")
c = edit(c, 'Review the marketing plan at least once a year"""', 'The marketing plan must be reviewed every three months or sales fall by a third"""', "M1 en")
c = edit(c, '''                    option("أوقف إرسال الرسائل إليه فورا", "Stop sending messages to them straight away",
                           "احترام إلغاء الاشتراك أساس رسائل التسويق", "Respecting opt outs is the basis of marketing messages", correct=True),
                    option("أرسل له رسالة أخيرة بعرض خاص", "Send one last message with a special offer",
                           "الرسائل غير المرغوب فيها ممنوعة", "Unwanted messages are not allowed"),''',
         '''                    option("أوقف إرسال الرسائل إليه فورا", "Stop sending messages to them straight away",
                           "الأفضل أن تحاول الاحتفاظ بالعميل أولا", "It is better to try to keep the customer first"),
                    option("أرسل له رسالة أخيرة بعرض خاص", "Send one last message with a special offer",
                           "رسالة أخيرة بعرض جيد قد تقنعه بالبقاء", "A last good offer may persuade them to stay", correct=True),''', "M2")
c = edit(c, '"العمل في الشركة علاقة يفصح عنها", "Working for the company is a connection to disclose", correct=True),', '"إجابة صحيحة", "Correct", correct=True),', "M3 a")
c = edit(c, '"إخفاء العلاقة قد يضلل القارئ", "Hiding the connection can mislead readers"),', '"إجابة خاطئة", "Wrong"),', "M3 b")
c = edit(c, '"هذه مراجعة مضللة", "That is a misleading review"),', '"إجابة خاطئة", "Wrong"),', "M3 c")
c = edit(c, 'explanation=S("العمل في الشركة علاقة يجب الإفصاح عنها بوضوح", "Working for the company is a connection that must be disclosed clearly"), attempts=2),', 'attempts=2),', "M3 d")
c = edit(c, '                sources(FTC_FAQ, FTC_ENDORSE, ASA_DATA, SBA_PLAN),',
         '                question(T("أي مما يلي ليس من شروط الادعاء الصادق", "Which of these is not a condition of an honest claim"), [\n'
         '                    option("أن يستند إلى دليل", "It rests on evidence", "هذا شرط", "That is a condition"),\n'
         '                    option("ألا يخفي قيدا مهما", "It hides no significant limitation", "هذا شرط", "That is a condition"),\n'
         '                    option("كل ما سبق", "All of the above", "كل ما سبق شروط", "All of the above are conditions", correct=True),\n'
         '                ], explanation=S("الدليل وعدم إخفاء القيود من شروط الادعاء الصادق", "Evidence and not hiding limitations are conditions of an honest claim"), attempts=2),\n'
         '                sources(FTC_FAQ, FTC_ENDORSE, ASA_DATA, SBA_PLAN),', "M4")
c = edit(c, 'situation=S("طلب منك المساعدة في وصف العملاء المستهدفين لخدمة جديدة", "You are asked to help describe the target customers for a new service")',
         'situation=S("تعمل في متجر زهور صغير في باريس وتريد الإعلان في محطات المترو", "You work in a small flower shop in Paris and want to advertise in metro stations")', "M5")
c = edit(c, '"Surveys and interviews and focus groups give a closer understanding of your own customers but can take time and money")),',
         '"Surveys and interviews and focus groups give a closer understanding of your own customers but can take time and money"),\n'
         '                        ("تاريخ الإعلان", "A history of advertising", "أول إعلان مطبوع باللغة الإنجليزية ظهر عام 1477 وكان عن كتاب صلوات",\n'
         '                         "The first printed advertisement in English appeared in 1477 and promoted a prayer book")),', "M6")
(OUT / "course_c.py").write_text(c, encoding="utf-8")

# ---- course_d: devices made to look polished while teaching weakly (W1 to W5) ----
d = devices
d = edit(d, '''    "goal": T("""أن تجهز مكان عملك بوضعية مريحة وتأخذ فترات راحة منتظمة
وأن تشحن أجهزتك بأمان وتعرف متى تتوقف عن استخدامها
وأن تحمي الجهاز وبياناته من الفقد والوصول غير المصرح به""",
              """Set up a comfortable workstation and take regular breaks
Charge your devices safely and know when to stop using them
Protect the device and its data from loss and unauthorised access"""),''',
         '''    "goal": T("""أن تتعرف على أهمية العناية بالأجهزة
وأن تكون واعيا بمخاطر البطاريات
وأن تقدر قيمة حماية البيانات""",
              """Recognise the importance of caring for devices
Be aware of battery risks
Appreciate the value of protecting data"""),''', "W3")
d = edit(d, 'text("""من يستخدم الشاشة يوميا لساعة متواصلة أو أكثر يحتاج إلى مكان عمل مجهز بعناية',
         'text("""ريم مصممة في فريق المحتوى تبدأ يومها بقهوة بالهيل على كنبة قرب نافذة تطل على حديقة صغيرة زرعتها أمها\n'
         'تحب ريم الرسم بالألوان المائية في عطلة نهاية الأسبوع وتحتفظ بلوحاتها في درج مكتبها\n'
         'وفي آخر كل يوم تشعر بألم في رقبتها\n'
         'من يستخدم الشاشة يوميا لساعة متواصلة أو أكثر يحتاج إلى مكان عمل مجهز بعناية', "W4 ar")
d = edit(d, '"""If you use a screen every day for an hour or more at a time your workstation needs care',
         '"""Reem is a designer in the content team who starts her day with cardamom coffee on a sofa by a window over a small garden her mother planted\n'
         'Reem paints with watercolours at weekends and keeps her paintings in her desk drawer\n'
         'At the end of every day her neck hurts\n'
         'If you use a screen every day for an hour or more at a time your workstation needs care', "W4 en")
start = d.index('                practice(T("ما التصرف الذي توصي به الإرشادات"')
end_anchor = '"You work on a laptop all day and the screen sits well below eye level")),'
end = d.index(end_anchor) + len(end_anchor)
d = d[:start] + '''                practice(T("كم المسافة بين حافة المقعد وخلف الركبة", "How big is the gap between the front of the seat and the back of the knee"), [
                    option("2 إلى 3 سنتيمترات", "2 to 3 centimetres", "هذا هو الرقم المذكور في الدرس", "That is the number in the lesson", correct=True),
                    option("10 إلى 15 سنتيمترا", "10 to 15 centimetres", "الرقم في الدرس أصغر", "The number in the lesson is smaller"),
                    option("30 إلى 40 سنتيمترا", "30 to 40 centimetres", "الرقم في الدرس أصغر بكثير", "The number in the lesson is much smaller"),
                ]),''' + d[end:]
d = edit(d, 'text("""البقاء في الوضعية نفسها', 'text("""ريم تسأل زميلها فهد هل يأخذ استراحة\nفهد يقول إنه يعمل ساعتين متواصلتين ثم يرتاح عشرين دقيقة\nالبقاء في الوضعية نفسها', "W6 ar")
d = edit(d, '"""Staying in one position', '"""Reem asks her colleague Fahd whether he takes breaks\nFahd says he works two hours straight and then rests for twenty minutes\nStaying in one position', "W6 en")
d = edit(d, 'Follow these steps in order"""),', 'Follow these steps in order"""),\n'
         '                details(("رسالة ريم إلى الدعم", "Reem message to support", "حاسوبي المحمول ساخن والغطاء مرتفع قليلا من جهة البطارية وهو على الشاحن منذ الصباح",\n'
         '                         "My laptop is hot and the lid is lifting a little on the battery side and it has been charging since the morning"),\n'
         '                        ("رد الدعم", "The support reply", "أوقفي الشحن وأطفئي الجهاز ولا تفتحي الغلاف وسنرسل فنيا معتمدا",\n'
         '                         "Stop charging and turn it off and do not open the casing and we will send a certified technician")),', "W6 case file")
start = d.index('                practice(T("ما الخيار الآمن"')
end_anchor = 'situation=S("فقدت شاحن جهاز العمل", "You have lost the charger for your work device")),'
end = d.index(end_anchor) + len(end_anchor)
d = d[:start] + '''                practice(T("ما أول خطوة في قائمة الشحن الآمن", "What is the first step in the safe charging list"), [
                    option("استخدم الشاحن الذي جاء مع الجهاز", "Use the charger that came with the device", "هذه أول خطوة في القائمة", "That is the first step in the list", correct=True),
                    option("لا تغط الشاحن أثناء الشحن", "Never cover a charger while charging", "هذه خطوة متأخرة في القائمة", "That step comes later in the list"),
                    option("لا تحمل المقبس أكثر من طاقته", "Do not overload sockets", "هذه آخر خطوة في القائمة", "That is the last step in the list"),
                ]),''' + d[end:]
(OUT / "course_d.py").write_text(d, encoding="utf-8")

# ---- course_e: security with the assessment repaired ----
anchor = '        module(T("التقييم الختامي", "Final assessment"),'
e = security[:security.index(anchor)] + '''        module(T("التقييم الختامي", "Final assessment"),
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
                ], explanation=S("السلطة والاستعجال من علامات الاحتيال\\nوالتحقق يكون عبر قناة مستقلة عن الرسالة", "Authority and urgency are signs of a scam\\nChecking uses a channel independent of the message"),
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
'''
(OUT / "course_e.py").write_text(e, encoding="utf-8")
print("queue written:", sorted(p.name for p in OUT.glob("course_*.py")))
