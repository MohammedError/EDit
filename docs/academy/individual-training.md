# Training for one employee

Owner requirement of 23 December 2026: a separate entry point in the console for writing a training for one specific employee. The "Courses" section and the "Create Course" flow stay as they are.

## The flow

1. **Name the employee.** The console gets a third section, «تدريب لموظف» (Training for one employee), at `/studio/individual/`. It asks for two things: the employee's name and email.
   - The address is checked first (`apps/courses/individual.py`):
     - it must be a valid address;
     - it must not be the Administrator's address;
     - it must not belong to someone the company has switched off.
   - Nothing is created for the person at this step.
   - A draft opens, titled with their name for now. The Administrator can change the title in the first stage.
2. **Write the training with the same stages.** The editor is the one used for every course, with the same nine stages:
   - name and summary
   - aim and audience
   - modules and lessons
   - content and activities
   - assessment and pass mark
   - sources
   - preview
   - approval
   - availability

   There is no second editor and no second learning engine.
3. **Review and send.** For a training for one employee, the availability stage becomes a review:
   - the employee's name and address, and whether they already have an account;
   - required or optional, the due date and the note;
   - the email exactly as it will be sent, shown as a preview first.

   Sending takes one explicit press. A repeated press, or a retry after a network error, returns the first send and sends nothing more, because of the idempotency key. A second send with a new key is refused (`already_sent`).

## Employee with an account

- **Assignment.** The training is assigned to their own record. No second account and no second record is made.
- **Email.** It goes to the address of their account, with a direct link.
- **Signed in:** the link opens the training.
- **Not signed in:** the link leads through the sign in page and back to the training.

## Employee without an account yet

- **What is created.** No account is created. At the moment of sending, a company record for the address is created: an employee record without a sign in, the same kind an administrator adds.
- **What they do.** The email asks them to create their account with this address.
- **After confirming.** Registration already links an existing record to the new account once the address is confirmed (`apps/accounts/registration.py`). After the first sign in, the training is waiting at the top of their home page as a required course.
- **Not covered.** The return to the exact training page after registering was not built. Registration happens in a new session from the confirmation email, so the person lands on the home page, where the training is the first thing shown.

## Privacy and rules, all enforced on the server

- **Never in the library.** A training for one employee never opens to everyone and cannot be given to a group (`personal_private`).
- **Hidden from everyone else.** Any other employee gets "not found" on its pages and never sees it on their home page.
- **Ending it.** The Administrator can end the assignment from the availability stage. Ending it stops access and cancels an email that has not gone out yet.
- **One administrator.** Only the Administrator reaches the section. An employee is refused.

## Tests

`tests/test_individual_training.py` covers:
- starting from the section;
- the refusals at step one;
- access to the section;
- a single send with one account and one record;
- never opening to everyone;
- registering after the send and finding the training;
- another employee being refused;
- the review data.
