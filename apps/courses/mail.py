"""The Academy's email: only individual messages about the reader's own account or certificate. Sending, retries,
duplicates and bounces belong to the outbox; this file decides what a message says. Each message has one purpose, one
button and a plain-text twin, and is written separately in each language.

The Academy is not a mailing platform: it has no campaigns, broadcasts, announcements or reminders. The company reaches
its employees through its own channels.

Nothing secret is stored with a queued message: it is written from the database at the moment it is sent, and cancelled
if it has become pointless (the certificate was revoked meanwhile).
"""

from pathlib import Path

from django.conf import settings
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import translation
from django.utils.formats import date_format

from apps.core.site import public_url
from apps.outbox.email_service import RenderedEmail

from . import covers

# Pictures are linked from the site at fixed addresses (scripts/build_email_assets.py): Outlook on phones showed the
# picture carried inside the message as a broken box (owner report, 23 December 2026).
EMAIL_ASSETS = "/static/studio/brand/email/"
LOGO_ALT = {"ar": "فنون حواء EVES ARTS", "en": "EVES ARTS فنون حواء"}  # visible text writes the brand without the apostrophe

# Every message, in each language written on its own (never translated word for word). Fields:
#   subject, heading; lead: why this message came; body: what it is about; button; expires: how long the link works;
#   safety: what to do if it wasn't you; after: one more useful sentence. Empty fields are simply left out.
#   code_label: a message that carries a code (account confirmation, password reset, Administrator recovery) shows the
#   code under this label and has no button and no link at all. The mail provider sends every link through its click
#   tracker; when the tracker failed on 24 December 2026 no confirmation link worked (apps/accounts/codes.py).
COPY = {
    "account_verify": {
        "ar": {"subject": "رمز تفعيل حسابك في أكاديمية فنون حواء", "heading": "خطوة واحدة تفصلك عن الأكاديمية",
               "lead": "طلبت إنشاء حساب في أكاديمية فنون حواء بهذا البريد",
               "body": ["اكتب هذا الرمز في صفحة التفعيل وسيتفعل حسابك مباشرة\nإن أغلقت الصفحة فادخل إلى الأكاديمية واختر تفعيل الحساب"],
               "code_label": "رمز التفعيل", "button": "",
               "expires": "الرمز صالح لمدة 30 دقيقة ويستخدم مرة واحدة",
               "safety": "إن لم تطلب إنشاء حساب فتجاهل هذه الرسالة\nلن يتفعل أي حساب دون هذا الرمز\nلا تشارك هذا الرمز مع أحد", "after": ""},
        "en": {"subject": "Your EVES ARTS Academy activation code", "heading": "One step to your Academy account",
               "lead": "You asked to create an EVES ARTS Academy account with this email address",
               "body": ["Type this code on the activation page and your account switches on straight away\nIf you closed the page open the Academy and choose Activate your account"],
               "code_label": "Activation code", "button": "",
               "expires": "The code works once and for 30 minutes",
               "safety": "If you did not ask for an account you can ignore this email\nNothing is activated without this code\nDo not share this code with anyone", "after": ""},
    },
    "account_verify_again": {
        "ar": {"subject": "رمز تفعيل جديد لحسابك", "heading": "هذا رمز التفعيل الجديد",
               "lead": "أرسلنا إليك رمزا جديدا كما طلبت",
               "body": ["اكتب هذا الرمز في صفحة التفعيل وسيتفعل حسابك مباشرة"],
               "code_label": "رمز التفعيل", "button": "",
               "expires": "الرمز صالح لمدة ثلاثين دقيقة ويستخدم مرة واحدة",
               "safety": "إن لم تطلب رمزا جديدا فتجاهل هذه الرسالة\nلا تشارك هذا الرمز مع أحد", "after": ""},
        "en": {"subject": "Your new activation code", "heading": "Here is your new activation code",
               "lead": "We have sent you a new code as you asked",
               "body": ["Type this code on the activation page and your account switches on straight away"],
               "code_label": "Activation code", "button": "",
               "expires": "This code works once and expires in 30 minutes",
               "safety": "If you did not ask for a new code you can ignore this email\nDo not share this code with anyone", "after": ""},
    },
    "password_reset": {
        "ar": {"subject": "رمز إعادة تعيين كلمة المرور في أكاديمية فنون حواء", "heading": "اختر كلمة مرور جديدة",
               "lead": "وصلنا طلب لإعادة تعيين كلمة مرور حسابك",
               "body": ["اكتب هذا الرمز في صفحة كلمة المرور الجديدة ثم اختر كلمة المرور"],
               "code_label": "رمز إعادة التعيين", "button": "",
               "expires": "الرمز صالح لمدة ثلاثين دقيقة ويستخدم مرة واحدة",
               "safety": "إن لم تطلب ذلك فتجاهل هذه الرسالة\nتبقى كلمة مرورك الحالية كما هي\nلا تشارك هذا الرمز مع أحد", "after": ""},
        "en": {"subject": "Your EVES ARTS Academy password reset code", "heading": "Choose a new password",
               "lead": "We received a request to reset the password for your account",
               "body": ["Type this code on the new password page and choose your new password"],
               "code_label": "Reset code", "button": "",
               "expires": "This code works once and expires in 30 minutes",
               "safety": "If you did not ask for this you can ignore this email\nYour current password stays as it is\nDo not share this code with anyone", "after": ""},
    },
    "password_changed": {
        "ar": {"subject": "تغيرت كلمة مرور حسابك في أكاديمية فنون حواء", "heading": "تغيرت كلمة المرور",
               "lead": "نبلغك بأن كلمة مرور حسابك في الأكاديمية تغيرت للتو",
               "body": ["إن كنت أنت من غيرها فلا يلزمك أي إجراء"], "button": "الدخول إلى الأكاديمية",
               "expires": "",
               "safety": "إن لم تغيرها بنفسك فاختر كلمة مرور جديدة فورا من صفحة الدخول\nثم أخبرنا لنساعدك", "after": ""},
        "en": {"subject": "Your EVES ARTS Academy password was changed", "heading": "Your password was changed",
               "lead": "The password for your Academy account was changed just now",
               "body": ["If you made this change there is nothing more to do"], "button": "Sign in",
               "expires": "",
               "safety": "If you did not change it choose a new password from the sign in page straight away\nThen let us know so we can help", "after": ""},
    },
    "account_exists": {
        "ar": {"subject": "لديك حساب في أكاديمية فنون حواء", "heading": "لديك حساب بهذا البريد",
               "lead": "وصلنا طلب لإنشاء حساب جديد بهذا البريد وهو مسجل لدينا من قبل",
               "body": ["لم يتغير شيء في حسابك\nادخل بكلمة مرورك المعتادة أو اختر كلمة جديدة من صفحة الدخول"],
               "button": "الدخول إلى الأكاديمية", "expires": "",
               "safety": "إن لم تكن أنت من طلب ذلك فحسابك بأمان ولا يلزمك أي إجراء", "after": ""},
        "en": {"subject": "You already have an EVES ARTS Academy account", "heading": "You already have an account",
               "lead": "We received a request to create a new account with this address and it is already registered",
               "body": ["Nothing in your account has changed\nSign in with your usual password or choose a new one from the sign in page"],
               "button": "Sign in", "expires": "",
               "safety": "If this was not you your account is safe and there is nothing you need to do", "after": ""},
    },
    "account_ready": {
        "ar": {"subject": "أهلا بك في أكاديمية فنون حواء", "heading": "مكانك في الأكاديمية جاهز",
               "lead": "تأكد بريدك وأصبح حسابك مفعلا",
               "body": ["أكاديمية فنون حواء مساحة أنشأتها الشركة لموظفيها ليتعلم كل واحد منا ويطور مهاراته ويكتشف ما يستطيع أن يضيفه",
                        "نرى الإتقان فنا يتعلم ويصقل بالممارسة\nلذلك تجد هنا دورات قصيرة وعملية ومرتبطة بعملك"],
               "steps_title": "ماذا تجد في حسابك",
               "steps": ["الدورات المطلوبة منك والمتاحة لك في مكان واحد مع موعد كل دورة مطلوبة",
                         "تقدمك محفوظ في كل درس فتكمل من حيث توقفت على أي جهاز",
                         "أنشطة وتقييمات تعرف بها موقعك وتشرح لك كل إجابة",
                         "شهاداتك باسمك عند إكمال الدورة واستيفاء شروطها وتصلك نسخة منها بالبريد"],
               "button": "ادخل إلى الأكاديمية",
               "expires": "", "safety": "إن لم تنشئ هذا الحساب فأخبرنا بالرد على هذه الرسالة",
               "after": "ابدأ بدرس واحد\nفالإتقان خطوة صغيرة تتكرر"},
        "en": {"subject": "Welcome to EVES ARTS Academy", "heading": "Your place at the Academy is ready",
               "lead": "Your email is confirmed and your account is active",
               "body": ["EVES ARTS Academy is the space the company created for its people to learn and sharpen their skills and find out what more they can bring to their work",
                        "We see getting better as an art you practise\nSo the courses here are short and practical and tied to the work you do"],
               "steps_title": "What you will find in your account",
               "steps": ["The courses asked of you and the ones open to you in one place with the date for each required course",
                         "Your progress saved in every lesson so you carry on where you stopped on any device",
                         "Activities and assessments that show where you stand and explain every answer",
                         "Your certificates in your name when you complete a course and meet its requirements with a copy by email"],
               "button": "Go to the Academy",
               "expires": "", "safety": "If you did not create this account let us know by replying to this email",
               "after": "Start with one lesson\nGetting better is a small step taken again and again"},
    },
    "sign_in": {
        "ar": {"subject": "رابط الدخول إلى أكاديمية فنون حواء", "heading": "رابط الدخول",
               "lead": "وصلنا طلب برابط دخول إلى حسابك",
               "body": ["اضغط الزر لتدخل إلى الأكاديمية"], "button": "الدخول إلى الأكاديمية",
               "expires": "الرابط صالح لمدة {minutes} دقيقة ويستخدم مرة واحدة",
               "safety": "إن لم تطلب هذا الرابط فتجاهل هذه الرسالة\nلا يستطيع أحد الدخول دون فتحه", "after": ""},
        "en": {"subject": "Your sign in link for EVES ARTS Academy", "heading": "Your sign in link",
               "lead": "We received a request for a sign in link to your account",
               "body": ["Use the button to sign in to the Academy"], "button": "Sign in",
               "expires": "This link works once and expires in {minutes} minutes",
               "safety": "If you did not ask for this link you can ignore this email\nNobody can sign in without opening it", "after": ""},
    },
    "course_passed": {
        "ar": {"subject": "شهادتك في {title}", "heading": "تهانينا على إتمام الدورة",
               "lead": "أتممت الدورة بنجاح وصدرت شهادتك باسمك",
               "body": ["أرفقنا الشهادة بهذه الرسالة بصيغة PDF\nوتجدها أيضا في صفحة الدورة متى احتجتها"],
               "button": "عرض صفحة الدورة", "expires": "", "safety": "",
               "after": "يستطيع أي شخص التحقق من صحة الشهادة برقمها أو بالرمز المطبوع عليها\nولا يظهر له إلا اسمك واسم الدورة وتاريخ إتمامها"},
        "en": {"subject": "Your certificate for {title}", "heading": "Congratulations on completing the course",
               "lead": "You have completed the course and your certificate has been issued in your name",
               "body": ["It is attached to this email as a PDF\nYou can also find it on the course page whenever you need it"],
               "button": "View the course page", "expires": "", "safety": "",
               "after": "Anyone can verify the certificate using its number or the code printed on it\nThey will see only your name with the course and the date you completed it"},
    },
    "personal_course": {
        "ar": {"subject": "دورة جديدة مخصصة لك في أكاديمية فنون حواء", "heading": "خصصت لك دورة جديدة",
               "lead": "أتاحت لك أكاديمية فنون حواء دورة مخصصة لك",
               "body": ["{state}"], "button": "فتح الدورة", "expires": "", "safety": "", "after": ""},
        "en": {"subject": "A new course for you at EVES ARTS Academy", "heading": "A new course for you",
               "lead": "EVES ARTS Academy has made a course available to you",
               "body": ["{state}"], "button": "Open the course", "expires": "", "safety": "", "after": ""},
    },
    "admin_invite": {
        "ar": {"subject": "دعوة لتفعيل حساب مسؤول أكاديمية فنون حواء", "heading": "تفعيل حساب المسؤول",
               "lead": "هذه دعوة لتفعيل حساب المسؤول في أكاديمية فنون حواء",
               "body": ["اضغط الزر لتختار اسم المستخدم وكلمة المرور اللذين تدخل بهما إلى إدارة الأكاديمية\nلا نرسل كلمات المرور بالبريد ولن نطلبها منك"],
               "facts": [["الحساب", "مسؤول الأكاديمية"], ["الدخول", "من صفحة دخول المسؤول باسم المستخدم"]],
               "button": "تفعيل الحساب",
               "expires": "الرابط صالح لمدة أربع وعشرين ساعة ويستخدم مرة واحدة",
               "safety": "إن لم تكن تنتظر هذه الدعوة فلا تفتح الرابط واحذف الرسالة", "after": ""},
        "en": {"subject": "Activate your EVES ARTS Academy administrator account", "heading": "Activate the administrator account",
               "lead": "You have been invited to activate the administrator account for EVES ARTS Academy",
               "body": ["Use the button to choose the username and password you will use to manage the Academy\nWe never send passwords by email and will never ask you for one"],
               "facts": [["Account", "Academy administrator"], ["Signing in", "On the administrator sign in page with the username"]],
               "button": "Activate the account",
               "expires": "This link works once and expires in 24 hours",
               "safety": "If you were not expecting this invitation do not open the link and delete this email", "after": ""},
    },
    "admin_recover": {
        "ar": {"subject": "استعادة دخول مسؤول أكاديمية فنون حواء", "heading": "اختر كلمة مرور جديدة",
               "lead": "وصلنا طلب لاستعادة الدخول إلى حساب المسؤول",
               "body": ["اكتب هذا الرمز في صفحة استعادة الدخول واختر كلمة مرور جديدة\nيبقى اسم المستخدم كما هو"],
               "code_label": "رمز الاستعادة", "button": "",
               "expires": "الرمز صالح لمدة ثلاثين دقيقة ويستخدم مرة واحدة",
               "safety": "إن لم تطلب ذلك فتجاهل هذه الرسالة\nتبقى كلمة المرور الحالية كما هي\nلا تشارك هذا الرمز مع أحد", "after": ""},
        "en": {"subject": "Recover access to the EVES ARTS Academy administrator account", "heading": "Choose a new password",
               "lead": "We received a request to recover access to the administrator account",
               "body": ["Type this code on the recovery page and choose a new password\nThe username stays the same"],
               "code_label": "Recovery code", "button": "",
               "expires": "This code works once and expires in 30 minutes",
               "safety": "If you did not ask for this you can ignore this email\nThe current password stays as it is\nDo not share this code with anyone", "after": ""},
    },
    "admin_activated": {
        "ar": {"subject": "اكتمل تفعيل حساب مسؤول أكاديمية فنون حواء", "heading": "اكتمل تفعيل حساب المسؤول",
               "lead": "حددت للتو اسم المستخدم وكلمة المرور لحساب المسؤول",
               "body": ["يكون الدخول إلى الإدارة من صفحة دخول المسؤول وحدها"], "button": "دخول المسؤول",
               "expires": "",
               "safety": "إن لم تكن أنت من فعل الحساب فاطلب رمز استعادة من صفحة دخول المسؤول فورا", "after": ""},
        "en": {"subject": "The EVES ARTS Academy administrator account is active", "heading": "Administrator account activated",
               "lead": "The username and password for the administrator account were set just now",
               "body": ["Sign in to manage the Academy from the administrator sign in page only"], "button": "Administrator sign in",
               "expires": "",
               "safety": "If this was not you request a recovery code from the administrator sign in page straight away", "after": ""},
    },
    "admin_password_changed": {
        "ar": {"subject": "تغيرت كلمة مرور مسؤول أكاديمية فنون حواء", "heading": "تغيرت كلمة المرور",
               "lead": "تغيرت كلمة مرور حساب المسؤول للتو",
               "body": ["إن كنت أنت من غيرها فلا يلزمك أي إجراء"], "button": "دخول المسؤول",
               "expires": "",
               "safety": "إن لم تغيرها بنفسك فاطلب رمز استعادة من صفحة دخول المسؤول فورا", "after": ""},
        "en": {"subject": "The EVES ARTS Academy administrator password was changed", "heading": "Your password was changed",
               "lead": "The password for the administrator account was changed just now",
               "body": ["If you made this change there is nothing more to do"], "button": "Administrator sign in",
               "expires": "",
               "safety": "If you did not change it request a recovery code from the administrator sign in page straight away", "after": ""},
    },
}
COMMON = {
    "ar": {"hello": "مرحبا {name}", "academy": "أكاديمية فنون حواء", "tagline": "فن الإتقان",
           "sign": "فريق أكاديمية فنون حواء", "contact": "إن احتجت إلى مساعدة فرد على هذه الرسالة",
           "why": "أرسلت إليك هذه الرسالة تلقائيا من أكاديمية فنون حواء", "link": "إن لم يعمل الزر فانسخ هذا الرابط في المتصفح",
           "number": "رقم الشهادة", "course": "الدورة", "holder": "الاسم", "completed": "تاريخ الإتمام",
           "art_full": "لوحة الدورة مكتملة"},
    "en": {"hello": "Hello {name}", "academy": "EVES ARTS Academy", "tagline": "The art of getting better",
           "sign": "The EVES ARTS Academy team", "contact": "If you need any help just reply to this email",
           "why": "This email was sent automatically by EVES ARTS Academy", "link": "If the button does not work copy this link into your browser",
           "number": "Certificate number", "course": "Course", "holder": "Name", "completed": "Completed on",
           "art_full": "The course artwork complete"},
}


