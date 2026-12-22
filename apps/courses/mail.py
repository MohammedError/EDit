"""The Academy's email. Sending, retries, duplicates and bounces belong to the outbox; this file decides what a message
says. Each message has one purpose, one button and a plain-text twin, and is written separately in each language.

Nothing secret is stored with a queued message: it is written from the database at the moment it is sent, and cancelled
if it has become pointless (the course closed, or the person finished meanwhile).
"""

from pathlib import Path

from django.conf import settings
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import translation
from django.utils.formats import date_format

from apps.campaigns.rendering import RenderedEmail

from . import covers
from .strings import count, strings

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
        "ar": {"subject": "حسابك في أكاديمية فنون حواء مفعل", "heading": "حسابك جاهز",
               "lead": "أكدت بريدك للتو وأصبح حسابك في الأكاديمية مفعلا",
               "body": ["تجد في صفحتك مكتبة الدورات المفتوحة لكل موظف", "اختر منها ما يناسبك وسجل بنفسك ثم تابع من حيث توقفت في كل مرة"], "button": "افتح صفحتي",
               "expires": "", "safety": "إن لم تفعل حسابا في الأكاديمية فرد على هذه الرسالة لنتحقق من الأمر", "after": ""},
        "en": {"subject": "Your EVES ARTS Academy account is active", "heading": "Your account is ready",
               "lead": "You have just confirmed your email address and your Academy account is now active",
               "body": ["Your page holds the course library open to every employee", "Choose what suits you enrol yourself and pick up where you left off each time"], "button": "Open my page",
               "expires": "", "safety": "If you did not activate an Academy account reply to this email and we will look into it", "after": ""},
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
    "course_invite": {
        "ar": {"subject": "دورة جديدة متاحة لك {title}", "heading": "دورة جديدة في انتظارك",
               "lead": "أتيحت لك دورة في أكاديمية فنون حواء", "body": ["يمكنك إكمالها على مراحل ويحفظ مكانك في كل مرة"],
               "button": "افتح الدورة", "expires": "", "safety": "",
               "after": "إن لم يكن لك حساب بعد فأنشئه بهذا البريد من صفحة الدخول"},
        "en": {"subject": "A new course is available to you {title}", "heading": "A new course is waiting for you",
               "lead": "A course has been made available to you at EVES ARTS Academy", "body": ["You can take it in stages and your place is kept each time"],
               "button": "Open the course", "expires": "", "safety": "",
               "after": "If you do not have an account yet create one with this email address from the sign in page"},
    },
    "course_assigned": {
        "ar": {"subject": "تدريب مطلوب منك {title}", "heading": "كلفت بدورة جديدة",
               "lead": "طلب منك إكمال هذه الدورة ضمن التدريب في الشركة", "body": ["يمكنك إكمالها على مراحل ويحفظ مكانك في كل مرة"],
               "button": "ابدأ الدورة", "expires": "", "safety": "",
               "after": "إن لم يكن لك حساب بعد فأنشئه بهذا البريد من صفحة الدخول"},
        "en": {"subject": "Training assigned to you {title}", "heading": "You have been assigned a course",
               "lead": "You have been asked to complete this course as part of the company training", "body": ["You can take it in stages and your place is kept each time"],
               "button": "Start the course", "expires": "", "safety": "",
               "after": "If you do not have an account yet create one with this email address from the sign in page"},
    },
    "course_reminder": {
        "ar": {"subject": "تذكير بموعد {title} {due}", "heading": "موعد دورتك يقترب",
               "lead": "هذه الدورة مطلوبة منك ولم تكتمل بعد", "body": ["{progress}"], "button": "أكمل الدورة",
               "expires": "", "safety": "", "after": "إن كنت أكملتها للتو فلا حاجة إلى أي إجراء"},
        "en": {"subject": "Reminder {title} is due {due}", "heading": "Your course is due soon",
               "lead": "This course is required of you and is not complete yet", "body": ["{progress}"], "button": "Continue the course",
               "expires": "", "safety": "", "after": "If you have just finished it there is nothing more to do"},
    },
    "course_continue": {
        "ar": {"subject": "مكانك محفوظ في {title}", "heading": "أكمل من حيث توقفت",
               "lead": "بدأت هذه الدورة ولم تكملها بعد", "body": ["{progress}", "الدرس التالي {resume}"], "button": "أكمل الدورة",
               "expires": "", "safety": "", "after": "اللوحة في أعلى الرسالة تمثل ما أنجزته وتكتمل بإكمال الدورة"},
        "en": {"subject": "Your place is kept in {title}", "heading": "Pick up where you left off",
               "lead": "You started this course and have not finished it yet", "body": ["{progress}", "Next lesson {resume}"], "button": "Continue the course",
               "expires": "", "safety": "", "after": "The artwork at the top shows how much you have done and it is completed with the course"},
    },
    "course_result": {
        "ar": {"subject": "نتيجتك في {title}", "heading": "أكملت الدورة ولم تبلغ درجة النجاح بعد",
               "lead": "هذه نتيجتك في الدورة", "body": ["درجتك {score} بالمئة ودرجة النجاح {mark} بالمئة", "{again}"], "button": "افتح نتيجتك",
               "expires": "", "safety": "", "after": "تجد في الصفحة الأسئلة التي لم تجب عنها إجابة صحيحة والدرس الذي يشرح كلا منها"},
        "en": {"subject": "Your result in {title}", "heading": "You have finished the course just short of the pass mark",
               "lead": "Here is your result in the course", "body": ["You scored {score} percent and the pass mark is {mark} percent", "{again}"], "button": "Open your result",
               "expires": "", "safety": "", "after": "The page lists the questions you have not answered correctly and the lesson that explains each one"},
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
    "notice": {
        "ar": {"subject": "{subject}", "heading": "{subject}", "lead": "", "body": [], "button": "افتح الأكاديمية", "expires": "", "safety": "", "after": ""},
        "en": {"subject": "{subject}", "heading": "{subject}", "lead": "", "body": [], "button": "Open the Academy", "expires": "", "safety": "", "after": ""},
    },
}
COMMON = {
    "ar": {"hello": "مرحبا {name}", "due": "أكملها قبل نهاية {date}", "due_in": "في {date}", "academy": "أكاديمية فنون حواء",
           "sign": "فريق أكاديمية فنون حواء", "contact": "لأي استفسار رد على هذه الرسالة وسيصلك الرد من فريق الأكاديمية",
           "why": "وصلتك هذه الرسالة لأن بريدك مسجل في أكاديمية فنون حواء", "link": "إن لم يعمل الزر فاضغط هذا الرابط",
           "not_started": "لم تبدأ هذه الدورة بعد", "started": "أكملت {n} من {total} من دروسها",
           "number": "رقم الشهادة", "course": "الدورة", "holder": "الاسم", "completed": "تاريخ الإكمال",
           "again": "يمكنك إعادة هذه الأسئلة لترفع درجتك", "no_again": "انتهت محاولاتك في هذه الأسئلة\nرد على هذه الرسالة وسيساعدك فريق الأكاديمية في الخطوة التالية",
           "art": "لوحة الدورة اكتمل منها {n} من {total}", "art_full": "لوحة الدورة مكتملة", "test": "تجربة", "link_text": "افتح الصفحة من هنا"},
    "en": {"hello": "Hello {name}", "due": "Complete by the end of {date}", "due_in": "on {date}", "academy": "EVES ARTS Academy",
           "sign": "The EVES ARTS Academy team", "contact": "If you have a question reply to this email and the Academy team will get back to you",
           "why": "You are receiving this because your email address is registered with EVES ARTS Academy", "link": "If the button does not work use this link",
           "not_started": "You have not started this course yet", "started": "You have completed {n} of its {total} lessons",
           "number": "Certificate number", "course": "Course", "holder": "Name", "completed": "Completed on",
           "again": "You can take these questions again to raise your score", "no_again": "You have used all your attempts at these questions\nReply to this email and the Academy team will help with the next step",
           "art": "The course artwork {n} of {total} painted", "art_full": "The course artwork complete", "test": "Test", "link_text": "Open the page here"},
}


