# The words beside the logo

Owner request of 23 December 2026. The text beside the symbol repeated the name in both languages: «أكاديمية فنون حواء» over "EVES ARTS Academy", or the reverse. The symbol, its colours and the name stay. Only the second line changes, to a short phrase that says how EVE'S ARTS sees learning.

## What the phrase is built on (only what is documented)

- **The name.** «فنون حواء», Eve's Arts. "Arts" is the word the brand chose for itself.
- **The Academy's own visual idea.** Every course picture is drawn only from the shapes of the symbol, and fills as the employee learns (`docs/design-rationale/source.md`). Learning is shown as a work that is made, step by step.
- **The owner's words in the welcome email.** «نتعلم معا ونتطور معا وننمو معا»: learning, development and growth, not a classroom.

The repository does not describe the company's line of business, so no phrase claims a sector, a market or a promise.

## Options

| | Arabic | English | Tie to EVE'S ARTS | Distinct and easy to remember | Fit for a corporate brand | Learning without sounding like a training slogan |
|---|---|---|---|---|---|---|
| 1 | **فن الإتقان** | **The art of getting better** | Strong: «فن» comes straight from «فنون», and "art" from "Arts" | Two words in Arabic, five in English, and both say one idea | Calm and adult: it reads as a stance, not an advertisement | Strong: «الإتقان» (doing a thing well and completely) is a value in its own right in Arabic; the English stresses continuous improvement, which matches the welcome email |
| 2 | كل مهارة فن | Every skill is a craft | Strong | Good | Good | Good, but it says what a skill is rather than what the Academy believes |
| 3 | نتقن ما نصنع | Made with mastery | Medium | Good | Good | Weak on learning: it reads as a statement about products |
| 4 | لوحة تكتمل بالتعلم | Learning, painted in | Strong with the course pictures | Weak: it needs the pictures to be understood | Medium | Good |
| 5 | حيث تنمو المواهب | Where talent grows | Weak: it could belong to any company | Weak: common wording | Good | Weak: it is the training slogan the brief asked to avoid |

The two languages are written for their own readers, not translated word for word:
- «فن الإتقان» means the art of mastery;
- "The art of getting better" carries the same idea in natural English, and keeps the word "art".

## Recommendation and what was applied

Option 1: «فن الإتقان» / "The art of getting better".

- **The phrase now takes the second line beside the symbol**, in the language of the page, in every place it appeared:
  - the account pages, the employee header and the error pages (`templates/includes/lockup.html`);
  - the console header (`templates/courses/console/bar.html`);
  - the static server error page (`templates/500.html`);
  - the header of every email (`templates/emails/academy/message.html`).
- **The first line keeps the Academy's name.**
- **On a phone** the employee header and the console show the symbol alone, as before, so the phrase appears there on wide screens only. It always appears on the account pages and in emails.
- **The certificate is unchanged.** It carries the symbol with EVE'S ARTS only, as a formal document (owner decision recorded in `docs/design-rationale/source.md`).

To choose another option, change `tagline` in `apps/courses/strings_console.py` and `apps/courses/mail.py`, in both languages.