# The certificate email as a recognition: the finished painting hung on the night stage with its wall label, then the
# certificate itself (attached) and how anyone can check it. Same facts as the result page, nothing invented.
RECOGNITION = {
    "ar": {"kicker": "شهادة إتمام", "heading": "تهانينا {name}", "heading_plain": "تهانينا",
           "lead": "أتممت دورة {title}\nوأضفت إلى مجموعتك لوحة جديدة",
           "by": "أنجزها {holder}", "when": "اكتملت في {date}", "place": "اللوحة {ordinal} في مجموعتك",
           "place_n": "اللوحة رقم {n} في مجموعتك",
           "ordinals": "الأولى الثانية الثالثة الرابعة الخامسة السادسة السابعة الثامنة التاسعة العاشرة",
           "body": "شهادتك مرفقة بهذه الرسالة بصيغة PDF\nوتجدها أيضا في صفحة الدورة متى احتجتها",
           "button": "عرض شهادتك في الأكاديمية", "art": "لوحة دورة {title} مكتملة"},
    "en": {"kicker": "Certificate of completion", "heading": "Congratulations {name}", "heading_plain": "Congratulations",
           "lead": "You have completed {title}\nAnd added a new painting to your collection",
           "by": "Completed by {holder}", "when": "Completed on {date}", "place": "The {ordinal} painting in your collection",
           "place_n": "Painting number {n} in your collection",
           "ordinals": "first second third fourth fifth sixth seventh eighth ninth tenth",
           "body": "Your certificate is attached to this email as a PDF\nYou can also find it on the course page whenever you need it",
           "button": "View your certificate in the Academy", "art": "The finished painting of {title}"},
}

