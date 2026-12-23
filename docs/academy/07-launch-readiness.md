# Launch readiness: library, communication centre, email

Status on 2026-12-22. Everything below is on the review link and nothing reaches an employee until the owner approves.

## What is in place

| Area | State |
|---|---|
| Course library | Employees discover courses on their home page and enrol themselves. A course shows only once it has a published version **and** the Administrator has opened it in the library (Training page, Library section). Closing it keeps everyone who already enrolled. One enrolment per person per course (database constraint). Enrolling is not completing: completion and the certificate come only from finishing the lessons and required activities. |
| Certificates | "Certificate of completion" / «شهادة إكمال», for completing a course, never for opening or enrolling. Unique reference and public check page. |
| Communication centre | Administrator only (anyone else gets 403, including the old campaign role). Recipients pasted, typed or uploaded as CSV. Invalid and repeated addresses are reported and dropped, and any address can be removed. Desktop and phone preview, a test copy to the Administrator, drafts, a history with per-address status, pause, resume, retry. |
| Privacy | One message per address, always a single To and never Cc or Bcc. Names are used only when the list gave one. No password, code or message body is written to logs. |
| Gmail limits | The free account's limit is 500 emails a day (Google support article 22839). Broadcasts get their own share, `BROADCAST_DAILY_LIMIT` (300 a day by default), separate from account mail (activation, sign-in, reset), which is never held behind a broadcast. Messages go out about 8 seconds apart (`BROADCAST_PACE_SECONDS`). When the share is used up the rest wait and carry on by themselves once the 24 hours roll over. There are no alternate senders, no splitting tricks and no Bcc. |
| Reliability | Each address has one row with its own key (`broadcast:<id>:<address>`), so handing over again, a retry, or a Docker restart never sends twice. A row left in "sending" after a crash is never resent automatically. One failed address does not stop the others. "Accepted by Gmail" is what the system can know; delivery and bounces are not visible to it and are not claimed. |
| Welcome message | A draft in the communication centre, written separately in Arabic and English, with no recipients. |

## Results of real tests (2026-12-22)

On the live academy with the real Gmail account, only to the owner's own addresses:

- The welcome message's test copy reached the Administrator's inbox (not spam) within seconds, with the Academy as the sender name. The draft stayed unsent with no recipients.
- A broadcast to a list of 5 lines: 3 valid, 1 invalid and 1 repeated address were found correctly. An address outside the trial list blocked sending until launch approval. A wrong confirmation number was refused.
- After confirming, exactly one email per address was queued. Handing over again, retrying again, and doing both after completion sent nothing extra.
- Both trial addresses received the message in the inbox, each with exactly one recipient and no copies. The broadcast shows as sent with 2 accepted.
- Automated tests: the whole backend suite passes, including new tests for library visibility and permissions, enrolling once, address parsing, one recipient per message, duplicate prevention, pause, the daily share and the trial list. The browser suites for the studio, learner and refinement pass.

What was found and fixed along the way: test copies and the mail server check code were blocked by the trial-list gate even though they only go to the signed-in Administrator. They now pass the gate only for that address, and the mail server was verified through its own code flow.

Not tested yet: an employee taking a course from the live library through to the certificate (the courses are not published yet, see below), Outlook rendering of the new templates, a full screen-reader pass.

## Needs the owner's approval before launch

1. **Publishing the three courses and opening them in the library.** Publishing creates a version and the Administrator opens each one. This was not done without your approval of the content.
2. **The welcome message content and design.** Read it in the communication centre (Broadcasts), and send yourself a test copy.
3. **The recipient list.** Only you add it. Nothing reaches it until you confirm the exact count.
4. **Lifting the trial list.** Real employees are refused before Gmail is contacted until `EMAIL_ALLOW_ALL_RECIPIENTS=true` is set in `.env.academy` (and `EMAIL_PILOT_RECIPIENTS` emptied), followed by `docker compose ... up -d --no-deps web worker`.
5. **A stable address.** The link is still a quick tunnel and changes when Docker restarts. A stable free address needs a free domain (eu.org, approval takes days) and a named Cloudflare tunnel, see [architecture.md](../architecture.md). Until then, run `academy.ps1 address` after every restart and send the new link.

## After a restart or power loss

- Docker Desktop starts at sign-in (scheduled task), and every service has a restart policy. Windows must sign in by itself for this to happen without anyone at the keyboard.
- The quick tunnel gets a **new** link. The sign-in task runs `academy.ps1 address`, which updates email links and `build\preview-access.txt`.
- Waiting broadcast emails resume from the queue. Rows that were mid-send are not resent: check the broadcast's status page and retry if needed.
