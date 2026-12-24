# Account emails carry a code, not a link (24 December 2026)

## What happened

On the morning of 24 December 2026 people received the account confirmation email, but its button led nowhere. The
web server log showed that no confirmation link reached the Academy at all.

Brevo Free rewrites every link in a message to its own click tracker (`*.sendibt2.com`), and this cannot be switched off
on that plan (see 22-email-deliverability-assessment.md). That tracker stopped answering on port 443 and port 80, both
from the Academy's network and from outside Saudi Arabia, while Brevo's status page showed an open incident
("Multiple Service Impacted", Transactional). Mail delivery itself kept working, so the emails arrived with dead links.

## The change

Every email that a person must act on to get in now carries a six-digit code and no link at all:

| Email | Where the code is typed |
| --- | --- |
| Account confirmation (and a new code on request) | `/sign-up/sent/`, shown right after signing up; later from the sign in page ("Activate your account"), with the address |
| Password reset | `/password/sent/`, shown right after asking, together with the new password |
| Administrator recovery | `/administrator/recover/sent/`, together with the new password |

With no link in the message, Brevo has nothing to rewrite, so a tracker outage can no longer stop anyone from
confirming an account or choosing a new password. Mail scanners that open links can no longer touch these steps either.

Signing in with the right address and password of an account that still waits for its code now leads to the code page
instead of the generic refusal, because people otherwise think their password is wrong.

## Security

- 6 digits from `secrets`, stored only as HMAC-SHA-256 under the secret key, salted with a random value per row
  (`apps/accounts/codes.py`).
- 30 minutes and single use. A newer code does not cancel the older ones: the three newest stay good together,
  because emails can arrive late or out of order. Using one uses them all.
- 5 wrong tries in all cancel every code still good. Wrong tries are also counted per network address (20 in 10
  minutes), as before.
- The same form sent twice within a minute (a double tap) sends one code, and the page itself ignores a second tap
  while it is sending.
- A wrong address, a wrong code, an old code and a used code all give the same answer, so the page reveals nothing
  about the address.
- A right reset code with a password that misses the rules is not used up.
- Digits are accepted in Arabic Indic form too, with or without spaces.

## Still links

- Links the Administrator hands over directly from the admin site (confirmation and reset) never go through email
  and still work.
- The Administrator invitation is still a link. It is rare and also written locally by the command.
- Messages that only lead to the site (welcome, password changed, certificate, a course made available) keep their
  button. If Brevo's tracker is down, that button fails, but nobody is blocked: the person opens the Academy as usual.

## Release

- Deployed on 24 December 2026 (commits 256556e and a1c03ab, migration accounts.0006). Backup taken first:
  `backups/academy/academy-manual-20261223-214856.dump`.
- Rollback: first undo the migration with the new image
  (`docker compose --env-file .env.academy -f deploy/academy/compose.yml run --rm --no-deps migrate python manage.py migrate accounts 0005`),
  then `docker tag academy-app:before-codes-20261224 academy-app:current` and `up -d --no-deps web worker`. The old code
  cannot write to the new columns, so the image alone is not enough.
- The image build now leaves the local `campaign` folder out (.dockerignore): at 1.1 GB it broke the build context.

## Second fix, the same morning

The first live sign up with a code failed. The form had gone to the server twice, a second apart (a double tap), so two
codes were emailed and the second cancelled the first. The owner typed the code of the first email, which the server
confirmed was the cancelled one, and five tries then cancelled the second code too. Three changes closed it: one code
per minute from the sign up form, a page that sends a form once, and earlier codes that stay good (above).
