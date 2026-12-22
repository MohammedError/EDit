"""Finished copy for every transactional email, written separately for Arabic and English (not translated line by
line). Placeholders in braces are filled at send time; tests check that none is left over.

Each entry has: subject, preheader, heading, lead (paragraphs before the code/facts), and optionally code_note,
button, after (paragraphs after), closing. Numbers are kept in Western digits in both languages, the same as the
code and the certificate number the reader has to type or compare.
"""

PRODUCT = {"ar": "تمهل", "en": "Pause"}
EXPERIENCE = {"ar": "خمس وقفات", "en": "Five Pauses"}

# The creator credit, set as its own band under the message. The organisation's name is never translated.
ORGANISATION = "EVES ARTS"
CREDIT = {
    "ar": {"label": "من تطوير", "before": "فريق", "after": "", "text": "من تطوير فريق EVES ARTS"},
    "en": {"label": "Created by", "before": "", "after": "Team", "text": "Created by the EVES ARTS team"},
}

FOOTER = {
    "ar": [
        "وصلتك هذه الرسالة لأن عنوانك أدخل في {site}\nلا نراسلك إلا بشأن الدخول وشهادتك ولا نرسل نشرات بريدية",
        "لن تطلب منك تمهل رمزا أو كلمة مرور أو بيانات بنكية لا بالبريد ولا بالهاتف",
    ],
    "en": [
        "You are receiving this because this address was entered on {site}\nWe only email you about signing in and your certificate\nNo newsletters",
        "Pause will never ask you for a code a password or bank details by email or by phone",
    ],
}

NEVER_SHARE = {
    "ar": "لا تشارك هذا الرمز مع أحد\nلن يطلبه منك أحد من تمهل لا باتصال ولا برسالة ولا ببريد",
    "en": "Never share this code\nNo one from Pause will ever ask you for it\nNot by phone by message or by email",
}

RESEND_NOTE = {
    "ar": "هذا الرمز الجديد يحل محل الرمز الذي أرسلناه قبل قليل والرمز السابق لم يعد يعمل",
    "en": "This new code replaces the one we sent a moment ago\nThe earlier code no longer works",
}
RESEND_PREFIX = {"ar": "رمز جديد ", "en": "New code "}  # joined straight onto the subject

FACT_LABELS = {
    "ar": {"certificate": "رقم الشهادة", "issued": "تاريخ الإصدار", "holder": "الاسم على الشهادة"},
    "en": {"certificate": "Certificate number", "issued": "Issued", "holder": "Name on certificate"},
}

PDF_LANGUAGE = {
    "ar": {"ar": "باللغة العربية", "en": "باللغة الإنجليزية"},
    "en": {"ar": "in Arabic", "en": "in English"},
}

