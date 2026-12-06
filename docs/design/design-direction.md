# Design direction

> **Superseded on 2026-12-06** by [art-direction.md](art-direction.md) ("Margin notes"). This page records the
> earlier exploration and is kept for history; the product no longer uses this palette or these fonts.

Two materially different directions were explored for the same three screens: Welcome, a scene, and the certificate. A side-by-side mockup is in [`mockups/directions.html`](mockups/directions.html), with a screenshot in `mockups/directions.png`.

## Direction A: "Editorial Ivory" (chosen)

**Idea.** A calm printed page. The experience reads like a well-edited note from a thoughtful colleague, not an app.

- **Background and layout:**
  - Warm ivory paper with near-black ink.
  - Content sits directly on the page, separated by hairlines and whitespace.
  - No cards, no shadows, no gradients.
- **Colour:**
  - One accent, plum (#4B2142), reserved for actions and the progress line.
  - Gold (#A3804D) appears only as fine rules and on the certificate.
- **Type:**
  - Large, confident headlines, one per screen.
  - Body text at 17 px in a single reading column.
- **Situations** are set as realistic artefacts (an email, a message, a call), drawn with type and hairlines.
- **The celebration** is the only dark moment: deep plum with an ivory ring that draws itself, then the certificate.

## Direction B: "Night Plum"

**Idea.** An immersive, cinematic journey.

- Deep plum backgrounds throughout.
- Each scene is a full-bleed "chapter" with large gold numerals.
- Situations float on frosted panels.
- Motion carries the story: slow cross-fades, parallax on the artefacts, an animated light sweep across the headline.

## Comparison

| Criterion | A: Editorial Ivory | B: Night Plum |
|---|---|---|
| Arabic readability | Dark ink on ivory. Body contrast 16:1, secondary 8.8:1 / 5.1:1. Comfortable for long Arabic lines. | Light text on dark is harder for long Arabic passages. Muted text struggles to reach AA without looking grey-on-grey. |
| Office and phone conditions | Works on bright office screens and in daylight. | Lower readability in bright rooms, and harsh at night on full brightness. |
| Time to understand | Immediate: one headline, one action. | Slower: the atmosphere competes with the message. |
| Risk of cliché | Low: editorial, not SaaS. | High: glow, frosted panels and gold numerals are the "premium SaaS" kit. |
| Motion and reduced motion | Minimal motion; removing it loses nothing. | Depends on motion; reduced motion removes much of the experience. |
| Performance | Tiny CSS, no images, one font family. | Heavier: blur, large animated layers. |
| Celebration impact | Strong *because* it is the one dark moment. | Diluted: everything is already dramatic. |

**Decision: A.** It serves the people and the purpose better: short, legible, trustworthy, calm. It also scores better on every accessibility and performance criterion. We keep B's best idea, the drama of deep plum, and spend it once, on the celebration.

## Design tokens (Direction A)

The source of truth is `web/src/css/tokens.css`.

### Colour (contrast measured on `paper` unless noted)

| Token | Value | Use | Contrast |
|---|---|---|---|
| `--paper` | #F7F3EC | Page background | — |
| `--surface` | #FFFDF9 | Inputs, artefacts, certificate frame | — |
| `--ink` | #1C1719 | Primary text | 16.2:1 |
| `--ink-2` | #4A4247 | Secondary text | 8.8:1 |
| `--muted` | #6E6469 | Captions, hints | 5.1:1 |
| `--line` | #E4DDD3 | Decorative hairlines | (decorative) |
| `--line-strong` | #8C8086 | Input and control borders | 3.4:1 (WCAG 1.4.11) |
| `--plum` | #4B2142 | Primary action, progress | 11.9:1; ivory on plum 13.2:1 |
| `--plum-deep` | #2B1026 | Celebration background, button hover | ivory on it 17:1 |
| `--gold` | #A3804D | Fine rules, certificate details (never text on paper) | (decorative) |
| `--text-gold` | #7A5A2B | Small accent text on paper | 5.7:1 |
| `--focus` | #1D5FA8 | Focus ring (3 px, 2 px offset) | 5.8:1 |
| `--success` | #1F6B45 | Correct-answer feedback, with an icon and text | 5.9:1 |
| `--error` | #A2281D | Errors, with an icon and text | 6.6:1 |
| `--on-dark-muted` | #CDBFC6 | Secondary text on `plum-deep` | 9.9:1 |

Colour is never the only signal: feedback always has a word ("Correct", "Not quite") and a symbol.

### Typography

- **Family:** IBM Plex Sans Arabic (SIL OFL), self-hosted woff2, weights 400 / 600 / 700. One family covers Arabic and Latin, so both editions share rhythm. No external font requests.
- **Scale:**
  - display: `clamp(2.25rem, 1.6rem + 3.2vw, 3.5rem)`
  - h1/headline: `clamp(1.875rem, 1.4rem + 2.4vw, 2.75rem)`
  - h2: `clamp(1.375rem, 1.2rem + 1vw, 1.75rem)`
  - lead: 1.25rem
  - body: 1.0625rem (17 px)
  - small: 0.875rem
- **Line height:**
  - body: 1.75 in English, 1.9 in Arabic (room for diacritics and descenders)
  - headlines: 1.25 in English, 1.45 in Arabic
- **Arabic is never letter-spaced** (it breaks joining). English small labels may use 0.06 em tracking.
- **Numerals:** Western digits in both languages for codes, dates and IDs (unambiguous on certificates and in emails).

### Space, layout and shape

- **Spacing:** a 4 px base scale — 4, 8, 12, 16, 24, 32, 48, 64, 96.
- **Layout:**
  - Single reading column, max 36 rem.
  - From 900 px, the situation artefact moves beside the text (two columns).
  - Page gutter: 20 px on phones, 32 px on desktop.
- **Shape:** 4 px radius on buttons and inputs, 0 on everything else. No shadows; hairlines only.
- **Controls:**
  - Primary button: 52 px high, plum, ivory text, weight 600. Hover: `plum-deep`. No glow.
  - Secondary: an underlined text button.
  - Minimum target 48 × 48 px.
- **Progress:**
  - A 2 px line divided into one segment per step in the current section (scenes or questions), plus a text label ("2 of 5").
  - The line is `aria-hidden`; the label is announced.

### Motion

- **Screen change:** 240 ms fade plus an 8 px slide in the reading direction (from the right in Arabic). Feedback: 200 ms. Celebration ring: 900 ms draw, once.
- **Under `prefers-reduced-motion: reduce`,** every transition becomes an instant change and the ring is drawn complete.

### Logical properties and direction

- All layout uses logical properties: `margin-inline`, `padding-block`, `inset-inline-start`, `text-align: start`.
- Direction comes from `<html dir>`.
- Directional symbols (back arrow) flip with `dir`. Codes, email addresses and IDs are isolated with `dir="ltr"` / `<bdi>`.

### What we do not use

- gradients, glows, glassmorphism or drop shadows
- repeated rounded cards, pills, badges or tags
- decorative icons, illustrations or stock imagery
- confetti, counters or gamification
- a fabricated logo

The brand appears as the typographic wordmark **EVE'S ARTS** until the company supplies its official logo.
