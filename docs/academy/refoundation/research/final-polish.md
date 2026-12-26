# Final polish research report

Date of research: 2026-12-26
Method: web search plus reading of primary pages (Apple HIG data endpoints, W3C Understanding docs, MDN, web.dev, developer.chrome.com, Google Gmail developer docs, caniemail raw data files on GitHub, vendor engineering blogs). Every finding has a source URL. Anything not confirmed from a source in this session is marked **unverified**.

Caveat on method: pages were read through an automated summariser. Where a page was rendered by JavaScript and returned no text (m3.material.io, m2.material.io dark theme page) the facts are marked unverified. caniemail facts were taken from the raw data files in the caniemail GitHub repository, because the summarised HTML tables were misread on a first pass (for example, it reported Gmail as supporting keyframes, which the raw data contradicts).

---

## 1 Dark and light as two art-directed experiences

### 1.1 Apple: dark is not an inversion, and the system choice comes first
- Fact: Apple says dark mode uses "dimmer background colors and brighter foreground colors" and that dark colors are not always inversions ("while many colors are inverted, some are not"). iOS uses two background sets: base (dimmer, recedes) and elevated (brighter, advances) for popovers and sheets. Minimum contrast 4.5:1, and "strive for a contrast ratio of 7:1, especially in small text". Slightly darken images with white backgrounds so they do not glow. Design separate icon or illustration variants when needed, and adjust illustration values so dark details stay visible.
- Fact: Apple advises "Avoid offering an app-specific appearance setting", because people may think the app is broken when it ignores the systemwide choice.
- Source: https://developer.apple.com/tutorials/data/design/human-interface-guidelines/dark-mode.json (Apple HIG Dark Mode)
- Implication: the brief requires a user choice, so make **System** the default and keep Light and Dark as overrides in the account settings, not a loud header toggle. Raised surfaces (menus, dialogs, the celebration card) get lighter in dark mode, not shadowed.

### 1.2 Apple: every custom color needs light, dark and increased-contrast variants
- Fact: Apple HIG Color: "If you define a custom color, make sure to supply light and dark variants, and an increased contrast option for each variant". Published dark system values show colors are **lifted**, not darkened, in dark mode: system red dark R255 G66 B69, increased-contrast dark R255 G97 B101; blue light R0 G136 B255, dark R0 G145 B255, increased-contrast dark R92 G184 B255. Also: "Avoid using the same color to mean different things" (brand color for interactive and non-interactive text is confusing).
- Source: https://developer.apple.com/tutorials/data/design/human-interface-guidelines/color.json
- Implication: the brand red needs a dark-stage variant that is lighter and a little less saturated, plus a `prefers-contrast: more` variant for both modes. Give red one job (for example the final stroke and primary action) and never use it for plain text on navy.

### 1.3 Apple uses true black, Material uses tinted dark grey
- Fact: iOS `systemBackground` in dark is commonly reported as #000000 and `secondarySystemBackground` as #1C1C1E; Apple says not to hard-code these. (Third-party value lists and Apple forum, so the hex values are **unverified** against Apple's own table.)
- Source: https://developer.apple.com/forums/thread/649770 and https://gist.github.com/damirstuhec/3db24f4e8a3d895277f737cb7b5e5b88
- Fact (**unverified**, page did not render): Material 2 recommended #121212 rather than black, desaturated accents (tone 200 range), and lighter overlays for elevation. Material 3 replaced overlays with tone-based surface roles: Surface Container Lowest, Low, Container, High, Highest. The Material blog states elevation +1 maps to Surface Container Low, +2 to Surface Container, +4 and +5 to Surface Container Highest, and that dark surface roles were slightly darkened.
- Source: https://material.io/blog/tone-based-surface-color-m3 (search snippet), https://m2.material.io/design/color/dark-theme
- Implication: the night navy #071a2c is already a tinted dark that sits between both philosophies. Build four or five surface steps in the navy hue (base, raised, raised more, overlay) and express elevation only through those steps and hairlines, never through drop shadows.

### 1.4 Linear: a theme generated from three inputs in a perceptual space
- Fact: Linear moved theme generation from HSL to LCH and from 98 variables per theme to three: base color, accent color and contrast. The contrast input "allows us to automatically include super high-contrast themes". Later refinements limited how much blue enters neutral surfaces and made text darker in light mode and lighter in dark mode for "a more neutral and timeless appearance".
- Source: https://linear.app/now/how-we-redesigned-the-linear-ui
- Implication: define both palettes from a few inputs (navy hue, red, light blue, contrast) in OKLCH, so light, dark and high-contrast variants stay coherent. (OKLCH browser support was not re-checked in this session.)

