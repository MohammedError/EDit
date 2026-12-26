# Claim check: AI at Work, version 3

Stage 7 (claim mode) for `docs/academy/programs/ai_at_work_v3.py`, done by the source verifier on 26 December 2026.
I did not write the course and did not change it.

Method:
- I extracted every visible line of v3 and v2 and compared them. Only lines that are new or changed in v3 are checked
  here. The ten scored questions keep the facts checked for v2, apart from three stems that add no fact.
- I used the writer's ledger (`claims.md`) only to find where a line is meant to come from, never as proof.
- I opened these pages again on 26 December 2026 and took the excerpts below from them: S2 (HBS AI Institute summary),
  S4 (Walters and Wilder), S5 (Goddard, Roudsari and Wyatt), S9 (UK AI Playbook), S10 (UK judicial guidance), S17, S19,
  S20, S21 (OpenAI and Microsoft help pages), S22 (Microsoft Learn). I did not reopen S1 (the NIST PDF), because that
  would download a file. Its lines are the v2 wording and use the pack excerpts of 24 December 2026. S11 and S13 also use
  the pack excerpts.
- Internal documents: `docs/private/internal-sources/` does not exist, so no company fact is supported.
- The reviewers flagged two things: the healthcare evidence on automation bias (rows 45 to 47) and the HBS study lines
  (rows 1 to 9).

Verdicts: 52 claims checked. 49 supported, 3 partly supported, 0 unsupported, 0 out of date.

## Ledger