KICKER = {
    "ar": {"account": "حسابك في الأكاديمية", "course": "دوراتك", "passed": "شهادتك", "notice": "رسالة من الأكاديمية"},
    "en": {"account": "Your Academy account", "course": "Your courses", "passed": "Your certificate", "notice": "From the Academy"},
}


def kicker(kind, language):
    group = ("passed" if kind == "course_passed" else "course" if kind.startswith("course_") else
             "notice" if kind in ("notice", "broadcast") else "account")
    return KICKER[language][group]


def _day(value, language):
    with translation.override(language):
        return date_format(value, "j F Y")


def logo():
    return (Path(settings.BASE_DIR) / "static" / "studio" / "brand" / "email-logo.png").read_bytes()


def artwork(name, progress, language):
    """The course's artwork as it stands for this person, sharp on dense screens and read in the direction of the text."""
    width, height = ART_SIZE
    return covers.png(name, width * 2, height * 2, progress, mirror=language == "ar")


def compose(kind, language, *, name, url, values=None, course=None, facts=(), note="", art="", test=False):
    """Subject, HTML and text. `course` is {title, goal, facts: [...]}; `note` is the sender's own paragraph; `art` is
    what the picture at the top says in words."""
    language = "en" if language == "en" else "ar"
    copy, common = COPY[kind][language], COMMON[language]
    values = values or {}
    subject = " ".join(copy["subject"].format(**values).split())
    if test:
        subject = f"{common['test']} {subject}"
    body = [line for line in (line.format(**values) for line in copy["body"]) if line]
    lead, expires = copy.get("lead", "").format(**values), copy.get("expires", "").format(**values)
    note = [line.strip() for line in note.splitlines() if line.strip()]
    context = {
        "lang": language, "dir": "rtl" if language == "ar" else "ltr", "align": "right" if language == "ar" else "left",
        "font": "'Segoe UI',Tahoma,Arial,sans-serif" if language == "ar" else "'Segoe UI',Helvetica,Arial,sans-serif",
        "subject": subject, "preheader": " ".join(filter(None, [lead, *body, *note, *(course or {}).get("facts", [])]))[:180],
        "kicker": kicker(kind, language), "lead": lead, "expires": expires, "safety": copy.get("safety", ""), "sign": common["sign"], "contact": common["contact"],
        "hello": common["hello"].format(name=name) if name else "", "heading": copy["heading"].format(**values), "body": body, "note": note, "course": course,
        "facts": facts, "button": copy["button"], "url": url, "after": copy["after"], "academy": common["academy"], "why": common["why"],
        "link_note": common["link"], "link_text": common["link_text"], "logo": f"cid:{LOGO}", "art": f"cid:{ART}" if art else "", "art_alt": art, "art_size": ART_SIZE,
    }
    html = render_to_string("emails/academy/message.html", context)
    text = render_to_string("emails/academy/message.txt", context)
    return RenderedEmail(subject, text.strip() + "\n", html, language), context["preheader"]


