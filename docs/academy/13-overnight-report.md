# Overnight report, 2026-12-22

The owner was away. This lists what was done and tested, what was found but not fixed, and what waits for the owner. Nothing was sent to employees, nothing was pushed, no DNS or company device was changed.

## Live preview

`https://trials-they-sydney-optimization.trycloudflare.com` (quick tunnel, same address all day). Deployed three times after database backups, recreating only the web and worker services. The welcome draft on the preview was refreshed to the new wording. Its status is still draft with 0 recipients.

## Done and tested

| Area | Change | How it was tested |
|---|---|---|
| Courses | The three courses are published (version 1 each) and open in the library | Live check with test employee employee1: the library shows 3 of 3, the course page has the enrol button, two presses give one enrolment, the first lesson opens |
| Library | "Continue" on a library card goes straight to the next lesson, not the course page | Read in the live page links |
| Library | Cards no longer repeat the full outcomes list. It stays on the course page, so a card is about one phone screen instead of 1.5. | Screenshots at 375 px on the live preview |
| Home | A course you started yourself says "In progress", not "Available to you" | Template rule plus the browser suite |
| Course page | The certificate line now says the real rule: completion **and** the pass mark | Matches `learning.py` (the certificate is issued when the course is passed) |
| Accessibility | The completion-rule text on dark course covers failed contrast (1.54 to 1). It now uses the cover's own text colour. | axe in the browser suite: failure first, then pass |
| Sign-up | The name and email hints are tied to their fields for screen readers. A clearer lead line that no longer repeats the email hint. | Browser suite with axe scans |
| Sign-in on phones | The artwork band is shorter, so the form starts in the first screen | Live screenshot before. CSS only. |
| Page titles | "Sign in At EVES ARTS Academy" became "Sign in at EVES ARTS Academy" | String and catalogue |
| Emails | All 14 email kinds in both languages plus the broadcast were rendered and checked for banned punctuation in the subject, HTML text and plain text: **0 problems** | Script render, a scratch file outside the repository |
| Emails | The account-ready email now points to the course library instead of "training asked of you and deadlines" | Rendered |
| Emails | "Ask your training manager" became "reply and the Academy team will help". The academy has no training managers. | Rendered |
| Welcome message | Rewritten for the employee: what it is, what they can do, how to start, an accurate certificate condition. The footer no longer mentions "a list prepared by the administration". | Rendered. Live draft updated, not sent. |
| Sources | 30 course sources checked. 6 journal DOIs match Crossref (title, year, journal). FTC, Dell, CISA and HP open in a real browser (they block scripts). One citation now carries its full official title in the program source. | Crossref API and browser |
| Tests | Backend **543 passed**. Browser suites (studio, refinement, learner) **all passed** after the fixes. | Commands in the session |
| Research | Design research from Satr, OpenLearn, GOV.UK, the DGA and NELC, applied to the library, the course page and sign-up | [12-design-research.md](12-design-research.md) |
| Hosting | Full inventory and recommendation | docs/private/11-hosting-decision.md (on the company computer only) |

## Found, not fixed

| Severity | Finding | Why not now |
|---|---|---|
| Medium | The assignment emails (course assigned, reminder) still exist for the Administrator's assign feature, with "required of you" wording | Decision: keep assignments for exceptional cases, or retire them in favour of the library only |
| Low | JavaScript modules import each other by unhashed names, so those files are revalidated every minute (hashed files are cached for years) | Small gain for 30 users. With a Cloudflare named tunnel the edge would also cache static files. |
| Low | The ISO page (Cloudflare bot check, which is not bypassed) and UNESCO (the connection closed) could not be verified today | Retry later in a browser |
| Low | The live customer service course still shows the short title of one citation | Needs a new course version. Publishing keeps history, but it waits for content approval. |
| Design | A deeper editorial redesign of the email layout, a typography audit across site, email and certificate, the studio and admin screens, and the error pages were not reviewed visually tonight | Larger work for the next sessions. Nothing broken was seen in the parts covered by the browser suite. |
| Design | The broadcast editor has no explicit "who is this for and why" field | Proposal: add an audience and purpose note shown only to the Administrator |

## Waiting for the owner (one list)

1. **Hosting:** approve architecture 1 (evesarts.com on Cloudflare free plus a named tunnel) or 2 (EU.org). Sign in to GoDaddy so the zone, renewal and auto-renew can be read. **The domain expires on 2027-01-04.**
2. **Railway:** sign in so its plan and usage can be read.
3. **MServer:** run the read-only check script kept in docs/private (not in the repository) and send the output.
4. **Laptop:** automatic Windows sign-in or a startup task, so the academy returns after a power cut.
5. **Welcome message:** read the new draft in Broadcasts, send yourself a test copy, then approve or edit it.
6. **Launch:** lift the trial list (`EMAIL_ALLOW_ALL_RECIPIENTS`) and the real recipient list, only after 1 and 5.
7. **Assignment emails:** keep or retire (see above).
8. **Git:** nothing committed since `ff357e2`. 135 modified and 105 new files sit in the working tree. Commit and push wait for your word.

## Not checked

GoDaddy and Railway accounts (the sign-in tabs closed). MServer hardware. The VMware host and two unidentified devices on the office network (details in docs/private). Outlook rendering of the new templates. A screen-reader walk-through beyond the automated axe scans.
