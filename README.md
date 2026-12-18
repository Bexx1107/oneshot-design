# oneshot-design (v3)

An Agent Skill (`SKILL.md` + `references/50-ai-tells.md` + zero-dependency Python parametric synthesis & deterministic auditing engine) that forces AI coding agents to build **4 genuinely distinct, non-slop websites first**—eliminating both 1st-order Tailwind/SaaS templates and 2nd-order 2026 AI design tells.

## Install

```bash
npx skills@latest add Bexx1107/oneshot-design
```

---

## What Makes v3 Different

1. **4 Structurally Incompatible Spatial Macro-Architectures (Kills `[Left Text | Right Window]` Clones):**
   - **`full-width-stage-over-plinth`** (`atmospheric-depth-showcase`) — Flush header, 3-cell horizontal header plinth (`[H1] | [Summary] | [1 CTA]`), and a **100%-width** elevated interactive domain stage below.
   - **`broadsheet-3col-editorial`** (`warm-editorial-publication`) — Print masthead, **100%-width** oversized `editorial_serif` `<h1>`, and a **3-column** asymmetric magazine spread on warm tinted paper (`C >= 0.028`, zero boxes, zero buttons).
   - **`inverted-left-visual-poster`** (`bold-chromatic-poster`) — Edge-to-edge chromatic color-blocked planes with the custom SVG diagram **first (left 58%)** and architectural typography **right (42%)**.
   - **`app-shell-sidebar-workbench`** (`precision-workbench-utility`) — Persistent `220px` left workspace rail + immediate full-height interactive filterable explorer/matrix (zero marketing hero pitch).

2. **50 Concrete 2026 AI Design Tells Blocked Deterministically (`references/50-ai-tells.md` + `audit`):**
   `scripts/diverge.py audit` statically parses HTML & CSS and hard-fails (`exit code 1`) on:
   - Small eyebrow/kicker lines, glowing status dots, pill badges, or `·` triplets above `<h1>`
   - Accent-colored `<em>`/`<span>` buzzwords inside `<h1>` or `background-clip: text` gradients
   - Fake 3-dot macOS `.winbar` titlebars & simulated user/AI hero chat bubbles
   - Floating `border-radius: 999px` frosted-glass pill navbars, `body::before` glow blobs, & CSS dot-matrix wallpapers
   - Repeated 2-column hero splits, cloned 3-tab widgets, `[Solid] + [Ghost]` dual-CTA pairs, `li::before` colored-dot bullet lists, Gumroad hard-offset shadow spam, & `side-tab` border stripes
   - Em-dash (`—`) addiction (`> 1` per preview), AI buzzwords, & self-conscious "honest AI" meta-copy (*"will not pretend otherwise"*, *"not a screenshot"*)
   - Cliché/LCD novelty fonts (`Inter`, `Space Grotesk`, `Fraunces`, `Playfair`, `Segment`), `file://`-broken `api.fontshare.com` links, washed-out gray collisions, & DOM cloning

3. **`file://`-Safe Direct HTTPS WOFF2 + Full `latin-ext` (`č/š/ž`) Coverage + Hard 4-Site Gate:**
   - **302 real `latin-ext` verified typefaces** (`data/typefaces.json`) emitting direct `https://cdn.fontshare.com/...woff2` `@font-face` rules so `file://` never falls back to system Arial or Times New Roman.
   - **`compile` and `audit --full-site` are locked in Python** until all 4 previews (`preview-1.html` .. `preview-4.html`) pass `audit`, preventing agents from picking 1 direction on their own.

---

## Structure

```text
.
├── SKILL.md                      # Agent workflow & Turn-1 4-site gate
├── README.md                     # Documentation & CLI reference
├── references/
│   └── 50-ai-tells.md            # Complete catalog of 50 concrete 2026 AI design tells
├── data/
│   └── typefaces.json            # 302 latin-ext verified Google Fonts & Fontshare records
└── scripts/
    ├── diverge.py                # Stdlib parametric synthesizer, switcher & 50-tell auditor
    └── build_typefaces.py        # Live API compiler for data/typefaces.json
```
