# Claims ledger: AI at Work, version 3

Every factual line of `docs/academy/programs/ai_at_work_v3.py` with its support. Source numbers are those of the
evidence pack `../ai-at-work-v2/sources.md` (S1 to S22, opened 24 December 2026). Two pack sources were reopened on
25 December 2026 for this version, and the new excerpts are quoted here: **S2** (HBS AI Institute,
https://aiinstitute.hbs.edu/?p=29980, page dated 9 April 2026) and **S5** (Goddard, Roudsari and Wyatt, JAMIA,
https://pmc.ncbi.nlm.nih.gov/articles/PMC3240751/, online 16 June 2011). No source outside the pack was added. No
company fact is stated: approved tools, data rules, disclosure and reporting stay gaps F1 to F3 and G4, written as
questions for management.

Labels: **S** supported by the quoted source; **H** a hypothetical case, illustrative and presented as such;
**E** an editorial conclusion or application drawn from the supported lines above it, not a new fact.

## Lesson 1

| # | Line (English side) | Label | Support |
|---|---|---|---|
| 1 | With the same tool consultants got faster and better at one kind of task and made more mistakes at another | S | S2: "worked roughly 25% faster", "about 32% higher in quality"; outside the frontier "accuracy fell to 70.6%" against 84.5% for the control group. Worded for consultants as a group, because S2 does not say whether the same people did both tasks |
| 2 | An experiment with 758 consultants where some worked with an AI tool and some without | S | S2: "randomized controlled trial involving 758 consultants"; "randomly assigned to one of three conditions: no AI access, GPT-4 access" and GPT-4 with "a brief prompt engineering overview" |
| 3 | A brand strategy task the tool did not handle well; without the tool about 85 percent got it right; with it about 71 percent | S | S2: "a difficult brand strategy case"; "The control group (no AI) answered correctly 84.5% of the time"; "accuracy fell to 70.6% for those with GPT access". Rounded to whole numbers as the writing rules require |
| 4 | Those without the tool got it right about 85 percent, so the knowledge was there | S | S2: 84.5%; "Over-reliance on AI output, not ignorance of the task, was the mechanism of failure" |
| 5 | The cause was relying too much on the output and not a lack of knowledge | S | S2, same sentence |
| 6 | Those given a short overview of writing requests got it right only about 60 percent; learning to write requests did not protect them | S | S2: "60% for those with access and the prompt-engineering overview"; "brief prompt engineering overview" |
| 7 | The task meant bringing together figures in spreadsheets and subtle clues in interview notes | S | S2: "required participants to reconcile spreadsheet data with subtle clues embedded in interview notes" |
| 8 | The tool read the surface figures correctly and missed a key insight buried in the interviews | S | S2: "The AI had correctly processed surface-level numerical data, but missed a critical insight buried in interview materials" |
| 9 | Those with the tool tended to trust its analysis and follow it to the wrong conclusion | S | S2: "Consultants who used AI tended to trust its analysis and follow it to the wrong conclusion" |
| 10 | It writes by predicting the next word so what it says comes out tidy and confident even when it is wrong; relying on it is easy | S | S1 2.2: "LLMs predict the next token or word"; S1 page 4 confabulation "confidently stated but erroneous or false content"; S1 2.2 "users believe false content – often due to the confident nature of the response"; S20 "might sound confident—even when it's wrong" |
| 11 | Three questions: can I check it, is the data allowed, is it a consequential decision that stays with a person such as hiring or bonuses or contracts | S | Check: S1 2.2 (domains that need expertise), S9 "Verify the information". Data: S9, S10, S11 (KM12, KM13). Decision: S9 "humans validate any high-risk decisions", S1 2.2 consequential decision making, S6. The three examples are the v2 wording, accepted by both v2 claim checks |
| 12 | Three worked tasks; the sixty page engineering report; the contract renewal view | H, E | Applications of line 11. "A ready assessment is easy to follow just as the consultants followed the tool" rests on line 9 and S1 2.7 automation bias |
| 13 | The consultants knew their work and went wrong by following the tool without checking | S, E | Lines 4 and 9; "without checking" paraphrases "trust its analysis and follow it" |

## Lesson 2

| # | Line | Label | Support |
|---|---|---|---|
| 14 | The colleague, the complaint, the request with name, ID and mobile, the rewrite and the reply she got | H | Illustrative case kept from v2; the customer name is example data |
| 15 | A name, an ID number and a mobile number identify a customer | S | S11 article 1 item 4 (personal data: any data that leads to identifying the individual); S13 "أسماء العملاء ومعلومات الاتصال" |
| 16 | What you type into an AI tool may be kept and used depending on the tool and your account | S | S21 (sharing on by default for personal plans, not for business plans, temporary chats kept up to 30 days); S22 (retention set by admins) |
| 17 | The Personal Data Protection Law protects any data that can identify a person; your company is bound by it and you follow its rules | S | S11 article 1 item 4, article 2 item 1, article 19. Obligations fall on the controller, as the pack requires (KM13) |
| 18 | A tool may work out who someone is by putting scattered details together | S | S1 2.4: "correctly infer PII ... by stitching together information from disparate sources" |
| 19 | OpenAI, page updated in December 2026: sharing on by default for personal accounts such as the free one; can be turned off; business content not used by default | S | S21 (page "updated 20 hours ago" on 24 December 2026, about 23 December): "data sharing is enabled by default"; "You can turn off Improve the model for everyone"; "By default, OpenAI does not use content from ChatGPT Business, Enterprise, Edu" |
| 20 | Microsoft, page updated 9 December 2026: prompts and responses not used to train the foundation models; admins can set how long chats are kept | S | S22: "aren't used to train foundation LLMs"; "Admins can also use Microsoft Purview to set retention policies" |
| 21 | Data terms differ from tool to tool and account to account; each vendor speaks only for its own tool | S | S21 and S22 differ by plan; S9 "Exceptions may apply for specific applications with different data handling terms provided under commercial licences" |
| 22 | Contract prices are confidential and stay out of an unapproved tool; the company may have an approved tool | S, E | S9 "Never enter any official information directly into public AI applications" (a UK example, KM12); course rule ذ4; "may have" leaves gap F1 open |
| 23 | The reply needed what happened and not who; what must not leave the company waits for an approved tool | E | Lines 14 to 22 |

## Lesson 3

| # | Line | Label | Support |
|---|---|---|---|
| 24 | The tool answered what it was given; it cannot know his team or first day unless you tell it | S, E | S17: "provide enough context for the model to understand what you are asking" |
| 25 | Goal, context, source, expectations; a request needs at least a clear goal (Microsoft, September 2026) | S | S19: "Prompts can include four parts"; "all that's required is a clear goal" |
| 26 | OpenAI, December 2026: a clear and specific request with enough context | S | S17: "clear, specific, and provide enough context" |
| 27 | The source goes in only if it is allowed in the tool | E | Lesson 2 rule |
| 28 | A follow up builds on what came back and says what should change; review what comes and follow up again | S | S17: "Start with an initial prompt, review the response, and refine the prompt based on the output"; S19: "Expect some back-and-forth conversation" |
| 29 | The same request gives the tool nothing new to work from | E | v2 wording kept after the v2 claim check removed an unsupported prediction (C25) |
| 30 | «فأول ناتج بداية الحوار لا نهايته» | S | S19: "Most likely, you'll follow up on the results with another prompt" |

## Lesson 4

| # | Line | Label | Support |
|---|---|---|---|
| 31 | The near miss: the summary, the 64 percent figure, the study, the presentation in an hour, the ending | H | Illustrative case kept from v2. The 64 percent is the invented figure inside the story, not a claim |
| 32 | A study name is no proof the study exists; the tool can invent references | S | S20: "Fabricated quotes, studies, citations or references to non-existent sources"; S1 2.2 |
| 33 | A mistake from the tool can look reasonable; it can state something wrong with confidence | S | S1 confabulation; S20 |
| 34 | The tool can invent references and quotes and even steps that look logical to justify a wrong answer | S | S1 2.2: "confabulated logic or citations that purport to justify or explain the system's answer"; "provide logical steps ... even when the answer itself is incorrect" |
| 35 | A study published in 2023: the older ChatGPT model of the time invented 55 percent of its references, the newer one 18 percent | S | S4: "55% of the GPT-3.5 citations but just 18% of the GPT-4 citations are fabricated" (2023 models, said as "of the time") |
| 36 | People tend to trust automated systems more than they should | S | S1 2.7 automation bias; S5 "the tendency to over-rely on automation" |
| 37 | Lesson 5 details (revision 1; removed from lesson 4): workload and time pressure were among the conditions that made these errors more likely, in a review focused on healthcare | S | S5 (reopened 25 December 2026): "Environmental mediators included workload, task complexity, and time constraint, which pressurized cognitive resources" |
| 38 | Every figure, name, reference and quote gets looked up at its source | S | S20: "Always verify quotes, data, technical information or references to external documents"; S1 MS-2.5-003; S9 |
| 39 | The output can carry a bias you never asked for; quality can be lower in languages other than English | S | S1 2.6; S9 "outputs tend to replicate the bias present in the data". Nothing said about Arabic specifically (E8) |
| 40 | The biased job ad case and its feedback | H, E | Line 39; S9 "check that outputs are accurate, non-discriminatory" |

## Lesson 5

| # | Line | Label | Support |
|---|---|---|---|
| 41 | The scenario: the report, the wrong figure, the meeting, the manager question, the endings | H | Hypothetical case; its consequences are illustrations, not results |
| 42 | Being short of time does not move the responsibility to the tool (poor ending, revision 1) | E | Line 43; no evidence cited in the scene |
| 43 | What goes out in your name is yours even if the tool helped write it | S | S10 "the personal responsibility judicial office holders have for all material produced in their name"; S9 "responsibility ... always rests with the public organisation"; S6; S8 |
| 44 | Correct a mistake clearly for everyone who got it and tell your manager; the sooner, the fewer people build on it | E | Line 43; the timing line is common reasoning shown in the scenario, not a measured result |
| 45 | Even judges in England and Wales are reminded by their AI guidance of their personal responsibility for everything produced in their name | S | S10, same sentence as line 43 |
| 46 | Some official guidance advises saying when AI was used to create content; whether your company asks is a question for management | S | S9 "Clearly signpost when AI has been used to create content"; S1 MP-5.1-003; gap F3 |
| 47 | Lesson 5 details: researchers reviewed 74 studies on relying too much on automated systems with a focus on healthcare; people who saw themselves as accountable made fewer of these errors | S | S5 (reopened): "Of 13 821 retrieved papers, 74 met the inclusion criteria"; "people who perceived themselves to be accountable made less AB errors"; conclusion "Increasing user accountability for decisions ... improve appropriate reliance". The review focuses on healthcare across several fields; the line says nothing beyond automated systems |
| 48 | Closing (revision 1): before you send something the tool helped with, read it as if you will have to explain every line yourself; whoever asks will be asking you | E | Lines 43 and 47; the moral line of the first draft was cut |

## Lesson 6

| # | Line | Label | Support |
|---|---|---|---|
| 49 | Approving a tool is for the company | S | S1 GV-6.1-007 "establish approved GAI technology and service provider lists"; S22 "Admins have full control"; gap F1 |
| 50 | A recording holds the voices of those present and what they said | S | S11 article 1 item 4; v2 wording accepted by the v2 checks |
| 51 | The tool can sound sure and still be wrong; its answer about itself is not a source | S | S20 |
| 52 | Dates are checked at their source, the announcements of the bodies themselves; deadlines can change | E | S20 and S9 verify; plain reasoning |
| 53 | The disclosure case | H | Stated as a hypothetical («افترض» / "Suppose"), gap F3 |
| 54 | The four questions for management, and that only the company can answer them | S | Gaps F1, F2, F3, G4 (`../ai-at-work-v2/sources.md` section 3) |

## Lesson 7

The ten scored questions are unchanged apart from three stems; their claims are those checked for v2
(`../ai-at-work-v2/review-1.md`, `review-2.md`, `acceptance-check.md`). The intro states the platform rules in
`../retakes.md`.

## Not used, and why

- **"The same consultants were better at one task and worse at another"** (the wording of the audit): not used. The
  reopened S2 page does not say whether the same people did both tasks, so the course speaks of consultants as a group.
- **The inside the frontier figures** (12.2 percent more subtasks, 25 faster, 32 higher quality): supported, but kept
  out of the lead for density; the lead says faster and better, which they support.
- **S2 bottom half 31 percent and top half 11 percent, S3 support agents:** supported, not needed for an objective.
- **Working paper figures** (25.1 percent, 40 percent, 19 points): never used, as the pack requires.
