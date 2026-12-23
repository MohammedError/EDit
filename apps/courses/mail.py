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

LOGO = "academy-logo"
ART = "course-art"
ART_SIZE = (600, 250)

# Every message, in each language written on its own (never translated word for word). Fields:
#   subject, heading; lead: why this message came; body: what it is about; button; expires: how long the link works;
#   safety: what to do if it wasn't you; after: one more useful sentence. Empty fields are simply left out.
COPY = {
    "account_verify": {
        "ar": {"subject": "فعل حسابك في أكاديمية فنون حواء", "heading": "خطوة واحدة لتفعيل حسابك",
               "lead": "طلبت إنشاء حساب في أكاديمية فنون حواء بهذا البريد",
               "body": ["لتأكيد أن البريد بريدك وتفعيل الحساب اضغط الزر أدناه"], "button": "فعل حسابي",
               "expires": "يعمل الرابط مرة واحدة خلال 30 دقيقة من إرسال هذه الرسالة",
               "safety": "إن لم تطلب إنشاء الحساب فتجاهل الرسالة ولن يفعل أي حساب دون فتح هذا الرابط", "after": ""},
        "en": {"subject": "Activate your EVES ARTS Academy account", "heading": "One step to activate your account",
               "lead": "You asked to create an EVES ARTS Academy account with this email address",
               "body": ["To confirm the address is yours and switch the account on use the button below"], "button": "Activate my account",
               "expires": "The link works once within 30 minutes of this email being sent",
               "safety": "If you did not ask for an account ignore this email\nNothing is activated unless this link is used", "after": ""},
    },
    "account_verify_again": {
        "ar": {"subject": "رابط تفعيل جديد لحسابك", "heading": "هذا رابط التفعيل الجديد",
               "lead": "طلبت رابطا جديدا لتفعيل حسابك في أكاديمية فنون حواء",
               "body": ["الرابط السابق لم يعد يعمل\nاستخدم هذا الرابط لتفعيل الحساب"], "button": "فعل حسابي",
               "expires": "يعمل الرابط مرة واحدة خلال 30 دقيقة من إرسال هذه الرسالة",
               "safety": "إن لم تطلب رابطا جديدا فتجاهل الرسالة فحسابك لا يفعل دون فتح الرابط", "after": ""},
        "en": {"subject": "A new activation link for your account", "heading": "Here is your new activation link",
               "lead": "You asked for a new link to activate your EVES ARTS Academy account",
               "body": ["The previous link no longer works\nUse this one to switch your account on"], "button": "Activate my account",
               "expires": "The link works once within 30 minutes of this email being sent",
               "safety": "If you did not ask for a new link ignore this email\nYour account is not activated unless the link is used", "after": ""},
    },
    "password_reset": {
        "ar": {"subject": "اختر كلمة مرور جديدة لأكاديمية فنون حواء", "heading": "كلمة مرور جديدة",
               "lead": "طلبت اختيار كلمة مرور جديدة لحسابك في أكاديمية فنون حواء",
               "body": ["اضغط الزر واكتب كلمة المرور الجديدة"], "button": "اختر كلمة مرور جديدة",
               "expires": "يعمل الرابط مرة واحدة خلال 30 دقيقة من إرسال هذه الرسالة",
               "safety": "إن لم تطلب ذلك فتجاهل الرسالة\nتبقى كلمة مرورك كما هي ما لم تفتح الرابط وتختر كلمة جديدة", "after": ""},
        "en": {"subject": "Choose a new password for EVES ARTS Academy", "heading": "A new password",
               "lead": "You asked to choose a new password for your EVES ARTS Academy account",
               "body": ["Use the button and type your new password"], "button": "Choose a new password",
               "expires": "The link works once within 30 minutes of this email being sent",
               "safety": "If you did not ask for this ignore this email\nYour password stays as it is unless the link is opened and a new one is chosen", "after": ""},
    },
    "password_changed": {
        "ar": {"subject": "تغيرت كلمة مرورك في أكاديمية فنون حواء", "heading": "تغيرت كلمة المرور",
               "lead": "اخترت للتو كلمة مرور جديدة لحسابك في الأكاديمية",
               "body": ["ادخل من الآن بكلمة المرور الجديدة"], "button": "ادخل إلى الأكاديمية",
               "expires": "", "safety": "إن لم تغيرها أنت فاختر كلمة مرور جديدة فورا من صفحة الدخول ثم رد على هذه الرسالة", "after": ""},
        "en": {"subject": "Your EVES ARTS Academy password has changed", "heading": "Your password has changed",
               "lead": "You have just chosen a new password for your Academy account",
               "body": ["From now on sign in with the new password"], "button": "Sign in to the Academy",
               "expires": "", "safety": "If you did not change it choose a new password at once from the sign in page and reply to this email", "after": ""},
    },
    "account_exists": {
        "ar": {"subject": "لديك حساب في أكاديمية فنون حواء", "heading": "حسابك موجود بالفعل",
               "lead": "طلب أحدهم إنشاء حساب بهذا البريد ولديك حساب مفعل به من قبل",
               "body": ["لا حاجة إلى حساب جديد\nادخل بكلمة مرورك أو اطلب رابط دخول يصل إلى بريدك\nإن نسيت كلمة المرور فاختر كلمة جديدة من صفحة الدخول"], "button": "ادخل إلى الأكاديمية",
               "expires": "", "safety": "إن لم تكن أنت من طلب ذلك فلا داعي للقلق فلم يتغير شيء في حسابك", "after": ""},
        "en": {"subject": "You already have an EVES ARTS Academy account", "heading": "Your account already exists",
               "lead": "Someone asked to create an account with this email address and you already have an active one",
               "body": ["There is no need for a new account\nSign in with your password or ask for a sign in link by email\nIf you forgot your password choose a new one from the sign in page"], "button": "Sign in to the Academy",
               "expires": "", "safety": "If this was not you there is nothing to worry about\nNothing in your account has changed", "after": ""},
    },
    "account_ready": {
        "ar": {"subject": "أهلا بك في أكاديمية فنون حواء", "heading": "أهلا بك في أكاديمية فنون حواء",
               "lead": "أكدت بريدك وأصبح حسابك جاهزا",
               "body": ["الأكاديمية هي المكان الذي يتعلم فيه فريق فنون حواء وينمي فيه معارفه ومهاراته في العمل",
                        "تدخلها متى شئت ومن أي جهاز وتتعلم بالوتيرة التي تناسبك\nويبقى ما أنجزته محفوظا لتكمل منه في المرة التالية",
                        "وكل شهادة تنالها تبقى في حسابك تعود إليها متى احتجت"],
               "button": "ادخل إلى الأكاديمية",
               "expires": "", "safety": "إن لم تنشئ حسابا في الأكاديمية فرد على هذه الرسالة لنتحقق من الأمر", "after": ""},
        "en": {"subject": "Welcome to EVES ARTS Academy", "heading": "Welcome to EVES ARTS Academy",
               "lead": "Your email address is confirmed and your account is ready",
               "body": ["The Academy is where the EVES ARTS team learns and builds its knowledge and skills for work",
                        "You can come in whenever suits you from any device and learn at your own pace\nWhat you complete is kept so you can carry on from there next time",
                        "Every certificate you earn stays in your account for whenever you need it"],
               "button": "Go to the Academy",
               "expires": "", "safety": "If you did not create an Academy account reply to this email and we will look into it", "after": ""},
    },
    "sign_in": {
        "ar": {"subject": "رابط الدخول إلى أكاديمية فنون حواء", "heading": "ادخل بضغطة واحدة",
               "lead": "طلبت رابطا للدخول إلى أكاديمية فنون حواء",
               "body": ["اضغط الزر لتدخل مباشرة دون كلمة المرور"], "button": "ادخل إلى الأكاديمية",
               "expires": "يعمل الرابط مرة واحدة خلال {minutes} دقيقة",
               "safety": "إن لم تطلب هذا الرابط فتجاهل الرسالة فلا يستطيع أحد الدخول دون فتحه", "after": ""},
        "en": {"subject": "Your sign in link for EVES ARTS Academy", "heading": "Sign in with one tap",
               "lead": "You asked for a link to sign in to EVES ARTS Academy",
               "body": ["Use the button to sign in straight away without your password"], "button": "Sign in to the Academy",
               "expires": "The link works once within {minutes} minutes",
               "safety": "If you did not ask for this link ignore this email\nNobody can sign in without opening it", "after": ""},
    },
    "course_passed": {
        "ar": {"subject": "شهادتك في {title}", "heading": "تهانينا اجتزت الدورة",
               "lead": "أكملت الدورة بنجاح وصدرت شهادتك", "body": ["الشهادة مرفقة بهذه الرسالة بصيغة PDF وتجدها دائما في صفحة دوراتك"],
               "button": "افتح صفحة الدورة", "expires": "", "safety": "",
               "after": "يمكن لأي شخص التحقق من الشهادة برقمها أو بمسح رمزها ولا يظهر له سوى اسمك واسم الدورة والتاريخ"},
        "en": {"subject": "Your certificate for {title}", "heading": "Congratulations you have passed",
               "lead": "You have completed the course and your certificate has been issued", "body": ["It is attached to this email as a PDF and you can always find it on your courses page"],
               "button": "Open the course page", "expires": "", "safety": "",
               "after": "Anyone can check the certificate by its number or QR code\nThey see only your name the course and the date"},
    },
}
COMMON = {
    "ar": {"hello": "مرحبا {name}", "academy": "أكاديمية فنون حواء",
           "sign": "فريق أكاديمية فنون حواء", "contact": "لأي استفسار رد على هذه الرسالة وسيصلك الرد من فريق الأكاديمية",
           "why": "وصلتك هذه الرسالة لأن بريدك مسجل في أكاديمية فنون حواء", "link": "إن لم يعمل الزر فاضغط هذا الرابط",
           "number": "رقم الشهادة", "course": "الدورة", "holder": "الاسم", "completed": "تاريخ الإكمال",
           "art_full": "لوحة الدورة مكتملة", "link_text": "افتح الصفحة من هنا"},
    "en": {"hello": "Hello {name}", "academy": "EVES ARTS Academy",
           "sign": "The EVES ARTS Academy team", "contact": "If you have a question reply to this email and the Academy team will get back to you",
           "why": "You are receiving this because your email address is registered with EVES ARTS Academy", "link": "If the button does not work use this link",
           "number": "Certificate number", "course": "Course", "holder": "Name", "completed": "Completed on",
           "art_full": "The course artwork complete", "link_text": "Open the page here"},
}


