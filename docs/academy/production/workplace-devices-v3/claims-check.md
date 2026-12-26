# Claim check: Using and Caring for Work Devices, version 3

Stage 7 (claim mode) for `docs/academy/programs/workplace_devices_v3.py`, done by the source verifier on
26 December 2026. I did not write the course and did not change it.

Method:
- I extracted every visible line of v3 and v2 and compared them. Only lines that are new or changed in v3 are checked
  here. Scored items keep the facts checked for v2 (`../workplace-devices-v2/review-1.md`, `review-2.md`); their reworded
  right feedback is in row 62.
- I used the writer's ledger (`claims.md`) only to find where a line is meant to come from, never as proof.
- I opened these pages again on 26 December 2026 and took the excerpts below from them: S3 (HSE work routine and
  breaks), S7 (OSHA positions), S14 (Health Canada), S20 (CISA physical security), S21 (NCSC advice for end users). The
  other lines use the pack excerpts of 24 December 2026.
- Internal documents: `docs/private/internal-sources/` does not exist, so no company fact is supported.
- The reviewers flagged lesson 2 on short frequent breaks. Rows 15 to 20 check it against the reopened HSE page.

Verdicts: 62 claims checked. 60 supported, 2 partly supported, 0 unsupported, 0 out of date.

## Ledger

