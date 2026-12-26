# Learning science and editorial craft for the lesson refoundation

Research for the creative refoundation of the academy's lessons. Written 2026-12-25.

## How to read this document

- **Scope.** A: learning science. B: real implementations. C: editorial craft and the tells of machine-written text. D: writing in short lines without punctuation, in Arabic and English. E: lesson personalities and an editor's checklist.
- **Evidence labels.** Each claim that comes from a source carries a link. Text marked **Inference** or **Use here** is my own reasoning from those sources, not a finding. Where a number comes from a secondary summary rather than the paper itself, it is marked *(secondary)*.
- **What did not load.** The Open Notebook pages (HTTP 403). The BBC subtitle guidelines on bbc.co.uk (blocked) and on GitHub (404). The full text of Sweller, van Merriënboer and Paas 2019 on CORE (403). The Jigsaw phishing quiz and *The Evolution of Trust*, which are JavaScript pages and returned only a loading screen. A BBC Arabic article mirror (404). PubMed abstracts (cookie wall). In each case I used another source, said so, and kept the claim narrow.
- **Privacy.** No search or request contained the company name, the product name, a person's name or an address of this project.
- **No invented content.** The examples in Part E show structure and voice only. Any situation, rule, cue list or channel inside them must come from the owner or an approved source before it goes into a course. The two external facts used in examples are cited: the second-channel check from the UK NCSC, and confabulation from NIST.
- **Example copy follows the product rules.** Any line meant to be read by employees is shown in a code block with no punctuation, symbols, contractions or tashkeel. The research prose around it uses normal punctuation, because it is not product text.

---

## Part A. Learning science: the evidence and its limits

### A1. Multimedia learning principles

**Finding.** Richard Mayer's 2023 summary chapter ([Mayer, APA Division 2 e-book, hosted by UNH](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf)) reports the median effect sizes from his own lab's experiments (Mayer 2021, *Multimedia Learning*, 3rd ed.). The measure is a transfer test, and the chapter treats d = 0.40 as educationally important.

| Principle | What it says | Tests positive | Median d |
|---|---|---|---|
| Coherence | Remove extraneous material | 18 of 19 | 0.86 |
| Signaling | Highlight the organization of essential material | 26 of 28 | 0.70 |
| Redundancy | Do not add on-screen text to narrated graphics | 8 of 12 | 0.10 |
| Spatial contiguity | Put words next to the part of the graphic they describe | 9 of 9 | 0.82 |
| Temporal contiguity | Narration at the same time as the matching graphic | 8 of 8 | 1.31 |
| Segmenting | Learner-paced parts rather than one continuous stream | 7 of 7 | 0.67 |
| Pre-training | Teach names and characteristics of key parts first | 10 of 10 | 0.78 |
| Modality | Spoken rather than printed words with graphics | 18 of 19 | 1.00 |
| Personalization | Conversational style ("your lungs") rather than formal | 13 of 15 | 1.00 |
| Voice | Human voice rather than machine voice | 6 of 7 | 0.74 |
| Embodiment | Onscreen agent gestures like a person | 16 of 17 | 0.58 |
| Image | A static image of the speaker does not help much | 4 of 7 | 0.19 |
| Generative activity | Prompt summarizing, self-explaining, self-testing and similar | 37 of 44 | 0.71 |

**Boundary conditions given in the same chapter.** Coherence matters most for learners with low working memory capacity, in system-paced lessons, and when the extra material is highly interesting. Signaling matters most for low-knowledge learners and complex material, and only when signals are used sparingly. Pre-training may not help high-knowledge learners, simple material, or slow, learner-controlled lessons. Personalization may not apply to experienced learners or long lessons. Redundancy weakens or reverses when the lesson is learner-paced or the text is short. Generative activities work only with guidance and scaffolding, so that they do not become too demanding.

**Limits.** Mayer says himself that most of the supporting research is short-term laboratory work, and that more work is needed in authentic settings such as workplace training (same chapter). An independent meta-analysis of Mayer's corpus ([Cromley & Chen 2025, *Educational Research Review*](https://par.nsf.gov/biblio/10637927); 92 articles, 181 studies, 591 effects) found a pooled **g = 0.37**, far below the medians above, with a small decline in effect size per year. Its largest effects were for removing seductive details, modality, personalization, the multimedia principle, sentence-level coherence and self-explanation. Animation, games and simulations were less consistent, and virtual reality showed no significant effect. A review of five strategies ([Castro-Alonso et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/7940870)) reports independent meta-analyses for spatial contiguity (d = 0.72 and g = 0.63) and for segmenting (d = 0.35 for transfer, 0.42 for retention), which is about half of Mayer's own median.

**Use here.** The lessons have no video and no narration, so modality, voice and embodiment do not apply. The principles that do apply are those for text and still images: coherence, signaling, spatial contiguity, segmenting, pre-training, personalization and generative activity. Plan on effects nearer the independent estimates than Mayer's medians.

### A2. Cognitive load