| # | Where | Claim as written (English side) | Source | Excerpt (word for word, at most two lines) | Verdict |
|---|---|---|---|---|---|
| 1 | L1 text 1 | With the same tool consultants got faster and better at one kind of task and made more mistakes at another | S2 | Consultants using GPT-4 "worked roughly 25% faster", and graders "rated about 32% higher in quality" their work; on the other task accuracy fell from 84.5% to 70.6% | supported. The page does not say whether the same people did both tasks, and the line speaks of consultants as a group |
| 2 | L1 text 1 | An experiment with 758 consultants, some with an AI tool and some without | S2 | "758 consultants"; "randomly assigned to one of three conditions" | supported |
| 3 | L1 P1 situation | A brand strategy task the tool did not handle well: about 85 percent right without it, about 71 percent with it | S2 | "The control group (no AI) answered correctly 84.5% of the time." Accuracy was 70.6% with GPT access | supported (rounded from 84.5 and 70.6) |
| 4 | L1 P1 first option | Those without the tool got it right about 85 percent of the time, so the knowledge was there | S2 | as row 3 | supported |
| 5 | L1 P1 right feedback | This is what the researchers found: they put the failures down to relying too much on the output | S2 | "Over-reliance on AI output, not ignorance of the task, was the mechanism of failure." | **partly supported**: this sentence is the summary writer's own prose on the institute page, not a quotation from the researchers, and the paper itself was not opened (pack gap E2) |
| 6 | L1 P1 third option and reveal | Those also given a short overview of writing requests got it right only about 60 percent of the time | S2 | 60% with GPT access plus "a brief prompt engineering overview" | supported |
| 7 | L1 reveal | The task meant bringing together figures in spreadsheets and subtle clues in interview notes | S2 | "a difficult brand strategy case that required participants to reconcile spreadsheet data with subtle clues embedded in interview notes." | supported |
| 8 | L1 reveal | The tool read the surface figures correctly and missed a key insight buried in the interviews | S2 | "The AI had correctly processed surface-level numerical data, but missed a critical insight buried in interview materials." | supported |
| 9 | L1 reveal | Those with the tool tended to trust its analysis and follow it to the wrong conclusion | S2 | "Consultants who used AI tended to trust its analysis and follow it to the wrong conclusion" | supported (summary prose, and the course does not credit it to the researchers) |
| 10 | L1 reveal | It writes by predicting the next word, so it comes out tidy and confident even when it is wrong | S1, S20 | "LLMs predict the next token or word in a sentence or phrase." (pack, S1); the model "might sound confident—even when it's wrong." (S20) | supported |
| 11 | L1 notice | Three questions; a consequential decision such as hiring, contracts or bonuses stays with a person | S9, S1 | "ensuring that humans validate any high-risk decisions influenced by AI" | supported (examples are the v2 wording) |
| 12 | L1 P2 | A reply with no personal or confidential data fits; a file with customer data does not go into an unapproved tool | S21, S9, gap F1 | applies row 11 and the course rule | supported (application) |
| 13 | L1 P3 | A second read catches wording; errors in the content need someone who knows the field | S1 | "in domains which require highly contextual and/or domain expertise" (pack) | supported (application) |
| 14 | L1 P4 | A ready assessment is easy to follow, just as the consultants followed the tool | S2, S1 | as row 9 | supported |
| 15 | L1 text | The consultants knew their work and went wrong by following the tool without checking | S2 | as rows 4 and 9 | supported |
| 16 | L2 P1 | A name, an ID number and a mobile number identify the customer; a mobile number also reaches him | S11, S13 | «كل بيان -مهما كان مصدره أو شكله- من شأنه أن يؤدي إلى معرفة الفرد على وجه التحديد» (pack) | supported |
| 17 | L2 P1 | That an order is two weeks late does not point to anyone on its own | S11 | as row 16 | supported (reasoning) |
| 18 | L2 text | A name is not the only thing that points to a person; a tool may work out who someone is from scattered details | S1 | "by stitching together information from disparate sources." (pack) | supported |
| 19 | L2 text | The Personal Data Protection Law in Saudi Arabia protects any data that can identify a person | S11 | as row 16 | supported |
| 20 | L2 text | What you type may be kept and used depending on the tool and your account | S21, S22 | "On personal workspaces with ChatGPT Free, Plus, or Pro, data sharing is enabled by default." | supported |
| 21 | L2 details | OpenAI, page updated in December 2026: sharing on by default for personal accounts, can be turned off, business content not used by default | S21 | as row 20 / "By default, OpenAI does not use content from ChatGPT Business, Enterprise, or Edu workspaces to train its models." | supported (page shows "Updated: 3 days ago" on 26 December 2026) |
| 22 | L2 details | Microsoft, page updated on 9 December 2026: prompts and responses not used to train the foundation models; admins can set how long chats are kept | S22 | "Prompts, responses, and data accessed through Microsoft Graph aren't used to train foundation LLMs" / "Admins can also use Microsoft Purview to set retention policies" | supported (page metadata 2026-12-09) |
| 23 | L2 details | Data terms differ by tool and account; each vendor speaks only for its own tool | S21, S22 | rows 21 and 22 differ by plan and product | supported |
| 24 | L2 P2 | Initials, district and month may be enough together to tell who he is | S1 | as row 18 | supported |
| 25 | L2 P3 | What goes into an unapproved tool may be kept; the company may have an approved tool | S21, gap F1 | as row 20 | supported |
| 26 | L3 text | The tool answered what it was given; it cannot know his team unless you tell it | S17 | "Ensure your prompts are clear, specific, and provide enough context for the model to understand what you are asking." | supported |
| 27 | L3 details | Microsoft names goal, context, source and expectations in a guide updated in September 2026; a clear goal is the one thing required | S19 | "Prompts can include four parts" / "all that's required is a clear goal." | supported |
| 28 | L3 details | OpenAI, page updated in December 2026, advises a clear and specific request with enough context | S17 | as row 26 (page shows "Updated: 22 days ago" on 26 December 2026) | supported |
| 29 | L3 P1 | With no length or tone the apology may come back too long or too stiff | S19 | Expectations: "How should Copilot respond?" | supported |
| 30 | L3 P2 | A follow up that says what should change builds on what came back; the same request in a new chat lacks the same things | S17, S19 | "Start with an initial prompt, review the response, and refine the prompt based on the output." | supported |
| 31 | L3 notice | Review what comes back and keep going; the first output is where the conversation starts | S19 | "Expect some back-and-forth conversation to get the results you're looking for." | supported |
| 32 | L4 P1 | A study name is no proof the study exists; the tool can invent references | S20 | "Fabricated quotes, studies, citations or references to non-existent sources." | supported |
| 33 | L4 P1 | A mistake from the tool can look reasonable and be stated with confidence | S20 | as row 10 | supported |
| 34 | L4 text | A 2023 study checked the references ChatGPT wrote: 55 percent invented by the older model of the time, 18 percent by the newer | S4 | "Within this set of documents, 55% of the GPT-3.5 citations but just 18% of the GPT-4 citations are fabricated." | supported (Scientific Reports, 7 September 2023) |
| 35 | L4 text | People tend to trust what automated systems produce more than they should | S1, S5 | AB is "the tendency to over-rely on automation" and "appears to be a fairly robust and generic effect across research fields." | supported (v2 said "too much") |
| 36 | L4 text | The tool can invent references, quotes and logical-looking steps to justify a wrong answer | S1, S20 | "GAI outputs may also include confabulated logic or citations" (pack, S1) | supported |
| 37 | L4 text | The output can carry a bias you never asked for; quality can be lower in languages other than English | S9, S1 | "their outputs tend to replicate the bias present in the data they were trained on." | supported (nothing said about Arabic) |
| 38 | L4 text | Every figure, name, reference and quote is looked up at its source | S20 | "Always verify quotes, data, technical information or references to external documents." | supported |
| 39 | L4 P2 | A biased job ad goes out in the company name and turns people away | S9 | "check that outputs are accurate, non-discriminatory, non-harmful" (pack) | supported (application) |
| 40 | L5 scene deflect | Being short of time does not move the responsibility to the tool | S10, S9 | "the personal responsibility judicial office holders have for all material produced in their name." | supported (application) |
| 41 | L5 notice | What goes out in your name is yours even if the tool helped write it | S10, S9 | as row 40; "responsibility for any output or decision made or supported by an AI system always rests with the public organisation." | supported (v2 wording) |
| 42 | L5 notice | The sooner you correct it the fewer people build on it | none needed | plain reasoning shown in the scenario | supported (editorial, not a measured result) |
| 43 | L5 text | Some official guidance advises saying when AI was used to create content | S9 | "Clearly signpost when AI has been used to create content," | supported |
| 44 | L5 details | Judges in England and Wales are reminded of their personal responsibility for everything produced in their name | S10 | as row 40 (page dated 31 October 2025) | supported |
| 45 | L5 details, line 1 | Researchers reviewed 74 studies on relying too much on automated systems, with a focus on healthcare | S5 | "Of 13,821 retrieved papers, 74 met the inclusion criteria." The search focused on healthcare, but "papers from any discipline were considered." | supported |
| 46 | L5 details, line 2 | People who saw themselves as accountable made fewer of these errors | S5 | "people who perceived themselves to be accountable made less AB errors" | **partly supported**: this comes from one study in the review, on high-tech cockpits, not from healthcare. The review's own text says accountability "may also prevent AB". After line 1 and «فوجدوا», it reads as a finding of the whole healthcare review |
| 47 | L5 details, line 3 | Workload and time pressure were among the conditions that made them more likely | S5 | "Environmental mediators included workload, task complexity, and time constraint, which pressurized cognitive resources." | **partly supported**: the abstract lists them as mediators, but the body says these links are "posited" and "suggested", so "made them more likely" is firmer than the review |
| 48 | L6 P1 | Approving a tool is a decision for the company | S1, S22 | "Admins have full control to select which agents are allowed in their organization." | supported (no tool named; gap F1) |
| 49 | L6 P1 | Even a short recording holds the voices of the people present and what they said | S11 | as row 16 | supported |
| 50 | L6 P2 | The tool can sound sure and still be wrong; its answer about itself is not a source | S20 | as row 10 | supported |
| 51 | L6 P2 | Dates are checked at the announcements of the bodies themselves; deadlines can change from year to year | S20 | as row 38 | supported (the deadline line comes from v2) |
| 52 | L6 notice | Each question on the list has an answer only your company can give | gaps F1 to F3, G4 | company matters | supported (no company fact stated) |

## Company facts

No line names an approved tool, a data class, a disclosure rule or a reporting route. The disclosure practice is opened
with "Suppose your company requires" and stays hypothetical (gap F3). Everything else is a question for management.

## What must change

1. Row 5, L1 P1, right option feedback. Credit the summary, not the researchers.
   - Arabic now: «هذا ما وجده الباحثون\nالسبب الاعتماد الزائد على ناتج الأداة لا الجهل بالمهمة»
   - Replace with: «هذا ما يقوله ملخص الدراسة\nفهو يرد السبب إلى الاعتماد الزائد على ناتج الأداة لا إلى الجهل بالمهمة» / "This is what the summary of the study says\nIt puts the failures down to relying too much on the output and not to a lack of knowledge"
2. Row 46, L5 details, second line.
   - Replace with: «ووجدت إحدى الدراسات التي راجعوها وهي في الطيران أن من يرى نفسه مسؤولا عن القرار يقع أقل في هذا الخطأ» / "One study in the review from aviation found that people who saw themselves as accountable made fewer of these errors"
3. Row 47, L5 details, third line.
   - Replace with: «ويرجحون أن ضغط العمل وضيق الوقت مما يزيده» / "They name workload and time pressure among the conditions thought to make these errors more likely"
