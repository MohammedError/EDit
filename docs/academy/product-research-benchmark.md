# Product research benchmark

Date of research 23 December 2026

## How this research was done and its limits

Every point below comes from a page that was actually read on that date. Each point is marked with how it is known.

- **Read** means the official page was read as text
- **Seen** means the page was looked at in a browser by me
- **Inferred** means my own conclusion from comparing sources
- **Not verified** means the page could not be read

The plan was to open the products themselves in a browser and inspect their screens and interactions. That was not possible in this session. The built-in browser asks the owner to approve each new site, and the owner was working remotely, so no approval could be given. The research therefore relies on official design system documentation and public help centres read as text. No reference product screen was inspected visually, so nothing here claims how a product looks or moves.

Pages that could not be read are listed at the end, so the gaps are clear.

## 1 Forms and sign in

| Source | Page read | Finding | Why it matters here | Use in the Academy | Do not copy |
|---|---|---|---|---|---|
| GOV.UK Design System | design-system.service.gov.uk/components/password-input | **Read**: hide the password by default and reveal it only with a Show button; always allow paste; set `autocomplete` to `current-password` or `new-password`; no confirm-password field; on a failed sign in, do not say which of the two fields was wrong, and clear the password | Every employee passes through sign up and sign in | Keep the Show button, but make it a real labelled button beside the field rather than loose text inside it; keep one password field on sign up; keep the neutral failure message | The GOV.UK visual style |
| GOV.UK Design System | design-system.service.gov.uk/patterns/passwords | **Read**: minimum 8 characters, no maximum, explain the rules up front, reject common passwords, no forced periodic change | Sign up and the new password page | State the rule once beside the field, before the person types | |
| GOV.UK Design System | design-system.service.gov.uk/components/error-summary and error-message | **Read**: place the error beside the field and in a summary above the form; say what went wrong and how to fix it; reuse the field label's wording; avoid "invalid", "sorry" and "this field is required"; never clear the person's answers | Every form | Errors placed beside the field, specific and in the label's words, with the field kept filled | The red colour as a rule; we use our own error tone |
| NIST SP 800-63B rev 4 | pages.nist.gov/800-63-4/sp800-63b.html | **Read**: no composition rules; at least 64 characters must be allowed; check against a blocklist; no periodic change. **Not verified**: the guidance on paste and on showing the password came back only as a summary, so it is not relied on | Password policy | Confirms the current policy and needs no change in behaviour | |
| GitHub | github.com/login | **Read** as text: a heading, then one field for username or email, then password with the forgot password link beside it, then the sign in button, then a create account link below, plus a passkey option | Sign in layout | The forgot password link sits beside the password field, and creating an account comes after the form | The passkey option, which the Academy does not have |
| Linear | linear.app/login | **Not verified**: the page loaded only a script | | | |

## 2 Spacing, type and focus

| Source | Page read | Finding | Use in the Academy |
|---|---|---|---|
| Atlassian Design System | atlassian.design/foundations/spacing | **Read**: an 8 px base unit with tokens at 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64 and 80 px. Small spacing (0 to 8) for icon gaps and inside inputs, medium (12 to 24) inside buttons and cards, large (32 to 80) between page sections | One spacing scale on the same steps, instead of the many ad hoc values in the current files |
| Atlassian Design System | atlassian.design/foundations/typography | **Read**: headings run from 32/36 down to 12/16 px; the default body is 14/20 and large body is 16/24; one h1 per page and no skipped heading levels | A short type scale. The Academy is a reading product, so its body is 17 to 18 px |
| GitHub Primer | primer.style/foundations/typography and product/primitives/typography | **Read**: line height has no unit and sits on a 4 px grid; lines stay at about 80 characters or fewer; Display 2.5 rem / 1.375 at weight 500, Title large 2 rem / 1.5 at 600 | Limit how wide lessons and descriptions run, and keep heading weights moderate |
| W3C WCAG 2.2 SC 2.5.8 | w3.org/WAI/WCAG22/Understanding/target-size-minimum | **Read**: targets at least 24 by 24 CSS px; the enhanced level is 44 by 44 | Buttons and links in the header and the language switch at least 44 px tall on a phone |
| W3C WCAG 2.2 SC 2.4.13 | w3.org/WAI/WCAG22/Understanding/focus-appearance | **Read**: the focus indicator is at least as large as a 2 px perimeter and has 3 to 1 contrast against its unfocused state | One focus ring across the whole product: 2 px plus a 2 px offset |

## 3 Empty and error states

| Source | Page read | Finding | Use in the Academy |
|---|---|---|---|
| GitHub Primer | primer.style/product/ui-patterns/empty-states | **Read**: an empty state has a title, optional short text and one main action. A feature not used yet should sound welcoming and human. When something is temporarily empty, say why. An error state states the problem specifically and shows how to recover | Applied to the empty library, no certificates yet, no courses in the console, no search results, and the 403 and 404 pages |
| Shopify Polaris | polaris.shopify.com/design/empty-states | **Not verified**: the page now redirects to the API documentation | |

## 4 Motion