def _panel(snap, language, due):
    t, course = strings(language), snap["course"]
    facts = [count(t["count_lessons"], sum(len(m["lessons"]) for m in snap["modules"]))]
    if course["minutes"]:
        facts.append(count(t["count_minutes"], course["minutes"]))
    if due:
        facts.append(COMMON[language]["due"].format(date=_day(due, language)))
    return {"title": course["title"], "goal": course.get("summary") or course["goal"], "facts": facts, "dir": "rtl" if course["language"] == "ar" else "ltr"}


def course_message(kind, language, *, name, opening, version, enrollment=None, note="", test=False):
    """(email, preheader, inline pictures) about one course for one person, from where they really stand in it."""
    from . import language as lang, learning

    raw, common, course_id = version.snapshot, COMMON[language], opening.course_id
    standing = learning.Standing(raw, enrollment)  # progress follows the shared structure
    snap = lang.snapshot_in(raw, enrollment.language if enrollment and enrollment.language else language)  # words: theirs
    if standing.resume:
        standing.resume = next((x for x in learning.lessons_of(snap) if x["id"] == standing.resume["id"]), standing.resume)
    values, url = {"title": snap["course"]["title"]}, reverse("learn:course", args=[course_id])
    started = enrollment is not None
    values["progress"] = common["started"].format(n=standing.done, total=standing.total) if started else common["not_started"]
    if kind == "course_reminder":
        values["due"] = common["due_in"].format(date=_day(opening.due_on, language))
    elif kind == "course_continue":
        values["resume"] = standing.resume["title"] if standing.resume else snap["course"]["title"]
        if standing.resume:
            url = reverse("learn:lesson", args=[course_id, standing.resume["id"]])
    elif kind == "course_result":
        values["score"], values["mark"] = enrollment.score if started and enrollment.score is not None else 0, snap["course"]["pass_mark"] or 0
        values["again"] = common["again"] if started and learning.retryable(snap, enrollment, standing) else common["no_again"]
        url = reverse("learn:summary", args=[course_id])
    rendered, preheader = compose(
        kind, language, name=name, url=settings.SITE_URL + url, values=values, course=_panel(snap, language, opening.due_on if kind != "course_result" else None),
        note=note, art=common["art"].format(n=standing.done, total=standing.total), test=test)
    return rendered, preheader, [(LOGO, logo()), (ART, artwork(covers.of(snap["course"]), standing.done / max(standing.total, 1), language))]