KICKER = {
    "ar": {"account": "حسابك في الأكاديمية", "passed": "شهادتك", "admin": "إدارة الأكاديمية", "course": "دورة مخصصة لك"},
    "en": {"account": "Your Academy account", "passed": "Your certificate", "admin": "Academy administration", "course": "A course for you"},
}
PERSONAL = {
    "ar": {"required": "هذه الدورة مطلوبة منك", "optional": "هذه الدورة متاحة لك وإكمالها اختياري",
           "status": "الحالة", "required_word": "مطلوبة", "optional_word": "اختيارية", "due": "الموعد النهائي", "note": "ملاحظة",
           "course": "الدورة", "join": "لم تنشئ حسابك بعد\nافتح الرابط وأنشئ حسابك بهذا البريد لتجد الدورة في صفحتك"},
    "en": {"required": "You are asked to complete this course", "optional": "This course is open to you and completing it is optional",
           "status": "Status", "required_word": "Required", "optional_word": "Optional", "due": "Due by", "note": "Note",
           "course": "Course", "join": "You do not have an account yet\nOpen the link and create your account with this email address to find the course there"},
}


def kicker(kind, language):
    group = "passed" if kind == "course_passed" else "admin" if kind.startswith("admin_") else "course" if kind == "personal_course" else "account"
    return KICKER[language][group]