| Source | Page read | Finding | Use in the Academy |
|---|---|---|---|
| Material Design 3 tokens, material-web repository | raw.githubusercontent.com/material-components/material-web/main/tokens/versions/v0_192/_md-sys-motion.scss | **Read**: short durations 50 to 200 ms, medium 250 to 400, long 450 to 600. Standard easing is `cubic-bezier(0.2, 0, 0, 1)` and standard decelerate is `cubic-bezier(0, 0, 0, 1)` | Three durations only: 120 ms for feedback such as hover and press, 200 ms for state changes such as opening a section or ticking a choice, 320 ms for content entering the page. One standard curve |
| Microsoft Fluent 2 | fluent2.microsoft.design/motion | **Read**: give larger elements more time than smaller ones; for top level navigation use a quick fade rather than sliding; staggering suits most groups; keep motion limited to the element in focus; design for a "no motion" setting | Navigation between pages uses no slide. Lesson content fades in once. A list may stagger only on the first view of the home page |
| W3C WCAG 2.2 SC 2.3.3 | w3.org/WAI/WCAG22/Understanding/animation-from-interactions | **Read**: motion triggered by interaction can be turned off unless it is essential, using the `prefers-reduced-motion` media query (technique C39). Changes of colour or opacity are not counted as motion | With reduced motion, every movement stops and only colour and opacity changes remain |

## 5 Arabic and two languages

| Source | Page read | Finding | Use in the Academy |
|---|---|---|---|
| W3C Arabic Layout Requirements | w3.org/TR/alreq | **Read**: when the main script is Arabic, the layout and structure run right to left; numbers are always written left to right; Latin text inside Arabic is left to right, and neutral characters take the paragraph direction. Justification by inter-word spacing alone "can lead to unpleasant results". **Inferred** from the summary of the later sections, so treat it as unconfirmed: letter spacing is not applied to joined Arabic letters, and Arabic ascenders and descenders run taller than Latin ones | No letter spacing on Arabic text at all, including small uppercase-style labels. Mixed titles are wrapped in `bdi`. No justified alignment. Arabic body text gets a looser line height than English |
| Material Design bidirectionality | m2.material.io/design/usability/bidirectionality | **Not verified**: the page did not render as text | Mirroring of direction icons was checked in our own code instead |
| Apple HIG Right to left | developer.apple.com/design/human-interface-guidelines/right-to-left | **Not verified**: the page did not render as text | |

## 6 Learning platforms

| Source | Page read | Finding | Use in the Academy |
|---|---|---|---|
| Moodle docs | docs.moodle.org/en/Dashboard | **Read**: the learner's dashboard is "a customisable page for providing users with details of their progress and upcoming deadlines". By default it holds the course overview and a timeline | The employee home starts with what is due and what is in progress, then the library. That is already the order, but the in-progress course currently appears twice |
| Moodle docs | docs.moodle.org/en/Course_homepage | **Read**: a course index lists sections and marks where the learner is; Previous and Next move between activities; sections collapse | The lesson page keeps a course index that marks the current lesson, and Previous and Next buttons |
| LinkedIn Learning help | linkedin.com/help/learning/answer/a705786 and a700836 | **Read**: in the contents pane, each item is an empty circle when not started, a grey circle when started, and a check mark when complete. The certificate is downloaded from the course page or from the learning history | Each lesson in the contents shows not started, started or done, and the certificate is reachable from both the course and the home page |
| Docebo, TalentLMS, 360Learning, Udemy Business, Viva Learning | their help centres | **Not verified**: 403, 404 or blocked | |

## 7 Security and performance references added with the second directive

| Source | Page read | Finding | Use in the Academy |
|---|---|---|---|
| OWASP Authentication Cheat Sheet | cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html | **Read**: use generic messages at sign in and on recovery so they do not reveal whether an account exists; passwords under 8 characters are weak even with MFA, and under 15 without MFA; allow at least 64 characters; check against breached and common lists. The page also advises **no** composition rules (no required capitals, digits or symbols) | The neutral sign in and recovery messages already follow it. The owner asked for composition rules (a capital, a small letter, a symbol). They are implemented as the owner's decision, and this difference from OWASP and NIST is recorded in `redesign-implementation.md`. The minimum stays at 12 rather than going down to 8, so accounts are not weakened |
| Google web.dev | web.dev/articles/vitals | **Read**: good is LCP 2.5 s or less, INP 200 ms or less and CLS 0.1 or less, at the 75th percentile of page loads | The lab measurements in `quality-assurance.md` are compared against these thresholds |
| Saudi Digital Government Design System | design.dga.gov.sa | **Not verified**: the page is built by script and returned no readable text | Its typography and form rules could not be compared |

## 8 What not to take

**Inferred** from the sources above together with the owner's instructions:

- No dashboard of statistics for the administrator. Moodle's dashboard shows progress and deadlines for the learner, not counters.
- No gamification, badges or streaks. Nothing in the read sources requires them, and the Academy is professional training.
- No social features, such as comments or likes.
- No sliding page transitions. Fluent advises a fade for navigation.

## Pages that could not be read

- linear.app/login (script only)
- m3.material.io (did not render; the token values were taken from the material-web source instead)
- m2.material.io bidirectionality
- Apple HIG right to left
- polaris.shopify.com empty states (redirect)
- help.docebo.com (403)
- help.talentlms.com (403 and 404)
- 360learning.com/help (404)
- business-support.udemy.com (403)
- learn.microsoft.com Viva Learning pages (404)
- dashboard.stripe.com (needed the owner's approval in the browser)

The visual inspection of Linear, Stripe, Notion, Figma, Coursera and the others remains to be done. It needs the owner present to approve each site in the browser.
