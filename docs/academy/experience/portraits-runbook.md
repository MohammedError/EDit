# Employee portraits: what is ready and what to do when the photographs arrive

Decision D5 in `decisions.md` sets the rules. This page is the sequence to follow. Everything here is built and tested;
the only thing missing is the photographs themselves and each employee's consent, which only the owner can provide.

## Where portraits appear

| Place | Who sees it | Which portraits |
|---|---|---|
| The welcome gate at the home address (`templates/welcome.html`) | Anyone, before signing in | Approved, consent "public", current employees, at most ten, no names |
| "The people of EVES ARTS" on the learner's home (`templates/courses/learn/home.html`) | Signed-in employees | Approved, consent "academy" or "public", current employees, never the viewer's own, no names, nothing at all below five people (`portraits.PEOPLE_MIN`) |

Neither place says anything about anyone's learning, and there is no page per person: it is company, not a directory.
Checked on a local throwaway copy on 25 December 2026 with synthetic gradient pictures (never faces): the gate took the
three public ones in its top row, the home showed six in the same arched frame, and no name appeared on either page.

## What the owner provides

1. **A folder of photographs** exported by whoever is allowed to export them. The academy has no connection to
   Snipe-IT or any company system and must not have one (`CLAUDE.md`); the export is the owner's to obtain.
2. **A consent manifest** in UTF-8 CSV, one row per photograph, with exactly these columns
   (`portraits-manifest-template.csv` has the header row):

   | Column | What goes in it |
   |---|---|
   | `email` | The address of the employee's academy record, exactly. A row that matches no record is skipped, never guessed. |
   | `file` | The photograph's file name inside the folder |
   | `visibility` | `hidden` (kept, never shown), `academy` (signed-in employees) or `public` (also the welcome page) |
   | `consent_note` | How and when the employee agreed, in the owner's words, for example the date of a signed form |

   Visibility comes only from what each employee agreed to. Nobody's photograph is public by default.

## The sequence

On the live stack the command runs in a one-off container with the folder and the manifest mounted read-only, the same
way course programs are built.

1. **A dry run with a report:** `python manage.py prepare_portraits <folder> --manifest <file.csv> --dry-run --report report.md`.
   Nothing is stored. The report lists each photograph's measured quality (size, sharpness, exposure, compression) and
   the bounded steps that would be applied, and every row that was skipped and why.
2. **Read the report.** A photograph too small or too blurred to show well is better left out than shown badly; it can
   be replaced by a better copy from the same source.
3. **The import:** the same command without `--dry-run`. Originals are stored exactly as received, with their checksum.
   Only global, bounded steps are applied to the derivatives (white balance within 8 percent per channel, a bounded
   gamma, half a levels stretch, light sharpening never on heavy compression, the same 4 by 5 crop for everyone, at most
   one and a half times enlargement). No face is generated, restored, smoothed or reshaped.
4. **Approve in the admin** (People, Portraits): look at each derivative beside its original and approve it. Nothing is
   shown before approval, and a replaced photograph needs approving again.
5. **Check the two places** above, signed out and signed in.

## Withdrawal and changes

- An employee who withdraws consent: set the portrait to `hidden` or use "withdraw" in the admin. It disappears from both
  places at once. The original stays stored until the owner decides to delete it.
- A former or disabled employee's portrait is never shown, whatever its visibility.
- After moving a focus point, `prepare_portraits --regenerate` makes the derivatives again from the originals.

## What is tested

`tests/test_portraits.py`: measured findings, bounded steps and the same frame for everyone, the original kept exactly,
approval before anything is shown, visibility respected, the manifest never guessing, the welcome showing only approved
public portraits without names, the people band appearing only from five and never with names or the viewer's own face,
and academy portraits refused to visitors.
