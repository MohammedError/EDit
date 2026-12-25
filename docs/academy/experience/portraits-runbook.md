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

1. **A folder of photographs** exported by whoever is allowed to export them, for example the employee photos kept in
   Snipe-IT. The academy has no connection to Snipe-IT or any company system (`CLAUDE.md`): the export is the owner's
   to obtain, and a photograph kept for IT administration is not consent to show it in the academy.
2. **A consent manifest** in UTF-8 CSV, one row per photograph, with exactly these columns
   (`portraits-manifest-template.csv` has the header row):

   | Column | What goes in it |
   |---|---|
   | `email` | The address of the employee's academy record, exactly. A row that matches no record is skipped, never guessed. |
   | `file` | The photograph's file name inside the folder |
   | `visibility` | `hidden` (kept, never shown), `academy` (signed-in employees) or `public` (also the welcome page) |
   | `consent_note` | How and when the employee agreed, in the owner's words, for example the date of a signed form |

   Visibility comes only from what each employee agreed to. Nobody's photograph is public by default.

## From an authorised Snipe-IT export (or any other source)

1. The owner exports the photographs from Snipe-IT as an authorised user, into a folder on this PC. Either each file is
   named by the employee's address (`name@example.com.jpg`), or a list beside it pairs each address with its file: a CSV
   with an address column (`email`) and a file column (`file`, `avatar`, `image`, `photo` or `picture`), or JSON records
   with the same fields, as a list or under `rows`, which is the shape of Snipe-IT's user list. A path or a link counts
   by its last part, as in Snipe-IT's avatar links.
2. **Preview, nothing stored:** `prepare_portraits <folder> --preview <preview folder>` (below) gives the before and after
   of every photograph and the verdict.
3. **The first draft of the manifest:**
   `prepare_portraits <folder> --draft-manifest <manifest.csv> [--mapping <export.csv>]`. One row per photograph whose
   address matches an employee record exactly, every row `hidden` with an empty consent note. It lists the photographs
   that match nobody, the files missing from the folder, and every current employee without a photograph. Nothing is
   guessed or stored.
4. **Consent:** the owner sets `academy` or `public` and writes the consent note only for employees who agreed. Every
   other row stays `hidden`.
5. The sequence below: the dry run, the import, approval and the check.

## The sequence

On the live stack the command runs in a one-off container with the folder mounted read-only, so the photographs are
only read. Put the manifest in the same folder as `manifest.csv`, then from `C:\Projects\EDit` in PowerShell:

```powershell
docker compose --env-file .env.academy -f deploy\academy\compose.yml run --rm --no-deps -v "D:\portraits:/import:ro" migrate python manage.py prepare_portraits /import --manifest /import/manifest.csv --dry-run
```

`D:\portraits` stands for wherever the export is. Without `--dry-run` the same line imports. The report lines are printed;
`--report` needs a writable path, so on the live stack read the printed lines instead. This exact line was run against
the live stack on 25 December 2026 with one synthetic gradient and an address that matches nobody: it was read, skipped
for "no matching employee record", and nothing was stored.

0. **A preview of the whole export, before any manifest or database:**
   `python manage.py prepare_portraits <folder> --preview <preview folder>` (locally with the development settings, or
   in the one-off container with a second, writable mount such as `-v "D:\preview:/preview"`). It looks at every
   picture in the folder and stores nothing. For each it writes a before and after picture (the original upright and
   whole beside the prepared portrait), and `index.html` and `report.md` with the measurements, the steps, the
   original's checksum and one verdict:
   - **ready as it is:** nothing needed beyond the shared frame;
   - **improved:** named steps changed it (upright, white balance, exposure, contrast, sharpening);
   - **needs a better original:** too small, heavily compressed, grainy at the size shown, or blurred beyond a light
     sharpening. Ask for a better copy from the same source.
   The preview folder holds real faces: keep it on this PC and delete it after the review.
1. **A dry run with a report:** `python manage.py prepare_portraits <folder> --manifest <file.csv> --dry-run --report report.md`.
   Nothing is stored. The report lists each photograph's measured quality (size, sharpness, exposure, contrast, colour,
   grain, orientation, compression) and the bounded steps that would be applied, and every row that was skipped and why.
   `--preview <folder>` adds the before and after pictures for the manifest's rows.
2. **Read the report.** A photograph that needs a better original is better left out than shown badly, and approval
   refuses it (below).
3. **The import:** the same command without `--dry-run`. Originals are stored exactly as received, with their checksum.
   Only global, bounded steps are applied to the derivatives (white balance within 8 percent per channel, a bounded
   gamma, half a levels stretch, light sharpening never on heavy compression, the same 4 by 5 crop for everyone, at most
   one and a half times enlargement). No face is generated, restored, smoothed or reshaped.
4. **Approve in the admin** (People, Portraits): look at each derivative beside its original and approve it. Nothing is
   shown before approval, and a replaced photograph needs approving again. Approval refuses, and says why, a portrait
   whose consent is `hidden` or that has no consent note. Changing the consent level or the consent note of an approved
   portrait withdraws its approval until it is approved again, so nobody can widen who sees a face by editing one field.
   Approval also refuses a photograph whose verdict is "needs a better original"; the admin's list shows each verdict.
   Every approval, withdrawal and consent change is kept in the audit log with who did it.
5. **Check the two places** above, signed out and signed in.

## Withdrawal and changes

- An employee who withdraws consent: set the portrait to `hidden` or use "withdraw" in the admin. It disappears from both
  places at once. The original stays stored until the owner decides to delete it.
- A former or disabled employee's portrait is never shown, whatever its visibility.
- Browsers keep a portrait for five minutes at most (`Cache-Control: max-age=300`), so a withdrawn or replaced
  portrait is gone everywhere within minutes, not an hour.
- To undo an import: withdraw or delete the portrait in the admin. The original the owner provided is untouched in the
  owner's folder, and running the import again is safe: an unchanged photograph is recognised by its checksum.
- Moving a focus point in the admin makes that portrait's derivatives again at once. `prepare_portraits --regenerate`
  makes every derivative again from its original, after a change to the preparation steps.
- The import marks a row shown at `academy` or `public` without a consent note: it is stored, but cannot be approved
  until a note is added.

## What is tested

`tests/test_portraits.py`: measured findings, bounded steps and the same frame for everyone, the original kept exactly,
approval before anything is shown, visibility respected, the manifest never guessing, the welcome showing only approved
public portraits without names, the people band appearing only from five and never with names or the viewer's own face,
academy portraits refused to visitors, approval refused without consent or a consent note, a widened consent needing
approval again, the audit records, the import flagging a missing note, grain and orientation, the verdict, approval
refused for a photograph that needs a better original, the preview touching no database, the five minute cache, and
the draft manifest matching exact addresses only, from file names or a Snipe-IT style mapping, with every row hidden. `e2e/test_learner.py` draws the band and the
welcome in a real browser with synthetic gradient pictures (never faces), checks that every picture loads with no
name or text beside it, and runs the accessibility scan on both.