def notice_message(language, *, name, subject, note, test=False):
    rendered, preheader = compose("notice", language, name=name, url=settings.SITE_URL + reverse("learn:home"), values={"subject": subject}, note=note, test=test)
    return rendered, preheader, [(LOGO, logo())]


BROADCAST_WORDS = {
    "ar": {"hello": "مرحبا", "hello_name": "مرحبا {name}",
           "why": "وصلتك هذه الرسالة لأنك من فريق فنون حواء\nأرسلت إليك وحدك فلا يرى عنوانك أحد غيرك"},
    "en": {"hello": "Hello", "hello_name": "Hello {name}",
           "why": "You are receiving this because you are part of the EVES ARTS team\nIt was sent to you alone so nobody else sees your address"},
}


def broadcast_message(broadcast, languages, *, name="", url, test=False):
    """One message to one address, in one language or both (Arabic first, then English), each written on its own."""
    from apps.campaigns.rendering import RenderedEmail

    sections = []
    for code in languages:
        common, words = COMMON[code], BROADCAST_WORDS[code]
        body = getattr(broadcast, f"body_{code}") or ""
        sections.append({
            "lang": code, "dir": "rtl" if code == "ar" else "ltr", "align": "right" if code == "ar" else "left",
            "font": "'Segoe UI',Tahoma,Arial,sans-serif" if code == "ar" else "'Segoe UI',Helvetica,Arial,sans-serif",
            "hello": words["hello_name"].format(name=name) if name else words["hello"], "kicker": KICKER[code]["notice"],
            "academy": common["academy"],
            "heading": getattr(broadcast, f"heading_{code}") or getattr(broadcast, f"subject_{code}"),
            "paragraphs": [p.strip() for p in body.replace("\r\n", "\n").split("\n\n") if p.strip()],
            "button": getattr(broadcast, f"button_{code}") if broadcast.action != "none" else "",
            "sign": common["sign"], "contact": common["contact"], "why": words["why"],
        })
    subject = "  ".join(" ".join(getattr(broadcast, f"subject_{c}").split()) for c in languages)
    if test:
        subject = f"{COMMON[languages[0]]['test']} {subject}"
    preheader = " ".join(getattr(broadcast, f"preheader_{c}") for c in languages if getattr(broadcast, f"preheader_{c}"))[:180]
    context = {"sections": sections, "subject": subject, "preheader": preheader, "url": url,
               "logo": f"cid:{LOGO}", "academy": COMMON[languages[0]]["academy"]}
    html = render_to_string("emails/academy/broadcast.html", context)
    text = render_to_string("emails/academy/broadcast.txt", context)
    return RenderedEmail(subject, text.strip() + "\n", html, languages[0]), preheader