KICKER = {
    "ar": {"account": "حسابك في الأكاديمية", "passed": "شهادتك"},
    "en": {"account": "Your Academy account", "passed": "Your certificate"},
}


def kicker(kind, language):
    return KICKER[language]["passed" if kind == "course_passed" else "account"]


def _day(value, language):
    with translation.override(language):
        return date_format(value, "j F Y")


def logo():
    return (Path(settings.BASE_DIR) / "static" / "studio" / "brand" / "email-logo.png").read_bytes()


def artwork(name, progress, language):
    """The course's artwork as it stands for this person, sharp on dense screens and read in the direction of the text."""
    width, height = ART_SIZE
    return covers.png(name, width * 2, height * 2, progress, mirror=language == "ar")


def compose(kind, language, *, name, url, values=None, facts=(), art=""):
    """Subject, HTML and text. `art` is what the picture at the top says in words."""
    language = "en" if language == "en" else "ar"
    copy, common = COPY[kind][language], COMMON[language]
    values = values or {}
    subject = " ".join(copy["subject"].format(**values).split())
    body = [line for line in (line.format(**values) for line in copy["body"]) if line]
    lead, expires = copy.get("lead", "").format(**values), copy.get("expires", "").format(**values)
    context = {
        "lang": language, "dir": "rtl" if language == "ar" else "ltr", "align": "right" if language == "ar" else "left",
        "font": "'Segoe UI',Tahoma,Arial,sans-serif" if language == "ar" else "'Segoe UI',Helvetica,Arial,sans-serif",
        "subject": subject, "preheader": " ".join(filter(None, [lead, *body]))[:180],
        "kicker": kicker(kind, language), "lead": lead, "expires": expires, "safety": copy.get("safety", ""), "sign": common["sign"], "contact": common["contact"],
        "hello": common["hello"].format(name=name) if name else "", "heading": copy["heading"].format(**values), "body": body,
        "facts": facts, "button": copy["button"], "url": url, "after": copy["after"], "academy": common["academy"], "why": common["why"],
        "link_note": common["link"], "link_text": common["link_text"], "logo": f"cid:{LOGO}", "art": f"cid:{ART}" if art else "", "art_alt": art, "art_size": ART_SIZE,
    }
    html = render_to_string("emails/academy/message.html", context)
    text = render_to_string("emails/academy/message.txt", context)
    return RenderedEmail(subject, text.strip() + "\n", html, language), context["preheader"]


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
        common = COMMON[language]
        rendered, preheader = compose(
            email.kind, language, name=name, url=public_url(reverse("learn:summary", args=[certificate.enrollment.course_id])),
            values={"title": certificate.title}, art=common["art_full"],
            facts=[(common["course"], certificate.title, ""), (common["holder"], certificate.holder_name, ""), (common["completed"], _day(certificate.completed_at, language), ""),
                   (common["number"], certificates.shown(certificate.public_id), "ltr")])
        return Message(rendered, preheader, [(f"certificate-{certificate.public_id}.pdf", certificates.render(certificate), "application/pdf")],
                       inline=[(LOGO, logo()), (ART, artwork(certificate.art, 1, language))])

    raise Cancel("kind_retired")