| # | Where | Claim as written (English side) | Source | Excerpt (word for word, at most two lines) | Verdict |
|---|---|---|---|---|---|
| 1 | L1 text | A badly set up desk can give you neck and back pain and tired eyes | S1 | "can lead to pain in necks, shoulders, backs, arms, wrists and hands as well as fatigue and eye strain." (pack) | supported |
| 2 | L1 steps | The seat supports the thighs and the backrest the lower back | S2 | "Back of the seat provides good lower back support" (pack) | supported |
| 3 | L1 steps | A footrest if your feet do not reach the floor | S7 | "Feet are fully supported by the floor or a footrest may be used if the desk height is not adjustable." | supported |
| 4 | L1 steps | Keyboard just below elbow height, mouse in line with the elbow, shoulders relaxed | S2, S7 | "Keyboard just below elbow height" / "Mouse in line with elbow" (pack) | supported |
| 5 | L1 steps | Top of the screen level with your eyes | S2 | "Top of screen level with eyes, about an arm's length away" (pack) | supported |
| 6 | L1 steps | About as far away as your outstretched arm | S2 | as row 5 | supported |
| 7 | L1 steps | Screen and keyboard straight in front so the back does not twist | S2 | "Screen and keyboard central - don't twist your back" (pack) | supported |
| 8 | L1 steps | On a laptop raise the screen and use a separate keyboard and mouse | S2 | "Keyboard and mouse separate from the laptop so screen can be elevated on a laptop riser or similar" (pack) | supported |
| 9 | L1 P1 right | His head comes up with the screen and his hands stay close to elbow height | S2 | as rows 4 and 8 | supported |
| 10 | L1 P1 wrong | Farther away is just as low; moving closer loses the backrest | S2 | as rows 2 and 5 | supported (read from the stated set-up) |
| 11 | L1 reveal | On a laptop screen and keyboard are one piece, so it needs a separate keyboard and a riser or something like it | S2 | as row 8 | supported |
| 12 | L1 P2 right | Lower the screen, adjust the chair, use a footrest if the feet still do not reach | S2, S7 | as rows 3 and 5 | supported |
| 13 | L1 P2 wrong | Head tipped up and feet hanging; raising the chair takes the feet further from the floor | S2, S7 | as rows 3 and 5 | supported (read from the stated set-up) |
| 14 | L1 text | A desk is set up for whoever sits at it today; ask your manager about a riser, keyboard or footrest | gap G2 | equipment is a company matter | supported (no company fact stated) |
| 15 | L2 text 1 | Holding the same position for a long time is not healthy however good it is | S7 | "sitting still for prolonged periods is not healthy." (the page applies this to any posture, even a good one) | supported |
| 16 | L2 P1 right | Short breaks taken often interrupt the sitting before it runs long | S3, S7 | "Take short breaks often, rather than longer ones less often." | supported. S3 gives no reason; the line is an inference from S3 with S7 (row 15) and does not credit HSE with it |
| 17 | L2 P1 wrong | Even when the minutes add up to about the same, short breaks taken often do more good than long ones taken rarely | S3 | "For example 5 to 10 minutes every hour is better than 20 minutes every 2 hours." | supported. In the HSE example the frequent breaks total the same or less, so "about the same" says no more than the source |
| 18 | L2 reveal | The minutes are only an example and not a limit; what you need depends on the work | S3 | "There is no legal guidance about how long and how often breaks should be for DSE work." / "It depends on the kind of work you are doing." | supported |
| 19 | L2 P2 right | A call made standing breaks up two hours of sitting without losing work time | S3, S7 | "In most jobs it is possible to stop DSE work to do other tasks, such as going to meetings or making phone calls." | supported |
| 20 | L2 P2 wrong | One long rest at the end does less good than short breaks along the way | S3 | as row 16 | supported |
| 21 | L2 P2 wrong | Closing your eyes in your seat: you have not moved | S3 | "Breaks or changes of activity should allow users to get up from their workstations and move around" | supported |
| 22 | L2 reveal | A change of activity counts; the best kind gets you up or changes your position; take a call standing or read away from the desk | S3, S7 | "or at least stretch and change posture." / "Perform some of your tasks in standing: computing, reading, phone, meetings." | supported |
| 23 | L2 text | Look at something far away; long spells at a screen tire the eyes without lasting harm | S8, S4 | "DSE work does not cause permanent damage to eyes." (pack) | supported |
| 24 | L2 text | For your body the best position is the next one | S7 | "You should change your working position frequently throughout the day" | supported (a restatement of S7, not a quotation; the phrase is not on the page) |
| 25 | L3 | Once you are asleep nobody watches the charging; unplug once full | S12, S10 | "you should not charge your battery while you are asleep or away from home." / "Unplug the charger once the battery is fully charged." (pack) | supported |
| 26 | L3 P1 | A pillow and a bed trap heat around the battery and can make the phone overheat | S14 | "away from soft surfaces, like a couch or bed, that can trap heat around the battery and cause the device to overheat" | supported |
| 27 | L3 P1 | Fake chargers can cause fires and injuries | S10 | "Counterfeit electrical chargers can be deadly – many fail to meet UK safety regulations leading to fires and injury." (pack) | supported |
| 28 | L3 P1 right feedback and L3 P2 second option feedback (English) | Nobody knows who made the stall charger | S10 | "always choose a branded, genuine product from a supplier you can trust." (pack) | **partly supported**: the Arabic says «لا تعرف من صنعه» (you do not know); the English "nobody knows" says more |
| 29 | L3 P1 | The mattress is still a soft surface that traps heat | S14 | as row 26 | supported |
| 30 | L3 reveal | Leaving a battery in direct sun or in a hot car is a fire risk too | S13 | "Don't put lithium-ion batteries in direct sunlight or keep them in hot cars. This is a fire risk." (pack) | supported |
| 31 | L3 P2 right | A genuine charger or one the maker approves, from a shop you know sells the genuine product | S10, S18, S14 | "Use the charger that came with your device." | supported |
| 32 | L3 P2 third option feedback | The charger was made for another laptop and the maker of yours has not approved it | S10, S14, S15, S18 | "Always use the charger that comes with the device or one approved by the manufacturer." (pack, S18) | **partly supported**: the sources say to use the device charger or one the maker approves; none says a charger for a different laptop is unapproved, and some makers approve one charger for several models |
| 33 | L3 notice | At home charge where you can see the device and unplug it when you sleep or go out | S12, S16 | as row 25; "Never leave any lithium-ion powered devices unattended while charging" (pack) | supported (office charging is gap G6 and is not stated) |
| 34 | L4 scenes | Hissing and strong heat are warning signs | S12, S13 | "making a hissing or cracking sound"; "feeling extremely hot to touch" (pack) | supported |
| 35 | L4 scenes | The sign means stop from the first moment and not after saving | S12, S15 | "Don't use or charge your device if you notice the battery:" (pack) | supported |
| 36 | L4 scenes | Stop working on it, turn it off and unplug it | S11, S10 | "immediately turn off the device and unplug it from the power source." (pack) | supported |
| 37 | L4 scenes | Unplugging alone leaves it running on the battery | S12 | as row 35 | supported |
| 38 | L4 scenes | Do not press a battery showing a sign; a light press is still a press | S10, S14 | "Do not throw, modify or tamper with them." | supported (the v2 rule, KM23) |
| 39 | L4 scenes | Report it; your company decides what happens to the device | gaps G1, G7 | the route and disposal are company matters | supported (no company fact stated) |
| 40 | L4 scenes | A device that showed a sign does not go back into use or onto a charger | S12 | "if you suspect it is damaged it should be recycled and should not be used or charged." (pack) | supported |
| 41 | L4 text | Other signs: swelling until the case bulges, unusual smell, cracking, leaking, change of shape or colour | S11, S12, S13 | "Stop using lithium-ion batteries if you notice an odor, change in color, too much heat, change in shape," (pack) | supported |
| 42 | L4 text | Any one sign is enough to stop using and charging | S12 | as row 35 | supported |
| 43 | L4 steps | Do not throw it away with ordinary rubbish | S13 | "Don't put lithium-ion batteries in the trash." (pack) | supported |
| 44 | L4 notice | Smoke or flames: get out, warn the people around you, call 911 or 998, do not fight it | S12, S11, S19 | "Do not try to extinguish the fire yourself." / "Call us 911 or 998" (pack) | supported (the warning line comes from v2) |
| 45 | L5 P1 | A screen lock protects the screen but does not stop anyone taking the device | S20 | "it may be tempting to leave your device momentarily, but it is crucial that you take it with you." | supported |
| 46 | L5 text | In a public place it is tempting to leave it for a moment; take it with you | S20 | as row 45 | supported |
| 47 | L5 P2 | Cars are easy to break into and devices are often stolen from them | S20 | "Devices are also commonly stolen when people leave them in cars or hotel rooms, which can be easily broken into." | supported |
| 48 | L5 P2 | Out of sight in the boot is still in the car | S20 | "Leave your devices unattended, including in a car or hotel room." (do not list) | supported |
| 49 | L5 P2 | A hot car is a fire risk for the battery | S13 | as row 30 | supported |
| 50 | L5 notice | Lock the screen however short the break; take the device with you away from the office; not in a car or hotel room | S20 | "even if you only step away from the screen for a few minutes" | supported |
| 51 | L6 P1 and reveal | The sooner a loss is reported the more can be done to protect the data | S21 | "The faster you get in contact, the better - there is more that can be done to prevent information being accessed." | supported (page dated 2016) |
| 52 | L6 P1 | A number found online may not be how your company takes reports | gap G1 | the route is a company matter | supported (reasoning, no route named) |
| 53 | L6 P1 | If your manager is away from the phone the report waits | gap G1 | as row 52 | supported (reasoning) |
| 54 | L6 P2 | New passwords shut out whoever finds the laptop | S20 | "You will need to immediately reset these account passwords" | supported |
| 55 | L6 P2 | Erasing a work device is a decision your company makes and does not replace telling them | S26, gap G4 | the v2 line "On a work device your company decides how erasing and backups are done" | supported (carried from v2) |
| 56 | L6 reveal | Erasing remotely and keeping backups limit the harm; on a work device the company decides how | S20, S26 | "For many mobile devices, you can perform a remote factory reset, which overwrites your data from the device." / "You should regularly back up your computers or mobile devices" | supported |
| 57 | L7 P1 | A table gives a better position and a hard surface to charge on | S2, S17, S18 | "Charge any lithium-ion battery device on a hard surface—never on your bed, couch, or under a pillow." (pack) | supported |
| 58 | L7 P1 | A cushion or sofa is a soft surface that traps heat while charging | S14 | as row 26 | supported |
| 59 | L7 P2 | Even in the office an open screen is there for anyone who walks past; locking solves it | S20 | as row 50 | supported |
| 60 | L7 P3 | The glove box only keeps the sun off a battery left in a hot car | S13 | as row 30 | supported |
| 61 | L7 P4 | A long rare break does less good than short frequent ones; a new task on the same screen keeps you in one position | S3, S7 | as rows 15 and 16 | supported |
| 62 | L8 ت3 to ت7 right feedback | Reworded lines (sitting broken up many times; hard table and awake to unplug; phone not covered; a lifting cover can mean swelling; the lock protects the screen) | S3, S17, S18, S12, S10, S11, S20 | as rows 16, 25, 41 and 50 | supported |

## Company facts

No line states a reporting route, equipment the company provides, a lock time, a backup method, an evacuation procedure
or a rule on charging at work. Each stays a question for the manager (gaps G1 to G10). The manager in the L3 P2 situation
who asks for a receipt is part of a hypothetical and states no procedure.

## What must change

1. Row 32, L3 P2, third option feedback, second line.
   - Replace with: «لكن الشاحن صنع لحاسوب آخر ولا تعرف هل يعتمده صانع حاسوبك» / "But the charger was made for another laptop and you do not know whether the maker of yours approves it"
2. Row 28, English only, to match the Arabic.
   - L3 P1 right feedback, first line: "You do not know who made the stall charger"
   - L3 P2 second option feedback, second line: "But you do not know who made a stall charger"
