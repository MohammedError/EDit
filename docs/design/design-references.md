# Design references

Researched on 2026-12-06 before any interface work. These are the qualities we borrow, not looks we copy. Nothing here is reproduced: no layouts, assets, typefaces or wording from these products appear in ours.

## 1. GOV.UK Design System: question pages

<https://design-system.service.gov.uk/patterns/question-pages/> (read in full)

- **What works.** It is the most tested pattern there is for asking ordinary people for information. Every page has:
  - a back link
  - one heading that *is* the question
  - one "Continue" button
- **Principles stated on the page:**
  - Start with one question per page, and use the label or legend as the page heading so screen readers hear it once.
  - Only ask for information you really need, and never twice in one journey.
  - Don't break the browser back button. For one-time actions, show a sensible message instead of allowing a repeat.
  - Test without a progress indicator first. If one is needed, use a simple "Question 3 of 4" form. Avoid step lists that show every step at once: they go unnoticed, take space, scale badly on phones and confuse some users.
  - Never mark mandatory fields with asterisks.
- **What to avoid copying.** The government visual identity: blue/black/yellow, the crown, its typeface.
- **Adaptation:**
  - Name, email and code are each one screen, with the label as the heading.
  - Each scene is one idea.
  - A visible back control plus a working browser/Android back button (we push a history entry per step).
  - "Continue" (متابعة) is the primary label, aligned to the start of the line (right in Arabic).
  - The progress indicator is a simple "2 of 5" with a thin line, never a step list.

## 2. Apple Human Interface Guidelines

<https://developer.apple.com/design/human-interface-guidelines/>

- **What works.**
  - Hierarchy comes from type size and weight, not from boxes.
  - Generous touch targets.
  - Motion explains change instead of decorating it.
  - Respect for system settings such as text size and Reduce Motion.
- **Principles:**
  - clarity
  - content first
  - consistent placement of primary actions
  - minimum comfortable touch target (44 × 44 pt)
  - animation that is brief, purposeful and optional
- **What to avoid.** Copying iOS chrome (navigation bars, SF Symbols, system blur) into a web page that is not iOS.
- **Adaptation:**
  - 52 px primary buttons and 48 px minimum targets, above WCAG 2.2's 24 px minimum.
  - Type-driven hierarchy.
  - Screen transitions of 200–320 ms that are removed under `prefers-reduced-motion`.
  - Sizes in `rem`, so browser text size settings scale everything.

## 3. Apple (product marketing pages)

<https://www.apple.com/>

- **What works.** One message per screen-height, stated in a short, confident headline with plenty of space around it. Copy is cut until each sentence carries weight.
- **Principles:**
  - one idea at a time
  - restraint
  - large type for the single thing that matters
  - specificity over adjectives
- **What to avoid:**
  - product photography and spectacle
  - scroll-jacking
  - very long pages
  - their typefaces and layouts
- **Adaptation.** Each scene opens with a one-line headline in large type ("Urgency is a warning sign, not an instruction."), then at most two short paragraphs. No marketing superlatives.

## 4. Aesop

<https://www.aesop.com/> (viewed)

- **What works.** Warm, quiet editorial restraint:
  - off-white and muted tones
  - typography doing the work
  - hairline rules instead of boxes
  - thin, rectangular controls
  - copy written with care

  It feels considered without being loud.
- **Principles:**
  - a limited, warm palette
  - whitespace as a material
  - text set like a printed page
  - no visual noise
- **What to avoid:**
  - large atmospheric photography
  - the retail grid and carousels
  - brand-specific serif type
  - low-contrast grey text (several small texts would fail AA)
- **Adaptation:**
  - An ivory paper background (#F7F3EC) with near-black ink.
  - Content set directly on the page with hairline dividers, not in cards.
  - Rectangular controls with a 4 px radius.
  - The certificate treated like a printed object.
  - Contrast raised to AA everywhere, with secondary text at 5.1:1 or more.

## 5. Linear

<https://linear.app/> (viewed)

- **What works.** Precision and consistency:
  - tight, well-tuned type
  - one accent colour
  - subtle borders
  - motion that is fast and quiet
  - keyboard-first interaction

  Every state is designed.
- **Principles:**
  - systematic tokens
  - restraint with colour
  - speed as a feature
  - every state accounted for: loading, empty, error, disabled
- **What to avoid:**
  - the dark, product-tool aesthetic
  - dense information layouts
  - developer-tool tone
- **Adaptation:**
  - One accent (plum) used only for actions and the progress line.
  - A full token set.
  - Designed states for loading, error, rate-limited, expired code, offline and backend-unavailable.
  - Instant feedback on answers.

## 6. Stripe (Checkout and product pages)

<https://stripe.com/> (viewed)

- **What works:**
  - Forms that feel trustworthy: clear labels, inline validation at the right moment, specific error messages.
  - Primary actions that are unmistakable.
  - Payment-grade attention to detail in small copy.
- **Principles:**
  - trust through clarity
  - errors that say what to do
  - focus states that are visible
  - no surprises in sensitive steps
- **What to avoid:**
  - the animated gradient backgrounds on the homepage, which are exactly the SaaS cliché we reject
  - logo walls
  - dense marketing copy
- **Adaptation:**
  - Email and code screens with specific, calm errors ("That code has expired. We can send a new one.").
  - Code entry that accepts paste and auto-advances.
  - No account enumeration: the same message whether or not the address is on the roster.

## Summary of what we take

| From | We take | We leave |
|---|---|---|
| GOV.UK | One question per page, back link, "Continue", simple progress, honest errors | Government identity |
| Apple HIG | Type hierarchy, touch targets, reduced motion | iOS chrome |
| Apple marketing | One idea per screen, short confident headlines | Spectacle, scroll effects |
| Aesop | Warm ivory palette, hairlines not cards, editorial calm | Low-contrast text, retail patterns |
| Linear | Tokens, single accent, every state designed | Dark tool UI, density |
| Stripe | Trustworthy forms, specific errors, visible focus | Gradients, logo walls |
