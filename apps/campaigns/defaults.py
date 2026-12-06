"""Starting text for new campaigns. Arabic and English are written independently, not machine-translated.

Invitations and reminders point to the employee awareness experience: a few short scenes, a few quick questions,
then a verifiable certificate. The copy avoids fixed counts so it stays true when the content changes.
"""

DEFAULTS = {
    "invitation": {
        "subject_ar": "دعوة: {{course_name}}",
        "body_ar": (
            "مرحباً {{first_name}}،\n\n"
            "ندعوك إلى «{{course_name}}»، تجربة قصيرة عن مواقف رقمية نمرّ بها جميعاً في العمل: "
            "رسالة مستعجلة، أو طلب بيانات، أو رمز تحقق، أو شاشة تُركت مفتوحة.\n\n"
            "تستغرق دقائق قليلة: مواقف قصيرة ثم أسئلة سريعة. تدخل باسمك وبريد العمل، "
            "ويصلك رمز تحقق لمرة واحدة، وفي النهاية تحصل على شهادة يمكن لأي أحد التحقق منها.\n\n"
            "مع التحية،\n{{company_name}}"
        ),
        "cta_label_ar": "ابدأ التجربة",
        "subject_en": "Invitation: {{course_name}}",
        "body_en": (
            "Hello {{first_name}},\n\n"
            "You're invited to {{course_name}}, a short experience about everyday digital moments at work: "
            "an urgent message, a request for information, a verification code, a screen left unlocked.\n\n"
            "It takes a few minutes: a handful of short scenes, then a few quick questions. You sign in with your "
            "name and work email, we send you a one-time code, and at the end you receive a certificate that "
            "anyone can verify.\n\n"
            "Kind regards,\n{{company_name}}"
        ),
        "cta_label_en": "Start the experience",
    },
    "reminder": {
        "subject_ar": "تذكير: {{course_name}}",
        "body_ar": (
            "مرحباً {{first_name}}،\n\n"
            "تذكير لطيف بإكمال «{{course_name}}». لا يستغرق إلا دقائق قليلة، "
            "ويمكنك المتابعة من حيث توقفت، حتى من جوالك.\n\n"
            "شكراً لك،\n{{company_name}}"
        ),
        "cta_label_ar": "أكمل التجربة",
        "subject_en": "Reminder: {{course_name}}",
        "body_en": (
            "Hello {{first_name}},\n\n"
            "A friendly reminder to finish {{course_name}}. It only takes a few minutes, and you can pick up "
            "where you left off, even on your phone.\n\n"
            "Thank you,\n{{company_name}}"
        ),
        "cta_label_en": "Continue",
    },
    "awareness": {
        "subject_ar": "ملاحظة توعوية من {{company_name}}",
        "body_ar": "مرحباً {{first_name}}،\n\n",
        "cta_label_ar": "اعرف المزيد",
        "subject_en": "An awareness note from {{company_name}}",
        "body_en": "Hello {{first_name}},\n\n",
        "cta_label_en": "Learn more",
    },
    "announcement": {
        "subject_ar": "إعلان من {{company_name}}",
        "body_ar": "مرحباً {{first_name}}،\n\n",
        "cta_label_ar": "",
        "subject_en": "An announcement from {{company_name}}",
        "body_en": "Hello {{first_name}},\n\n",
        "cta_label_en": "",
    },
}
