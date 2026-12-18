# 50 Concrete 2026 AI Web Design Tells (Strictly Forbidden)

Every item below is an instant visual or textual fingerprint of LLM-generated web UI. Avoid all 50 when authoring HTML, CSS, SVG, and copy—`scripts/diverge.py audit` deterministically checks and fails builds on the structural, CSS, font, and copy tells below.

---

## I. Hero & Above-the-Fold Skeleton Tells (1–10)

1. **Left-Pitch / Right-Window Split Clone:** Putting `[Small Eyebrow + Big H1 + Paragraph + 2 Buttons]` on the left and `[Framed Box / App Window]` on the right.
2. **Eyebrow / Kicker Above `<h1>`:** Placing a small `<p>` or `<span>` kicker/eyebrow/breadcrumb line directly above `<h1>`—let the headline lead on its own hierarchy.
3. **Glowing / Pulsing Status Dot:** An `8px` colored circle (`border-radius: 50%` + `box-shadow: 0 0 0 4px ...` or pulse keyframe) next to *"Early release"*, *"Live"*, or *"System operational"*.
4. **Middle-Dot (`·` or `•`) Triplet Kickers:** `"Early release · v0.1.0 · Windows only"` metadata strings floating above headings.
5. **Pill Badge Above `<h1>`:** `border-radius: 999px` / `rounded-full` pill banner (`"v2.0 is live"`, `"Beta"`, `"Introducing"`).
6. **Solid + Ghost Dual-CTA Pair:** Placing two side-by-side buttons (`[Solid Accent Button] [1px Outlined Ghost Button]`) beneath every hero paragraph. Prefer one decisive primary action or an inline text link.
7. **Colored Keyword Inside `<h1>`:** Wrapping 1–2 words inside `<h1>` in `<em>` or `<span>` with `color: var(--accent)` (e.g. `<h1>Local <em>AI agent</em> for Windows</h1>`) or `background-clip: text` gradients.
8. **Floating Frosted-Glass Pill Navbar:** Detached `border-radius: 999px` + `backdrop-filter: blur(12px)` top capsule bar (`[Logo] --- [3 Links] --- [Pill Button]`).
9. **Micro-Disclaimer / Dot-Bullet List Under Hero CTAs:** Tacking a `<p class="fineprint">` or custom colored-dot `<ul>` directly underneath the hero button.
10. **Hero 3/4-Stat Metric Strip:** A row of 3–4 oversized numbers (`99.9%`, `10k+`, `<5ms`, `24/7`) with tiny muted labels beneath the hero.

---

## II. Fake Product Mockup & Chrome Tells (11–18)

11. **Fake macOS Traffic-Light Window Dots:** 3 small circles (`.winbar > .dot` × 3, red/yellow/green or accent/gray/gray) faking a desktop titlebar.
12. **Simulated Chat Bubble Widget in the Hero:** Fake right-aligned user bubble + left-aligned AI reply bubble inside a hero card to "illustrate" an AI tool.
13. **Cloned 3-Tab Switcher Card:** Reusing a 3-tab (`Tab A | Tab B | Tab C`) switcher widget across multiple concepts or sections.
14. **Generic `>_` Terminal Prompt Logo / `$ npm install` Box:** Defaulting to `>_` terminal chevrons or a dark bash snippet box as primary visual art.
15. **Faux Status Chips Along Card Bottoms:** Non-interactive pill tags (`127.0.0.1:8080`, `llama.cpp`, `Active`) lined up purely as decorative UI filler.
16. **3D-Tilted Perspective Dashboard Card:** `transform: perspective(1000px) rotateY(-8deg)` floating cards with neon underglow.
17. **Generic Tech Clipart SVG Collage:** Combining `< />` code brackets + a toothed gear icon + a 3-dot speech bubble + connected network nodes in an SVG illustration.
18. **Fake Browser URL Bar Wrapper:** Wrapping diagrams or screenshots in a faux browser bar (`https://localhost:3000`).

---

## III. Container, Grid & Layout Tells (19–27)

19. **Symmetric 3-Equal-Card Row (`repeat(3, 1fr)` / `grid-cols-3`):** Three identical boxes with `[Icon + H3 + 2-Line Blurb]`.
20. **Default 4-Box Bento Grid with Glowing 1px Borders:** Generic Apple/Linear-clone bento boxes with radial hover spotlights.
21. **Cards Nested Inside Cards (`nested-cards`):** Outer bordered/shaded card wrapping an inner bordered card (`stage > art-frame` double borders).
22. **Left-Border Accent Stripe (`side-tab`):** `border-left: 3px solid var(--accent)` or `box-shadow: inset 3px 0 0 var(--accent)` on list items, nav links, or callouts.
23. **`01 / 02 / 03 / 04` Zero-Padded Numbering Monotony:** Prefixing every list row, nav link, or section with `01`, `02`, `03`.
24. **4-Corner Floating HUD Boxes:** Pinning 4 small bordered boxes to the 4 corners of a `100vh` screen.
25. **Uniform Alternating Section Cadence:** Stacking centered `max-width: 1200px` bands with identical `padding: 5rem 0` and `border-top: 1px solid` rules.
26. **Gumroad-Clone Hard Offset Shadows Everywhere:** Putting `2px solid #000` + `box-shadow: 5px 5px 0 #000` on every button, pill, and container.
27. **Grayscale "Trusted By" Logo Marquee:** Infinite-scrolling monochrome logo strip below the fold.