**Finding.** Cognitive load theory holds that working memory is very limited when handling new information from the environment, but not when using organized knowledge from long-term memory. Instruction should reduce load that does not serve learning. The 2019 twenty-year review ([Sweller, van Merriënboer & Paas 2019, *Educational Psychology Review*](https://link.springer.com/article/10.1007/s10648-019-09465-5)) covers newer effects as well as the classic ones: compound effects, the four-component instructional design model, and new ways to measure load. The full text would not load (CORE returned 403), so I rely on the abstract and on Mayer's chapter. Mayer's three goals map directly onto the theory: reduce extraneous processing, manage essential processing, and foster generative processing ([Mayer 2023](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf)).

**Limits.** Most effects depend on learner expertise and on how complex the material is for that learner. What overloads a novice can bore an expert (A3).

**Use here.** Mobile screens and short lines already ration text. The danger is the opposite one: splitting a single idea across so many taps that the learner holds fragments in memory. Keep a whole idea, together with the image it needs, on one screen.

### A3. Worked examples and the expertise reversal effect

**Finding.** Low-knowledge learners learn more from studying worked examples than from solving problems unaided. The advantage shrinks and then reverses as expertise grows, so guidance should fade ([Kalyuga 2007, *Educational Psychology Review*](https://www.uky.edu/~gmswan3/EDC608/Kalyuga2007_Article_ExpertiseReversalEffectAndItsI.pdf); [Kalyuga, Rikers & Paas 2012](https://link.springer.com/doi/10.1007/s10648-012-9195-x)). In a tutored problem-solving study, fading adapted to each learner beat fixed fading, and fixed fading beat pure problem solving ([Salden et al. 2010, *Instructional Science*](https://link.springer.com/doi/10.1007/s11251-009-9107-8); details from the search summary). The US Institute of Education Sciences practice guide rates "interleave worked example solutions with problem-solving exercises" as **moderate** evidence ([Pashler et al. 2007, IES](https://ies.ed.gov/ncee/WWC/Docs/PracticeGuide/20072004.pdf)).

**Limits.** Most of this research uses well-structured problems, often in mathematics or science. Workplace judgment tasks such as "is this request legitimate" are less structured, so the transfer of these findings is plausible but less tested.

**Use here.** The first time a skill appears, show it done (a worked case with the reasoning visible). Next, give a partly done case. Then a fresh case. The rule card that grows lesson by lesson already supports fading, if each lesson asks for more of the reasoning and shows less.

### A4. Retrieval practice and the testing effect

**Finding.**
- A meta-analysis of 118 articles (272 effect sizes, 15,472 participants) found practice tests more beneficial than restudying and all other comparison conditions. Effects varied with test format and study features ([Adesope, Trevisan & Sundararajan 2017, *Review of Educational Research*](https://education.wsu.edu/documents/2018/01/rethinking-use-tests.pdf/)). A secondary summary reports multiple choice as the most effective single format, and finds the feedback results mixed *(secondary)*.
- A classroom meta-analysis (222 studies, over 48,000 students) found quizzes produce a medium gain in attainment, **g = 0.50**. Corrective feedback was among the moderators ([Yang et al. 2021, *Psychological Bulletin*](https://scholars.hkbu.edu.hk/en/publications/testing-quizzing-boosts-classroom-learning-a-systematic-and-meta-); figures as reported in the search summary).
- The Bjorks: a retrieval attempt "even when no corrective feedback is given" can beat rereading in the long term. Unsuccessful retrieval attempts can strengthen the study that follows ([Bjork & Bjork 2011](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/04/EBjork_RBjork_2011.pdf)).
- IES rates "use quizzes to re-expose students to key content" as **strong** and "use pre-questions to introduce a new topic" as **low** ([Pashler et al. 2007](https://ies.ed.gov/ncee/WWC/Docs/PracticeGuide/20072004.pdf)). A later preregistered meta-analysis of prequestions reports g = 0.54 for the material that was asked about *(secondary, from a search summary of a 2024 Psychonomic Bulletin & Review paper)*.
- **A risk specific to multiple choice.** Reading wrong options can plant false knowledge ([Roediger & Marsh 2005](https://scholars.duke.edu/publication/677292)). Feedback, whether immediate or delayed, increased correct answers and reduced these lure intrusions ([Butler & Roediger 2008](https://pubmed.ncbi.nlm.nih.gov/18491500/)).

**Limits.** Most effects are measured as recall or recognition of the content tested. Transfer to new situations is weaker and less consistent. Pre-question benefits apply mainly to the material asked about.

**Use here.** Questions are learning events, not just checks. Always give feedback after multiple choice, so wrong options do not stick. Prefer questions that apply a rule to a new situation over questions that recall a sentence.

### A5. Spacing

**Finding.** A quantitative synthesis of 839 assessments in 317 experiments found that the gap between study sessions and the retention interval work together: the gap that gives the best retention grows as the retention interval grows ([Cepeda et al. 2006, *Psychological Bulletin*](https://www.yorku.ca/ncepeda/publications/CPVWR2006.html)). The Bjorks call spacing one of the most general and robust effects in research on learning ([Bjork & Bjork 2011](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/04/EBjork_RBjork_2011.pdf)). IES rates "arrange to review key elements after a delay of several weeks to several months" as **moderate** ([Pashler et al. 2007](https://ies.ed.gov/ncee/WWC/Docs/PracticeGuide/20072004.pdf)). In the workplace, randomized trials of "spaced education" (short scenario questions with immediate explanations, sent by email over weeks) improved clinicians' knowledge retention ([Kerfoot et al. 2007, *Medical Education*](https://pubmed.ncbi.nlm.nih.gov/17209889/); [Kerfoot et al. 2012](https://pubmed.ncbi.nlm.nih.gov/22664558/)). The 2009 paper discloses that Kerfoot held equity in a spaced-education company.

**Limits.** Most spacing studies use verbal recall. A course of eight lessons taken over one or two days has little room for spacing inside it.

**Use here.** Inside a course: reuse earlier rules in later situations, and end with a mixed cumulative review (the rule card already accumulates). Beyond a course, any later review would be a product decision for the owner. It is listed under open questions.

### A6. Interleaving

**Finding.** A meta-analysis of 59 studies found a moderate overall interleaving effect, **g = 0.42**. It was strongest for paintings (g = 0.67) and other visual categories, small for mathematics (g = 0.34), and ambiguous for expository texts. Words showed an advantage for blocking (g = −0.39). Interleaving helped more when categories were similar to each other, when items within a category varied, and when material was complex. The authors advise caution with expository texts and words ([Brunmair & Richter 2019, *Psychological Bulletin*](https://www.psychologie.uni-wuerzburg.de/fileadmin/06020400/2019/Brunmair_Richter_in_press__2019_META-ANALYSIS_OF_INTERLEAVED_LEARNING.pdf)). Learners judge blocking to be more effective even when interleaving produced better results ([Bjork & Bjork 2011](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/04/EBjork_RBjork_2011.pdf), citing Kornell & Bjork 2008).

**Use here.** Interleave where the skill is telling apart similar things: a real message and a fake one, an acceptable and an unacceptable use of an AI tool, an honest and a misleading claim. Do not interleave explanatory text.

### A7. Desirable difficulties

**Finding.** Conditions that make performance improve quickly often fail to support long-term retention and transfer. Conditions that slow apparent learning often help it. The desirable difficulties include varying conditions, interleaving, spacing and testing. But a difficulty is desirable only if the learner has the background to respond to it successfully; otherwise it becomes undesirable ([Bjork & Bjork 2011](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/04/EBjork_RBjork_2011.pdf)).

**Use here.** Do not judge a lesson by in-lesson scores or by how easy it feels, to learners or to reviewers. A lesson where most first answers are right may be too easy to teach anything. Pair each difficulty with the support a novice needs (worked example, hint, coaching before a retry).

### A8. Feedback, and what good multiple choice feedback contains

**Findings.**
- A synthesis of 435 studies (994 effects, over 61,000 learners) found an average effect of **d = 0.48**, with large variation. Feedback with little information content had low effects. Effects were larger on cognitive and motor outcomes than on motivational ones ([Wisniewski, Zierer & Hattie 2020, *Frontiers in Psychology*](https://www.frontiersin.org/articles/10.3389/fpsyg.2019.03087/full)).
- Shute's review ([Shute 2008, *Review of Educational Research*](https://myweb.fsu.edu/vshute/pdf/shute%202008_b.pdf)) gives guidelines, each referenced to research.
  - **Do.** Focus on the task, not the learner. Give elaborated feedback that explains the what, how and why; it is typically more effective than verification alone. Deliver it in manageable units, not all at once. Be specific and clear. Keep it as simple as possible but no simpler; overly complex feedback did not help. Reduce uncertainty about the goal. Give feedback only after the learner has attempted the item.
  - **Avoid.** Normative comparisons with others. Overall grades. Feedback that discourages. Praise, which directs attention to the self. Interrupting a learner who is engaged. Progressive hints that always end in the answer. Extensive error diagnosis, whose cost may exceed its benefit.
  - **Timing and learners.** Immediate feedback helps difficult tasks, procedural skills and low-achieving learners. Delayed feedback may help transfer and suits high-achieving learners and simple tasks. Novices need explicit, directive feedback rather than hints.
  - Shute's table of feedback types runs from verification and correct-answer feedback up to elaborated forms: attribute isolation, topic-contingent, response-contingent ("why the incorrect answer is wrong and why the correct answer is correct"), hints, bugs or misconceptions, and informative tutoring.
- A meta-analysis of computer-based feedback (40 studies, 70 effects) is summarized secondhand as finding that explanations or hints helped more than simply showing the correct answer, and that immediate feedback was more effective for lower-order outcomes ([Van der Kleij, Feskens & Eggen 2015, *Review of Educational Research*](https://people.acer.org/en/publications/effects-of-feedback-in-a-computer-based-learning-environment-on-s/)) *(secondary; full text not read)*.
- **Hypercorrection.** Errors made with high confidence are corrected more often after feedback than low-confidence errors, probably because the surprise draws attention ([Butterfield & Metcalfe 2001](https://pmc.ncbi.nlm.nih.gov/articles/PMC3079415); the effect persisted for a week, though some high-confidence errors returned, [PubMed 21989771](https://pubmed.ncbi.nlm.nih.gov/21989771/)).

**Use here: the anatomy of good feedback on one option.** Inference built from the findings above.
1. **Verdict in a word or two.** Correct, or not this one. This is the verification Shute treats as the minimum.
2. **The cue in the situation.** Which detail in this case should have led there. It points back to the situation, not to the lesson text.
3. **Why this option fails, or holds.** The specific mistaken belief behind a wrong option, named without blame.
4. **What to do instead, if this was wrong.** One concrete action.
5. **Short.** Two to four lines. No praise, no score, no comparison with others.

The project rubric already asks for these properties: a reason per option, a pointer to the cue, and no restating of the correct option ([rubric dimension 12](../../production/rubric.md); [register](../../production/register.md)).

### A9. Scenario-based and branching learning

**Findings.**
- Ruth Clark's scenario-based e-learning model has these components: a task deliverable, a trigger event, case data, guidance and instruction, feedback, and reflection. It separates *intrinsic* feedback (the consequence) from *instructional* feedback (the coaching) ([book page](https://www.oreilly.com/library/view/scenario-based-e-learning-evidence-based/9781118416457/); [review](https://journals.uair.arizona.edu/index.php/itet/article/download/17915/17634)). The same review quotes Clark and Mayer describing the evidence on scenario-based learning as mixed.
- A meta-analysis of 145 studies in higher education found simulation-based learning had a large overall effect, **g = 0.85**. Scaffolding had positive effects, and different scaffolding types helped at different stages of skill ([Chernikova et al. 2020, *Review of Educational Research*](https://epub.ub.uni-muenchen.de/84298/)).
- In serious games (77 comparisons), learning gains were d = 0.29 and retention d = 0.36 against conventional instruction, but games were **not more motivating**. They worked better when supplemented with other instruction, used over several sessions, and played in groups ([Wouters et al. 2013, *Journal of Educational Psychology*](https://research.tue.nl/p/en/research-outputs/a-meta-analysis-of-the-cognitive-and-motivational-effects-of-seri)) *(numbers from a later review quoting it)*.
- Practitioners Cathy Moore and Christy Tucker, building on Clark and Thalheimer, recommend the same few things. Show frequent, immediate consequences. Give coaching before a retry. Coach novices immediately and experts at the end. Avoid labelling choices right or wrong when a consequence can show it ([Tucker, feedback in branching scenarios](https://christytuckerlearning.com/feedback-in-branching-scenarios-what-works-for-novices-experts-and-everyone/); [Tucker, show don't tell](https://www.christytuckerlearning.com/show-dont-tell-for-scenario-feedback/); [Moore, three tips](https://blog.cathy-moore.com/3-quick-tips-for-strong-scenarios/)).

**Limits.** The large simulation effect comes from higher education with rich simulations and scaffolding. Clark's own summary is that results are mixed. A branching scenario on its own is not a guarantee of anything.

### A10. Active learning and generative activity

**Finding.** The ICAP framework ranks engagement as Interactive above Constructive above Active above Passive, according to what the learner generates ([Chi & Wylie 2014, *Educational Psychologist*](https://csi.asu.edu/wp-content/uploads/2018/01/ChiWylie2014ICAP.pdf)). Critics argue that inferring engagement from overt behavior, and ranking the modes in a strict order, can mislead ([Thurn et al. 2023, *npj Science of Learning*](https://www.nature.com/articles/s41539-023-00197-4.pdf)). Mayer's generative activity data give guided effects of: summarizing d = 0.50, mapping 0.62, drawing 0.40, imagining 0.65, self-testing 0.57, self-explaining 0.61, teaching 0.77 and enacting 0.51 ([Mayer 2023](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf)). IES rates "ask deep explanatory questions" as **strong** ([Pashler et al. 2007](https://ies.ed.gov/ncee/WWC/Docs/PracticeGuide/20072004.pdf)).

**Use here.** Count what the learner must produce (a prediction, a choice with a reason, a ranking, a judgment), not how many clicks a lesson has. A tap that reveals text is passive, however interactive it looks.

### A11. Transfer to the workplace

**Findings.** A meta-analysis of 89 studies looked at how trainee characteristics, work environment and training interventions predict transfer ([Blume et al. 2010, *Journal of Management*](https://bohrium.dp.tech/paper/arxiv/811150895751364610)). A review built on that literature names the factors with the strongest and most consistent links to transfer ([Grossman & Salas 2011, *International Journal of Training and Development*](https://ftq.qc.ca/wp-content/uploads/sites/5/2019/04/Grossman_et_al-2011-International_Journal_of_Training_and_Development.pdf)).
- **Trainee:** cognitive ability, self-efficacy, motivation, and perceived usefulness of the training.
- **Training design:**
  - **Behavior modeling.** Transfer was strongest with mixed positive and negative models, the authors note, citing Taylor et al. 2005.
  - **Error management.** Trainees given error training plus error-management instructions transferred more than those kept from making errors.
  - **Realistic training environments.** Low-fidelity simulations such as role play and high-fidelity ones have both been shown to be effective.
- **Work environment:** transfer climate, support, the opportunity to perform, and follow-up.

**A sobering case from security awareness itself.**
- In an 8-month randomized study of over 19,500 employees, there was no relationship between how recently someone had completed annual awareness training and whether they clicked simulated phishing. Embedded training cut failure rates by only about 2 percentage points. Between 37 and 51 percent of embedded training sessions had no engagement at all: people closed the page at once. Those who completed interactive training failed less later, but in the static training groups, completing more sessions went with higher failure ([Ho et al., IEEE S&P 2025](https://sysnet.ucsd.edu/~voelker/pubs/phishtrain-oakland25.pdf)).
- A 15-month study of over 14,000 employees found that embedded training as commonly deployed did not make employees more resilient and could have side effects. Warnings on suspicious emails worked, and employee reporting was a practical collective detector ([Lain, Kostiainen & Čapkun, IEEE S&P 2022](https://arxiv.org/abs/2112.07498)).
- A reproduction with 12,511 employees found no significant training effect on clicks or reporting ([Rozema & Davis 2025](https://arxiv.org/abs/2506.19899)).
- The UK NCSC says training cannot teach everyone to spot every phishing email. It recommends teaching normal ways of working so that unusual requests stand out, verifying important requests through a second channel, not reprimanding people, and counting reports as well as clicks ([NCSC phishing guidance, reviewed 2024](https://www.ncsc.gov.uk/guidance/phishing)).

**Use here.** A course cannot control the work environment, but it can rehearse the behaviors that matter at work: verify through a second channel, report even after a mistake. It can present them without blame, and end each lesson with a concrete thing to do at work. Do not promise that a course makes people "spot every phish".

### A12. Motivation and self-determination theory

**Finding.** Self-determination theory holds that the needs for competence, autonomy and relatedness, when supported, increase self-motivation and well-being; when thwarted, they reduce them ([Ryan & Deci 2000, *American Psychologist*](https://pubmed.ncbi.nlm.nih.gov/11392867/)). For important but uninteresting activities, an experiment showed that three things help people internalize the activity rather than comply under pressure: a meaningful rationale, acknowledging the person's feelings, and conveying choice ([Deci, Eghrari, Patrick & Leone 1994, *Journal of Personality*](https://link.springer.com/doi/10.1007/BF00991650); abstract level). Shute adds: avoid feedback that is controlling or critical of the learner ([Shute 2008](https://myweb.fsu.edu/vshute/pdf/shute%202008_b.pdf)). Games did not prove more motivating than conventional instruction ([Wouters et al. 2013](https://research.tue.nl/p/en/research-outputs/a-meta-analysis-of-the-cognitive-and-motivational-effects-of-seri)).

**Use here.** Mandatory courses suit this finding well. Open with why the behavior matters to the person's own work. Acknowledge that the situation is hard or annoying. Offer real choices, such as the order of explorations or which case to examine first. Do not use gamified points as motivation.

### A13. Microlearning, where the evidence is thin

**Finding.** A 2024 systematic review of 40 studies found no universally accepted definition of microlearning. It described earlier results as "scattered and mixed", with studies concentrated in medicine and in the United States. Some included studies found microlearning no better than traditional instruction ([Monib, Qazi & Apong 2024, *Heliyon*](https://pmc.ncbi.nlm.nih.gov/articles/PMC11774797/)).

**Use here.** Short lessons are fine for segmenting and for fitting into a working day. Being short is not itself a mechanism. What does the work is retrieval, feedback, spacing and realistic practice inside the short lesson.

### A14. Seductive details

**Finding.** Interesting but irrelevant material reduces learning. Mayer's coherence principle was supported in 18 of 19 tests (d = 0.86), most strongly when the extra material is highly interesting ([Mayer 2023](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf)). A meta-analysis of 58 studies with over 7,500 students found lower outcomes with seductive details ([Sundararajan & Adesope 2020](https://news.wsu.edu/2020/03/19/seductive-details-inhibit-learning/)), reported elsewhere as g ≈ −0.33 *(secondary)*. The harm was greater when the detail sat next to relevant diagrams. Most studies used sessions of only 6 to 12 minutes. Removing seductive details was among the largest effects in the independent meta-analysis ([Cromley & Chen 2025](https://par.nsf.gov/biblio/10637927)).

**Use here.** This finding warns most directly against the "personality" the owner wants. A character, a story or a visual flourish earns its place only if it carries the idea being taught. A story that is merely charming costs learning.

### A15. Where interactivity does not help

Each item is a **Finding**; the closing paragraph is inference.

- **Learner control** (choosing pace, path or content) had an average effect near zero, g = 0.05, across 18 studies from 1996 to 2012 ([Karich, Burns & Maki 2014](https://experts.umn.edu/en/publications/updated-meta-analysis-of-learner-control-within-educational-techn/fingerprints/); [Education Week](https://edweek.org/leadership/review-casts-doubt-on-importance-of-learner-control-in-computerized-instruction/2014/05)).
- **Unguided discovery** underperformed explicit instruction (d ≈ −0.38). Guided or enhanced discovery did better ([Alfieri et al. 2011](https://www.fisme.science.uu.nl/publicaties/literatuur/2011_alfieri_discovery_learning.pdf) *(figures from secondary summary)*). Kirschner, Sweller and Clark argue that minimal guidance is less effective and efficient than guidance designed to support learning ([summary](https://caseresources.hsph.harvard.edu/resource/why-minimal-guidance-during-instruction-does-not-work)).
- **Animation** often does not beat an equivalent static graphic. Its clearest benefit is for real-time changes in time and space ([Tversky, Morrison & Bétrancourt 2002](https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf)). Animation, games and simulations gave inconsistent effects in Mayer's corpus ([Cromley & Chen 2025](https://par.nsf.gov/biblio/10637927)).
- **Most readers do not interact** with interactive news graphics. This has become a rule of thumb at the New York Times, with caveats, and production is costly and accessibility hard ([Hohman et al. 2020, *Distill*](https://distill.pub/2020/communicating-with-interactive-articles/)).
- **Interactive security pages had lower completion** than static ones, because the completion button came only after every question ([Ho et al. 2025](https://sysnet.ucsd.edu/~voelker/pubs/phishtrain-oakland25.pdf)).
- **Simple interaction can help when it controls pace**: learner-paced segments beat a continuous animation ([Mayer & Chandler 2001](https://doi.org/10.1037/0022-0663.93.2.390), cited in Mayer 2023).

**Inference.** Interactivity helps when it carries the cognitive work: predicting before a reveal, deciding, discriminating, manipulating the one variable that explains something, or pacing a sequence. It does not help when it only hides text behind taps, offers free navigation, or decorates. The test for each interaction: what does the learner have to think in order to do this?

---

## Part B. Real implementations worth learning from

### B1. Explorable Explanations (Bret Victor, 2011)

**What it does** ([essay](http://worrydream.com/ExplorableExplanations/)). Victor proposes three techniques. *Reactive documents* let the reader change an author's assumptions and see the consequences at once. *Explorable examples* let readers find behavior the author never mentioned. *Contextual information* lets readers check a claim without leaving the page. In a 2024 postscript he says the term has drifted to mean any article with interactive graphics, while he meant arguments backed by models readers can change.

**Borrow.** Let a learner test a claim inside the lesson (the explorer and comparison layers). Put details on demand next to the claim they support.
**Do not borrow.** Open models the author cannot fully check. With no invented content allowed, every state a learner can reach must be authored and sourced.

### B2. Nicky Case: *The Evolution of Trust* and *Parable of the Polygons*

**What it does.** The piece itself would not load (JavaScript only). Case's own account of the method ([How I make an explorable explanation, 2017](https://blog.ncase.me/how-i-make-an-explorable-explanation/)):
- Start from a question the reader cares about. Case cites Strogatz on teaching that answers questions nobody asked.
- Start on the ground with a concrete experience, such as dragging shapes or playing opponents, then climb the "ladder of abstraction".
- Link steps with "but" and "therefore", not "and then".
- End with a sandbox.
- Raise the reader's understanding rather than simplifying the idea.

*Parable of the Polygons* has readers run a segregation rule themselves, then simulates how slight personal biases add up to segregation ([Hohman et al. 2020](https://distill.pub/2020/communicating-with-interactive-articles/)).

**Borrow.** Open with a concrete act or question, not a definition. Connect steps with "but" and "therefore". Let the learner feel the mechanism before naming it.
**Do not borrow.** Long game mechanics. Games were not more motivating in the meta-analysis (A9), and building them is costly.

### B3. Bartosz Ciechanowski, *Mechanical Watch* (2022)

**What it does** ([article](https://ciechanow.ski/mechanical-watch/)). A demo appears almost at once. Each demo isolates one idea: a spring, a gear pair, an escapement. Only a few sentences, sometimes one line, sit between demos. Parts are colour-coded, so names stay tied to visuals. Each subsystem appears alone, then joins a growing assembly that the reader's mental model accumulates. A scale comparison and a short reflection close the piece.

**Borrow.** One idea per interaction. A few lines between interactions. Name the parts first and keep their names and colours constant, which is pre-training plus signaling. Build the whole from parts the learner has already handled. This suits the rule card and the explorer.
**Do not borrow.** Heavy 3D rendering. It would not suit an upload link with limited bandwidth.

### B4. New York Times *You Draw It* (2015) and the research it prompted

**What it does.** Readers draw what they expect a trend to look like before the real data appears ([Hohman et al. 2020](https://distill.pub/2020/communicating-with-interactive-articles/)). A controlled study found that predicting the data, then reflecting on the gap, improved recall and comprehension over a control group. The benefit held for people with little prior knowledge ([Kim, Reinecke & Hullman, CHI 2017, best paper](https://idl.uw.edu/papers/explaining-the-gap)). Showing other people's predictions (social comparison) did not improve recall ([Hohman et al. 2020](https://distill.pub/2020/communicating-with-interactive-articles/)).

**Borrow.** Commit before reveal: ask for a prediction, then show the answer next to it and explain the gap.
**Do not borrow.** Comparing the learner's answer with what colleagues chose. It did not help recall, and Shute warns against normative comparison.

### B5. *Quantum Country* (Matuschak and Nielsen, 2019)

**What it does** ([essay on the mnemonic medium](https://numinous.productions/ttft/)). An essay with 112 question cards embedded in the text. Readers answer as they read, then get review sessions by email at growing intervals. After six reviews, users averaged about 54 days of demonstrated retention per question, for about 95 minutes of total review against about 4 hours of reading. The authors call these results preliminary. They name the limits: small informal experiments, expert-written rather than self-written cards, and no evidence yet of better recall in real-world use. They also retracted one card-design claim after finding an analysis error.

**Borrow.** Questions woven into the reading at the point where the idea lands, not stacked at the end.
**Open question.** Any spaced review after a course is a product decision for the owner, not a lesson design choice.

### B6. *Communicating with Interactive Articles* (Hohman et al., 2020)

**What it does** ([Distill](https://distill.pub/2020/communicating-with-interactive-articles/)). A research survey of interactive articles. It lists their affordances: connecting people and data, playful systems, prompting self-reflection, personalization, and reducing cognitive load with details on demand. It also lists the challenges: few readers interact, little public evidence, high production cost, archiving, mobile and bandwidth limits, accessibility, and "not everything needs interactivity". It notes that step and scroll layouts were preferred to static ones without a significant difference in engagement (McKenna et al. 2017).

**Borrow.** Use the survey as a checklist of why an interaction should exist.

### B7. Jigsaw phishing quiz (2019)

**What it does.** The quiz did not render (JavaScript), so this comes from press coverage. It shows eight email examples based on real phishing seen in the wild. Some are legitimate. The learner judges each as phishing or legitimate and is then shown the signs to look for ([Inc.](https://inc.com/minda-zetlin/google-jigsaw-phishing-quiz-cybersecurity-fake-emails.html); [Vice](https://vice.com/en/article/google-jigsaw-phishing-quiz); [SecurityWeek](https://www.securityweek.com/alphabets-jigsaw-helps-users-identify-phishing-attacks)). Vice noted that one legitimate example was a confusing real security alert.

**Borrow.** Mix genuine and fake examples so that learners discriminate rather than hunt for red flags in everything. This is the interleaving finding (A6).
**Caution.** Spotting practice alone has weak real-world effect (A11). Pair it with verification and reporting.

### B8. UK NCSC *Top Tips for Staff*

**What it does** ([NCSC](https://www.ncsc.gov.uk/information/top-tips-for-staff); [blog](https://www.ncsc.gov.uk/blog-post/ncsc-cyber-security-training-for-staff-now-available)). Free e-learning for non-technical staff that takes under 30 minutes. It covers why security matters, how attacks happen, phishing, passwords, device management and incident reporting, and ends with a short quiz. The NCSC's own phishing guidance places training as one layer of four, and stresses no blame and fast reporting ([NCSC phishing guidance](https://www.ncsc.gov.uk/guidance/phishing)).

**Borrow.** A respectful, non-technical tone, and a scope close to the Security and Devices courses. External facts in those courses can cite the NCSC where the owner's approved sources allow.

### B9. Workplace branching scenarios (Moore, Tucker)

**What they do.**
- Moore's method starts from the business goal and asks why people are not already doing the task. It plans endings first (one best, a few fair, some poor). It writes dialogue as quoted speech to expose stiff wording, and makes the common mistake appealing so learners experience its consequence ([Moore 2015](https://blog.cathy-moore.com/3-quick-tips-for-strong-scenarios/)). Her well-known example, *Connect with Haji Kamal*, casts the learner as a sergeant advising a lieutenant before a meeting with a local leader ([description](https://blog.cathy-moore.com/category/featured-scenarios/)).
- Tucker replaces "Incorrect" with what the other character does. In her example, the person being counselled frowns and says the goal sounds too hard. She adds a visible meter for an invisible factor (motivation), a coach character for novices, and direct coaching before any retry ([Tucker](https://www.christytuckerlearning.com/show-dont-tell-for-scenario-feedback/)).

**Borrow.** All of it fits the decision path layer. Consequence first, then a short coaching line that names the cue.

### B10. Embedded phishing training as an example of what not to do

**What it does** ([Ho et al. 2025](https://sysnet.ucsd.edu/~voelker/pubs/phishtrain-oakland25.pdf); [Lain et al. 2022](https://arxiv.org/abs/2112.07498)). A static page of advice appears after a click in a simulation. Many people close it at once. Interactive versions are completed less often, but people who complete them do better later.

**Lesson.** Advice pages after a mistake do not teach. Short, contextual practice with low friction and a clear end point stands a better chance, and success should be measured by behavior such as reporting, not by completion.

---

## Part C. Editorial craft

### C1. How strong explainers open

**Findings.**
- **An open question.** Curiosity is a feeling of deprivation that comes from noticing a gap between what one knows and what one wants to know ([Loewenstein 1994, *Psychological Bulletin*](https://stafforini.com/works/loewenstein-1994-psychology-curiosity-review/)). An opening creates that gap: a question the reader now wants answered ([Case 2017](https://blog.ncase.me/how-i-make-an-explorable-explanation/); Clark tool 31, "build your work around a key question", [Poynter quick list](https://emcrit.org/wp-content/uploads/2019/10/50-tipsPoynter.pdf)).
- **A small scene with tension.** Open Notebook advice, from the search summary because the page returned 403: a lede should give a taste and leave the reader wanting more. Ledes often work as mini-anecdotes that carry tension, mystery, surprise or challenge, and often start with a person or a striking detail ([Good Beginnings, 2015](https://www.theopennotebook.com/2015/07/14/good-beginnings/)).
- **Then the point.** After an anecdotal lede comes the nut graf, which ties the scene to the larger context and states the premise. Hart's preferred form is a short subject-verb-object theme statement ([Hart 2021, Nieman Storyboard](https://niemanstoryboard.org/nut-grafs-getting-to-the-heart-of-the-story/)).

**Use here.** A lesson opening has two beats: a concrete moment or question, then one or two lines that say why it matters to this person's work. The project register already bans opening every lesson with an explanatory paragraph ([register](../../production/register.md)).

### C2. Structure, pacing, tension, reveal

**Findings.**
- **Explanatory narrative** is a narrative line with frequent digressions into context, the classic New Yorker form (McPhee). It differs from a story narrative built on a protagonist, a complication, rising action, insight, climax and resolution. Hart warns against staying in the middle of the ladder of abstraction ([Hart 2011 interview](https://niemanstoryboard.org/2011/10/20/jack-hart-storycraft-narrative-nonfiction-interview/)).
- **Momentum, conflict, resolution.** Olson's And, But, Therefore template, credited to Trey Parker's habit of replacing "and" with "but" or "therefore" ([NCSE](https://ncse.ngo/and-therefore-randy-olson-and-art-science-storytelling-part-1)). Case uses the same idea to avoid "one damn thing after another" ([Case 2017](https://blog.ncase.me/how-i-make-an-explorable-explanation/)).
- **Clark's tools** ([Poynter quick 50](https://emcrit.org/wp-content/uploads/2019/10/50-tipsPoynter.pdf)):
  - 18: set the pace with sentence length.
  - 19: vary paragraph length.
  - 20: choose the number of elements on purpose.
  - 22: climb up and down the ladder of abstraction.
  - 28: put odd and interesting things next to each other.
  - 29: foreshadow.
  - 30: use internal cliffhangers; make readers wait.
  - 32: place gold coins along the path, especially in the middle.
  - 33: repeat with purpose.
  - 11: use shorter words and sentences at points of complexity.
  - 14: get the name of the dog, meaning the concrete detail.
- **Reveal.** Withhold the explanation until the learner has committed to a guess (B4) or felt the problem (B2).

**Use here.** Build a lesson as a line of action (a case, a decision, a discovery) with short digressions into the rule, not as a run of facts. Each step should answer the last with "but" or "therefore". Put the most interesting case in the middle, not only at the start.

### C3. Examples

**Findings.** Concrete, specific detail is the most repeated craft advice: the name of the dog, details that appeal to the senses (Clark 14), and scenes rather than abstract report (Hart 2011). Mixed positive and negative models aid transfer ([Grossman & Salas 2011](https://ftq.qc.ca/wp-content/uploads/sites/5/2019/04/Grossman_et_al-2011-International_Journal_of_Training_and_Development.pdf)). Contrasting similar cases helps discrimination ([Brunmair & Richter 2019](https://www.psychologie.uni-wuerzburg.de/fileadmin/06020400/2019/Brunmair_Richter_in_press__2019_META-ANALYSIS_OF_INTERLEAVED_LEARNING.pdf)).

**Use here.** An example needs who, when, what makes it hard, and one detail that only someone who does the job would know. That detail must come from the owner, not be invented (a project rule).

### C4. Transitions

**Inference from Case, Olson and Clark.** Transitions are logic, not ornament. "But" introduces the complication, "so" or "therefore" the consequence, "until" the turn. In short-line text the connective sits at the start of the line and does the work that commas and semicolons would do (Part D).

### C5. Endings

**Findings.** Open Notebook, from the search summary only (page 403): a kicker is the writer's last word to the reader. One common type comes full circle to the opening scene ([Good Endings, 2015](https://www.theopennotebook.com/2015/11/24/good-endings-how-to-write-a-kicker-your-editor-and-your-readers-will-love/)). Susan Orlean, via Nieman Storyboard, describes unlearning the summary wrap-up. She ends on a scene or an abrupt cut and leaves the meaning to the reader ([Armstrong 2026](https://niemanstoryboard.org/?p=16612)). Clark tool 39: write toward an ending that closes the circle of meaning.

**Use here.** The project register already replaces summary endings with a return to work: a tool, a step, or a question for one's manager. Craft suggests two more options. Come back to the opening case, now resolved. Or end on the action itself.

### C6. The tells of machine-written text

#### English

**Findings.** Wikipedia's editors keep a descriptive list of signs ([Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)). Each item is a sign, followed by the editing move that removes it.
- **Inflated significance** ("a testament to", "pivotal", "setting the stage"). Move: say what happened, plainly.
- **Shallow trailing -ing clauses** ("highlighting", "underscoring", "reflecting"). This matches Clark tool 6, "take it easy on the -ings". Move: cut the clause, or make it a separate sentence with a real claim.
- **Vague attribution** ("experts argue", "observers note"). Move: name the source, or cut the claim.
- **Formulaic conclusions about challenges and the future** ("despite these challenges"). Move: end on the case or the action.
- **A cluster of favoured words** ("delve", "crucial", "showcase", "tapestry", and "Additionally" at the start of sentences). Move: use the plain word.
- **Avoiding "is" and "has"** ("serves as", "stands as", "boasts"). Move: use "is".
- **Negative parallelism** ("not just X but Y"). Move: state Y.
- **The rule of three.** Move: choose the number of elements on purpose (Clark 20).
- **Hedges and disclaimers.** Move: state what is known and cite it, or cut.
- **Chatbot address to the user** ("I hope this helps"). Move: delete.
- **Title case, excess bold, section summaries.** Move: delete or restyle.

The page warns that these are observations, not rules. Human text shares them, and human judges do no better than chance. It also warns against treating the signs as the problem: removing them only makes text harder to detect without making it better.

**Inference (editor's observations, not from a cited source).** In training content specifically:
- Every block opens the same way.
- Every block ends on a moral.
- Rhetorical questions open the lesson ("Have you ever wondered").
- Generic people in generic places, with no time, stake or detail.
- Answer options built from one template, with the right answer the longest.
- Feedback that restates the correct option.
- Symmetric "on the one hand, on the other hand" balance.
- Emotional intensifiers ("truly", "incredibly").

Several of these are already banned habits in the project register.

#### Arabic

**Findings.**
- **Word-for-word translation** makes Arabic stiff and unnatural. Translators should understand the whole paragraph and rewrite it as if writing it themselves, split sentences where needed, and drop descriptors ([Microsoft Arabic style guide, sections 2.1 and 2.1.4](https://download.microsoft.com/download/5/6/d/56d1774f-ac3f-4ad9-80af-a6dfd5df419d/ara-sau-StyleGuide.pdf)).
- **Unnecessarily formal choices.** The same guide prefers أيضا over كذلك, التالي over اللاحق, and يمكنك over يتسنى لك.
- **Possessive pronouns.** Do not overuse them. Arabic sounds more natural with the definite article when the possessor is obvious (same guide, 4.1.13).
- **Internal passives** need a damma to avoid ambiguity (same guide). That matters here because the product bans tashkeel. **Inference:** prefer active verbs.
- **English influence on the passive.** A corpus study found English influence on the Arabic passive in translated scientific texts, and apparently also in original Arabic scientific texts ([Algahtani 2022, Leeds PhD](https://etheses.whiterose.ac.uk/31852/)).
- **The تم passive.** The construction with تم or يتم has grammaticalized into a passive auxiliary in Modern Standard Arabic ([Alasmari 2022, ASU thesis](https://keep.lib.asu.edu/system/files/c7/Alasmari_asu_0010N_21631.pdf)). It is a recognized feature of formal written registers.
- **Conjunctions.** Netflix's Arabic subtitle guide asks for Modern Standard Arabic only, clarity and naturalness, and repeated conjunctions rather than commas ([Netflix Arabic Timed Text Style Guide](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215517947)).
- **Tells are hard to pin down.** Arabic AI text can be linguistically correct yet carry Western rather than Arabic frames of reference (BBC Arabic, per a search summary; the page did not load). Detection vendors themselves say no single sign is conclusive ([Pangram, Arabic page](https://www.pangram.com/ar/signs-of-ai-writing)).

**Inference (editor's observations for the Arabic reviewer to confirm).** Patterns that make Arabic workplace text read as translated or machine-made, each with its fix:
- **Stock openers** (في ظل، في عالم اليوم، لا شك أن، تجدر الإشارة إلى، من الجدير بالذكر). Fix: start with the action or the case.
- **تم or قام بـ followed by a verbal noun** (تم إرسال، قام بمراجعة). Fix: use the verb itself, with the actor first (أرسل، راجع).
- **من قبل for the agent.** Fix: make the agent the subject.
- **يعد and يعتبر as fillers.** Fix: drop them or use هو.
- **بالإضافة إلى ذلك at line starts** (an echo of "Additionally"). Fix: use و or أيضا.
- **Triads of near-synonyms** (مهم وضروري وأساسي). Fix: keep one word.
- **حيث as a catch-all connector.** Fix: use لأن، ف، or a new line.
- **Every sentence opening with a noun** in the English pattern. Fix: use verbal sentences for actions.
- **Abstract nouns where a verb would do** (إجراء عملية التحقق). Fix: تحقق.

#### How editors remove the tells

Inference, combining the sources above.
1. **Delete test.** Remove each line in turn. If nothing is lost, it goes. The rubric already uses this test.
2. **Concretize.** Replace each abstraction with one detail, taken from the owner's material.
3. **Logic pass.** Replace "and then" links with "but" or "so", or cut the line.
4. **Count pass.** Look at every list of three and ask whether it should be one or two.
5. **Actor pass.** Make sure every sentence says who does what. In Arabic, use a verbal sentence with the actor first.
6. **Read aloud** (Clark 23). Rewrite anything you would not say to a colleague. Rubric dimension 16 already asks for this.
7. **End pass.** Cut the final moral line of each block.
8. **Do not polish only the surface.** If the thinking is generic, removing tells will not fix it ([Wikipedia caution](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)).

---

## Part D. Writing without punctuation: lines that read as prose

The product bans punctuation, so the line break is the only boundary. Four fields have thought hard about such boundaries: poetry, subtitling, plain language and research on reading.

### D1. What the fields say

- **Poetry lineation.**
  - Levertov treats the line break as a second, parallel kind of punctuation. It marks a slight pause of roughly half a comma, records the movement of thought, and changes intonation. She warns that arbitrary breaks give unwanted emphasis to weak words at the start of a line ([Levertov 1979, reprinted](https://paulenelson.com/on-the-function-of-the-line-by-denise-levertov/)).
  - Dana Levin names four effects of the break: drama (hesitation), silence (what goes unsaid), speed (long lines push forward, short lines stop the reader) and accrual (short lines build, then release) ([Levin 2014, poets.org](https://poets.org/text/where-it-breaks-drama-silence-speed-and-accrual)).
- **Subtitling.**
  - Guidelines, including the BBC's, keep linguistic units together on one line: article and noun, noun and adjective, first and last name, preposition and its phrase, conjunction and its clause, pronoun and verb, and the parts of a complex verb.
  - In an eye-tracking study, viewers strongly preferred syntactically segmented lines. A related study by the same authors found no comprehension difference but higher cognitive load for badly segmented subtitles ([Gerber-Morón & Szarkowska 2018, *Journal of Eye Movement Research*](https://www.mdpi.com/1995-8692/11/3/21)).
  - The BBC puts good timing and well-edited text ahead of perfect breaks, and prefers one sentence per caption ([summary](https://clevercast.com/bbc-subtitling-guidelines)).
  - Netflix's Arabic guide lists pairs that must not be split. It also asks for at most two lines, one line where possible, no lone word on the second line, a bottom-heavy shape and 42 characters per line ([Netflix Arabic guide](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215517947)).
- **Plain language.** One idea per sentence; long, complicated sentences often mean the writer is unsure of the point. One topic per paragraph. Vary paragraph length, and an occasional one-sentence paragraph is fine ([digital.gov plain language guide](https://digital.gov/guides/plain-language/writing/clear-short)).
- **Semantic line breaks.** A convention for source text: break after every sentence and after independent clauses, optionally after dependent clauses. It lets the structure of the text follow the structure of the thinking ([sembr.org](https://sembr.org/)).
- **Reading research on phrase-per-line text.** Visual-syntactic text formatting puts phrases and clauses on separate short lines. A within-teacher randomized study over a year found a *modest* benefit, only for middle-school students near or at grade level ([Tate et al. 2019, *Scientific Studies of Reading*](https://ies.ed.gov/ncee/wwc/Study/88755)). Larger claims come from the developers' own earlier work ([Walker et al.](https://faculty.washington.edu/farkas/TC510-Fall2011/Walker-VSTF-IPCC-07.pdf)), and an independent thesis found no significant difference ([UCT](https://humanities.uct.ac.za/media/251287)). **Inference:** short lines cut at phrase boundaries are at worst neutral for comprehension and may help some readers. Lines cut in the wrong places add load.

### D2. Why short lines read like a list, and how to stop it

**Inference from D1 and Part C.** Short-line prose turns into a list when:
1. Every line has the same length and the same grammar.
2. Every line starts with the same word.
3. Lines do not connect: each could be moved without loss.
4. Each line is a label or a noun phrase, not a sentence with a subject and a verb.
5. Line after line, there is no case, no actor and no time.

It reads as prose when:
1. **The lines carry a line of action.** Someone does something, something happens, the reader decides. This is Hart's narrative line with digressions.
2. **Connectives open the lines that turn.** In English: But, So, Then, Until, Unless, Because, Still. In Arabic: لكن، ف، ثم، حتى، إلا إذا، لأن، و. These replace commas, semicolons and colons. Netflix's Arabic rule to repeat conjunctions rather than use commas points the same way.
3. **Line length varies on purpose** (Clark 18; Levin's speed). Two longer lines then a short one gives emphasis. A one-word line is for rare emphasis only.
4. **The strong word ends the line** (Clark 2). Lines do not start with weak words such as "it" (Levertov).
5. **Blank lines group lines into short stanzas,** each doing one job. The blank line is a paragraph break, and the line break is a sentence end.
6. **Every line is a full sentence** with its actor and verb (Clark 1).

### D3. Line rules for this product

**Inference: practical rules drawn from D1 and D2. Test them on the real mobile width.**

1. **One sentence per line.** If a sentence would wrap on a phone, rewrite it as two sentences joined by a connective at the start of the second line. Do not let a sentence wrap mid-phrase. As a starting target, keep most lines within about one subtitle line: Netflix uses 42 characters for Arabic. Confirm against the real layout.
2. **Never split a unit that belongs together** if a line must wrap, or when deciding where one sentence ends and the next begins:
   - English: article and noun, adjective and noun, preposition and its object, verb and its particle, auxiliary and main verb, first and last name, a number and its noun.
   - Arabic, from Netflix: verb and subject, adjective and noun, مضاف and مضاف إليه, preposition and its noun, number and its counted noun, vocative particle and the person addressed, exception particle and what is excepted.
3. **Two to five lines per stanza,** then a blank line.
4. **Questions are recognizable without a question mark** if built with question words or inversion: Which, What, Who, When, Would you, and in Arabic هل، ما، ماذا، أي، كيف، متى، لماذا. Or phrase the prompt as an instruction: Choose, Mark, Put in order.
5. **Dialogue without quotation marks.** Put the speaker on one line and the words on the next, or let the interface carry the speech (a message card or chat bubble). Moore's advice to write dialogue as quoted speech to expose stiffness still applies while drafting. Remove the marks after.
6. **Numbers and symbols in words.** Write "percent", not the sign; in Arabic, في المئة. Avoid abbreviations that need dots.
7. **No tashkeel means choosing unambiguous words.** Where a word is ambiguous without marks, choose another word or another structure. Prefer active verbs to internal passives, which need a damma.

### D4. Before and after

**English: a list that reads as machine-made**
```
Phishing is a serious threat
Phishing emails can steal your data
Phishing can also cost the company money
Always be careful with emails
```
**English: the same idea as prose in lines**
```
The message says it is from your bank
It asks you to sign in before noon
That deadline is the part to stop on
A real bank can wait while you check
```
The second version has an actor and a case. It turns at line three, and it ends on the strong word. Its factual content (that pressure of time is a common lure) must still come from an approved source before use.

**Arabic: translated syntax**
```
تم إرسال رسالة إليك من قبل شخص يدعي أنه مديرك
ويجب عليك القيام بالتحقق من صحة الطلب
```
**Arabic: native lines**
```
وصلتك رسالة
يقول مرسلها إنه مديرك
ويطلب منك تحويلا اليوم
لكنك لم تسمع بهذا الطلب من قبل
فتحقق منه بطريق آخر تعرفه
```
The rewrite replaces تم, من قبل and القيام بـ with verbs whose actor comes first. Lines open with و، لكن، ف where the logic turns. The check through a second route follows the NCSC guidance ([NCSC](https://www.ncsc.gov.uk/guidance/phishing)). The company's own process must come from approved sources.

### D5. Arabic: natural Modern Standard Arabic for the workplace

**Findings and inferences combined. Each item says which it is.**
- **Register.** Modern Standard Arabic, without dialect, natural rather than literal (Netflix, finding). Plain everyday MSA words over formal ones (Microsoft's يمكنك over يتسنى لك, finding).
- **Write natively.** Draft the Arabic from the idea, not from the English sentence. Split and reorder freely (Microsoft 2.1.4, finding).
- **Actor first, verb first for actions.** Use active verbal sentences (inference, consistent with Algahtani's evidence of English pressure on the passive).
- **Possessives.** Use the definite article where the owner is obvious (Microsoft 4.1.13, finding). For example, write افتح البريد instead of افتح بريدك الإلكتروني الخاص بك.
- **Conjunctions.** Repeated و and ف carry the logic, which suits a no-punctuation rule (Netflix, finding).
- **Gendered address.** Arabic second-person forms are gendered. The course needs one consistent choice: the masculine as generic, alternating forms, or plural address. *Inference:* this is an editorial decision the owner should make once and record. I found no source for it in this research.

---

## Part E. From research to practice

### E1. Lesson personalities

Each personality has an objective it suits, a structure (beats), the blocks it uses, how feedback works, its evidence, when not to use it, and an example of structure and voice. The names are working names. Courses should not repeat a shape in two consecutive lessons ([register](../../production/register.md)).

---

#### 1. The investigation (التحقيق)

- **Suits:** telling apart similar things in the real world, such as a genuine message and a fake one, or a safe setting and an unsafe one.
- **Beats:**
  1. A case file arrives: two or three artifacts, at least one genuine.
  2. The learner examines them through the explorer and marks what makes them pause.
  3. The learner commits to a verdict.
  4. The reveal names each cue on the artifact itself.
  5. A second, different pair is mixed in.
  6. The lesson closes on the action to take when unsure, not on "spot them all".
- **Blocks:** image (artifact), explorer layer, question, details for optional depth, notice for the one rule, checklist to carry to work. The comparison layer suits pairs.
- **Feedback:** per cue, placed on the artifact (spatial contiguity). For a missed cue, show where it was. For a false alarm on the genuine artifact, explain what made it look suspicious and why it is fine.
- **Evidence:** interleaving similar categories (A6), signaling and spatial contiguity (A1), commit before reveal (B4), mixing genuine with fake (B7). Spotting alone has limited real-world effect (A11), hence the closing action.
- **Avoid when:** the content is a concept to understand, not a distinction to make.
- **Example (Security, phishing cues). The cue list must come from the approved source.**
```
Two messages arrived this morning
One of them is real
Open each one
Mark what makes you pause
```
```
وصلتك رسالتان هذا الصباح
إحداهما حقيقية
افتح كل رسالة
وحدد ما يجعلك تتوقف
```
Feedback on a missed cue:
```
You did not mark the address
The name is one you know
The address after it is not
That gap is the signal
```

---

#### 2. The decision path (مسار القرار)

- **Suits:** judgment under realistic pressure, where the right action competes with a tempting wrong one.
- **Beats:**
  1. A trigger event.
  2. Three or four decision points, each with options built from real mistakes.
  3. A consequence shown after each choice.
  4. A short coaching line.
  5. Endings planned first: one best, a few fair, some poor.
  6. Coaching before any retry.
- **Blocks:** branching scenario, decision path layer, notice for the rule once earned, acknowledgment if the lesson ends on a commitment.
- **Feedback:** the consequence first (intrinsic), then coaching (instructional) that names the cue. Immediate coaching for novices. No "correct" or "wrong" labels where the consequence speaks.
- **Evidence:** A9 (Clark's components, the simulation effect with scaffolding, Moore and Tucker practice), A11 (error management, realistic environment).
- **Avoid when:** there is only one sensible action. Then a worked example teaches faster.
- **Example (Security, verifying a request).** The second-channel principle comes from the NCSC. The company's verification route must come from the approved source.

Option chosen: reply to the same message to confirm.
```
Your reply goes back to the same sender
If the account is not real the answer will be yes
A real check uses a second route you already trust
```
```
ردك يعود إلى المرسل نفسه
وإن لم يكن الحساب حقيقيا فسيأتيك الجواب نعم
التحقق الحقيقي يمر بطريق آخر تثق به
```

---

#### 3. The working model (النموذج الذي يعمل أمامك)

- **Suits:** understanding how something works, so that the learner can predict what it will do in new cases.
- **Beats:**
  1. Pre-training: name the two to four parts.
  2. One part at a time, each with one small interaction.
  3. A prediction before each reveal.
  4. The parts assembled.
  5. A new case where the learner applies the model.
- **Blocks:** image or explorer for the parts, steps, question (prediction), details, rule card.
- **Feedback:** set the prediction beside the result, and explain the gap in two or three lines.
- **Evidence:** pre-training and segmenting (A1), prediction and self-explanation (B4), one idea per interaction (B3). Animation is not needed (A15).
- **Avoid when:** the learner needs a procedure, not a model. Use the workshop instead.
- **Example (AI at Work, why a tool can be confident and wrong).** The underlying fact is from NIST AI 600-1 (2024): generative models approximate the statistical patterns of their training data, so they can produce "confidently stated but erroneous or false content" ([NIST AI 600-1, PDF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf)).
```
The tool writes one word after another
Each word is the one it predicts should come next
That often gives correct text
It can also give text that sounds sure and is wrong
```
```
تكتب الأداة كلمة بعد كلمة
وكل كلمة هي ما تتوقع أن يأتي بعد ما سبقها
فيخرج النص صحيحا في أحيان كثيرة
ويخرج أحيانا واثقا وهو خطأ
```
Prediction prompt before the reveal:
```
You ask the tool about a report that does not exist
Choose what you expect it to do
```

---

#### 4. The discovery sequence (سلسلة الاكتشاف)

- **Suits:** changing a belief or building a principle from cases, where telling the rule first would make it sound obvious and forgettable.
- **Beats:**
  1. A puzzle that opens an information gap.
  2. Each step reveals one piece, joined by "but" and "therefore".
  3. The learner states the principle before seeing it (generative activity).
  4. The rule card gains a line.
- **Blocks:** question (prediction), details (the reveal), short text between reveals, rule card, comparison layer.
- **Feedback:** after each prediction, show what happened and the one fact that explains it.
- **Evidence:** curiosity as an information gap (C1), pre-questions and prediction (A4, B4), generative activity (A10). Desirable difficulty only with support (A7).
- **Avoid when:** learners lack the background to make a sensible guess. Unguided discovery fails (A15). Add a worked case first.
- **Example (Marketing Basics, a claim and its proof). The principle and any rule about claims must come from the approved source.**
```
Here are three ways to describe the same offer
Each one promises a little more than the last
Pick the one a customer would hold you to
```
```
هذه ثلاث طرق لوصف العرض نفسه
كل طريقة تعد بأكثر قليلا مما قبلها
اختر الطريقة التي سيحاسبك عليها العميل
```

---

#### 5. The story in frames (القصة في لقطات)

- **Suits:** the why behind a behavior. It makes a consequence felt and gives the rationale that supports internalization (A12).
- **Beats:**
  1. Five to eight image frames, each with one to three lines and one moment.
  2. The story pauses at the turning frame and asks what the learner would do.
  3. The story continues.
  4. One short line connects it to the learner's own day.
  5. The lesson ends on an action.
- **Blocks:** image sequence, text, question at the turn, acknowledgment or checklist at the end.
- **Feedback:** the next frames are the feedback. One coaching line follows if the learner chose differently from the story.
- **Evidence:** rationale and acknowledging feelings (A12), segmenting (A1). The story must carry the content, or it becomes a seductive detail (A14).
- **Avoid when:** the story is decoration. Then cut it.
- **Example (Devices, leaving a device unattended). The rule about locking must come from the approved source. The scene is an illustration, not a company incident.**
```
A work laptop on a cafe table
Its owner stands up to order
The screen is still open
What would you do before you stand up
```
```
حاسوب العمل على طاولة في مقهى
صاحبه يقوم ليطلب قهوته
والشاشة ما زالت مفتوحة
ماذا تفعل قبل أن تقوم
```

---

#### 6. The workshop (الورشة)

- **Suits:** producing something usable at work, such as a better request to an AI tool, a stronger passphrase, an honest rewrite of a claim, or a set-up step.
- **Beats:**
  1. A worked example with the reasoning visible.
  2. A partly done case (completion).
  3. The learner's own attempt.
  4. A self-check against a short checklist.
  5. The finished item to take away.
- **Blocks:** steps, the draft that improves as answers are chosen, checklist, file (template, if the owner supplies one), question.
- **Feedback:** the draft changes with each choice, so the learner sees the effect. One line names the criterion met or missed.
- **Evidence:** worked examples with fading (A3), generative activity (A10), opportunity to perform (A11).
- **Avoid when:** the learner has no realistic chance to use the product at work.
- **Example (AI at Work, a request that keeps work data out). What counts as confidential must come from the approved policy.**
```
This request names a client and pastes a price list
Choose the part to remove before you send it
```
```
هذا الطلب يذكر اسم عميل ويلصق قائمة أسعار
اختر ما تحذفه قبل أن ترسله
```

---

#### 7. The job simulation (المحاكاة)

- **Suits:** carrying out a procedure in an environment that looks like the real one, such as reporting a suspicious message or finding a setting.
- **Beats:**
  1. A realistic screen (a still image or a mock).
  2. The learner performs each step.
  3. Immediate feedback per step.
  4. A recovery step after a deliberate mistake (error management).
  5. A final run without hints.
- **Blocks:** image (mock screen), steps, channel map (which route to use), checklist, question.
- **Feedback:** immediate and directive for each step (Shute: procedural tasks and novices). Any error is framed as normal and recoverable, never blamed.
- **Evidence:** realistic training environments, where low fidelity can suffice (A11); error management (A11); the NCSC's no-blame reporting guidance (A11).
- **Avoid when:** the real interface differs across employees and the owner cannot supply an accurate one.
- **Example (Security, reporting after a mistake). The reporting route must come from the approved source.**
```
You typed your password on that page
It happens
What you do next matters more than the click
```
```
كتبت كلمة المرور في تلك الصفحة
هذا يحدث
وما تفعله الآن أهم من النقرة نفسها
```

---

#### 8. The mixed review (المراجعة المختلطة)

- **Suits:** consolidation across lessons, usually the last lesson of a course.
- **Beats:**
  1. New situations, not repeats.
  2. Topics mixed in random order.
  3. Each question draws on an earlier lesson's rule.
  4. An optional confidence choice before the answer.
  5. The completed rule card at the end.
- **Blocks:** question, branching scenario for one or two items, rule card.
- **Feedback:** elaborated, per option (A8). A confident wrong answer gets the clearest correction (hypercorrection).
- **Evidence:** testing effect (A4), interleaving (A6), spacing within the course (A5). The register's rule against four questions in a row, and its guess-proof design, apply here.
- **Avoid when:** the course is short enough that a review only repeats.
- **Example (Security, closing lesson).**
```
Six new situations from your week
Each one uses something from an earlier lesson
Before each answer choose how sure you are
```
```
ستة مواقف جديدة من أسبوعك
كل موقف يحتاج شيئا تعلمته في درس سابق
قبل كل إجابة اختر مدى ثقتك
```

### E2. Choosing a personality by objective

| If the objective is to | Use |
|---|---|
| Tell apart similar things | The investigation, with the comparison layer |
| Act well when the right move competes with a tempting one | The decision path |
| Understand how something works | The working model |
| Replace a belief or derive a principle | The discovery sequence |
| Feel why a behavior matters | The story in frames, kept short and tied to an action |
| Produce something usable | The workshop |
| Carry out a procedure in a real interface | The job simulation |
| Consolidate the whole course | The mixed review |

**Course rhythm.** Inference, aligned with the register.
- Open a course with a lesson that names the key parts (pre-training).
- Do not repeat a shape in consecutive lessons.
- Place the richest decision lesson in the middle (Clark's gold coins).
- Close with the mixed review.
- End each lesson with something to do at work.

### E3. The editor's checklist for every lesson

Apply it in order. Each item can be checked with a yes or a no.

**1. Objective and personality**
- [ ] The lesson objective is an observable act ("decides", "marks", "reports"), not "understands".
- [ ] The personality matches the objective, using E2.
- [ ] Its shape differs from the lesson before it.

**2. Opening**
- [ ] The first screen is a concrete moment, artifact or question, not a definition or an explanatory paragraph.
- [ ] Within two screens, one or two lines say why this matters to the learner's own work (rationale).
- [ ] No rhetorical question opener and no stock opener in either language.

**3. One idea at a time (coherence)**
- [ ] Each screen carries one idea, with its image beside it.
- [ ] Delete test: removing any block or line loses something.
- [ ] Every story element, character or image carries the content. If not, it is a seductive detail and goes.
- [ ] Optional depth sits in details. Core content is not hidden behind a tap.

**4. Thinking required**
- [ ] The learner must predict, decide, discriminate, order or explain at least once per segment.
- [ ] At least one task applies a rule to a new situation, not one already shown.
- [ ] Novices see a worked case before an unaided one. Support fades across the course.

**5. Questions and options**
- [ ] Each wrong option is a real mistake that someone makes, and the reviewer can say who and why.
- [ ] Options are similar in length and grammar. The right answer is not the longest.
- [ ] The question is recognizable as a question without a question mark (question word, inversion or instruction).

**6. Feedback**
- [ ] Each option has its own feedback: a verdict, the cue in the situation, the reason, and what to do instead.
- [ ] Two to four lines. No praise, scores or comparison with others.
- [ ] It does not restate the correct option.
- [ ] In scenarios, the consequence comes first and coaching follows. Coaching comes before any retry.

**7. Scenario realism**
- [ ] Who, when, and what makes it hard are stated, with a detail supplied by the owner.
- [ ] Endings are planned: best, fair, poor.
- [ ] Errors are treated as recoverable. Reporting after a mistake is shown as the right move.

**8. Interactivity earns its place**
- [ ] For each interaction you can name the thinking it requires.
- [ ] No interaction exists only to reveal text that could simply be shown.
- [ ] The lesson works on a phone over a slow connection, and every interaction has a keyboard and screen-reader path.

**9. Line craft**
- [ ] One sentence per line, with no sentence wrapping mid-phrase on a phone.
- [ ] No line splits a unit that belongs together (D3 lists for English and Arabic).
- [ ] Lines that turn begin with a connective. Line length varies on purpose.
- [ ] Stanzas of two to five lines, separated by blank lines.
- [ ] Read top to bottom, the lines form a line of action, not a list.

**10. Arabic naturalness**
- [ ] Written natively from the idea, not translated from the English line.
- [ ] Actor first, with active verbal sentences for actions. No تم or قام بـ followed by a verbal noun, and no من قبل for the agent.
- [ ] The definite article replaces possessive pronouns where the owner is obvious.
- [ ] Everyday MSA words; no dialect and no needless formality.
- [ ] No word is ambiguous without tashkeel.
- [ ] Gendered address follows the course's recorded choice.

**11. English naturalness**
- [ ] No contractions or possessive apostrophes; sentences are rebuilt rather than patched.
- [ ] Plain verbs ("is", "has", "check") rather than "serves as" or "ensures".
- [ ] Read aloud, it sounds like one colleague talking to another.

**12. Machine-writing sweep (both languages)**
- [ ] No inflated significance, vague attribution, trailing -ing analysis or negative parallelism. No reflexive triads.
- [ ] No moral line closing each block, and no "challenges and the future" ending.
- [ ] Openings and endings vary across the lesson's blocks.

**13. Facts and sources**
- [ ] Every company fact traces to an approved internal source.
- [ ] Every external fact traces to a cited, verified source.
- [ ] No situation, rule, cue list, result or person is invented.
- [ ] Course files pass `lint.py`. No punctuation, symbols, emoji or tashkeel in visible text.

**14. Ending and transfer**
- [ ] The lesson ends on an action at work, a return to the opening case, or a question for one's manager. It does not end on a summary.
- [ ] The lesson does not promise more than training can deliver (for example, never "you will spot every phish").

---

## Open questions for the owner

These came up in the research and are not mine to decide.

1. **Depicted artifacts.** An image of a message or a settings screen would show real punctuation, such as the symbols in an email address. Does the no-punctuation rule apply inside depicted artifacts, or only to the course's own text?
2. **Spaced review after a course.** The evidence favors review weeks later (A5, B5). Any such follow-up would be a product decision.
3. **Confidence choices.** Asking learners how sure they are before an answer supports the hypercorrection effect (A8). It adds one tap per question.
4. **Gendered address in Arabic.** One recorded choice for the course voice (D5).

---

## Sources

Learning science
- Mayer, R. E. (2023). Research-based principles for designing multimedia instruction. https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf
- Cromley, J. G., & Chen, R. (2025). A meta-analysis of Richard Mayer's multimedia learning research. https://par.nsf.gov/biblio/10637927
- Castro-Alonso, J. C., et al. (2021). Five strategies for optimizing instructional materials. https://pmc.ncbi.nlm.nih.gov/articles/7940870
- Sweller, J., van Merriënboer, J., & Paas, F. (2019). Cognitive architecture and instructional design: 20 years later. https://link.springer.com/article/10.1007/s10648-019-09465-5
- Kalyuga, S. (2007). Expertise reversal effect and its implications. https://www.uky.edu/~gmswan3/EDC608/Kalyuga2007_Article_ExpertiseReversalEffectAndItsI.pdf
- Kalyuga, S., Rikers, R., & Paas, F. (2012). https://link.springer.com/doi/10.1007/s10648-012-9195-x
- Salden, R., et al. (2010). Adaptive fading. https://link.springer.com/doi/10.1007/s11251-009-9107-8
- Pashler, H., et al. (2007). Organizing Instruction and Study to Improve Student Learning (IES). https://ies.ed.gov/ncee/WWC/Docs/PracticeGuide/20072004.pdf
- Adesope, O., Trevisan, D., & Sundararajan, N. (2017). Rethinking the use of tests. https://education.wsu.edu/documents/2018/01/rethinking-use-tests.pdf/
- Yang, C., et al. (2021). Testing (quizzing) boosts classroom learning. https://scholars.hkbu.edu.hk/en/publications/testing-quizzing-boosts-classroom-learning-a-systematic-and-meta-
- Bjork, E. L., & Bjork, R. A. (2011). Making things hard on yourself, but in a good way. https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/04/EBjork_RBjork_2011.pdf
- Roediger, H. L., & Marsh, E. J. (2005). https://scholars.duke.edu/publication/677292
- Butler, A. C., & Roediger, H. L. (2008). https://pubmed.ncbi.nlm.nih.gov/18491500/
- Cepeda, N. J., et al. (2006). Distributed practice in verbal recall tasks. https://www.yorku.ca/ncepeda/publications/CPVWR2006.html
- Kerfoot, B. P., et al. (2007). Spaced education. https://pubmed.ncbi.nlm.nih.gov/17209889/ and (2012) https://pubmed.ncbi.nlm.nih.gov/22664558/
- Brunmair, M., & Richter, T. (2019). Similarity matters. https://www.psychologie.uni-wuerzburg.de/fileadmin/06020400/2019/Brunmair_Richter_in_press__2019_META-ANALYSIS_OF_INTERLEAVED_LEARNING.pdf
- Wisniewski, B., Zierer, K., & Hattie, J. (2020). The power of feedback revisited. https://www.frontiersin.org/articles/10.3389/fpsyg.2019.03087/full
- Shute, V. J. (2008). Focus on formative feedback. https://myweb.fsu.edu/vshute/pdf/shute%202008_b.pdf
- Van der Kleij, F., Feskens, R., & Eggen, T. (2015). https://people.acer.org/en/publications/effects-of-feedback-in-a-computer-based-learning-environment-on-s/
- Butterfield, B., & Metcalfe, J. hypercorrection: https://pmc.ncbi.nlm.nih.gov/articles/PMC3079415 and https://pubmed.ncbi.nlm.nih.gov/21989771/
- Clark, R. C. Scenario-Based e-Learning. https://www.oreilly.com/library/view/scenario-based-e-learning-evidence-based/9781118416457/ and review https://journals.uair.arizona.edu/index.php/itet/article/download/17915/17634
- Chernikova, O., et al. (2020). Simulation-based learning in higher education. https://epub.ub.uni-muenchen.de/84298/
- Wouters, P., et al. (2013). Serious games meta-analysis. https://research.tue.nl/p/en/research-outputs/a-meta-analysis-of-the-cognitive-and-motivational-effects-of-seri
- Chi, M. T. H., & Wylie, R. (2014). ICAP. https://csi.asu.edu/wp-content/uploads/2018/01/ChiWylie2014ICAP.pdf ; critique: https://www.nature.com/articles/s41539-023-00197-4.pdf
- Blume, B. D., et al. (2010). Transfer of training. https://bohrium.dp.tech/paper/arxiv/811150895751364610
- Grossman, R., & Salas, E. (2011). The transfer of training: what really matters. https://ftq.qc.ca/wp-content/uploads/sites/5/2019/04/Grossman_et_al-2011-International_Journal_of_Training_and_Development.pdf
- Ho, G., et al. (2025). Understanding the efficacy of phishing training in practice. https://sysnet.ucsd.edu/~voelker/pubs/phishtrain-oakland25.pdf
- Lain, D., Kostiainen, K., & Čapkun, S. (2022). https://arxiv.org/abs/2112.07498
- Rozema, A. T., & Davis, J. C. (2025). https://arxiv.org/abs/2506.19899
- NCSC. Phishing attacks: defending your organisation. https://www.ncsc.gov.uk/guidance/phishing
- Ryan, R. M., & Deci, E. L. (2000). https://pubmed.ncbi.nlm.nih.gov/11392867/
- Deci, E. L., et al. (1994). Facilitating internalization. https://link.springer.com/doi/10.1007/BF00991650
- Monib, W. K., et al. (2024). Microlearning beyond boundaries. https://pmc.ncbi.nlm.nih.gov/articles/PMC11774797/
- Sundararajan, N., & Adesope, O. (2020), press summary. https://news.wsu.edu/2020/03/19/seductive-details-inhibit-learning/
- Karich, A., Burns, M., & Maki, K. (2014). Learner control. https://experts.umn.edu/en/publications/updated-meta-analysis-of-learner-control-within-educational-techn/fingerprints/
- Alfieri, L., et al. (2011). Discovery learning. https://www.fisme.science.uu.nl/publicaties/literatuur/2011_alfieri_discovery_learning.pdf
- Tversky, B., Morrison, J. B., & Bétrancourt, M. (2002). Animation: can it facilitate? https://hci.stanford.edu/courses/cs448b/papers/Tversky_AnimationFacilitate_IJHCS02.pdf
- NIST (2024). AI 600-1 Generative AI Profile. https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf

Implementations
- Victor, B. (2011). Explorable Explanations. http://worrydream.com/ExplorableExplanations/
- Case, N. (2017). How I make an explorable explanation. https://blog.ncase.me/how-i-make-an-explorable-explanation/
- Ciechanowski, B. (2022). Mechanical Watch. https://ciechanow.ski/mechanical-watch/
- Hohman, F., et al. (2020). Communicating with interactive articles. https://distill.pub/2020/communicating-with-interactive-articles/
- Kim, Y.-S., Reinecke, K., & Hullman, J. (2017). Explaining the gap. https://idl.uw.edu/papers/explaining-the-gap
- Matuschak, A., & Nielsen, M. (2019). How can we develop transformative tools for thought? https://numinous.productions/ttft/
- Jigsaw phishing quiz coverage. https://inc.com/minda-zetlin/google-jigsaw-phishing-quiz-cybersecurity-fake-emails.html ; https://vice.com/en/article/google-jigsaw-phishing-quiz
- NCSC Top Tips for Staff. https://www.ncsc.gov.uk/information/top-tips-for-staff
- Moore, C. (2015). 3 quick tips for strong scenarios. https://blog.cathy-moore.com/3-quick-tips-for-strong-scenarios/
- Tucker, C. Show, don't tell for scenario feedback. https://www.christytuckerlearning.com/show-dont-tell-for-scenario-feedback/ ; Feedback in branching scenarios. https://christytuckerlearning.com/feedback-in-branching-scenarios-what-works-for-novices-experts-and-everyone/

Editorial craft and machine-writing tells
- Loewenstein, G. (1994). The psychology of curiosity. https://stafforini.com/works/loewenstein-1994-psychology-curiosity-review/
- The Open Notebook, Good Beginnings (2015) https://www.theopennotebook.com/2015/07/14/good-beginnings/ and Good Endings (2015) https://www.theopennotebook.com/2015/11/24/good-endings-how-to-write-a-kicker-your-editor-and-your-readers-will-love/ (both returned 403; summaries only)
- Hart, J. (2021). Nut grafs. https://niemanstoryboard.org/nut-grafs-getting-to-the-heart-of-the-story/ ; (2011) interview https://niemanstoryboard.org/2011/10/20/jack-hart-storycraft-narrative-nonfiction-interview/
- Armstrong, M. (2026). How to end a story. https://niemanstoryboard.org/?p=16612
- Clark, R. P. Quick 50 writing tools. https://emcrit.org/wp-content/uploads/2019/10/50-tipsPoynter.pdf ; If I were a carpenter (2002) https://poynter.org/?p=1812
- Olson, R. ABT. https://ncse.ngo/and-therefore-randy-olson-and-art-science-storytelling-part-1
- Wikipedia: Signs of AI writing. https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- Microsoft Arabic localization style guide. https://download.microsoft.com/download/5/6/d/56d1774f-ac3f-4ad9-80af-a6dfd5df419d/ara-sau-StyleGuide.pdf
- Algahtani, H. (2022). English influence on the Arabic passive. https://etheses.whiterose.ac.uk/31852/
- Alasmari (2022). The periphrastic passive in MSA. https://keep.lib.asu.edu/system/files/c7/Alasmari_asu_0010N_21631.pdf
- Pangram, Arabic signs page (vendor source, cited for its caution only). https://www.pangram.com/ar/signs-of-ai-writing

Line breaks and plain language
- Levertov, D. (1979). On the function of the line. https://paulenelson.com/on-the-function-of-the-line-by-denise-levertov/
- Levin, D. (2014). Where it breaks. https://poets.org/text/where-it-breaks-drama-silence-speed-and-accrual
- Gerber-Morón, O., & Szarkowska, A. (2018). Line breaks in subtitling. https://www.mdpi.com/1995-8692/11/3/21
- BBC subtitling summary. https://clevercast.com/bbc-subtitling-guidelines
- Netflix Arabic Timed Text Style Guide. https://partnerhelp.netflixstudios.com/hc/en-us/articles/215517947
- digital.gov plain language: write short sentences. https://digital.gov/guides/plain-language/writing/clear-short
- Semantic line breaks. https://sembr.org/
- Tate, T., et al. (2019). Visual-syntactic text format. https://ies.ed.gov/ncee/wwc/Study/88755 ; Walker et al. https://faculty.washington.edu/farkas/TC510-Fall2011/Walker-VSTF-IPCC-07.pdf ; UCT thesis https://humanities.uct.ac.za/media/251287