def _day(value, language):
    with translation.override(language):
        return date_format(value, "j F Y")


def asset_url(name):
    """The address of a picture for email, on the site itself over HTTPS."""
    return public_url(EMAIL_ASSETS + name)


def art_url(name, language):
    """The course picture complete, read in the direction of the text (covers.py names, mirrored for Arabic)."""
    return asset_url(f"art-{covers.known(name) or covers.NAMES[0]}-{'rtl' if language == 'ar' else 'ltr'}.png")


def compose(kind, language, *, name, url="", values=None, facts=(), art="", art_name="", code=""):
    """Subject, HTML and text. `art` is what the picture at the top says in words. A message with a `code` shows it
    in place of the button and carries no link."""
    language = "en" if language == "en" else "ar"
    copy, common = COPY[kind][language], COMMON[language]
    values = values or {}
    subject = " ".join(copy["subject"].format(**values).split())
    body = [line for line in (line.format(**values) for line in copy["body"]) if line]
    lead, expires = copy.get("lead", "").format(**values), copy.get("expires", "").format(**values)
    context = {
        "lang": language, "dir": "rtl" if language == "ar" else "ltr", "align": "right" if language == "ar" else "left",
        "font": "'Segoe UI',Tahoma,Arial,sans-serif" if language == "ar" else "'Segoe UI',Helvetica,Arial,sans-serif",
        "subject": subject, "preheader": " ".join(" ".join(filter(None, [lead, *body])).split())[:180],
        "kicker": kicker(kind, language), "lead": lead, "expires": expires, "safety": copy.get("safety", ""), "sign": common["sign"], "contact": common["contact"],
        "hello": common["hello"].format(name=name) if name else "", "heading": copy["heading"].format(**values), "body": body,
        "facts": facts or [(label, value, "") for label, value in copy.get("facts", [])],
        "steps": copy.get("steps", []), "steps_title": copy.get("steps_title", ""), "tagline": common["tagline"], "button": copy["button"], "url": "" if code else url,
        "code": code, "code_label": copy.get("code_label", ""), "after": copy["after"], "after_strong": kind == "account_ready", "academy": common["academy"], "why": common["why"],
        "link_note": common["link"], "link_text": "" if code else url, "logo": asset_url("logo.png"), "logo_alt": LOGO_ALT[language],
        "art": art_url(art_name, language) if art else "", "art_alt": art,
    }
    html = render_to_string("emails/academy/message.html", context)
    text = render_to_string("emails/academy/message.txt", context)
    return RenderedEmail(subject, text.strip() + "\n", html, language), context["preheader"]