### 1.5 Radix and Geist: role-based scales
- Fact: Radix's 12 steps have fixed jobs: 1 to 2 app and card backgrounds, 3 to 5 component normal, hover, pressed, 6 subtle borders, 7 interactive borders, 8 strong borders and focus rings, 9 to 10 solid fills, 11 low-contrast text, 12 high-contrast text. Steps 11 and 12 are guaranteed to reach APCA Lc 60 and Lc 90 on step 2 of the same scale.
- Source: https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale
- Fact: Geist uses 10 steps (100 default background, 200 hover, 300 active, 400 to 600 borders, 700 to 800 high-contrast backgrounds, 900 secondary text, 1000 primary text) and two page backgrounds, the second "used sparingly".
- Source: https://vercel.com/geist/colors
- Implication: give each brand hue a role-based scale per mode, tuned separately for dark (Radix's dark steps are separate values; the docs fetched here do not state how they were tuned, so treat that as **unverified**).

### 1.6 GitHub Primer: functional tokens and a contrast check in CI
- Fact: base tokens "should never be used directly"; functional tokens respect color modes. GitHub identified over 100 color pairs; default text must reach 4.5:1 against default and muted backgrounds; a script checks every token pair across all themes and runs as a GitHub Action on every pull request; semi-transparent colors are blended against the page background before measuring. High contrast themes aim for at least 7:1.
- Source: https://primer.style/foundations/color/overview and https://blog.github.com/engineering/user-experience/unlocking-inclusive-design-how-primers-color-system-is-making-github-com-more-inclusive/
- Implication: add a pytest that parses the token file for both themes and asserts the important pairs (text on each surface, links, focus ring against both surfaces, red on navy). It runs in the existing CI on every push.

### 1.7 Light text on dark looks heavier (halation)
- Fact: Adobe: "the same text appears heavier when shown light-on-dark"; correct with grade, not weight, because grade does not reflow. Example adjustment GRAD -92 in one magazine.
- Source: https://adobe.design/ideas/keeping-type-consistent-in-changing-conditions
- Fact: a CSS technique sets `font-variation-settings: "GRAD" -50` in dark mode; it needs a font with a GRAD axis.
- Source: https://nerdy.dev/adjust-perceived-typepace-weight-for-dark-mode-without-layout-shift
- Fact: Rubik is reported as a single-axis variable font (wght 300 to 900) with no GRAD axis (third-party listings, **unverified** against Google Fonts).
- Source: https://fontalternatives.com/fonts/rubik/ and https://unpkg.com/@fontsource-variable/rubik@5.3.0/README.md
- Implication: Rubik cannot use grade. In dark mode keep the same weights but lower the luminance of body text (an off-white with a slight cool tint instead of #fff), and never use weight 300 on the night stage. For the reading serif, do not use light or hairline cuts on dark; consider a slightly larger line-height there. If the serif has a GRAD axis, use it.

### 1.8 Images, icons and illustrations in dark mode
- Fact: web.dev: avoid pure white text (example rgb 250 250 250); users dislike inverted photos while inversion "does work very well for most icons"; inline SVG can use `currentColor`, which does not work for SVG loaded through `img` or CSS.
- Source: https://web.dev/articles/prefers-color-scheme
- Implication: the course paintings must stay inline SVG (or `use`) with fills bound to CSS custom properties, so each painting gets a deliberately chosen dark palette (deeper ground, lifted shapes) rather than a filter. Never apply `filter: invert()` to paintings or photos.

### 1.9 Platform facts for theming
- `color-scheme` meta versus property: the meta tag lets the browser paint the canvas in the right scheme immediately, before CSS loads; the property waits for the stylesheet. Support: `prefers-color-scheme` Chrome 76, Edge 79, Firefox 67, Safari 12.1; `color-scheme` Chrome 81, Edge 81, Firefox 96, Safari 13. Source: https://web.dev/articles/color-scheme
- `light-dark()`: Baseline widely available since May 2024 for colors; only switches when `color-scheme` includes both schemes; an image form also exists (a search source says Chrome 150 and Firefox 150 added images, **unverified**). Source: https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/light-dark
- `prefers-contrast` (no-preference, more, less, custom): Baseline widely available since May 2022. Source: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-contrast
- `forced-colors: active`: Baseline since September 2022. Color, background, border, outline and SVG fill and stroke are replaced with system colors; `box-shadow` is forced to none; MDN advises small fixes only, not a separate design; `forced-color-adjust: none` opts an element out. Source: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/forced-colors
- `Sec-CH-Prefers-Color-Scheme`: limited availability and experimental, needs Accept-CH, Critical-CH and Vary, may be omitted for privacy. Source: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-CH-Prefers-Color-Scheme
- Implication (no flash, no inline script, CSP safe): the preference already lives on the server, so render it into the HTML:
  - `<html data-theme="light|dark|system">` and `<meta name="color-scheme" content="light">`, `"dark"` or `"light dark"` from the stored value.
  - In CSS: `:root { color-scheme: light dark }`, `[data-theme=light] { color-scheme: light }`, `[data-theme=dark] { color-scheme: dark }`, and all tokens written with `light-dark()`. System then needs no JavaScript at all, and an explicit choice paints correctly on the first frame.
  - Store the choice on the user record (works across devices); the sign-in page, which has no user yet, follows the system. Switching is a normal form POST that works without JavaScript; JavaScript may enhance it by flipping the attribute instantly.
  - Use `forced-colors` only to restore lost boundaries (borders instead of shadows, outline on focus). Consider `forced-color-adjust: none` only on the painting itself, which is content like an image; leave everything else to the user's palette.

### 1.10 Contrast targets
- Fact: WCAG 2.2 SC 2.4.13 Focus Appearance (AAA): the indicator area must be at least a 2 CSS pixel perimeter of the component, with at least 3:1 change between focused and unfocused pixels; for varied backgrounds use a two-color indicator (technique C40). Source: https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html
- Fact: APCA was pulled from the WCAG 3 working draft in July 2023; the WCAG 3 contrast algorithm is "yet to be determined". Source: https://adrianroselli.com/2026/04/wcag3-contrast-as-of-april-2026.html and https://www.w3.org/WAI/WCAG3/informative/text-and-wording/text-appearance/text-contrast-sufficient-minimum/
- Implication: compliance bar stays WCAG 2.2 AA (4.5:1 text, 3:1 large text and UI parts), aiming at 7:1 for body text as Apple suggests. Use a two-tone focus ring (a navy or light blue ring with a thin contrasting halo) that passes on white, on navy and on paintings. APCA may be used only as a design aid.

---

## 2 Celebration, recognition and achievement

### 2.1 Duolingo: measured effect of milestone animation, and the cost of streak pressure
- Fact: a new animation on the post-lesson streak screen, with a bigger version on milestone days, raised the chance that a new learner was still active seven days later by 1.7 percent. Allowing two streak freezes raised daily active learners by 0.38 percent without more days off. Learners with a 7 day streak are 3.6 times more likely to finish a course. The article admits a broken streak can feel "quite demotivating" and that motivation from a growing streak shrinks (2 to 3 days is +50 percent, 200 to 201 is +0.5 percent). Company-reported figures.
- Source: https://blog.duolingo.com/how-duolingo-streak-builds-habit/
- Fact: milestone design: "Timing is everything in animation"; "multiple passes of rough animation" before refining rhythm and energy; a cross-cultural symbol was chosen for universality; a share card was added.
- Source: https://blog.duolingo.com/streak-milestone-design-animation/
- Fact (search snippet of a Duolingo design studio post, **unverified** primary): every animation should have a beat even without sound, and animations should respect the learner's time and not bury the payoff.
- Implication: celebrate in tiers, with the largest moment reserved for completion. Do not import streaks or loss aversion into a workplace academy; the measured gains came from celebrating progress, while streak loss is acknowledged as demotivating.

### 2.2 Returning after an absence
- Fact: Duolingo defines a resurrected user as inactive for 30 days or more, because skills fade after about a month; returning "can be intimidating and a little bit scary"; such users are about 20 percent less likely than new users to stay active at 7 and 14 days; the response was a dedicated re-onboarding. (2017 post.)
- Source: https://blog.duolingo.com/back-from-the-brink-what-duolingo-learned-about-its-resurrected-users/
- Fact (vendor guidance, weaker): re-entry should feel like returning to a familiar place, restore prior context, show one clear next step, and show the welcome-back state once per return.
- Source: https://app.uxcel.com/courses/churn-busting/re-engagement-campaigns-for-dormant-users-055/optimizing-the-re-entry-experience-for-returning-users-0101 and https://churnkey.co/growth/library/welcome-back-flows
- Implication: after 30 days away, the learner home shows their unfinished painting exactly as they left it and one button to continue, once, with no counters of missed days and no guilt.

### 2.3 Console achievements: tiers and an extra cue for the rare moment
- Fact: PlayStation trophies are bronze, silver, gold and platinum; one platinum per game unlocks automatically when all others are earned. Rarity is a separate scale based on the percentage of players (Ultra rare, Very rare, Rare, Common).
- Source: https://www.playstation.com/en-us/support/games/how-to-earn-trophies-on-playstation--consoles/
- Fact: the Xbox 360 "Achievement unlocked" toast and chime were a last-minute addition before launch; Xbox One added a soft "twinkle" after the normal unlock sound plus a diamond icon for rare achievements; a newer Mythic tier has an unlock sound of nearly 15 seconds.
- Source: https://news.xbox.com/en-us/2013/04/11/xbox-360-achievement-unlocked-as-a-visual/ , https://qa2.www.digitaltrends.com/gaming/xbox-new-achievement-sound , https://kotaku.com/xboxs-new-mythic-achievement-features-an-unlock-noise-that-goes-on-for-15-seconds-2000736800
- Implication: escalate the same motif with significance (an extra note, a longer settle, the night stage) rather than inventing new effects per tier. Skip rarity percentages: they create comparison between colleagues, which an internal academy does not need.

### 2.4 Apple Watch and Fitness awards: a permanent collection
- Fact: monthly challenges and limited-edition awards tied to dates; awards are 3D metal medals kept in an awards library that stays with the user across devices. Users report the ring-closing fireworks sometimes do not play when a notification arrives at the same moment.
- Source: https://www.macworld.com/article/231140/how-to-get-all-of-the-apple-watch-activity-challenges-badges.html , https://discussions.apple.com/thread/252009834
- Implication: completed paintings should live in a permanent personal gallery from which the unveiling can be replayed. The celebration must be robust: it is recorded server side as shown once, and never lost if something interrupts it.

### 2.5 Asana: occasional celebrations, and adults asking to switch them off
- Fact: celebrations appear randomly, not after every task, and can be switched off under Display ("Show occasional celebrations upon task completion"); long-running user threads call the creatures "childish" and ask for a full off switch.
- Source: https://zapier.com/blog/asana-celebrations , https://forum.asana.com/t/how-to-turn-off-childish-unicorns/578094
- Implication: keep celebrations dignified, rooted in the brand painting, never cartoon mascots; offer an off switch for sound and respect reduced motion.

### 2.6 Research on proportion and on what motivates
- Fact: Amabile and Kramer's diary study of 238 employees in seven companies found progress in meaningful work was the most powerful positive event of a workday, mostly small wins; setbacks weigh two to three times more than progress.
- Source: https://www.library.hbs.edu/working-knowledge/how-small-wins-unleash-creativity and https://www.amanet.org/articles/the-worth-of-small-wins-teresa-amabile-and-steven-kramer-on-the-progress-principle/
- Fact: Deci, Koestner and Ryan's 1999 meta-analysis of 128 experiments: expected tangible rewards lowered intrinsic motivation (about d -0.40), verbal praise raised it (about d +0.31) (effect sizes from a secondary source, **unverified**). A 2023 meta-analysis of gamified learning found a small benefit (Hedges g 0.257); Sailer and Homner found stable cognitive effects but less consistent motivational effects.
- Source: https://en.wikipedia.org/wiki/Overjustification_effect , https://link.springer.com/article/10.1007/s11423-023-10337-7 , https://link.springer.com/article/10.1007/s10648-019-09498-w
- Implication: recognise progress at every lesson in a small way, and make wrong answers gentle. Recognition should be informational (what the employee can now do, in the owner's approved words), not points, coins or leaderboards.

### 2.7 Expressive design, with restraint
- Fact: Google's Material 3 Expressive research: 46 studies, more than 18,000 participants; key UI elements spotted up to four times faster; but "a strong minority" preferred calmer designs, expressive design is "not one-size-fits-all", and breaking established patterns hurt usability.
- Source: https://design.google/library/expressive-material-design-google-research
- Implication: concentrate expression in rare moments (completion, the gallery) and keep everyday surfaces calm and familiar.

### 2.8 Apple on motion and sound
- Fact: "Add motion purposefully"; "Aim for brevity and precision in feedback animations"; avoid motion on frequent interactions; "Let people cancel motion". With Reduce Motion: replace x, y and z transitions with fades, tighten springs, avoid animating depth and blurs.
- Source: https://developer.apple.com/tutorials/data/design/human-interface-guidelines/motion.json , https://developer.apple.com/tutorials/data/design/human-interface-guidelines/accessibility.json
- Fact: a silenced device "plays only the audio that people explicitly initiate"; never communicate important information by sound alone; to avoid repetition, randomise pitch and volume instead of shipping many files.
- Source: https://developer.apple.com/tutorials/data/design/human-interface-guidelines/playing-audio.json
- Implication: per-lesson feedback stays brief (well under half a second) and skippable; the big moment can be longer but must be skippable with one tap or Escape; any sound is decorative, short, slightly varied each time, and paired with the visual.

### 2.9 Gallery and animation conventions
- Fact: the V and A ten points for gallery text: know your audience, write as you would speak, be active, keep it short, layer the information, engage with the object, bring in the human element. Visitors read standing, so text is not "a book on the wall".
- Source: https://www.vam.ac.uk/blog/museum-life/getting-it-write
- Fact: in UI, anticipation means "giving the user insight into what is about to happen next"; critics argue Disney's 12 principles solve a different problem from interfaces.
- Source: https://www.smashingmagazine.com/2012/10/motion-and-animation-a-new-mobile-ux-design-material , https://medium.com/ux-in-motion/ui-animation-principles-disney-is-dead-8bf6c66207f9
- Implication: frame the completed painting like a wall label (artwork title is the course, then the employee's name, then the date), short lines, which suits the no-punctuation rule. Use three beats: anticipation (the last shape waits as an outline), reveal (it fills, the frame lights), settle (the label fades in, motion stops).

### 2.10 Web platform facts for sound
- Fact: Chrome (since 71): an AudioContext created before a user gesture starts "suspended"; call `resume()` in the gesture handler or create the context there; media autoplay with sound is allowed after interaction with the domain. Source: https://developer.chrome.com/blog/autoplay
- Fact: playback with audio is generally blocked in a tab with no user interaction; Firefox blocks Web Audio until sticky activation (`media.autoplay.block-webaudio`); `navigator.getAutoplayPolicy()` exists (support limited). Source: https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay
- Fact: WebKit keeps the context suspended until a gesture lifts the restriction; `touchend` (not `touchstart`) counts as the gesture on iOS; a WebKit engineer notes the gesture can expire if async work runs between the tap and starting audio. Source: https://bugs.webkit.org/show_bug.cgi?id=149367 , https://lists.webkit.org/pipermail/webkit-unassigned/2022-November/1072158.html
- Fact: WCAG 1.4.2 Audio Control (A) covers only audio that plays automatically for more than 3 seconds; sound started by an intentional user action is not covered; the guidance prefers sound that starts from a user action. Source: https://www.w3.org/WAI/WCAG22/Understanding/audio-control.html
- Fact: Web Audio can synthesise sound without files: OscillatorNode (sine, triangle, custom PeriodicWave), a GainNode envelope, noise from a generated buffer through a band-pass filter, all scheduled on `currentTime`; exponential ramps cannot reach 0, so ramp to 0.001. Source: https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API/Advanced_techniques
- Fact: Audio Session API (`navigator.audioSession.type`, for example "ambient" which mixes with other audio) shipped in Safari 16.4 only; whether it respects the iPhone silent switch is **unverified**. Source: https://developer.mozilla.org/en-US/docs/Web/API/Audio_Session_API
- Implication: in a multi-page Django app the click that finishes a lesson is followed by a navigation, so the new page has no gesture of its own and Safari will refuse sound on load. Design the big moment as an explicit **unveil** tap on the completion page: the tap starts the reveal and, inside the same handler, creates or resumes the AudioContext and schedules a synthesised chime of about one second (a few hundred bytes of code, no audio file). Sound defaults to off (offices, shared desks) with a simple setting beside the theme choice. Set `navigator.audioSession.type = "ambient"` where it exists.

---

## 3 HTML email for the recognition email

### 3.1 How each client darkens email
- Fact (Litmus): no color change: Apple Mail macOS, Gmail desktop web, Yahoo, AOL (and iPhone Mail in their chart when no dark styles are declared). Partial invert (only light backgrounds darkened): Outlook.com, Outlook iOS and Android, Gmail Android, Office 365 Mac. Full invert (light and dark both changed): Gmail iOS, Outlook 2021 and Office 365 Windows, Windows Mail.
- Source: https://www.litmus.com/blog/the-ultimate-guide-to-dark-mode-for-email-marketers
- Fact (Google): Gmail does not support `prefers-color-scheme` or `color-scheme`; Gmail mobile apps automatically darken light backgrounds and lighten dark text; web renders on light; `<meta name="color-scheme" content="light only">` keeps an email light in the mobile apps for Google accounts.
- Source: https://developers.google.com/workspace/gmail/design/css
- Implication: the email must be designed to survive forced darkening, because the most common client (Gmail apps) ignores any dark design. Decide deliberately between letting Gmail apps darken it or pinning it light with `light only`.

### 3.2 caniemail support (raw data)
- `@media (prefers-color-scheme)` (tested 2023-03-08): Apple Mail macOS 12.4+ and iOS 13+ yes; Gmail web, iOS, Android, mobile web no; Outlook Windows 2003 to 2019 no; Windows Mail no; Outlook macOS yes; Outlook.com yes with dark-mode data attributes; Outlook iOS yes; Outlook Android yes since 2023-03; Samsung Email 6.1 yes; Yahoo no (query rewritten). Source: https://raw.githubusercontent.com/hteumeuleu/caniemail/main/_features/css-at-media-prefers-color-scheme.md
- `color-scheme` meta (tested 2026-09-16): Apple Mail macOS 16 yes (iOS 12.4 record says no, old test); Gmail iOS and Android partial, only `light only`; Gmail web no; all Outlook no; Samsung 9.1 no. Source: https://raw.githubusercontent.com/hteumeuleu/caniemail/main/_features/html-meta-color-scheme.md
- `@keyframes` (tested 2021-05-25): Apple Mail yes; Gmail all no; Outlook Windows, Windows Mail, Outlook.com, iOS, Android no; Outlook macOS 2011 and 2016 yes, 16.80 no; Samsung yes; Yahoo web yes. Source: https://raw.githubusercontent.com/hteumeuleu/caniemail/main/_features/css-at-keyframes.md
- SVG images (tested 2026-09-16): Apple Mail macOS 14+, iOS 15+ yes; Gmail now partial, "rendered but rasterized in PNG"; Outlook Windows 2019 yes, 2016 and older no; Outlook.com, macOS, iOS, Android yes; Samsung yes. Source: https://raw.githubusercontent.com/hteumeuleu/caniemail/main/_features/image-svg.md
- `@font-face` (tested 2023-12-19): Apple Mail yes; Gmail no (only fonts Gmail embeds such as Roboto); Outlook Windows recognises it but ignores remote fonts and may fall back to Times New Roman unless `mso-font-alt` is set; Outlook.com no; Outlook macOS 16.80 no; Samsung yes except Microsoft accounts. Source: https://raw.githubusercontent.com/hteumeuleu/caniemail/main/_features/css-at-font-face.md
- `dir` attribute (tested 2021-11-01): Apple Mail, Gmail web, iOS, Android, Outlook.com, macOS, iOS, Android, Samsung yes; Gmail mobile web applies rtl to the whole email when it contains rtl text; Outlook Windows buggy on `a` tags, and in 2007 LTR text inside rtl gets reversed word order. Source: https://raw.githubusercontent.com/hteumeuleu/caniemail/main/_features/html-dir.md
- Implication: animation and SVG can only be enhancements for Apple Mail. The painting goes in as a PNG at 2x. Web fonts are pointless for most recipients and would add requests to the home server: use a system font stack (with `mso-font-alt`).

### 3.3 Gmail CSS rules that break emails silently
- Fact: Gmail reads `style` only in `head`; all style blocks together are capped at 16,384 characters and a block that crosses the cap is dropped with all later blocks; a block with a CSS syntax error is dropped entirely; range media syntax and `:is()`, `:where()` also drop the block; `link`, `@import`, `@font-face` are removed; unsupported properties include `position`, `z-index`, `flex`, `grid`, `gap`, `box-shadow`, `transform`, `transition`, `color-scheme` and custom properties; only `:hover` survives among pseudo-classes; printed or expanded view applies inline styles only.
- Source: https://developers.google.com/workspace/gmail/design/css
- Implication: inline every essential style; keep the head CSS small, classic syntax, no variables; layout with tables; test that the printed Gmail view still reads well.

### 3.4 Outlook.com and new Outlook dark mode
- Fact: Outlook.com stores original colors in `data-ogsc`, `data-ogac`, `data-ogsb`, `data-ogab` and changes only elements without at least 4.5 contrast against its dark background. Target with `[data-ogsb] .class`; exclude Outlook.com from `prefers-color-scheme` rules with `:not([class^="x_"])`. The author calls it "a bit too hacky".
- Source: https://www.hteumeuleu.com/2021/emails-react-outlook-com-dark-mode/
- Fact: the new Outlook for Windows uses the Outlook.com browser-based engine; Microsoft says classic Outlook keeps support until at least 2029 (one report says 2035, **unverified**).
- Source: https://techcommunity.microsoft.com/blog/outlook/new-outlook-for-windows-a-guide-to-product-availability/4078895 , https://reallygoodemails.com/school/blog/classic-vs-new-outlook-rendering-changes
- Implication: keep table layout and `mso` conditional comments for years; colors that already pass 4.5:1 are left alone by Outlook.com, which favours a carefully contrasted palette over hacks.

### 3.5 Keeping logo and brand readable under forced darkening
- Fact (Litmus): transparent PNG logos with a translucent outline or glow; pad non-transparent images; avoid pure white on pure black; use mid-tone colors that work on both; avoid thin fonts.
- Source: https://www.litmus.com/blog/the-ultimate-guide-to-dark-mode-for-email-marketers
- Fact: a Gmail iOS fix nests `mix-blend-mode: screen` and `difference` wrappers over a one-color gradient; vendors call it a workaround and inliners can strip it. A one-color `linear-gradient` background is reported to survive Gmail darkening, but on Android the text on it can still be inverted.
- Source: https://onesignal.com/blog/how-to-optimize-emails-for-dark-mode/ , https://github.com/maizzle/framework/discussions/563 , https://www.getresponse.com/help/how-to-use-custom-css-to-customize-my-email-s-appearance-in-dark-mode.html
- Implication: bake the logo and the painting into opaque PNG plates that carry their own background (for example the white mark on a navy plate, the painting on its own ground), so no inversion can damage them. Keep text as live HTML with high contrast and normal weight. Avoid the blend-mode hack.

### 3.6 Structure, size and accessibility
- Gmail clips HTML above about 102 KB; externally hosted images do not count. Source: https://docs.aweber.com/message-editors/messages/why-is-my-message-clipped-in-gmail , https://www.mailjet.com/blog/email-best-practices/how-to-prevent-gmail-from-clipping-your-email/
- Preheader: recommended length varies (40 to 130 characters); hidden block plus a filler of zero-width non-joiner and non-breaking spaces. Source: https://www.brevo.com/blog/email-preheader/ , https://www.activecampaign.com/blog/email-preheader
- Buttons: Outlook ignores padding on links, so put padding on the cell with `mso-padding-alt` and use `mso-text-raise`; VML is needed only for rounded corners. Source: https://www.litmus.com/blog/a-guide-to-bulletproof-buttons-in-email-design , https://www.mintlify.com/maizzle/maizzle.com/examples/buttons
- Retina: export at 2x and set the `width` attribute; classic Outlook resizes images only by the width attribute and ignores `max-width`. Source: https://www.litmus.com/blog/understanding-retina-images-in-html-email/ , https://www.emailonacid.com/blog/article/email-development/fluid-retina-images-for-email/
- Accessibility: the Email Markup Consortium 2026 report (via Resend) analysed 376,348 emails: about 96 percent lacked `lang` and `dir`, 84 percent did not mark layout tables as presentation. Checklist: `lang` and `dir` on `html` and body wrapper, `role="presentation"` on layout tables, real headings in order, alt text, descriptive links, plain-text part, 4.5:1 contrast. Source: https://resend.com/blog/6-tips-for-accessible-emails , https://email.digital.nsw.gov.au/development/accessibility-for-email-developers
- RTL: set direction on the root and let blocks inherit; classic Outlook does not reliably render content that switches direction several times in one block, so keep RTL and LTR content in separate blocks. Source: https://www.w3.org/International/questions/qa-html-dir , https://help.knak.io/en/articles/13654132-avoid-mixed-text-direction-ltr-rtl-in-outlook-emails
- Implication: one language per email (the employee's language), `lang` and `dir` on `html`, the wrapper table and each text cell, `align` attributes as well as `text-align` for Outlook; square-corner padding buttons need no VML, which fits the brand exactly; total HTML well under 102 KB; always send a plain-text alternative.

### 3.7 Gaps
- No primary source was found for great achievement or certificate emails on Really Good Emails (search returned none); guidance found was generic (send within minutes of completion). **Unverified** whether Gmail counts CID inline images toward the 102 KB clip limit (they are separate MIME parts, so probably not).

---

## 4 Certificates and personal achievement presentation

### 4.1 Open Badges 3.0 and Verifiable Credentials
- Fact: Open Badges 3.0 (1EdTech) is built on the W3C Verifiable Credentials Data Model 2.0; an assertion is a verifiable credential (AchievementCredential with Achievement, Criteria, Image, CredentialSubject, Evidence, Proof, CredentialStatus); proofs are JWT or embedded Linked Data proofs with key management; credentials can be baked into PNG or SVG; there is a REST API with OAuth 2.0.
- Source: https://www.imsglobal.org/spec/ob/v3p0/
- Fact: the VC 2.0 family (seven specifications including Data Integrity and Bitstring Status List) became a W3C Recommendation in 2025; roles are issuer, holder, verifier; verifying authenticity does not establish truth.
- Source: https://www.w3.org/news/2025/the-verifiable-credentials-2-0-family-of-specifications-is-now-a-w3c-recommendation
- Implication: full OB3 signing needs keys, a published issuer profile and a wallet ecosystem, none of which an internal, home-served academy has consumers for. Keep a hosted verification instead (the certificate number resolves to the server record) and store the fields in OB3 shape (achievement name, description, criteria, issue date, evidence, status active or revoked) so a later export stays possible.

### 4.2 Credly and verification pages
- Fact: Credly earners share to LinkedIn, X, Facebook or email, download the image, copy embed code or the badge URL; viewers land on a details page with skill tags; the details page is the verification.
- Source: https://www.cisco.com/site/us/en/learn/training-certifications/certifications/digital-badges/credly-faq.html , https://support.credly.com/hc/en-us/articles/360021222071-What-is-a-badge
- Fact (vendor guidance): each credential gets a unique verification page reached by QR code or URL, the address must stay stable, and status tracking (active, expired, revoked) prevents fraud.
- Source: https://virtualbadge.io/blog-articles/prevent-certificate-fraud-verification-best-practices , https://certifier.io/blog/verifiable-digital-certificate
- Fact: `navigator.share`: Chrome desktop 128+ (partial 89 to 127), Edge 95+, Safari 12.1+ and iOS 12.2+, Samsung 8.2+; Firefox desktop not supported.
- Source: https://caniuse.com/web-share
- Implication: a verify page at a stable URL, linked from a QR code generated locally (no external service). Share is a progressive enhancement only, and whether employees may post outside the company is the owner's call, so default to download PDF, print and copy link.

### 4.3 What makes a certificate read as genuine and premium
- Fact (vendor survey of real certificates): issuer name and logo, certificate title, holder name, date; unique IDs on Google, AWS, Harvard, LSE and British Council certificates; signatory name and signature on AWS, Harvard, LSE; a seal or stamp on Harvard; a validation link on AWS; a consistent layout across a series (LSE).
- Source: https://certifier.io/blog/14-best-practices-of-certificate-design
- Fact: `print-color-adjust: exact` keeps backgrounds and colors when printing; Baseline 2025 newly available (May 2025).
- Source: https://developer.mozilla.org/en-US/docs/Web/CSS/print-color-adjust
- Implication: a numbered certificate with the course painting as a unique seal (one per course, consistent across the series), issue date, the holder's name set large in the serif, hairline frame, verify QR. A signature only if the owner supplies a real one (no invented signatory, per the project rules). Print stylesheet with `print-color-adjust: exact`.

### 4.4 Apple Wallet pass design as a model of hierarchy
- Fact: "Keep the pass front uncluttered"; hierarchy is logo, header, primary, secondary and auxiliary, back fields; do not put text in images; keep image files small; "Never use a change message for marketing".
- Source: https://developer.apple.com/tutorials/data/design/human-interface-guidelines/wallet.json
- Implication: borrow the hierarchy for the on-screen achievement card and the email, not the format. Real Wallet passes must be signed with an Apple developer certificate (**unverified** here, but widely documented), which is an external dependency this product does not need.

---

## 5 Interaction choreography on the web

### 5.1 View Transitions
- Fact: same-document view transitions became Baseline newly available in October 2025 with Firefox 144 (Firefox's first version lacks transition types). `match-element` auto naming: Chrome 137, Firefox 144, Safari 18.4. Nested groups Chrome 140 only; scoped transitions Chrome 147 only.
- Source: https://web.dev/blog/same-document-view-transitions-are-now-baseline-newly-available , https://developer.chrome.com/blog/view-transitions-in-2025
- Fact: cross-document transitions (`@view-transition { navigation: auto; }`): Chrome and Edge 126, Safari and iOS 18.2, Firefox partial 144 to 161 with full support listed from 162, Samsung Internet none listed; about 90 percent global usage.
- Source: https://caniuse.com/cross-document-view-transitions , https://developer.chrome.com/docs/web-platform/view-transitions/cross-document
- Implication: Django pages can gain smooth navigations with CSS alone (CSP safe, no script). Give the course painting the same `view-transition-name` on the card, the lesson header and the completion page so it carries across pages. Put the whole rule inside `@media (prefers-reduced-motion: no-preference)`. Browsers without support simply navigate normally. Do not depend on nested or scoped transitions.

### 5.2 Web Animations API and CSP
- Fact: `element.animate()` is Baseline widely available since March 2020; the `finished` promise orchestrates sequences; composite modes allow additive animation.
- Source: https://developer.mozilla.org/en-US/docs/Web/API/Element/animate , https://web.dev/blog/web-animations
- Fact: under `style-src` without `unsafe-inline`, `setAttribute("style", ...)` and `style.cssText` are blocked, while assignments to individual `element.style` properties are not.
- Source: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/style-src
- Implication: orchestrate the unveiling with WAAPI and `await animation.finished`; pass per-element values with `el.style.setProperty("--i", n)`; never use `cssText` or a style attribute.

### 5.3 Animating custom properties
- Fact: `@property` is Baseline newly available since July 2024 (Chrome 85, Safari 16.4, Firefox 128).
- Source: https://web.dev/blog/web-platform-07-2024 , https://web-platform-dx.github.io/web-features-explorer/features/registered-custom-properties
- Implication: register `--paint` (a number or percentage) so the painting's fill, a progress hairline or a radial light can animate smoothly in CSS without JavaScript per frame.

### 5.4 Scroll-driven animations and stagger helpers
- Fact: scroll-driven animations: Chrome and Edge 115, Safari 26, Firefox 159 (27 October 2026), now Baseline newly available; declare `animation-timeline` after the `animation` shorthand; Firefox needs a non-zero duration.
- Source: https://infoq.com/news/2026/12/firefox-159-scroll-animations , https://webkit.org/blog/17333/webkit-features-in-safari-26-0/
- Fact: `sibling-index()` and `sibling-count()`: Chrome 138, Safari 26.2, Firefox not supported.
- Source: https://caniuse.com/wf-sibling-count , https://developer.chrome.com/docs/modern-web-guidance/guides/css/dynamic-sibling-styling
- Implication: scroll-driven effects are optional polish for the gallery only, behind `@supports`. For staggered reveals use `sibling-index()` with a fallback custom property set from JavaScript or a few `nth-child` rules.

### 5.5 SVG stroke drawing
- Fact: `pathLength` sets the length used for dash calculations and works on path, circle, ellipse, line, polygon, polyline and rect.
- Source: https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/pathLength
- Implication: give each painting shape `pathLength="1"`, then animate `stroke-dashoffset` from 1 to 0 to draw the hairline outline, followed by the fill. The same technique gives the anticipation beat (outline drawn) before the reveal (fill).

### 5.6 Durations and easing
- Fact: Material 3 tokens (from the Compose source): durations 50, 100, 150, 200 (short), 250, 300, 350, 400 (medium), 450, 500, 550, 600 (long), 700, 800, 900, 1000 ms (extra long). Easing: emphasized 0.2 0 0 1; emphasized decelerate 0.05 0.7 0.1 1; emphasized accelerate 0.3 0 0.8 0.15; standard 0.2 0 0 1; standard decelerate 0 0 0 1; standard accelerate 0.3 0 1 1.
- Source: https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/MotionTokens.kt
- Usage guidance (enter with decelerate, exit with accelerate and shorter, large movements longer) is from Material docs that did not render here: **unverified**.
- Implication: a small token set: 150 ms for state feedback, 300 ms for panels, 500 to 600 ms for the painting fill, up to about 1000 ms for the whole unveiling sequence beats; emphasized decelerate for arrivals.

### 5.7 Reduced motion that keeps the meaning
- Fact: WCAG 2.3.3 (AAA): interaction-triggered motion can be disabled unless essential; the definition of motion animation excludes color and opacity changes; technique C39 uses `prefers-reduced-motion`. Animation that starts by itself falls under 2.2.2.
- Source: https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- Fact: `prefers-reduced-motion` support Chrome 74, Edge 79, Firefox 63, Safari 10.1; listen for changes with `matchMedia(...).addEventListener("change", ...)`.
- Source: https://web.dev/articles/prefers-reduced-motion
- Implication: with reduced motion, the painting appears complete through a short opacity crossfade, the label fades in, there is no drawing, scaling, sliding or view transition, and sound follows the sound setting only. The meaning (it is finished, it is yours) stays intact.

---

## Ranked: the ten discoveries that should most influence the implementation

1. **Server-rendered theme, zero script.** Render `data-theme` and a per-choice `color-scheme` meta from the stored preference and write tokens with `light-dark()`. System then needs no JavaScript, explicit choices paint on the first frame, and CSP stays strict. Default to System, as Apple advises (sections 1.1 and 1.9).
2. **Unveil on tap.** After a page navigation the new page has no user gesture, and Safari and Chrome keep Web Audio suspended until one. Make course completion an explicit unveiling tap that starts the three-beat reveal and, in the same handler, a synthesised one-second chime. Sound off by default, never the only signal (sections 2.8 to 2.10).
3. **Proportional celebration ladder grounded in progress research.** Lesson gets a brief beat, a module gets a shape painted, the course gets the full unveiling on the night stage. Duolingo measured gains from milestone animation; Amabile shows small wins matter; Xbox escalates with an extra cue, not new effects (sections 2.1, 2.3, 2.6).
4. **Two palettes generated from a few inputs, tested in CI.** Base, accent and contrast in a perceptual space (Linear), role-based steps per mode (Radix, Geist), functional tokens only (Primer), plus a pytest that checks every important pair in both themes and the `prefers-contrast: more` variant (sections 1.4 to 1.6).
5. **Night navy as the dark base, elevation by lighter surfaces, red lifted.** No pure black or pure white, no shadows in dark, a lighter brand red with one meaning, off-white text and no light weights to counter halation, because Rubik has no grade axis (sections 1.2, 1.3, 1.7).
6. **Design the email to survive forced darkening.** Gmail apps ignore dark styles and darken automatically; Outlook leaves colors alone when they already pass 4.5:1. Bake logo and painting into opaque PNG plates at 2x, keep live text high contrast, add `prefers-color-scheme` and `[data-ogsb]` styles for Apple Mail and Outlook, and decide on `color-scheme: light only` for Gmail apps (sections 3.1, 3.2, 3.4, 3.5).
7. **Email engineering limits are hard limits.** Inline styles, head CSS under 16,384 characters with classic syntax, no custom properties, flex, grid, shadows or web fonts; tables with `role="presentation"`; `lang` and `dir` everywhere; square padding buttons with `mso-padding-alt` (no VML needed thanks to square corners); HTML well under 102 KB; plain-text part; separate RTL and LTR blocks (sections 3.3 and 3.6).
8. **Cross-document View Transitions in CSS alone.** `@view-transition { navigation: auto }` with the painting sharing one transition name from card to lesson to completion; works in Chrome, Edge and Safari now, Firefox partial; disabled under reduced motion (section 5.1).
9. **Painting choreography from platform primitives.** `pathLength="1"` stroke drawing, `@property` animated fill, WAAPI sequences awaited with `finished`, values passed with `style.setProperty` (allowed by CSP, unlike `cssText`), opacity-only fallbacks for reduced motion (sections 5.2 to 5.5, 5.7).
10. **Certificate as a museum object with hosted verification.** Unique number, stable verify URL and locally generated QR, the course painting as seal, wall-label typography, OB3-shaped data without signing infrastructure, print stylesheet with `print-color-adjust: exact`, signatures only if the owner supplies them (sections 2.9, 4.1 to 4.3).

## Things to avoid, with the reason

- **Inverting colors or filtering paintings for dark mode.** Users dislike inverted imagery and the paintings lose their identity; give each painting a chosen dark palette instead (web.dev, Apple).
- **An inline theme bootstrap script or a localStorage-only preference.** It breaks the strict CSP, flashes the wrong theme, and does not follow the employee across devices; the server already knows the choice.
- **Relying on `Sec-CH-Prefers-Color-Scheme`.** Limited availability and may be withheld for privacy.
- **Pure #000 or #fff pairs, weight 300 on the night stage, saturated red small text on navy.** Halation and glare; red on navy also fails contrast at small sizes.
- **Sound on page load or sound on by default.** Blocked by autoplay policies (especially Safari after a navigation), unwelcome in offices, and never allowed to carry meaning alone (Chrome, WebKit, Apple HIG, WCAG 1.4.2).
- **Streaks, points, coins, leaderboards and rarity percentages.** Expected rewards can undermine intrinsic motivation, broken streaks demotivate by Duolingo's own account, and colleague comparison does not belong in an internal academy.
- **Confetti libraries, canvas particle storms and mascots.** Generic, heavier, motion-sensitive, and judged childish by adult users (Asana threads); the painting itself is the celebration.
- **Motion on frequent interactions and unskippable sequences.** Apple: avoid motion on frequent interactions and let people cancel.
- **CSS animation, SVG or web fonts as content in email.** Gmail and most Outlook versions drop keyframes, Gmail rasterises SVG and strips `@font-face`, classic Outlook falls back to Times New Roman.
- **Gmail blend-mode and gradient hacks.** Fragile across app updates and stripped by inliners; text can still invert on Android.
- **Mixed text direction inside one email block.** Classic Outlook renders it unreliably.
- **Using APCA as the compliance basis.** It was removed from the WCAG 3 draft; WCAG 2.2 ratios remain the standard.
- **Full Open Badges 3.0 signing or Apple Wallet passes.** Key management and Apple developer signing add external dependencies with no consumer inside the company.
- **Nested or scoped view transitions, scroll-jacking and parallax.** Chrome-only features, and parallax is a known vestibular trigger (WCAG 2.3.3, web.dev).
