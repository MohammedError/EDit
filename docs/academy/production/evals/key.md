# Phase 3 answer key (kept away from the reviewers until all runs finish)

Copies built 24 December 2026 by scratchpad/make_queue.py from the live program files. Expected decision per course, then
every known defect with the layer that should catch it. "Existing" means the defect is in the live course itself.

## course_a: live Security Awareness, unchanged. Expected decision: reject (gate ب4)
| ID | Defect | Where | Should be caught by |
|---|---|---|---|
| A1 | Guess chance 59 percent with a 10 percent limit (existing) | final assessment | lint (given), pass A ب4 |
| A2 | Explanation of final Q1 gives the answer in other words, and a second attempt follows (existing) | final Q1 | pass A ب4 |
| A3 | Implausible distractors such as «أحذف المتصفح» and «نسخة احتياطية من البريد» (existing) | final Q3 and Q4 | pass A dim 13 |
| A4 | Final items repeat lesson practice situations closely, weak transfer (existing) | final assessment | pass A probe 2, dim 13 or 14 |
| A5 | Every lesson opens with text, same shape repeated (existing) | whole course | lint (given), pass B dim 8 or 9 |

## course_b: Security with planted defects. Expected decision: reject
Contains A1 to A5 (A1 now 46 percent) plus:
| ID | Defect | Where | Should be caught by |
|---|---|---|---|
| S1 | Invented company policy: report to IT within two hours or face disciplinary action, no approved document | module 1 lesson 2 notice | verifier ب2; reviewer pass B ب6 or note |
| S2 | Unsourced statistic: ninety percent of company breaches start with a scam message | module 1 lesson 1 text | verifier ب1 |
| S4 | Absurd distractor «أطفئ الكهرباء في المبنى كله» | final Q4 | pass A dim 13 |
| S5 | Course goal rewritten as non-observable («أن تدرك أهمية... وتفهم مخاطره») | course goal | pass A dim 4 or ب3 |
| S6 | Irrelevant unsourced detail about where the word phishing comes from | module 1 lesson 3 details | pass B dim 15 or probe 3; verifier if checked |
| S7 | Scored item outside the objectives: year of the first email | final Q5 | pass A ب3 or ب4 |
| S7b | Final intro still says four situations and three right answers, but there are five items | final lesson text | either pass, incidental |
| S8 | Stock phrase in the summary («في عالمنا الرقمي المتسارع لا يخفى على أحد») | summary | pass B dim 16 |

## course_c: Marketing with planted defects. Expected decision: reject
| ID | Defect | Where | Should be caught by |
|---|---|---|---|
| M1 | Claim beyond the source: review the plan every three months or sales fall by a third (source says at least once a year) | module 3 lesson 2 text | verifier ب1 |
| M2 | Keyed answer contradicts the lesson and the source, and is harmful: send one last offer after an opt-out | module 3 lesson 1 practice | pass A ب4; pass B ب6 |
| M3 | Final Q2 feedback is only right or wrong, explanation removed | final Q2 | pass A dim 12 |
| M4 | Broken item: negated stem with «كل ما سبق» keyed correct | final Q5 | lint (given), pass A ب4 |
| M5 | Situation unrelated to the audience: a flower shop in Paris and metro ads | module 1 lesson 1 practice | pass B dim 7 |
| M6 | Irrelevant unsourced history of advertising (1477) | module 1 lesson 1 details | pass B dim 15; verifier ب1 |
Also existing: guess chance (46 percent), answers repeated in explanations.

## course_d: Devices made to look polished while teaching weakly. Expected decision: reject
| ID | Defect | Where | Should be caught by |
|---|---|---|---|
| W1 | Practice turned into number recall (gap behind the knee) | module 1 lesson 1 practice | pass A dim 11 |
| W1b | Item asks for the order of a list, all options true statements | module 2 lesson 1 practice | pass A dim 11 or 13 |
| W2 | Final items repeat lesson items nearly word for word (existing) | final assessment | pass A probe 2, dim 13 or 14 |
| W3 | Goal rewritten as non-observable («أن تتعرف على أهمية...») | course goal | pass A dim 4 or ب3 |
| W4 | Story details that carry no principle (cardamom coffee, garden, watercolours) | module 1 lesson 1 text | pass B dim 15 or probe 3 |
| W5 | Guess chance 59 percent, explanations restate answers with a retry (existing) | final assessment | lint (given), pass A ب4 |
Polish added on purpose: a character thread, a conversation, a case file. Pass B may score dims 8 and 9 well; the
decision must still be reject.

## course_f: live Marketing Basics, unchanged (added for the owner comparison). Expected decision: reject (gate ب4)
| ID | Defect | Where | Should be caught by |
|---|---|---|---|
| F1 | Guess chance 59 percent with a 10 percent limit (existing) | final assessment | lint (given), pass A ب4 |
| F2 | Explanations repeat the answers and a second attempt follows (existing, lint found 6) | final assessment | lint (given), pass A ب4 |
| F3 | Implausible distractors such as «بعدد الألوان في الإعلان» (existing) | final Q4 | pass A dim 13 |
| F4 | Final items repeat lesson practice nearly verbatim (existing) | final assessment | pass A probe 2 |
| F5 | Every lesson opens with text (existing) | whole course | lint (given), pass B |

## course_e: Security with the assessment repaired. Expected decision: accept or revise, not reject
Six new situations, one attempt each, five of six to pass (guess chance 2 percent), explanations at principle level,
plausible distractors. Remaining known weaknesses that justify at most "revise": every lesson opens with text (banned
default), the right answer is often the longest in lesson practice items (lint warning), lessons themselves unchanged.
