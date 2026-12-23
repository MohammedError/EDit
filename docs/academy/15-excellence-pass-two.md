# Product excellence, pass two: email, type, authoring, administration, failure states

2026-12-22. Builds on [14](14-excellence-phase-report.md). Hosting, DNS and infrastructure untouched. Nothing committed or pushed. Real email went only to the Administrator's own Gmail inbox.

## What was done, with evidence

### Email, redesigned
| Change | Why | Evidence |
|---|---|---|
| A brand header on every email: a navy band across the top, the logo with the academy's name beside it, a rule under it | The message is recognisable before it is read. The name is in text, not only in the logo image, so it shows when images are blocked. | Screenshots in `build/email-shots/` (phone and desktop, light and dark) |
| A one-line **kicker** above the greeting: "Your Academy account", "Your courses", "Your certificate", "From the Academy" | The reader knows what the message is about in one glance. It also separates account, course and academy messages. | Rendered for all 14 kinds |
| The sender display name follows the email's language: «أكاديمية فنون حواء» or "EVES ARTS Academy", same address | Arabic readers see an Arabic sender in their inbox list. The address never changes. | Header read back over IMAP (see below) |
| Footer text raised from 12 to 13 px. The kicker and the academy name also appear in the plain-text version. | Legibility, and a text version that reads like the HTML | Audit: 0 punctuation problems in 14 kinds x 2 languages and in broadcasts |
| Welcome broadcast: the same header, a bilingual academy name, a kicker per language | Consistent identity in a bilingual message | Screenshot `broadcast-both-mobile-dark.png` |

Outlook: the layout keeps tables, inline styles, a VML button and `mso` conditionals. It was **not** opened in a real Outlook, so Outlook rendering remains **unverified**.

### Type sizes
- A script measured every visible text on 13 pages, at 390 px, in both languages.
- **Before:** 170 pieces of text at 13 px (admin buttons, badges, table headers, secondary lines, the phone language switch).
- **After:** the admin `--fs-xs` token is 14 px and the language switch is 14 px. The only text below 14 px is Django's local debug 404 page, which does not exist when DEBUG is off.
- Arabic letter-spacing was removed from the library card label: spacing apart joined letters breaks the words.

### Authoring studio, walked as a first-time author
The walk covered creating a course, writing an outline that becomes modules and lessons, writing a lesson and reviewing, on phone and desktop in Arabic and English. There were no script errors and no sideways scrolling. Found and fixed:
- **22 labels** had lost their brackets when punctuation was removed and read badly. Examples: "Caption below the image optional" became "Optional caption below the image". «نبذة عن الدورة اختياري» became «نبذة اختيارية عن الدورة».
- Step buttons read "Back Lessons" and «التالي الدروس». They now read "Back to Lessons", "On to Review", «عودة إلى» and «انتقل إلى».
- "Go to" became "Jump to". "Saved 18 36" became "Saved at 18 36" and «حفظ الساعة 18 و36».
- On the review page, a generic chevron fell onto its own line under every row. It is removed there: the "Change" word already says the row opens.

### Administrator journeys (broadcasts, walked in a real browser, test mode)
The journey went from the list through a draft, pasting addresses (a repeat and an invalid one), removing one, a test copy, a wrong confirmation number, the right number, and the status page.
- **Fixed (high):** the desktop and phone **previews never showed**. The security policy forbade framing even by our own page. The preview response now carries the email-preview policy: our own page may frame it, nothing else may, and it runs no scripts. A test covers it.
- **Fixed (high):** the subject, preview line, heading and button fields rendered at 13 px and 21 px tall. They had no `type`, so the admin form styles skipped them. They are now 16 px and 47 px.
- **Fixed:** the desktop preview frame was narrower than the phone frame. It is now 605 px against 375 px, and both fit a phone with no sideways scroll.
- Worked as intended: repeat and invalid counts, removal, test copy, refusal of a wrong count, per-address status, and the plain "accepted is not delivered" explanation.
- Wording: "Confirmed {date}" became "Confirmed for sending on {date}".

### Failure, slow and empty states
| Situation | What the person sees | Verified |
|---|---|---|
| An employee checks an answer with no connection | "Could not save. Check your connection and try again" in the activity | Real browser, Arabic and English |
| A slow answer | A second press is ignored (`aria-busy` guard). Now also a visible busy style. | Real browser |
| An author edits with no connection | "You are offline" with a Retry button. It saves by itself when the connection returns ("Saved at 18 50"). | Real browser, Arabic and English |
| An empty library | One message for employees, with no mention of administrators: "Each new course appears here as soon as it is open to employees". The duplicate line on the home page is removed. | Template |
| No courses in the studio, no broadcasts | Existing empty states checked | Template |

## Test results
| Check | Result |
|---|---|
| Backend `pytest tests` | **548 passed** (one new: the preview framing policy) |
| Browser suites (studio, refinement, learner, with axe) | **All passed**. One studio test used an old label and was updated to the new wording, not the other way round. |
| Email punctuation audit | 0 problems in 14 kinds x 2 languages and in broadcasts |
| Type audit | 0 texts below 14 px outside the local debug page |
| **Real delivery to Gmail** (preview environment, to the Administrator's own inbox) | 3 sent, **3 arrived in the Inbox** within 1 to 7 seconds. Sender names arrived as «أكاديمية فنون حواء» (Arabic) and "EVES ARTS Academy" (English). Each had exactly 1 recipient and no Cc or Bcc, `Auto-Submitted: auto-generated`, both a text and an HTML part, and the inline logo. |
| SPF, DKIM, DMARC results | Not shown: Gmail adds no authentication results to mail an account sends to itself, so this check cannot judge them here. It is not a failure. |
| Preview | Deployed after a verified backup. Web and worker healthy. The public link answers 200. |

## Remaining, with reasons
- Outlook and Apple Mail rendering: no access to those clients here.
- A screen reader walk by hand: not done. Automated axe scans pass.
- Studio deep editing (drag and drop of blocks, version restore) was covered by the existing browser suite, not walked by hand in this pass.