def personal_course(course, employee, language, *, required, due, note):
    """The single email that tells one employee a course was made available to them. The note is shown exactly as the
    assigner wrote it; nothing is rewritten or added."""
    words = PERSONAL["en" if language == "en" else "ar"]
    version = course.versions.first()
    title = (version.snapshot["course"].get("texts", {}).get(language, {}).get("title") if version else "") or course.title
    facts = [(words["course"], title, ""), (words["status"], words["required_word"] if required else words["optional_word"], "")]
    if due:
        facts.append((words["due"], _day(due, language), ""))
    if note:
        facts.append((words["note"], note, ""))
    rendered, _ = compose("personal_course", language, name=employee.first_name if hasattr(employee, "first_name") else "",
                          url=public_url(reverse("learn:summary", args=[course.pk])),
                          values={"title": title, "state": (words["required"] if required else words["optional"])
                                  + ("" if getattr(employee, "user_id", None) else "\n" + words["join"])}, facts=facts)
    return rendered


def exhibit_url(name, language):
    """The course painting in its true proportion, read in the direction of the text (scripts/build_email_assets.py)."""
    return asset_url(f"exhibit-{covers.known(name) or covers.NAMES[0]}-{'rtl' if language == 'ar' else 'ltr'}.png")


def recognition(certificate, employee, language):
    """The certificate email: subject and the after line as before, the rest a small exhibition of the finished painting."""
    from . import certificates
    from .models import Enrollment

    language = "en" if language == "en" else "ar"
    words, common, old = RECOGNITION[language], COMMON[language], COPY["course_passed"][language]
    enrollment = certificate.enrollment
    place = Enrollment.objects.filter(employee=enrollment.employee, passed_at__isnull=False,
                                      passed_at__lte=enrollment.passed_at or certificate.completed_at).count() or 1
    ordinals = words["ordinals"].split()
    name = employee.first_name if employee else ""
    title = certificate.title
    context = {
        "lang": language, "dir": "rtl" if language == "ar" else "ltr", "align": "right" if language == "ar" else "left",
        "start": "right" if language == "ar" else "left",
        "font": "'Segoe UI',Tahoma,Arial,sans-serif" if language == "ar" else "'Segoe UI',Helvetica,Arial,sans-serif",
        "serif": "'Sakkal Majalla','Traditional Arabic','Times New Roman',serif" if language == "ar" else "Georgia,'Times New Roman',serif",
        "display": (38, 48) if language == "ar" else (32, 42),  # the Arabic serif has the smaller body at the same size
        "subject": " ".join(old["subject"].format(title=title).split()),
        "kicker": words["kicker"], "heading": words["heading"].format(name=name) if name else words["heading_plain"],
        "lead": words["lead"].format(title=title), "title": title,
        "by": words["by"].format(holder=certificate.holder_name), "when": words["when"].format(date=_day(certificate.completed_at, language)),
        "place": words["place"].format(ordinal=ordinals[place - 1]) if place <= len(ordinals) else words["place_n"].format(n=place),
        "body": words["body"], "number_label": common["number"], "number": certificates.shown(certificate.public_id),
        "button": words["button"], "url": public_url(reverse("learn:summary", args=[enrollment.course_id])),
        "after": old["after"], "link_note": common["link"], "sign": common["sign"], "contact": common["contact"],
        "why": common["why"], "academy": common["academy"], "tagline": common["tagline"],
        "logo": asset_url("logo.png"), "logo_alt": LOGO_ALT[language],
        "art": exhibit_url(certificate.art, language), "art_alt": words["art"].format(title=title),
    }
    context["preheader"] = " ".join(f"{context['lead']} {context['by']}".split())[:180]
    html = render_to_string("emails/academy/recognition.html", context)
    text = render_to_string("emails/academy/recognition.txt", context)
    return RenderedEmail(context["subject"], text.strip() + "\n", html, language), context["preheader"]


def build(email):
    """The certificate notice for the outbox worker. Rows of kinds the Academy no longer sends are cancelled."""
    from apps.outbox.render import Cancel, Message

    from . import certificates
    from .models import CourseCertificate

    employee, language = email.person, email.language
    name = employee.first_name if employee else ""
    if email.kind == "course_passed":
        certificate = CourseCertificate.objects.select_related("enrollment").filter(public_id=email.options.get("certificate")).first()
        if certificate is None or certificate.status != CourseCertificate.Status.VALID:
            raise Cancel("certificate_not_valid")
        rendered, preheader = recognition(certificate, employee, language)
        return Message(rendered, preheader, [(f"certificate-{certificate.public_id}.pdf", certificates.render(certificate), "application/pdf")])

    if email.kind == "personal_course":
        from .models import Assignment

        assignment = Assignment.objects.select_related("course").filter(pk=email.options.get("assignment"), personal=True).first()
        if assignment is None or assignment.ended_at or employee is None:
            raise Cancel("assignment_ended")
        rendered = personal_course(assignment.course, employee, language, required=assignment.required,
                                   due=assignment.due_on, note=assignment.note)
        return Message(rendered, "", [])

    raise Cancel("kind_retired")
