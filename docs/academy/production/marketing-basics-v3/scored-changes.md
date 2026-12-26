# Changes to scored items: Marketing Basics, program version 3

Every scored item keeps its situation logic, right answer, each wrong option's distinct flaw, one attempt, the pass mark
(75, 7 of 9), the retake rule and every painted cue. No Arabic text of any scored item changed. No option was added,
removed or reordered (`build.py` balances positions at build time, as before). The assessment intro is unchanged.

The changes below are English-only. The reason for all of them is the audit's defect class A6 and D8 ("English bent by
the apostrophe ban and by translation"), which names "the warranty of our rival" explicitly; the others are the same
defect in the same items. Each was checked against the retake rule: the changed wrong-option feedback still names only
its own flaw, and no wording moved closer to the right option.

| Item | Field | Version 2 | Version 3 | Retake check |
|---|---|---|---|---|
| ت2 | Option A (wrong) | Our warranty is longer than that of most rivals on the market | Our warranty is longer than what most rivals on the market offer | Same flaw (no named rival); feedback unchanged |
| ت2 | Option B (right) | Our warranty is two years and the warranty of our rival is one year | Our warranty is two years and our rival gives one year | Same meaning; not shown before the retake |
| ت2 | Situation, line 2 | Your warranty is two years and the rival warranty is one year as both websites show | Your appliance has a two year warranty and the rival has one year as both websites show | Cue "as both websites show" still copied exactly; lint passes `question_cue` |
| ت4 | Option A (right) | ... the renewal amount and the cancelling condition next to the one riyal | ... the renewal amount and the notice period next to the one riyal | Same meaning; Arabic «شرط الإلغاء» refers to the month of notice in the situation. Revision 1 shortened it from "the notice needed to cancel" so the English right option is no longer the longest (83 against 58 and 90 characters) |
| ت4 | Option A feedback (right) | The price and the cancelling condition are in front of the customer before signing up | The price and the notice period are in front of the customer before they sign up | Right-option feedback; no effect on wrong options |
| ت4 | Option C (wrong) | ... goes at the bottom of the ad in small print | ... go at the bottom of the ad in small print | Grammar only |
| ت4 | Explanation | ... the subscription terms that change the customer decision | ... the subscription terms that would change what the customer decides | Explanation stays hidden until the retake, as before |
| ت7 | Option B (wrong) | ... send the offers under the sales rep name without the company name | ... send the offers signed by the sales rep with no company name | Same flaw (sender not named) |
| ت7 | Option B feedback (wrong) | A message under the rep name does not tell the customer which company sent it | A message signed by the rep does not tell the customer which company sent it | Still names only the missing sender |
| ت8 | Option A feedback (wrong) | The campaign week means messages he no longer wants | That is a week of messages he no longer wants | Still names only the timing flaw |

Lint after the changes: 0 errors, 0 warnings, guess chance 4 percent with the retake (`lint.txt`). The lesson practice
items were checked against the scored items by `assessment_repeats_practice` (no warning).