---

## IV. Color, Lighting & Atmosphere Tells (28–34)

28. **Dark Mode + Purple/Indigo/Bubblegum-Pink Neon Glow:** `#09090b` / `#071211` dark surface paired with `#6366f1` indigo, `#a855f7` purple, or `#E083D2` neon magenta-pink buttons.
29. **Fixed Full-Viewport Ambient Glow Overlay (`body::before` / `blur(60px+)`):** Giant translucent radial gradient blobs pinned behind dark-mode pages.
30. **Blanket Safe Cream (`#FCFBF9`) Beige Default:** Defaulting to low-contrast off-white + thin italic serif without genuine print grid structure.
31. **Washed-Out Concrete Gray Light Mode (`#E7E5E5` / `#F4F5F5`):** Dull low-chroma light grays that look like disabled UI states.
32. **CSS Dot-Matrix / Graph-Paper `<body>` Wallpaper:** `radial-gradient(... 1px, transparent 1px)` dot grid repeated over the entire background as lazy texture.
33. **12%-Opacity Pastel Pill Badges (`oklch(... / 0.12)`):** Soft translucent tinted status pills on every row corner.
34. **Uncalibrated `#000000` / `#FFFFFF` or Muddy Low-Contrast Gray Text:** Raw un-tinted black/white or `< 4.5:1` muted gray copy.

---

## V. Typography Tells (35–41)

35. **1st-Order Default Font Stack:** `Inter`, `Roboto`, `Open Sans`, `Montserrat`, `Poppins`, `Lato`.
36. **2nd-Order "Indie AI" Cliché Font Stack:** `Space Grotesk`, `Playfair Display`, `Fraunces`, `Plus Jakarta Sans`, `Syne`, `Outfit`, `DM Serif Display`.
37. **Novelty 7-Segment / LCD / Sci-Fi Fonts:** Digital alarm-clock or arcade faces (`Segment`, `Orbitron`, `Audiowide`, `Silkscreen`, `VT323`).
38. **MS-Office Clones & Bland Body Fonts as Display:** `Caladea`, `Carlito`, `Arimo`, `Tinos`, `Lora`, `Archivo` used for `<h1>` headlines.
39. **Monospace All-Caps Micro-Labels Everywhere:** `0.7rem` uppercase letter-spaced monospace labels slapped onto every card and header.
40. **Missing `latin-ext` Ransom-Note Diacritics:** English-only fonts causing `č`, `š`, `ž`, `ć`, `đ`, `ä`, `ö` to render in fallback Arial/Times.
41. **Quirky Self-Aware Conversational Taglines:** *"Early and open about it."* / *"Small, honest, and yours."*

---

## VI. Copywriting & Punctuation Tells (42–46)

42. **Em-Dash (`—`) Addiction:** Sprinkling ` — ` in headlines, ledes, captions, and lists (*"made for local models — Cvetka — and hosted APIs too"*). Use normal periods, commas, or colons; max 1 em-dash per page.
43. **AI Marketing Buzzword Soup:** *"Supercharge"*, *"Elevate"*, *"Unleash"*, *"Seamless"*, *"Cutting-edge"*, *"Next-generation"*, *"Empower"*, *"Crafted with care"*, *"Reimagining"*.
44. **Self-Conscious "Honest AI" Meta-Bragging:** Writing *"and this page will not pretend otherwise"*, *"drawn from the README, not a screenshot"*, *"no hype, no roadmap promises"*. State facts plainly without bragging about being honest.
45. **"Not X. Not Y. Just Z." Contrast Formula:** *"Not a cloud trap. Not a wrapper. Just local AI."*
46. **Sparkle & Rocket Emoji Crutches:** `✨`, `🚀`, `⚡`, `🔥` anywhere in copy or badges.

---

## VII. Motion, Interaction & Micro-Element Tells (47–50)

47. **Universal `translateY(-2px)` Hover Float:** Making every button and card float upward by `2px` on `:hover`.
48. **`transition: all` & `ease-in` Sluggishness:** Animating layout properties or using `ease-in` / `> 400ms` transitions on UI controls.
49. **Bouncy Overshoot Springs on Standard Controls:** Applying `cubic-bezier(0.34, 1.56, 0.64, 1)` bounce to ordinary tabs and buttons.
50. **Custom Colored Circle `li::before` Bullet Dots:** Replacing standard lists or editorial structure with `6px–8px` `border-radius: 50%; background: var(--accent)` pseudo-element dots under hero text.