COPY = {
    "verify_code": {
        "ar": {
            "subject": "أكد بريدك لتبدأ خمس وقفات",
            "preheader": "رمزك المكون من ستة أرقام في الداخل ويعمل مرة واحدة خلال {minutes} دقائق",
            "heading": "أكد أنه أنت",
            "lead": ["أدخل هذا الرمز في تمهل لتأكيد بريدك الإلكتروني وبدء خمس وقفات"],
            "code_note": "صالح لمدة {minutes} دقائق ولمرة واحدة فقط",
            "after": [
                NEVER_SHARE["ar"],
                "لم تحاول التسجيل\nربما كتب أحدهم عنوانك عن طريق الخطأ\nيمكنك تجاهل هذه الرسالة فلن يحدث شيء دون الرمز",
            ],
        },
        "en": {
            "subject": "Confirm your email to begin Five Pauses",
            "preheader": "Your 6 digit code is inside\nIt works once for the next {minutes} minutes",
            "heading": "Confirm it is you",
            "lead": ["Enter this code on Pause to confirm your email address and start Five Pauses"],
            "code_note": "Valid for {minutes} minutes\nWorks once",
            "after": [
                NEVER_SHARE["en"],
                "Did not try to sign up\nSomeone may have typed your address by mistake\nYou can ignore this email\nNothing happens without the code",
            ],
        },
    },
    "signin_code": {
        "ar": {
            "subject": "رمز الدخول إلى تمهل",
            "preheader": "استخدمه خلال {minutes} دقائق لتكمل من حيث توقفت",
            "heading": "أهلا بعودتك",
            "lead": ["هذا رمز دخولك إلى تمهل\nستكمل من حيث توقفت أو تفتح شهادتك إن كنت قد حصلت عليها"],
            "code_note": "صالح لمدة {minutes} دقائق ولمرة واحدة فقط",
            "after": [
                NEVER_SHARE["ar"],
                "لم تحاول الدخول\nتجاهل هذه الرسالة\nيبقى حسابك كما هو وتنتهي صلاحية الرمز تلقائيا",
            ],
        },
        "en": {
            "subject": "Your sign-in code for Pause",
            "preheader": "Use it in the next {minutes} minutes to continue where you left off",
            "heading": "Welcome back",
            "lead": ["Here is your code to sign in to Pause\nYou will continue from where you stopped or open your certificate if you have already earned it"],
            "code_note": "Valid for {minutes} minutes\nWorks once",
            "after": [
                NEVER_SHARE["en"],
                "Did not try to sign in\nIgnore this email\nYour account stays as it is and the code expires on its own",
            ],
        },
    },
    "welcome": {
        "ar": {
            "subject": "تم تأكيد بريدك وخمس وقفات بانتظارك",
            "preheader": "نحو أربع دقائق ويحفظ تقدمك أولا بأول\nإليك ما ينتظرك",
            "heading": "أهلا {first_name}",
            "heading_anon": "أهلا بك",
            "lead": [
                "تم تأكيد بريدك الإلكتروني وحسابك جاهز",
                "تأخذك خمس وقفات إلى خمس لحظات يومية يعتمد عليها المحتالون\nرسالة مستعجلة واتصال يطلب رمزا وكلمة مرور مكررة ورابط مقنع والدقيقة التي تلي الخطأ\nكل وقفة تستغرق أقل من دقيقة",
                "يحفظ تقدمك بعد كل خطوة\nإذا أغلقت الصفحة فادخل مجددا بهذا البريد وستكمل من حيث توقفت تماما",
                "في النهاية خمسة أسئلة\nأجب عن أربعة منها على الأقل إجابة صحيحة لتحصل على شهادة يستطيع أي شخص التحقق منها",
            ],
            "button": "تابع خمس وقفات",
        },
        "en": {
            "subject": "Your email is confirmed\nFive pauses to go",
            "preheader": "About four minutes saved as you go\nHere is what to expect",
            "heading": "You are in {first_name}",
            "heading_anon": "You are in",
            "lead": [
                "Your email address is confirmed and your account is ready",
                "Five Pauses takes you through five everyday moments that scams depend on\nAn urgent message a call asking for a code a reused password a convincing link and the minute after a mistake\nEach takes less than a minute",
                "Your progress is saved after every step\nIf you close the page sign in again with this address and you will pick up exactly where you left off",
                "At the end there are five questions\nAnswer at least four correctly and you will receive a certificate that anyone can verify",
            ],
            "button": "Continue Five Pauses",
        },
    },
    "certificate": {
        "ar": {
            "subject": "الشهادة {cert_id}\nأتممت خمس وقفات",
            "preheader": "صدرت في {issued_on} ويستطيع أي شخص التأكد من صحتها عبر رمز QR",
            "heading": "أحسنت يا {first_name}",
            "lead": ["أتممت خمس وقفات وأجبت إجابة صحيحة عن {correct} من {total} أسئلة وصدرت شهادتك"],
            "after": [
                "أرفقنا الشهادة بصيغة PDF {pdf_language}\nويمكنك تنزيلها بالعربية أو الإنجليزية من الزر أدناه خلال {link_days} أيام أو في أي وقت بالدخول بهذا البريد",
            ],
            "button": "نزل شهادتي",
            "closing": [
                "يمكن لأي شخص التحقق من صحتها\nبمسح رمز QR الموجود عليها أو بإدخال رقمها في صفحة التحقق {verify_page}\nسيرى اسمك واسم التجربة والتاريخ فقط ولن يرى بريدك أبدا",
                "العادة التي تبقى معك\nإذا شعرت بالاستعجال فتمهل وتحقق عبر قناة تثق بها أصلا",
            ],
        },
        "en": {
            "subject": "Certificate {cert_id}\nYou completed Five Pauses",
            "preheader": "Issued {issued_on}\nAnyone can confirm it is genuine with its QR code",
            "heading": "Well done {first_name}",
            "lead": ["You completed Five Pauses and answered {correct} of {total} questions correctly\nYour certificate has been issued"],
            "after": [
                "The certificate is attached as a PDF {pdf_language}\nYou can also download it in Arabic or English with the button below for the next {link_days} days or any time by signing in with this address",
            ],
            "button": "Download my certificate",
            "closing": [
                "Anyone can check it is genuine\nScan the QR code on the certificate or enter its number on the verification page at {verify_page}\nThey will see your name the experience and the date never your email",
                "The habit to keep\nWhen something feels urgent pause and check it through a channel you already trust",
            ],
        },
    },
    "certificate_reissued": {
        "ar": {
            "subject": "شهادتك المصححة {cert_id}",
            "preheader": "تحل محل الشهادة {old_id} التي لم تعد صالحة للتحقق",
            "heading": "أعيد إصدار شهادتك",
            "lead": [
                "أعيد إصدار شهادة خمس وقفات الخاصة بك بعد تصحيح بياناتها ورقمها الجديد {cert_id}",
                "أما الشهادة السابقة {old_id} فقد سحبت وتظهر صفحة التحقق أنها استبدلت وتشير إلى الشهادة الجديدة",
            ],
            "after": [
                "أرفقنا الشهادة الجديدة بصيغة PDF {pdf_language}\nويمكنك تنزيلها بالعربية أو الإنجليزية من الزر أدناه خلال {link_days} أيام أو في أي وقت بالدخول بهذا البريد",
            ],
            "button": "نزل شهادتي",
        },
        "en": {
            "subject": "Your corrected certificate {cert_id}",
            "preheader": "It replaces certificate {old_id} which no longer verifies",
            "heading": "Your certificate was reissued",
            "lead": [
                "Your Five Pauses certificate was reissued with corrected details\nIts new number is {cert_id}",
                "The previous certificate {old_id} has been withdrawn\nThe verification page now shows it as replaced and points to the new one",
            ],
            "after": [
                "The new certificate is attached as a PDF {pdf_language}\nYou can also download it in Arabic or English with the button below for the next {link_days} days or any time by signing in with this address",
            ],
            "button": "Download my certificate",
        },
    },
    "certificate_link": {
        "ar": {
            "subject": "شهادتك من خمس وقفات\nرابط التنزيل في الداخل",
            "preheader": "يعمل الرابط لمدة {hours} ساعة\nإن لم تطلبه فتجاهل هذه الرسالة",
            "heading": "شهادتك جاهزة للتنزيل",
            "lead": ["طلبت تنزيل شهادتك من خمس وقفات {cert_id}\nيفتح الزر أدناه الشهادة بالعربية أو الإنجليزية ويعمل لمدة {hours} ساعة من الآن"],
            "button": "نزل شهادتي",
            "after": ["لم تطلب هذا\nيمكنك تجاهل الرسالة\nفالرابط لا يفتح إلا شهادتك وتنتهي صلاحيته تلقائيا"],
        },
        "en": {
            "subject": "Your Five Pauses certificate\nDownload link inside",
            "preheader": "The link works for {hours} hours\nIf you did not ask for it you can ignore this email",
            "heading": "Here is your certificate",
            "lead": ["You asked to download your Five Pauses certificate {cert_id}\nThe button below opens it in Arabic or English and works for the next {hours} hours"],
            "button": "Download my certificate",
            "after": ["Did not ask for this\nYou can ignore this email\nThe link only opens your certificate and it expires on its own"],
        },
    },
}
