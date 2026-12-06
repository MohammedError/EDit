/* EVE'S ARTS Academy — static edition (GitHub Pages).
   Plain JavaScript, no build step. Progress lives in localStorage on the employee's device. */
(function () {
  "use strict";

  var CFG = window.ACADEMY_CONFIG;
  var DATA = window.ACADEMY_CONTENT;
  var STORE_KEY = "ea-academy-v1";
  var main = document.getElementById("main");

  /* ------------------------------------------------------------------ strings */
  var T = {
    ar: {
      skip: "انتقل إلى المحتوى", academy: "الأكاديمية", menu: "القائمة", mainNav: "القائمة الرئيسية",
      navHome: "الرئيسية", navProgram: "البرنامج", navExam: "الاختبار", navCert: "الشهادة", navVerify: "التحقق من شهادة",
      langSwitch: "English",
      footerNote: "المحتوى مبني على إرشادات NIST وCISA والمركز الوطني البريطاني للأمن السيبراني (NCSC). يُحفظ تقدمك على جهازك فقط، ولا يُرسل إلى أي خادم.",
      heroEyebrow: "برنامج التوعية الرقمية للموظفين",
      heroTitle: "وعيك الرقمي <em>خط الدفاع الأول</em> لك وللشركة",
      heroLead: "دروس قصيرة وعملية بلغة بسيطة: كيف تكتشف الاحتيال، وتحمي المعلومات، وتحافظ على أجهزتك. أكمل البرنامج، واجتز الاختبار، واحصل على شهادة قابلة للتحقق.",
      start: "ابدأ البرنامج", resume: "تابع التعلّم", viewProgram: "استعرض المحاور",
      statLessons: "درساً قصيراً", statMinutes: "دقيقة تقريباً", statModules: "محاور", statCert: "شهادة قابلة للتحقق",
      yourProgress: "تقدّمك", progressOf: "الدروس المكتملة: {done} من {total}",
      notStarted: "لم تبدأ بعد. أول درس يستغرق 6 دقائق فقط.",
      allDone: "أكملت كل الدروس. الاختبار النهائي بانتظارك.", passedAll: "مبروك! اجتزت البرنامج وحصلت على شهادتك.",
      goExam: "ابدأ الاختبار النهائي", goCert: "اعرض شهادتك",
      howKicker: "كيف يعمل", howTitle: "ثلاث خطوات إلى شهادتك",
      how1t: "تعلّم", how1: "15 درساً قصيراً في خمسة محاور، لكل درس مثال واقعي وسؤال تحقق سريع.",
      how2t: "اختبر نفسك", how2: "اختبار نهائي من {n} سؤالاً بخيارات متعددة. درجة النجاح {pass}٪، والمحاولات غير محدودة.",
      how3t: "احصل على الشهادة", how3: "شهادة باسمك فيها رمز QR ورقم تحقق، تحمّلها صورة أو PDF.",
      modulesKicker: "محاور البرنامج", modulesTitle: "خمسة محاور لعملك اليومي",
      modulesLead: "ابدأ من أي محور، لكن الترتيب المقترح يبني المعرفة خطوة بخطوة.",
      moduleN: "المحور {n}", completed: "مكتمل",
      lessonsCount: function (v) { return arLessons(v.n); },
      minutesCount: function (v) { return arCount(v.n, "دقيقة واحدة", "دقيقتان", "دقائق", "دقيقة"); },
      trust: "مصادر المحتوى", privacyNote: "لا حسابات ولا تتبّع: تقدّمك محفوظ في متصفحك فقط.",
      programTitle: "البرنامج", programLead: "كل المحاور والدروس في مكان واحد. الدروس المكتملة تظهر بعلامة خضراء.",
      lessonN: "الدرس {n}", openLesson: "افتح الدرس",
      objectives: "ماذا ستتعلم", explanation: "الفكرة باختصار", terms: "مصطلحات", example: "مثال", scenario: "موقف من بيئة العمل",
      whatToDo: "ماذا تفعل؟", check: "تحقق من فهمك", summary: "الخلاصة", sources: "المصادر", reviewed: "آخر مراجعة: {d}",
      submitAnswer: "تحقق من الإجابة", correct: "إجابة صحيحة", incorrect: "ليست الإجابة الأفضل",
      correctIs: "الإجابة الصحيحة:", completeNext: "أكمل وانتقل للدرس التالي", completeExam: "أكمل وانتقل إلى الاختبار",
      completeModule: "أكمل الدرس", answerFirst: "أجب عن سؤال التحقق أولاً لإكمال الدرس.", prev: "السابق", next: "التالي",
      backTo: "العودة إلى {m}", lessonDone: "تم إكمال الدرس",
      examTitle: "الاختبار النهائي",
      examLead: "أسئلة مختارة عشوائياً من كل المحاور. اقرأ كل سؤال بتمعن واختر أفضل تصرف.",
      ruleQuestions: "سؤالاً", rulePass: "درجة النجاح", ruleAttempts: "المحاولات", unlimited: "غير محدودة", ruleTime: "بلا وقت محدد",
      ruleTimeL: "خذ وقتك",
      examLocked: function (v) { return "يُفتح الاختبار بعد إكمال جميع الدروس. المتبقي: " + arLessons(v.n) + "."; },
      examStart: "ابدأ الاختبار", examResume: "تابع الاختبار", examRestart: "ابدأ من جديد",
      qOf: "السؤال {i} من {n}", finish: "أنهِ الاختبار وسلّم", unanswered: "لم تُجب عن {n} من الأسئلة. هل تريد التسليم على أي حال؟",
      resultPass: "مبروك! لقد اجتزت الاختبار", resultFail: "لم تصل إلى درجة النجاح هذه المرة",
      resultPassLead: "حصلت على {s}٪. يمكنك الآن إصدار شهادتك.", resultFailLead: "حصلت على {s}٪، ودرجة النجاح {p}٪. راجع الإجابات أدناه ثم حاول مرة أخرى.",
      issueCert: "أصدر شهادتي", retry: "أعد المحاولة", review: "مراجعة الإجابات", yourAnswer: "إجابتك:", noAnswer: "لم تُجب",
      best: "أفضل نتيجة: {s}٪",
      certTitle: "شهادتك", certLead: "اكتب اسمك كما تريد أن يظهر على الشهادة.",
      certLocked: "تُصدر الشهادة بعد اجتياز الاختبار النهائي.",
      fullName: "الاسم الكامل", fullNameHint: "بالعربية أو الإنجليزية، كما في سجلات الشركة.",
      dept: "القسم أو الإدارة (اختياري)", nameError: "اكتب اسمك الكامل (3 أحرف على الأقل).",
      makeCert: "أصدر الشهادة", download: "تحميل صورة PNG", print: "طباعة / حفظ PDF", printHint: "اختر «حفظ كـ PDF» في نافذة الطباعة.",
      certId: "رقم الشهادة", verifyLink: "رابط التحقق", copy: "نسخ", copied: "تم النسخ",
      registerTitle: "التوثيق الرسمي", registerText: "لتظهر شهادتك «موثّقة رسمياً» عند التحقق، أرسل رابط التحقق إلى إدارة الأكاديمية لتسجيلها.",
      sendEmail: "أرسل بالبريد", changeName: "تعديل الاسم", certOnDevice: "الشهادة محفوظة على هذا الجهاز.",
      verifyTitle: "التحقق من شهادة", verifyLead: "امسح رمز QR في الشهادة، أو الصق رابط التحقق هنا.",
      verifyInput: "رابط التحقق", verifyBtn: "تحقق",
      vChecking: "جارٍ التحقق…",
      vRegistered: "شهادة موثّقة رسمياً", vRegisteredText: "هذه الشهادة مسجلة لدى الأكاديمية، وبياناتها مطابقة لرقمها.",
      vSelf: "غير مسجلة لدى الأكاديمية بعد", vSelfText: "هذه الشهادة غير موجودة في سجل الأكاديمية. قد يعني ذلك أنها لم تُسجَّل بعد، أو أن بياناتها عُدّلت. تأكد أن رقم الشهادة المطبوع عليها يطابق الرقم أدناه، وللتأكيد تواصل مع إدارة الأكاديمية.",
      vRevoked: "شهادة ملغاة", vRevokedText: "ألغت الأكاديمية هذه الشهادة.",
      vInvalid: "رابط غير صالح", vInvalidText: "لا يمكن قراءة هذا الرابط. تأكد أنك نسخته كاملاً.",
      vRegistryDown: "تعذّر الوصول إلى سجل الأكاديمية الآن، لذلك لم نتحقق من التسجيل الرسمي.",
      holder: "الاسم", score: "النتيجة", issued: "تاريخ الإصدار", program: "البرنامج", department: "القسم", reason: "السبب",
      notFound: "الصفحة غير موجودة", home: "العودة للرئيسية",
      // certificate artwork
      cTitle: "شهادة إتمام", cAwarded: "تُمنح هذه الشهادة إلى",
      cFor: "لإكمال «{p}» بنجاح بنتيجة {s}٪", cAdmin: "إدارة الأكاديمية", cDate: "تاريخ الإصدار", cVerify: "امسح للتحقق"
    },
    en: {
      skip: "Skip to content", academy: "Academy", menu: "Menu", mainNav: "Main navigation",
      navHome: "Home", navProgram: "Program", navExam: "Exam", navCert: "Certificate", navVerify: "Verify a certificate",
      langSwitch: "العربية",
      footerNote: "Content based on guidance from NIST, CISA and the UK National Cyber Security Centre (NCSC). Your progress is saved on your device only and never sent to a server.",
      heroEyebrow: "Digital Awareness Program for Staff",
      heroTitle: "Your digital awareness is <em>the first line of defence</em>",
      heroLead: "Short, practical lessons in plain language: how to spot scams, protect information and look after your devices. Complete the program, pass the exam and get a verifiable certificate.",
      start: "Start the program", resume: "Continue learning", viewProgram: "Browse the topics",
      statLessons: "short lessons", statMinutes: "minutes in total", statModules: "topics", statCert: "verifiable certificate",
      yourProgress: "Your progress", progressOf: "{done} of {total} lessons complete",
      notStarted: "Not started yet. The first lesson takes just 6 minutes.",
      allDone: "All lessons complete. The final exam is waiting for you.", passedAll: "Congratulations! You passed the program and earned your certificate.",
      goExam: "Start the final exam", goCert: "View your certificate",
      howKicker: "How it works", howTitle: "Three steps to your certificate",
      how1t: "Learn", how1: "15 short lessons in five topics, each with a real-life example and a quick check.",
      how2t: "Test yourself", how2: "A final exam of {n} multiple-choice questions. The pass mark is {pass}%, with unlimited attempts.",
      how3t: "Get certified", how3: "A certificate in your name with a QR code and verification ID, as an image or PDF.",
      modulesKicker: "Program topics", modulesTitle: "Five topics for your everyday work",
      modulesLead: "Start anywhere — but the suggested order builds knowledge step by step.",
      moduleN: "Topic {n}", minutesCount: "{n} min", completed: "Complete",
      lessonsCount: function (v) { return enLessons(v.n); },
      trust: "Content sources", privacyNote: "No accounts, no tracking: your progress stays in your browser.",
      programTitle: "Program", programLead: "Every topic and lesson in one place. Completed lessons show a green tick.",
      lessonN: "Lesson {n}", openLesson: "Open lesson",
      objectives: "What you'll learn", explanation: "The idea in brief", terms: "Key terms", example: "Example", scenario: "A workplace situation",
      whatToDo: "What to do", check: "Check your understanding", summary: "Key takeaways", sources: "Sources", reviewed: "Last reviewed: {d}",
      submitAnswer: "Check answer", correct: "Correct", incorrect: "Not the best answer",
      correctIs: "The correct answer:", completeNext: "Complete and go to the next lesson", completeExam: "Complete and go to the exam",
      completeModule: "Complete lesson", answerFirst: "Answer the check question to complete the lesson.", prev: "Previous", next: "Next",
      backTo: "Back to {m}", lessonDone: "Lesson complete",
      examTitle: "Final exam",
      examLead: "Questions drawn at random from every topic. Read each one carefully and choose the best action.",
      ruleQuestions: "questions", rulePass: "pass mark", ruleAttempts: "attempts", unlimited: "Unlimited", ruleTime: "No time limit",
      ruleTimeL: "take your time",
      examLocked: function (v) { return "The exam opens once you've completed every lesson. " + enLessons(v.n) + " to go."; },
      examStart: "Start the exam", examResume: "Resume the exam", examRestart: "Start over",
      qOf: "Question {i} of {n}", finish: "Finish and submit",
      unanswered: function (v) { return "You haven't answered " + v.n + (v.n === 1 ? " question" : " questions") + ". Submit anyway?"; },
      resultPass: "Congratulations — you passed!", resultFail: "You didn't reach the pass mark this time",
      resultPassLead: "You scored {s}%. You can now issue your certificate.", resultFailLead: "You scored {s}%; the pass mark is {p}%. Review the answers below, then try again.",
      issueCert: "Issue my certificate", retry: "Try again", review: "Review your answers", yourAnswer: "Your answer:", noAnswer: "Not answered",
      best: "Best score: {s}%",
      certTitle: "Your certificate", certLead: "Enter your name as you'd like it to appear on the certificate.",
      certLocked: "The certificate is issued once you pass the final exam.",
      fullName: "Full name", fullNameHint: "In Arabic or English, as in company records.",
      dept: "Department (optional)", nameError: "Enter your full name (at least 3 characters).",
      makeCert: "Issue certificate", download: "Download PNG", print: "Print / Save as PDF", printHint: "Choose “Save as PDF” in the print dialog.",
      certId: "Certificate ID", verifyLink: "Verification link", copy: "Copy", copied: "Copied",
      registerTitle: "Official registration", registerText: "To have your certificate show as “officially registered” when verified, send the verification link to the academy administration.",
      sendEmail: "Send by email", changeName: "Edit name", certOnDevice: "Your certificate is saved on this device.",
      verifyTitle: "Verify a certificate", verifyLead: "Scan the QR code on the certificate, or paste the verification link here.",
      verifyInput: "Verification link", verifyBtn: "Verify",
      vChecking: "Checking…",
      vRegistered: "Officially registered certificate", vRegisteredText: "This certificate is registered with the academy, and its details match its ID.",
      vSelf: "Not yet registered with the academy", vSelfText: "This certificate isn't in the academy's register. It may not have been registered yet, or its details may have been changed. Check that the ID printed on the certificate matches the ID below, and contact the academy administration to confirm.",
      vRevoked: "Revoked certificate", vRevokedText: "The academy has revoked this certificate.",
      vInvalid: "Invalid link", vInvalidText: "This link can't be read. Make sure you copied all of it.",
      vRegistryDown: "The academy's register couldn't be reached right now, so official registration wasn't checked.",
      holder: "Name", score: "Score", issued: "Issued", program: "Program", department: "Department", reason: "Reason",
      notFound: "Page not found", home: "Back to home",
      cTitle: "Certificate of Completion", cAwarded: "This certificate is awarded to",
      cFor: "for successfully completing the {p} with a score of {s}%", cAdmin: "Academy Administration", cDate: "Date of issue", cVerify: "Scan to verify"
    }
  };

  /* ------------------------------------------------------------------ icons */
  var ICON_PATHS = {
    shield: '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6l8-3z"/>',
    shieldCheck: '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6l8-3z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7.5a4 4 0 0 1 8 0V11"/>',
    monitor: '<rect x="2.5" y="4" width="19" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
    users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8"/><path d="M18 14.6a6 6 0 0 1 3.5 5.4"/>',
    laptop: '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    book: '<path d="M4 19.5V5a2 2 0 0 1 2-2h14v14H6a2 2 0 0 0-2 2.5z"/><path d="M4 19.5A2 2 0 0 0 6 21h14v-4"/>',
    award: '<circle cx="12" cy="9" r="6"/><path d="M8.6 14 7 22l5-3 5 3-1.6-8"/>',
    target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    bulb: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    list: '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6h.01M4 12h.01M4 18h.01"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    x: '<path d="M6 6l12 12M18 6 6 18"/>',
    alert: '<path d="M12 3.5 21.5 20h-19z"/><path d="M12 10v4M12 17h.01"/>',
    download: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    printer: '<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>',
    copy: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h8"/>',
    mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    refresh: '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/>',
    edit: '<path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="m13.5 6.5 4 4"/>',
    pen: '<path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/><path d="M2 2l7.6 7.6"/><circle cx="11" cy="11" r="2"/>'
  };
  function icon(name, cls) {
    return '<svg class="' + (cls || "") + '" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + (ICON_PATHS[name] || "") + "</svg>";
  }
  function fwd() { return icon("arrow", "flip"); }
  function back() { return '<svg class="flip" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>'; }

  /* ------------------------------------------------------------------ helpers */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function fill(s) {
    return String(s).replace(/\{\{\s*report_contact\s*\}\}/g, CFG.reportContact[lang()])
      .replace(/\{\{\s*company_name\s*\}\}/g, CFG.companyName);
  }
  /* Escape, substitute placeholders, then allow **bold** only. */
  function rich(s) { return esc(fill(s)).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>"); }
  function t(key, vars) {
    var v = T[lang()][key] != null ? T[lang()][key] : T.en[key];
    if (typeof v === "function") return v(vars || {});
    var s = v || key;
    if (vars) Object.keys(vars).forEach(function (k) { s = s.split("{" + k + "}").join(vars[k]); });
    return s;
  }
  /* Arabic counted nouns: 1 and 2 have their own forms, 3–10 take the plural, 11+ the singular accusative. */
  function arCount(n, one, two, few, many) {
    if (n === 1) return one;
    if (n === 2) return two;
    var r = n % 100;
    return n + " " + (r >= 3 && r <= 10 ? few : many);
  }
  function arLessons(n) { return arCount(n, "درس واحد", "درسان", "دروس", "درساً"); }
  function enLessons(n) { return n + (n === 1 ? " lesson" : " lessons"); }
  function L(obj, base) { return obj[base + "_" + lang()]; }
  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) { var j = rand(i + 1); var x = a[i]; a[i] = a[j]; a[j] = x; }
    return a;
  }
  function rand(n) {
    var buf = new Uint32Array(1); window.crypto.getRandomValues(buf); return buf[0] % n;
  }
  function today() { var d = new Date(); return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function fmtDate(iso, lg) {
    var p = String(iso).split("-");
    var d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]));
    try {
      return d.toLocaleDateString((lg || lang()) === "ar" ? "ar-SA-u-ca-gregory-nu-latn" : "en-GB",
        { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
    } catch (e) { return iso; }
  }
  function toast(msg) {
    var el = document.getElementById("toast");
    el.textContent = msg; el.classList.add("is-on");
    clearTimeout(toast._t); toast._t = setTimeout(function () { el.classList.remove("is-on"); }, 2200);
  }
  function copyText(text) {
    var done = function () { toast(t("copied")); };
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(done, fallback); } else { fallback(); }
    function fallback() {
      var ta = document.createElement("textarea"); ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); done(); } catch (e) { /* ignore */ } ta.remove();
    }
  }

  /* ------------------------------------------------------------------ store */
  function blankState() { return { lang: CFG.defaultLang || "ar", completed: {}, checks: {}, exam: null, attempts: 0, best: 0, passed: null, cert: null }; }
  var state = (function () {
    try { var s = JSON.parse(localStorage.getItem(STORE_KEY)); if (s && typeof s === "object") return Object.assign(blankState(), s); } catch (e) { /* ignore */ }
    return blankState();
  })();
  function save() { try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) { /* storage full or blocked */ } }
  function lang() { return state.lang === "en" ? "en" : "ar"; }

  /* ------------------------------------------------------------------ content lookups */
  var LESSONS = {}; DATA.lessons.forEach(function (l, i) { l.index = i; LESSONS[l.slug] = l; });
  var MODULES = {}; DATA.modules.forEach(function (m, i) { m.index = i; MODULES[m.key] = m; });
  var TOTAL_MIN = DATA.lessons.reduce(function (a, l) { return a + (l.minutes || 5); }, 0);
  var EXAM_SIZE = CFG.examPerModule * DATA.modules.length;
  function doneCount(keys) { return (keys || DATA.lessons.map(function (l) { return l.slug; })).filter(function (k) { return state.completed[k]; }).length; }
  function nextLesson() { for (var i = 0; i < DATA.lessons.length; i++) { if (!state.completed[DATA.lessons[i].slug]) return DATA.lessons[i]; } return null; }
  function allDone() { return doneCount() === DATA.lessons.length; }
  function moduleMinutes(m) { return m.lessons.reduce(function (a, k) { return a + LESSONS[k].minutes; }, 0); }

  /* ------------------------------------------------------------------ chrome (header, lang) */
  function applyLang() {
    var lg = lang();
    document.documentElement.lang = lg;
    document.documentElement.dir = lg === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-i18n]").forEach(function (el) { el.textContent = t(el.getAttribute("data-i18n")); });
    document.querySelectorAll("[data-i18n-label]").forEach(function (el) { el.setAttribute("aria-label", t(el.getAttribute("data-i18n-label"))); });
    var btn = document.getElementById("lang-toggle");
    btn.querySelector("span").textContent = t("langSwitch");
    btn.setAttribute("lang", lg === "ar" ? "en" : "ar");
  }
  document.getElementById("lang-toggle").addEventListener("click", function () {
    state.lang = lang() === "ar" ? "en" : "ar"; save(); applyLang(); render();
  });
  var menuBtn = document.querySelector(".menu-btn"), nav = document.getElementById("site-nav");
  menuBtn.addEventListener("click", function () {
    var open = nav.classList.toggle("is-open"); menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
  });
  nav.addEventListener("click", function (e) { if (e.target.closest("a")) { nav.classList.remove("is-open"); menuBtn.setAttribute("aria-expanded", "false"); } });

  /* ------------------------------------------------------------------ router */
  function route() {
    var h = location.hash.replace(/^#\/?/, "");
    var parts = h.split("/");
    return { name: parts[0] || "home", arg: parts.slice(1).join("/") };
  }
  var VIEWS = { home: viewHome, program: viewProgram, module: viewModule, lesson: viewLesson, exam: viewExam, certificate: viewCertificate, verify: viewVerify };
  var lastRouteKey = null;
  function render() {
    var r = route();
    var view = VIEWS[r.name] || viewNotFound;
    var out = view(r.arg) || {};
    main.innerHTML = '<div class="fade-in">' + out.html + "</div>";
    document.title = (out.title ? out.title + " · " : "") + CFG.academyName[lang()];
    document.querySelectorAll(".nav a").forEach(function (a) {
      var active = a.getAttribute("data-route") === (r.name === "module" || r.name === "lesson" ? "program" : r.name);
      if (active) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    if (out.mount) out.mount();
    var key = location.hash;
    if (key !== lastRouteKey) {
      var first = lastRouteKey === null;
      lastRouteKey = key;
      window.scrollTo(0, 0);
      // Move focus to the new page heading so screen-reader and keyboard users land on the new content.
      var h1 = main.querySelector("h1");
      if (h1 && !first) { h1.setAttribute("tabindex", "-1"); h1.focus({ preventScroll: true }); }
    }
  }
  window.addEventListener("hashchange", render);
  function go(hash) { if (location.hash === hash) render(); else location.hash = hash; }

  /* ------------------------------------------------------------------ views: home */
  function viewHome() {
    var done = doneCount(), total = DATA.lessons.length, pct = Math.round(done / total * 100), nl = nextLesson();
    var status, cta;
    if (state.passed) { status = t("passedAll"); cta = '<a class="btn btn--gold" href="#/certificate">' + icon("award") + t("goCert") + "</a>"; }
    else if (!nl) { status = t("allDone"); cta = '<a class="btn btn--gold" href="#/exam">' + t("goExam") + fwd() + "</a>"; }
    else if (done === 0) { status = t("notStarted"); cta = '<a class="btn btn--gold" href="#/lesson/' + nl.slug + '">' + t("start") + fwd() + "</a>"; }
    else { status = t("progressOf", { done: done, total: total }); cta = '<a class="btn btn--gold" href="#/lesson/' + nl.slug + '">' + t("resume") + fwd() + "</a>"; }

    var html = '' +
      '<section class="hero"><div class="wrap hero__inner">' +
        '<div>' +
          '<span class="eyebrow">' + icon("shieldCheck") + esc(t("heroEyebrow")) + '</span>' +
          '<h1>' + t("heroTitle") + '</h1>' +
          '<p class="hero__lead">' + esc(t("heroLead")) + '</p>' +
          '<div class="btn-row">' + cta + '<a class="btn btn--light" href="#/program">' + esc(t("viewProgram")) + '</a></div>' +
          '<div class="hero__stats">' +
            stat(DATA.modules.length, t("statModules")) + stat(total, t("statLessons")) + stat(TOTAL_MIN, t("statMinutes")) + stat("QR", t("statCert")) +
          '</div>' +
        '</div>' +
        '<aside class="hero-card" aria-labelledby="prog-h">' +
          '<h2 id="prog-h">' + esc(t("yourProgress")) + '</h2>' +
          '<div class="hero-card__ring"><div class="ring" style="--p:' + pct + '" role="img" aria-label="' + pct + '%"><div class="ring__inner">' + pct + '%</div></div>' +
          '<p>' + esc(status) + '</p></div>' + cta.replace("btn--gold", "btn--gold") +
        '</aside>' +
      '</div></section>' +

      '<div class="band"><div class="wrap trust"><span>' + esc(t("trust")) + '</span><strong>NIST</strong><strong>CISA</strong><strong>UK NCSC</strong>' +
        '<span>· ' + esc(t("privacyNote")) + '</span></div></div>' +

      '<section class="section"><div class="wrap">' +
        '<div class="section__head"><div><span class="kicker">' + esc(t("howKicker")) + '</span><h2 class="mb-0">' + esc(t("howTitle")) + '</h2></div></div>' +
        '<div class="grid grid--3">' +
          stepCard(1, "book", t("how1t"), t("how1")) +
          stepCard(2, "target", t("how2t"), t("how2", { n: EXAM_SIZE, pass: CFG.passMark })) +
          stepCard(3, "award", t("how3t"), t("how3")) +
        '</div>' +
      '</div></section>' +

      '<section class="section" style="padding-top:0"><div class="wrap">' +
        '<div class="section__head"><div><span class="kicker">' + esc(t("modulesKicker")) + '</span><h2 class="mb-0">' + esc(t("modulesTitle")) + '</h2></div>' +
        '<p>' + esc(t("modulesLead")) + '</p></div>' +
        '<div class="grid grid--modules">' + DATA.modules.map(moduleCard).join("") + '</div>' +
      '</div></section>';
    return { html: html, title: "" };
  }
  function stat(n, l) { return '<div><span class="stat__n">' + esc(n) + '</span><span class="stat__l">' + esc(l) + "</span></div>"; }
  function stepCard(n, ic, title, text) {
    return '<div class="card step-card"><div class="step-card__n">' + n + '</div><h3>' + esc(title) + '</h3><p>' + esc(text) + "</p></div>";
  }
  function moduleCard(m) {
    var d = doneCount(m.lessons), n = m.lessons.length, pct = Math.round(d / n * 100);
    return '<a class="card module-card" href="#/module/' + m.key + '">' +
      '<div class="module-card__top"><span class="icon-tile">' + icon(m.icon) + '</span>' +
      (d === n ? '<span class="badge-done">' + icon("check") + esc(t("completed")) + "</span>" : '<span class="module-card__num">' + esc(t("moduleN", { n: m.index + 1 })) + "</span>") +
      '</div><h3>' + esc(L(m, "title")) + '</h3><p>' + esc(L(m, "summary")) + '</p>' +
      '<div class="module-card__meta"><span>' + esc(t("lessonsCount", { n: n })) + " · " + esc(t("minutesCount", { n: moduleMinutes(m) })) + '</span><span>' + d + "/" + n + "</span></div>" +
      '<div class="bar" aria-hidden="true"><span style="width:' + pct + '%"></span></div></a>';
  }

  /* ------------------------------------------------------------------ views: program / module */
  function pageHead(title, lead, crumbs, chips) {
    return '<header class="page-head"><div class="wrap">' +
      (crumbs ? '<nav aria-label="breadcrumb"><ol class="crumbs">' + crumbs.map(function (c) {
        return "<li>" + (c[1] ? '<a href="' + c[1] + '">' + esc(c[0]) + "</a>" : '<span aria-current="page">' + esc(c[0]) + "</span>") + "</li>";
      }).join("") + "</ol></nav>" : "") +
      "<h1>" + esc(title) + "</h1>" + (lead ? "<p>" + esc(lead) + "</p>" : "") + (chips || "") + "</div></header>";
  }
  function lessonRows(m) {
    return '<ol class="lesson-list">' + m.lessons.map(function (k) {
      var l = LESSONS[k], done = !!state.completed[k];
      return '<li><a class="card lesson-row' + (done ? " is-done" : "") + '" href="#/lesson/' + k + '">' +
        '<span class="lesson-row__n">' + (done ? icon("check") : l.index + 1) + '</span>' +
        '<span class="lesson-row__body"><strong>' + esc(l[lang()].title) + '</strong><span>' + esc(t("lessonN", { n: l.index + 1 })) + " · " +
        esc(t("minutesCount", { n: l.minutes })) + (done ? " · " + esc(t("completed")) : "") + '</span></span>' +
        '<span class="lesson-row__go">' + fwd() + '</span></a></li>';
    }).join("") + "</ol>";
  }
  function viewProgram() {
    var html = pageHead(t("programTitle"), t("programLead"), [[t("navHome"), "#/"], [t("navProgram")]],
      '<div class="chips"><span class="chip">' + icon("book") + esc(t("lessonsCount", { n: DATA.lessons.length })) + '</span><span class="chip">' + icon("clock") +
      esc(t("minutesCount", { n: TOTAL_MIN })) + '</span><span class="chip">' + icon("check") + doneCount() + "/" + DATA.lessons.length + "</span></div>") +
      '<section class="section"><div class="wrap--read">' + DATA.modules.map(function (m) {
        return '<div class="block"><h2>' + '<span class="icon-tile" style="width:40px;height:40px;border-radius:12px">' + icon(m.icon) + "</span>" +
          esc(t("moduleN", { n: m.index + 1 })) + " · " + esc(L(m, "title")) + "</h2>" + lessonRows(m) + "</div>";
      }).join("") + examTeaser() + "</div></section>";
    return { html: html, title: t("programTitle") };
  }
  function examTeaser() {
    var left = DATA.lessons.length - doneCount();
    return '<div class="card card--pad mt-3"><h2 style="display:flex;gap:.6rem;align-items:center">' + icon("target") + esc(t("examTitle")) + "</h2>" +
      "<p class=\"muted\">" + esc(left ? t("examLocked", { n: left }) : t("allDone")) + "</p>" +
      '<a class="btn ' + (left ? "btn--ghost" : "btn--primary") + '" href="#/exam">' + esc(t("navExam")) + fwd() + "</a></div>";
  }
  function viewModule(key) {
    var m = MODULES[key]; if (!m) return viewNotFound();
    var html = pageHead(L(m, "title"), L(m, "summary"), [[t("navHome"), "#/"], [t("navProgram"), "#/program"], [L(m, "title")]],
      '<div class="chips"><span class="chip">' + icon("book") + esc(t("lessonsCount", { n: m.lessons.length })) + '</span><span class="chip">' + icon("clock") +
      esc(t("minutesCount", { n: moduleMinutes(m) })) + "</span></div>") +
      '<section class="section"><div class="wrap--read">' + lessonRows(m) + "</div></section>";
    return { html: html, title: L(m, "title") };
  }

  /* ------------------------------------------------------------------ views: lesson */
  function optionsHtml(name, opts, order) {
    var letters = lang() === "ar" ? ["أ", "ب", "ج", "د", "هـ"] : ["A", "B", "C", "D", "E"];
    return '<div class="options">' + order.map(function (oi, pos) {
      return '<label class="option" data-opt="' + oi + '"><input type="radio" name="' + name + '" value="' + oi + '">' +
        '<span class="option__dot" aria-hidden="true"></span><span class="option__key" aria-hidden="true">' + letters[pos] + '</span><span>' + rich(opts[oi]) + "</span></label>";
    }).join("") + "</div>";
  }
  function viewLesson(slug) {
    var l = LESSONS[slug]; if (!l) return viewNotFound();
    var c = l[lang()], m = MODULES[l.module], done = !!state.completed[slug];
    var prev = DATA.lessons[l.index - 1], next = DATA.lessons[l.index + 1];
    var answered = state.checks[slug] != null;
    var order = c.check.options.map(function (_, i) { return i; });

    var html = pageHead(c.title, null, [[t("navProgram"), "#/program"], [L(m, "title"), "#/module/" + m.key], [t("lessonN", { n: l.index + 1 })]],
      '<div class="chips"><span class="chip">' + icon("clock") + esc(t("minutesCount", { n: l.minutes })) + '</span><span class="chip">' + icon(m.icon) + esc(L(m, "title")) + "</span>" +
      (done ? '<span class="chip" style="color:var(--success)">' + icon("check") + esc(t("completed")) + "</span>" : "") + "</div>") +
      '<article class="lesson"><div class="wrap--read">' +
        '<section class="block objectives"><h2>' + esc(t("objectives")) + '</h2><ul class="ticks">' + c.objectives.map(function (o) { return "<li>" + rich(o) + "</li>"; }).join("") + "</ul></section>" +
        '<section class="block prose"><h2>' + icon("bulb") + esc(t("explanation")) + "</h2>" + c.explanation.map(function (p) { return "<p>" + rich(p) + "</p>"; }).join("") + "</section>" +
        (c.terms && c.terms.length ? '<section class="block"><h2>' + icon("book") + esc(t("terms")) + '</h2><dl class="terms">' + c.terms.map(function (x) {
          return "<div><dt>" + rich(x.term) + "</dt><dd>" + rich(x.meaning) + "</dd></div>"; }).join("") + "</dl></section>" : "") +
        '<section class="block"><div class="callout callout--example">' + icon("info") + '<p><span class="callout__title">' + esc(t("example")) + "</span>" + rich(c.example) + "</p></div></section>" +
        '<section class="block"><div class="callout callout--scenario">' + icon("chat") + '<p><span class="callout__title">' + esc(t("scenario")) + "</span>" + rich(c.scenario) + "</p></div>" +
          '<h2 class="mt-3">' + icon("list") + esc(t("whatToDo")) + '</h2><ol class="steps">' + c.steps.map(function (s) { return "<li>" + rich(s) + "</li>"; }).join("") + "</ol></section>" +
        '<section class="block" aria-labelledby="check-h"><h2 id="check-h">' + icon("target") + esc(t("check")) + '</h2>' +
          '<form class="card q-card" id="check-form" novalidate><fieldset><legend>' + rich(c.check.question) + "</legend>" + optionsHtml("check", c.check.options, order) + "</fieldset>" +
          '<div id="check-feedback" aria-live="polite"></div>' +
          '<div class="btn-row mt-2" id="check-actions"><button class="btn btn--primary" type="submit">' + esc(t("submitAnswer")) + "</button></div></form></section>" +
        '<section class="block summary-box"><h2>' + icon("award") + esc(t("summary")) + '</h2><ul class="ticks">' + c.summary.map(function (s) { return "<li>" + rich(s) + "</li>"; }).join("") + "</ul></section>" +
        '<section class="block sources"><strong>' + esc(t("sources")) + "</strong><ul>" + l.sources.map(function (s) {
          return '<li><a href="' + esc(s.url) + '" target="_blank" rel="noopener noreferrer" lang="en" dir="ltr">' + esc(s.publisher + " — " + s.title) + "</a></li>"; }).join("") + "</ul>" +
          (l.reviewed_on ? '<p class="mt-2 mb-0">' + esc(t("reviewed", { d: fmtDate(l.reviewed_on) })) + "</p>" : "") + "</section>" +
        '<div class="lesson-foot">' +
          (prev ? '<a class="btn btn--ghost" href="#/lesson/' + prev.slug + '">' + back() + esc(t("prev")) + "</a>" : '<a class="btn btn--ghost" href="#/module/' + m.key + '">' + back() + esc(t("backTo", { m: L(m, "title") })) + "</a>") +
          '<div class="btn-row"><span class="muted" id="complete-hint" style="font-size:.9rem">' + (answered ? "" : esc(t("answerFirst"))) + "</span>" +
          '<button class="btn btn--primary" type="button" id="complete-btn"' + (answered ? "" : ' aria-disabled="true"') + ">" +
            esc(next ? t("completeNext") : t("completeExam")) + fwd() + "</button></div>" +
        "</div>" +
      "</div></article>";

    function mount() {
      var form = document.getElementById("check-form"), fb = document.getElementById("check-feedback"), btn = document.getElementById("complete-btn");
      function showResult(choice) {
        var ok = choice === c.check.answer;
        form.querySelector(".options").classList.add("is-locked");
        form.querySelectorAll(".option").forEach(function (el) {
          var i = +el.getAttribute("data-opt"); var input = el.querySelector("input");
          input.disabled = true; if (i === choice) input.checked = true;
          if (i === c.check.answer) el.classList.add("is-correct"); else if (i === choice) el.classList.add("is-wrong");
        });
        fb.innerHTML = '<div class="feedback ' + (ok ? "feedback--ok" : "feedback--no") + '">' + icon(ok ? "check" : "info") + "<p><strong>" + esc(ok ? t("correct") : t("incorrect")) + "</strong>" +
          (ok ? "" : esc(t("correctIs")) + " " + rich(c.check.options[c.check.answer]) + "<br>") + rich(c.check.explain) + "</p></div>";
        document.getElementById("check-actions").hidden = true;
        btn.removeAttribute("aria-disabled"); document.getElementById("complete-hint").textContent = "";
      }
      if (answered) showResult(state.checks[slug]);
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var sel = form.querySelector("input:checked"); if (!sel) { form.querySelector("input").focus(); return; }
        state.checks[slug] = +sel.value; save(); showResult(+sel.value);
      });
      btn.addEventListener("click", function () {
        if (btn.getAttribute("aria-disabled") === "true") { document.getElementById("check-h").scrollIntoView({ behavior: "smooth", block: "start" }); form.querySelector("input:not([disabled])") && form.querySelector("input").focus({ preventScroll: true }); return; }
        if (!state.completed[slug]) { state.completed[slug] = today(); save(); toast(t("lessonDone")); }
        go(next ? "#/lesson/" + next.slug : "#/exam");
      });
    }
    return { html: html, title: c.title, mount: mount };
  }

  /* ------------------------------------------------------------------ views: exam */
  function newExam() {
    var picked = [];
    DATA.modules.forEach(function (m) {
      var pool = DATA.questions.filter(function (q) { return q.module === m.key; });
      picked = picked.concat(shuffle(pool).slice(0, CFG.examPerModule));
    });
    return {
      started: Date.now(), pos: 0,
      items: shuffle(picked).map(function (q) { return { key: q.key, order: shuffle(q.ar.options.map(function (_, i) { return i; })), answer: null }; })
    };
  }
  var QBYKEY = {}; DATA.questions.forEach(function (q) { QBYKEY[q.key] = q; });

  function viewExam(arg) {
    if (arg === "result" && state.lastResult) return viewResult();
    var left = DATA.lessons.length - doneCount();
    var head = pageHead(t("examTitle"), t("examLead"), [[t("navHome"), "#/"], [t("examTitle")]]);
    if (state.exam && state.exam.items && state.exam.items.every(function (it) { return QBYKEY[it.key]; })) return examRunner(head);

    var rules = '<div class="rules"><div class="rule"><strong>' + EXAM_SIZE + '</strong><span>' + esc(t("ruleQuestions")) + '</span></div>' +
      '<div class="rule"><strong>' + CFG.passMark + '%</strong><span>' + esc(t("rulePass")) + '</span></div>' +
      '<div class="rule"><strong>' + esc(t("unlimited")) + '</strong><span>' + esc(t("ruleAttempts")) + '</span></div>' +
      '<div class="rule"><strong>' + esc(t("ruleTime")) + '</strong><span>' + esc(t("ruleTimeL")) + "</span></div></div>";
    var body;
    if (left > 0) {
      var nl = nextLesson();
      body = '<div class="notice notice--warn">' + icon("lock") + "<p>" + esc(t("examLocked", { n: left })) + "</p></div>" + rules +
        '<a class="btn btn--primary" href="#/lesson/' + nl.slug + '">' + esc(t("resume")) + fwd() + "</a>";
    } else {
      body = rules + (state.best ? '<p class="muted">' + esc(t("best", { s: state.best })) + "</p>" : "") +
        '<div class="btn-row">' + '<button class="btn btn--primary" type="button" id="start-exam">' + esc(t("examStart")) + fwd() + "</button>" +
        (state.passed ? '<a class="btn btn--ghost" href="#/certificate">' + icon("award") + esc(t("goCert")) + "</a>" : "") + "</div>";
    }
    var html = head + '<section class="section"><div class="wrap--read"><div class="card card--pad">' + body + "</div></div></section>";
    return {
      html: html, title: t("examTitle"), mount: function () {
        var b = document.getElementById("start-exam");
        if (b) b.addEventListener("click", function () { state.exam = newExam(); save(); render(); });
      }
    };
  }

  function examRunner(head) {
    var ex = state.exam, n = ex.items.length, it = ex.items[ex.pos], q = QBYKEY[it.key], c = q[lang()];
    var answeredN = ex.items.filter(function (x) { return x.answer != null; }).length;
    var html = head + '<section class="section"><div class="wrap--read">' +
      '<div class="exam-top"><span class="exam-top__count">' + esc(t("qOf", { i: ex.pos + 1, n: n })) + '</span>' +
      '<div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="' + n + '" aria-valuenow="' + answeredN + '"><span style="width:' + Math.round(answeredN / n * 100) + '%"></span></div></div>' +
      '<form class="card q-card" id="q-form" novalidate><fieldset>' +
        (c.scenario ? '<div class="q-scenario">' + rich(c.scenario) + "</div>" : "") +
        "<legend>" + rich(c.prompt) + "</legend>" + optionsHtml("q", c.options, it.order) + "</fieldset></form>" +
      '<div class="exam-nav">' +
        '<button class="btn btn--ghost" type="button" id="q-prev"' + (ex.pos === 0 ? " disabled" : "") + ">" + back() + esc(t("prev")) + "</button>" +
        (ex.pos < n - 1 ? '<button class="btn btn--primary" type="button" id="q-next">' + esc(t("next")) + fwd() + "</button>"
          : '<button class="btn btn--gold" type="button" id="q-finish">' + icon("check") + esc(t("finish")) + "</button>") +
      "</div>" +
      '<div class="dots" role="group" aria-label="' + esc(t("navExam")) + '">' + ex.items.map(function (x, i) {
        return '<button type="button" data-go="' + i + '" class="' + (x.answer != null ? "is-answered" : "") + '"' + (i === ex.pos ? ' aria-current="step"' : "") +
          ' aria-label="' + esc(t("qOf", { i: i + 1, n: n })) + '">' + (i + 1) + "</button>";
      }).join("") + "</div>" +
      '<p class="center mt-3"><button class="btn btn--ghost" type="button" id="q-restart" style="min-height:40px;font-size:.9rem">' + icon("refresh") + esc(t("examRestart")) + "</button></p>" +
      "</div></section>";

    function mount() {
      var form = document.getElementById("q-form");
      if (it.answer != null) { var inp = form.querySelector('input[value="' + it.answer + '"]'); if (inp) inp.checked = true; }
      form.addEventListener("change", function (e) { it.answer = +e.target.value; save();
        var dot = document.querySelector('.dots [data-go="' + ex.pos + '"]'); if (dot) dot.classList.add("is-answered"); });
      function move(i) { ex.pos = i; save(); render(); var f = document.querySelector("#q-form input"); if (f) f.focus({ preventScroll: true }); }
      var p = document.getElementById("q-prev"); if (p) p.addEventListener("click", function () { move(ex.pos - 1); });
      var nx = document.getElementById("q-next"); if (nx) nx.addEventListener("click", function () { move(ex.pos + 1); });
      document.querySelectorAll(".dots [data-go]").forEach(function (b) { b.addEventListener("click", function () { move(+b.getAttribute("data-go")); }); });
      var fin = document.getElementById("q-finish"); if (fin) fin.addEventListener("click", function () {
        var miss = ex.items.filter(function (x) { return x.answer == null; }).length;
        if (miss && !window.confirm(t("unanswered", { n: miss }))) return;
        gradeExam();
      });
      document.getElementById("q-restart").addEventListener("click", function () { state.exam = newExam(); save(); render(); });
    }
    return { html: html, title: t("examTitle"), mount: mount };
  }

  function gradeExam() {
    var ex = state.exam, right = 0;
    var review = ex.items.map(function (it) { var q = QBYKEY[it.key]; var ok = it.answer === q.answer; if (ok) right++; return { key: it.key, answer: it.answer, ok: ok }; });
    var score = Math.round(right / ex.items.length * 100);
    state.attempts = (state.attempts || 0) + 1;
    state.best = Math.max(state.best || 0, score);
    state.lastResult = { score: score, date: today(), review: review };
    if (score >= CFG.passMark && (!state.passed || score > state.passed.score)) state.passed = { score: score, date: today() };
    state.exam = null; save();
    go("#/exam/result");
  }

  function viewResult() {
    var r = state.lastResult, pass = r.score >= CFG.passMark;
    var html = pageHead(t("examTitle"), null, [[t("navHome"), "#/"], [t("examTitle"), "#/exam"]]) +
      '<section class="section"><div class="wrap--read">' +
        '<div class="card card--pad"><div class="result-head">' +
          '<div class="ring ring--light ' + (pass ? "ring--success" : "ring--danger") + '" style="--p:' + r.score + '" role="img" aria-label="' + r.score + '%"><div class="ring__inner">' + r.score + "%</div></div>" +
          "<div><h2 style=\"font-size:1.5rem\">" + esc(pass ? t("resultPass") : t("resultFail")) + "</h2><p class=\"muted mb-0\">" +
          esc(pass ? t("resultPassLead", { s: r.score }) : t("resultFailLead", { s: r.score, p: CFG.passMark })) + "</p></div></div>" +
          '<div class="btn-row mt-3">' + (pass ? '<a class="btn btn--gold" href="#/certificate">' + icon("award") + esc(t("issueCert")) + "</a>" : "") +
          '<button class="btn ' + (pass ? "btn--ghost" : "btn--primary") + '" type="button" id="retry">' + icon("refresh") + esc(t("retry")) + "</button></div></div>" +
        '<h2 class="mt-3">' + esc(t("review")) + '</h2><div class="review">' + r.review.map(function (x, i) {
          var q = QBYKEY[x.key]; if (!q) return ""; var c = q[lang()];
          return '<div class="card review-item' + (x.ok ? " is-ok" : "") + '"><h3>' + (i + 1) + ". " + (c.scenario ? rich(c.scenario) + " " : "") + rich(c.prompt) + "</h3>" +
            "<p><span class=\"lbl\">" + esc(t("yourAnswer")) + "</span> " + (x.answer == null ? esc(t("noAnswer")) : rich(c.options[x.answer])) + " " + (x.ok ? "✓" : "✗") + "</p>" +
            (x.ok ? "" : "<p><span class=\"lbl\">" + esc(t("correctIs")) + "</span> " + rich(c.options[q.answer]) + "</p>") +
            '<p class="muted">' + rich(c.explain) + "</p></div>";
        }).join("") + "</div></div></section>";
    return {
      html: html, title: t("examTitle"), mount: function () {
        document.getElementById("retry").addEventListener("click", function () { state.exam = newExam(); save(); go("#/exam"); });
      }
    };
  }

  /* ------------------------------------------------------------------ certificates: id + link */
  var B32 = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
  function utf8(s) { return new TextEncoder().encode(s); }
  function b64url(bytes) { var s = ""; bytes.forEach(function (b) { s += String.fromCharCode(b); }); return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }
  function unb64url(s) { s = s.replace(/-/g, "+").replace(/_/g, "/"); while (s.length % 4) s += "="; var bin = atob(s); var out = new Uint8Array(bin.length); for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i); return out; }
  function sha256(bytes) { return window.crypto.subtle.digest("SHA-256", bytes).then(function (b) { return new Uint8Array(b); }); }
  function hex(bytes) { return Array.prototype.map.call(bytes, function (b) { return (b < 16 ? "0" : "") + b.toString(16); }).join(""); }
  /* Certificate ID: first 50 bits of SHA-256(canonical payload), Crockford base32, as EA-XXXXX-XXXXX. */
  function certId(canonical) {
    return sha256(utf8(canonical)).then(function (h) {
      var bits = ""; for (var i = 0; i < 7; i++) bits += ("00000000" + h[i].toString(2)).slice(-8);
      var s = ""; for (var j = 0; j < 10; j++) s += B32[parseInt(bits.substr(j * 5, 5), 2)];
      return "EA-" + s.slice(0, 5) + "-" + s.slice(5);
    });
  }
  function makePayload(name, dept, score, date) {
    var nonce = new Uint8Array(6); window.crypto.getRandomValues(nonce);
    return [1, name, dept || "", score, date, b64url(nonce), DATA.version];
  }
  function canonicalOf(p) { return JSON.stringify(p); }
  function verifyUrl(p) { return location.origin + location.pathname + "#/verify/" + b64url(utf8(canonicalOf(p))); }
  function decodePayload(token) {
    var p = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(unb64url(token)));
    if (!Array.isArray(p) || p[0] !== 1 || typeof p[1] !== "string" || typeof p[3] !== "number" || !/^\d{4}-\d{2}-\d{2}$/.test(p[4])) throw new Error("bad payload");
    return p;
  }

  /* ------------------------------------------------------------------ certificate artwork (SVG) */
  function qrPath(text, x, y, size) {
    var qr = window.qrcode(0, "M"); qr.addData(text); qr.make();
    var n = qr.getModuleCount(), cell = size / n, d = "";
    for (var r = 0; r < n; r++) for (var c = 0; c < n; c++) if (qr.isDark(r, c)) d += "M" + (x + c * cell).toFixed(2) + " " + (y + r * cell).toFixed(2) + "h" + cell.toFixed(2) + "v" + cell.toFixed(2) + "h-" + cell.toFixed(2) + "z";
    return '<path d="' + d + '" fill="#2c1027"/>';
  }
  function nameSize(name) { var n = name.length; return n > 44 ? 30 : n > 34 ? 36 : n > 24 ? 42 : 48; }
  function certSvg(p, id, url) {
    var name = p[1], dept = p[2], score = p[3], date = p[4];
    var F = "'Plex Arabic', 'Segoe UI', Tahoma, sans-serif";
    var progAr = DATA.title_ar, progEn = DATA.title_en;
    var W = 1123, H = 794, cx = W / 2;
    var corner = function (tx, ty, sx, sy) {
      return '<g transform="translate(' + tx + " " + ty + ") scale(" + sx + " " + sy + ')" fill="none" stroke="#a3804d" stroke-width="1.6">' +
        '<path d="M0 46V0h46"/><path d="M10 46V10h36" stroke-width=".8"/><rect x="-5" y="-5" width="10" height="10" transform="rotate(45)" fill="#a3804d" stroke="none"/></g>';
    };
    var s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + " " + H + '" width="' + W + '" height="' + H + '" role="img" aria-label="' + esc(T.en.cTitle + " — " + name) + '" direction="ltr" font-family="' + F + '">' +
      '<defs>' +
        '<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8bf8f"/><stop offset=".5" stop-color="#a3804d"/><stop offset="1" stop-color="#c9a46a"/></linearGradient>' +
        '<radialGradient id="glow" cx=".5" cy=".42" r=".7"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#f7f1e7"/></radialGradient>' +
        '<pattern id="guil" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M0 14c7-9 21-9 28 0M0 14c7 9 21 9 28 0" fill="none" stroke="#4b2142" stroke-opacity=".035" stroke-width="1"/></pattern>' +
      '</defs>' +
      '<rect width="' + W + '" height="' + H + '" fill="url(#glow)"/>' +
      '<rect width="' + W + '" height="' + H + '" fill="url(#guil)"/>' +
      '<rect x="18" y="18" width="' + (W - 36) + '" height="' + (H - 36) + '" fill="none" stroke="#4b2142" stroke-width="10"/>' +
      '<rect x="36" y="36" width="' + (W - 72) + '" height="' + (H - 72) + '" fill="none" stroke="url(#gold)" stroke-width="2"/>' +
      '<rect x="44" y="44" width="' + (W - 88) + '" height="' + (H - 88) + '" fill="none" stroke="#a3804d" stroke-opacity=".45" stroke-width=".8"/>' +
      corner(56, 56, 1, 1) + corner(W - 56, 56, -1, 1) + corner(56, H - 56, 1, -1) + corner(W - 56, H - 56, -1, -1) +
      // header
      '<g text-anchor="middle">' +
        '<text x="' + cx + '" y="112" font-size="20" font-weight="700" letter-spacing="8" fill="#4b2142">EVE’S ARTS</text>' +
        '<rect x="' + (cx - 22) + '" y="124" width="44" height="2.5" rx="1.25" fill="url(#gold)"/>' +
        '<text x="' + cx + '" y="150" font-size="13" letter-spacing="6" fill="#8a6631">ACADEMY</text>' +
        '<text x="' + cx + '" y="222" font-size="50" font-weight="700" fill="#2c1027" direction="rtl">' + esc(T.ar.cTitle) + "</text>" +
        '<text x="' + cx + '" y="258" font-size="16" letter-spacing="6" fill="#a3804d">' + esc(T.en.cTitle.toUpperCase()) + "</text>" +
        '<text x="' + cx + '" y="312" font-size="19" fill="#46424f" direction="rtl">' + esc(T.ar.cAwarded) + "</text>" +
        '<text x="' + cx + '" y="336" font-size="14" fill="#686475" font-style="italic">' + esc(T.en.cAwarded) + "</text>" +
        '<text x="' + cx + '" y="' + (dept ? 400 : 408) + '" font-size="' + nameSize(name) + '" font-weight="700" fill="#1d1b26" direction="' + (/[؀-ۿ]/.test(name) ? "rtl" : "ltr") + '">' + esc(name) + "</text>" +
        '<rect x="' + (cx - 230) + '" y="' + ((dept ? 422 : 430) - 0.75) + '" width="460" height="1.5" fill="url(#gold)"/>' +
        '<circle cx="' + cx + '" cy="' + (dept ? 422 : 430) + '" r="3.5" fill="#a3804d"/>' +
        (dept ? '<text x="' + cx + '" y="450" font-size="15" fill="#686475" direction="' + (/[؀-ۿ]/.test(dept) ? "rtl" : "ltr") + '">' + esc(dept) + "</text>" : "") +
        '<text x="' + cx + '" y="' + (dept ? 494 : 486) + '" font-size="19" fill="#46424f" direction="rtl">' + esc(T.ar.cFor.replace("{p}", progAr).replace("{s}", score)) + "</text>" +
        '<text x="' + cx + '" y="' + (dept ? 522 : 514) + '" font-size="14.5" fill="#686475">' + esc(T.en.cFor.replace("{p}", progEn).replace("{s}", score)) + "</text>" +
      "</g>" +
      // footer: date (left) · seal (centre) · signature (right) · QR (far right)
      '<g text-anchor="middle">' +
        '<text x="250" y="640" font-size="17" font-weight="700" fill="#1d1b26" direction="rtl">' + esc(fmtDate(date, "ar")) + "</text>" +
        '<text x="250" y="662" font-size="13" fill="#686475">' + esc(fmtDate(date, "en")) + "</text>" +
        '<path d="M150 676h200" stroke="#cfc8d6"/>' +
        '<text x="250" y="697" font-size="13" fill="#8a6631" direction="rtl">' + esc(T.ar.cDate) + "</text>" +
        '<text x="250" y="714" font-size="11" fill="#8a6631">' + esc(T.en.cDate) + "</text>" +

        '<g transform="translate(' + cx + ' 640)">' +
          '<circle r="62" fill="url(#gold)"/><circle r="55" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.2" stroke-dasharray="2 3"/>' +
          '<circle r="46" fill="#4b2142"/><circle r="41" fill="none" stroke="#d8bf8f" stroke-width="1"/>' +
          '<text y="9" font-size="27" font-weight="700" fill="#fff" font-family="Georgia, \'Times New Roman\', serif" letter-spacing="1">EA</text>' +
          '<text y="27" font-size="7.5" letter-spacing="2.5" fill="#d8bf8f">CERTIFIED</text>' +
        "</g>" +

        '<text x="' + (W - 330) + '" y="652" font-size="16" font-weight="700" fill="#1d1b26" direction="rtl">' + esc(T.ar.cAdmin) + "</text>" +
        '<path d="M' + (W - 420) + ' 676h180" stroke="#cfc8d6"/>' +
        '<text x="' + (W - 330) + '" y="697" font-size="13" fill="#8a6631">' + esc(T.en.cAdmin) + "</text>" +
      "</g>" +
      '<g>' +
        '<rect x="' + (W - 220) + '" y="550" width="140" height="140" rx="8" fill="#fff" stroke="#e7e2ea"/>' +
        qrPath(url, W - 212, 558, 124) +
        '<text x="' + (W - 150) + '" y="706" text-anchor="middle" font-size="10.5" fill="#686475" direction="rtl">' + esc(T.ar.cVerify) + "</text>" +
        '<text x="' + (W - 150) + '" y="720" text-anchor="middle" font-size="9.5" fill="#686475">' + esc(T.en.cVerify) + "</text>" +
      "</g>" +
      '<text x="' + cx + '" y="' + (H - 58) + '" text-anchor="middle" font-size="12" fill="#686475" letter-spacing="1.5" font-family="Consolas, \'Courier New\', monospace">' + esc(id) + "</text>" +
      "</svg>";
    return s;
  }

  function loadScript(src) {
    return new Promise(function (resolve, reject) {
      var s = document.createElement("script"); s.src = src; s.onload = resolve; s.onerror = reject; document.head.appendChild(s);
    });
  }
  function downloadPng(svgEl, fileName) {
    var ready = window.ACADEMY_CERT_FONTS ? Promise.resolve() : loadScript("assets/js/cert-fonts.js");
    return ready.then(function () {
      var clone = svgEl.cloneNode(true);
      var style = document.createElementNS("http://www.w3.org/2000/svg", "style");
      style.textContent = "@font-face{font-family:'Plex Arabic';font-weight:400;src:url(" + window.ACADEMY_CERT_FONTS["400"] + ") format('woff2');}" +
        "@font-face{font-family:'Plex Arabic';font-weight:700;src:url(" + window.ACADEMY_CERT_FONTS["700"] + ") format('woff2');}";
      clone.insertBefore(style, clone.firstChild);
      var blob = new Blob([new XMLSerializer().serializeToString(clone)], { type: "image/svg+xml;charset=utf-8" });
      var url = URL.createObjectURL(blob);
      return new Promise(function (resolve, reject) {
        var img = new Image();
        img.onload = function () {
          // Give the embedded fonts a moment to apply before rasterising.
          setTimeout(function () {
            var scale = 2.5, canvas = document.createElement("canvas");
            canvas.width = 1123 * scale; canvas.height = 794 * scale;
            var ctx = canvas.getContext("2d"); ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
            URL.revokeObjectURL(url);
            canvas.toBlob(function (png) {
              var a = document.createElement("a"); a.href = URL.createObjectURL(png); a.download = fileName;
              document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000); resolve();
            }, "image/png");
          }, 150);
        };
        img.onerror = reject; img.src = url;
      });
    });
  }

  /* ------------------------------------------------------------------ views: certificate */
  function viewCertificate(arg) {
    var head = pageHead(t("certTitle"), null, [[t("navHome"), "#/"], [t("certTitle")]]);
    if (!state.passed) {
      return { html: head + '<section class="section"><div class="wrap--read"><div class="card card--pad empty">' + icon("award", "") +
        "<h2 class=\"mt-2\">" + esc(t("certLocked")) + '</h2><a class="btn btn--primary mt-2" href="#/exam">' + esc(t("navExam")) + fwd() + "</a></div></div></section>", title: t("certTitle") };
    }
    var editing = arg === "edit" || !state.cert;
    if (editing) {
      var prevName = state.cert ? state.cert.p[1] : "", prevDept = state.cert ? state.cert.p[2] : "";
      var html = head + '<section class="section"><div class="wrap--read"><form class="card card--pad" id="cert-form" novalidate>' +
        '<p class="muted">' + esc(t("certLead")) + '</p><div class="form-grid">' +
        '<div class="field"><label for="f-name">' + esc(t("fullName")) + '</label><input class="input" id="f-name" name="name" autocomplete="name" maxlength="70" required aria-describedby="f-name-h f-name-e" value="' + esc(prevName) + '">' +
        '<span class="hint" id="f-name-h">' + esc(t("fullNameHint")) + '</span><span class="field-error" id="f-name-e" aria-live="polite"></span></div>' +
        '<div class="field"><label for="f-dept">' + esc(t("dept")) + '</label><input class="input" id="f-dept" name="dept" autocomplete="organization-title" maxlength="50" value="' + esc(prevDept) + '"></div>' +
        '</div><button class="btn btn--gold" type="submit">' + icon("award") + esc(t("makeCert")) + "</button></form></div></section>";
      return {
        html: html, title: t("certTitle"), mount: function () {
          var f = document.getElementById("cert-form");
          f.addEventListener("submit", function (e) {
            e.preventDefault();
            var name = f.name.value.replace(/\s+/g, " ").trim(), dept = f.dept.value.replace(/\s+/g, " ").trim();
            if (name.length < 3) { document.getElementById("f-name-e").textContent = t("nameError"); f.name.setAttribute("aria-invalid", "true"); f.name.focus(); return; }
            var p = makePayload(name, dept, state.passed.score, state.passed.date);
            certId(canonicalOf(p)).then(function (id) { state.cert = { p: p, id: id }; save(); go("#/certificate"); });
          });
        }
      };
    }
    var p = state.cert.p, id = state.cert.id, url = verifyUrl(p);
    var mailto = CFG.registrarEmail ? "mailto:" + encodeURIComponent(CFG.registrarEmail) + "?subject=" + encodeURIComponent(CFG.academyName[lang()] + " — " + id) +
      "&body=" + encodeURIComponent(p[1] + "\n" + id + "\n" + url) : "";
    var htmlC = head + '<section class="section"><div class="wrap cert-layout">' +
      '<div class="cert-frame" id="cert-frame">' + certSvg(p, id, url) + "</div>" +
      '<aside class="cert-side no-print">' +
        '<div class="card card--pad"><div class="btn-row" style="flex-direction:column;align-items:stretch">' +
          '<button class="btn btn--primary" type="button" id="dl-png">' + icon("download") + esc(t("download")) + "</button>" +
          '<button class="btn btn--ghost" type="button" id="print">' + icon("printer") + esc(t("print")) + "</button></div>" +
          '<p class="muted mt-2 mb-0" style="font-size:.88rem">' + esc(t("printHint")) + "</p></div>" +
        '<div class="card card--pad"><p class="muted mb-0" style="font-size:.88rem">' + esc(t("certId")) + '</p><p class="cert-id">' + esc(id) + "</p>" +
          '<p class="muted mb-0" style="font-size:.88rem">' + esc(t("verifyLink")) + '</p><div class="copy-field mt-0"><input class="input" readonly value="' + esc(url) + '" aria-label="' + esc(t("verifyLink")) + '">' +
          '<button class="btn btn--ghost" type="button" id="copy-link" style="min-height:44px;padding:0 1rem">' + icon("copy") + '<span class="visually-hidden">' + esc(t("copy")) + "</span></button></div></div>" +
        '<div class="card card--pad"><h2 style="font-size:1.05rem">' + esc(t("registerTitle")) + '</h2><p class="muted" style="font-size:.92rem">' + esc(t("registerText")) + "</p>" +
          (mailto ? '<a class="btn btn--ghost" href="' + esc(mailto) + '">' + icon("mail") + esc(t("sendEmail")) + "</a>" : "") +
          '<a class="btn btn--ghost mt-2" href="#/verify/' + esc(url.split("#/verify/")[1]) + '">' + icon("shieldCheck") + esc(t("navVerify")) + "</a></div>" +
        '<p class="center"><a href="#/certificate/edit">' + esc(t("changeName")) + '</a> · <span class="muted" style="font-size:.88rem">' + esc(t("certOnDevice")) + "</span></p>" +
      "</aside></div></section>";
    return {
      html: htmlC, title: t("certTitle"), mount: function () {
        var svg = document.querySelector("#cert-frame svg");
        document.getElementById("dl-png").addEventListener("click", function (e) {
          var b = e.currentTarget; b.setAttribute("aria-busy", "true"); b.disabled = true;
          downloadPng(svg, "EVES-ARTS-Certificate-" + id + ".png").catch(function () { window.print(); }).then(function () { b.disabled = false; b.removeAttribute("aria-busy"); });
        });
        document.getElementById("print").addEventListener("click", function () { window.print(); });
        document.getElementById("copy-link").addEventListener("click", function () { copyText(url); });
      }
    };
  }

  /* ------------------------------------------------------------------ views: verify */
  function viewVerify(token) {
    var head = pageHead(t("verifyTitle"), t("verifyLead"), [[t("navHome"), "#/"], [t("verifyTitle")]]);
    var form = '<form class="card card--pad mt-3" id="verify-form" novalidate><div class="field mb-0"><label for="v-in">' + esc(t("verifyInput")) + '</label>' +
      '<div class="copy-field"><input class="input" id="v-in" dir="ltr" placeholder="https://…/#/verify/…" autocomplete="off">' +
      '<button class="btn btn--primary" type="submit" style="min-height:44px">' + esc(t("verifyBtn")) + "</button></div></div></form>";
    var html = head + '<section class="section"><div class="wrap--read">' +
      (token ? '<div class="card verify-card" id="verify-out" aria-live="polite"><p class="muted">' + esc(t("vChecking")) + "</p></div>" : "") + form + "</div></section>";
    return {
      html: html, title: t("verifyTitle"), mount: function () {
        document.getElementById("verify-form").addEventListener("submit", function (e) {
          e.preventDefault();
          var v = document.getElementById("v-in").value.trim(); if (!v) return;
          var tok = v.indexOf("#/verify/") >= 0 ? v.split("#/verify/")[1] : v;
          go("#/verify/" + tok.trim());
        });
        if (token) runVerify(token);
      }
    };
  }
  function statusBlock(kind, ic, title, text) {
    return '<div class="verify-status verify-status--' + kind + '"><span class="verify-status__icon">' + icon(ic) + "</span><div><h2 style=\"margin:0;font-size:1.35rem\">" + esc(title) + "</h2></div></div><p>" + esc(text) + "</p>";
  }
  function runVerify(token) {
    var out = document.getElementById("verify-out"), p;
    try { p = decodePayload(token); } catch (e) { out.innerHTML = statusBlock("bad", "x", t("vInvalid"), t("vInvalidText")); return; }
    certId(canonicalOf(p)).then(function (id) {
      return sha256(utf8(id)).then(function (h) {
        return fetch("registry.json?v=" + Date.now(), { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
          .then(function (reg) { return { id: id, entry: (reg.certificates || {})[hex(h)] || null, reachable: true }; },
                function () { return { id: id, entry: null, reachable: false }; });
      });
    }).then(function (res) {
      var e = res.entry, block;
      if (e && e.status === "revoked") block = statusBlock("bad", "x", t("vRevoked"), t("vRevokedText"));
      else if (e) block = statusBlock("ok", "shieldCheck", t("vRegistered"), t("vRegisteredText"));
      else block = statusBlock("warn", "info", t("vSelf"), t("vSelfText"));
      var rows = [[t("holder"), p[1]]];
      if (p[2]) rows.push([t("department"), p[2]]);
      rows.push([t("program"), DATA["title_" + lang()]], [t("score"), p[3] + "%"], [t("issued"), fmtDate(p[4])], [t("certId"), res.id]);
      if (e && e.status === "revoked" && e.reason) rows.push([t("reason"), e.reason]);
      out.innerHTML = block + '<dl class="dl">' + rows.map(function (r) {
        return "<dt>" + esc(r[0]) + "</dt><dd" + (r[0] === t("certId") ? ' class="cert-id"' : "") + ">" + esc(r[1]) + "</dd>"; }).join("") + "</dl>" +
        (res.reachable ? "" : '<div class="notice notice--warn mt-3">' + icon("alert") + "<p>" + esc(t("vRegistryDown")) + "</p></div>");
    }).catch(function () { out.innerHTML = statusBlock("bad", "x", t("vInvalid"), t("vInvalidText")); });
  }

  /* ------------------------------------------------------------------ 404 */
  function viewNotFound() {
    return { html: '<section class="section"><div class="wrap--read card card--pad empty"><h1>' + esc(t("notFound")) + '</h1><a class="btn btn--primary" href="#/">' + esc(t("home")) + "</a></div></section>", title: t("notFound") };
  }

  /* ------------------------------------------------------------------ boot */
  applyLang();
  render();
})();