def build(email):
    """An Academy message for the outbox worker."""
    from apps.mailings.models import Mailing
    from apps.outbox.render import Cancel, Message

    from . import certificates
    from . import learning
    from .models import CourseCertificate, CourseVersion, Enrollment

    employee, language = email.person, email.language
    name = employee.first_name if employee else ""
    if email.kind == "course_passed":
        certificate = CourseCertificate.objects.select_related("enrollment").filter(public_id=email.options.get("certificate")).first()
        if certificate is None or certificate.status != CourseCertificate.Status.VALID:
            raise Cancel("certificate_not_valid")
        common = COMMON[language]
        rendered, preheader = compose(
            email.kind, language, name=name, url=settings.SITE_URL + reverse("learn:summary", args=[certificate.enrollment.course_id]),
            values={"title": certificate.title}, art=common["art_full"],
            facts=[(common["course"], certificate.title, ""), (common["holder"], certificate.holder_name, ""), (common["completed"], _day(certificate.completed_at, language), ""),
                   (common["number"], certificates.shown(certificate.public_id), "ltr")])
        return Message(rendered, preheader, [(f"certificate-{certificate.public_id}.pdf", certificates.render(certificate), "application/pdf")],
                       inline=[(LOGO, logo()), (ART, artwork(certificate.art, 1, language))])

    if email.kind == "broadcast":
        from apps.mailings import broadcasts
        from apps.mailings.models import Broadcast, BroadcastAddress

        broadcast = Broadcast.objects.filter(pk=email.options.get("broadcast")).first()
        if broadcast is None:
            raise Cancel("broadcast_deleted")
        row = BroadcastAddress.objects.filter(pk=email.options.get("row")).first()
        test = bool(email.options.get("test"))
        langs = [email.options["language"]] if test and email.options.get("language") in ("ar", "en") else broadcast.languages()
        rendered, preheader = broadcast_message(broadcast, langs, name=row.name if row else "", url=broadcasts.action_url(broadcast), test=test)
        return Message(rendered, preheader, inline=[(LOGO, logo())])

    mailing = Mailing.objects.filter(pk=email.options["mailing"]).first() if email.options.get("mailing") else None
    if email.options.get("mailing") and mailing is None:
        raise Cancel("mailing_deleted")
    note = getattr(mailing, f"note_{language}") if mailing else ""
    test = bool(email.options.get("test"))
    if email.kind == "notice":
        rendered, preheader, inline = notice_message(language, name=name, subject=getattr(mailing, f"subject_{language}"), note=note, test=test)
        return Message(rendered, preheader, inline=inline)

    opening = learning.reach_of(email.options.get("course")) if email.options.get("course") else None
    if opening is None:
        raise Cancel("course_closed")
    enrollment = Enrollment.objects.select_related("version").filter(course_id=opening.course_id, employee=employee).first() if employee else None
    if not test:
        if enrollment and email.kind in ("course_invite", "course_assigned"):
            raise Cancel("already_started")
        if enrollment and enrollment.completed_at and email.kind in ("course_reminder", "course_continue"):
            raise Cancel("already_completed")
        if email.kind == "course_result" and (enrollment is None or enrollment.passed_at):
            raise Cancel("already_passed")
    if email.kind == "course_reminder" and opening.due_on is None:
        raise Cancel("no_due_date")
    member = learning.memberships(employee).filter(assignment__course_id=opening.course_id).first() if employee else None
    version = enrollment.version if enrollment else (member.assignment.version if member else CourseVersion.objects.filter(course_id=opening.course_id).first())
    rendered, preheader, inline = course_message(email.kind, language, name=name, opening=opening, version=version, enrollment=enrollment, note=note, test=test)
    return Message(rendered, preheader, inline=inline)
