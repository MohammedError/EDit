"""Starting text for new campaigns. Arabic and English are written independently, not machine-translated."""

DEFAULTS = {
    "invitation": {
        "subject_ar": "دعوة للمشاركة في {{course_name}}",
        "body_ar": (
            "مرحباً {{first_name}}،\n\n"
            "يسعدنا دعوتك للمشاركة في {{course_name}} ضمن أكاديمية {{company_name}}.\n\n"
            "البرنامج قصير وعملي: دروس لا تتجاوز بضع دقائق، بأمثلة من بيئة العمل اليومية، "
            "وفي نهايته اختبار بسيط وشهادة إتمام.\n\n"
            "نرجو إكمال البرنامج قبل {{due_date}}.\n\n"
            "مع خالص التحية،\nفريق أكاديمية {{company_name}}"
        ),
        "cta_label_ar": "ابدأ البرنامج",
        "subject_en": "You're invited: {{course_name}}",
        "body_en": (
            "Hello {{first_name}},\n\n"
            "You're invited to join {{course_name}} at the {{company_name}} Academy.\n\n"
            "It's short and practical: lessons of a few minutes each, real workplace examples, "
            "and a short quiz at the end with a certificate of completion.\n\n"
            "Please complete the program by {{due_date}}.\n\n"
            "Kind regards,\nThe {{company_name}} Academy team"
        ),
        "cta_label_en": "Start the program",
    },
    "reminder": {
        "subject_ar": "تذكير: {{course_name}} بانتظارك",
        "body_ar": (
            "مرحباً {{first_name}}،\n\n"
            "نذكّرك بإكمال {{course_name}}. الدروس قصيرة، ويمكنك المتابعة من حيث توقفت، "
            "حتى من جوالك.\n\n"
            "نرجو إكماله قبل {{due_date}}.\n\n"
            "شكراً لك،\nفريق أكاديمية {{company_name}}"
        ),
        "cta_label_ar": "أكمل البرنامج",
        "subject_en": "Reminder: {{course_name}} is waiting for you",
        "body_en": (
            "Hello {{first_name}},\n\n"
            "This is a friendly reminder to finish {{course_name}}. The lessons are short, and you can "
            "pick up where you left off — even on your phone.\n\n"
            "Please complete it by {{due_date}}.\n\n"
            "Thank you,\nThe {{company_name}} Academy team"
        ),
        "cta_label_en": "Continue the program",
    },
    "awareness": {
        "subject_ar": "تذكير توعوي من أكاديمية {{company_name}}",
        "body_ar": "مرحباً {{first_name}}،\n\n",
        "cta_label_ar": "اعرف المزيد",
        "subject_en": "An awareness tip from the {{company_name}} Academy",
        "body_en": "Hello {{first_name}},\n\n",
        "cta_label_en": "Learn more",
    },
    "announcement": {
        "subject_ar": "إعلان من أكاديمية {{company_name}}",
        "body_ar": "مرحباً {{first_name}}،\n\n",
        "cta_label_ar": "",
        "subject_en": "Announcement from the {{company_name}} Academy",
        "body_en": "Hello {{first_name}},\n\n",
        "cta_label_en": "",
    },
}
