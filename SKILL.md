---
name: oneshot-design
description: >
  Preset-free parametric web design, art direction, and deterministic anti-slop
  auditing skill. Use whenever creating websites, landing pages, portfolios, or
  web apps—especially from rough prompts. Replaces named aesthetic presets with
  continuous 12-axis OKLCH color math, metric-matched pairing across 400+ real
  Google Fonts & Fontshare typefaces, 2x2 domain-tension matrices, orthogonal
  functional entry/navigation constraints, and a hard HTML/CSS slop & DOM-clone linter.
---

# Preset-Free Anti-Slop Web Design System

Never build a generic centered-hero + 3-feature-card + purple-gradient template (**1st-order AI slop**).
Never swap in pre-baked "indie AI presets" like `Fraunces`/`Playfair`/`Space Grotesk` on `#FAF7F2` beige or random retro/brutalist costumes (**2nd-order AI slop**).
Never guess tokens or reuse one HTML skeleton across options—drive every build through `scripts/diverge.py`.

> **Python invocation:** Use `python3 scripts/diverge.py ...` on macOS/Linux or `python scripts/diverge.py ...` on Windows (run from this skill's root directory, or pass its absolute path).

---

## Workflow (Follow Strictly in Order)

### Step 1: Parametric Divergence & Domain Tension Matrix (Do NOT build the full site yet)
1. Synthesize 4 maximally distant, preset-free design contracts from continuous $[0, 1]^{12}$ parameter space:
   ```bash
   python scripts/diverge.py diverge "<user prompt>"
   ```
   Each of the 4 contracts is computed mathematically on the fly (zero lookup presets):
   - **Procedural OKLCH Palette:** Tinted neutrals via parabolic chroma scaling + lightness-linked hue shifting, pre-verified for WCAG contrast (`--surface`, `--surface-alt`, `--ink`, `--ink-muted`, `--hairline`, `--accent`, `--accent-ink`).
   - **Metric-Paired Typography:** Distinct `Display` + `Body` + `Mono` triad selected from 400+ real Fontshare & Google Fonts optical metrics with exact valid `<link>` URLs and multi-session cooldown.
   - **Mutually Exclusive Structural Tuple:** Every preview receives a unique `(entry_mode, navigation_topology, separation_law, grid_template_desktop)` combination.

2. **Before writing any HTML**, write down a concise **Domain Tension Brief** for the user's specific subject:
   - **Quarantine Typicality:** List 5 predictable website tropes for *this exact industry* (both corporate templates and trendy redesign clichés) and ban all 5.
   - **2×2 Domain Tension Matrix:** Identify two real strategic tensions *inside* the subject matter (`Axis X: Pole A <-> Pole B`, `Axis Y: Pole C <-> Pole D`). Assign `Concept 1..4` to the 4 quadrants, anchoring each to a **real-world non-web physical or historical information artifact native to that domain** (translate its *information mechanics*—how it structures hierarchy, specs, indices, or controls—never literal clipart or skeuomorphic cosplay).

---

### Step 2: Build 4 Genuinely Distinct Standalone Previews + Switcher
Create **4 separate, self-contained HTML files** (`preview-1.html`, `preview-2.html`, `preview-3.html`, `preview-4.html`) in a scratch or preview folder, then generate the live comparison shell:
```bash
python scripts/diverge.py switcher --out <preview_dir>
```
Follow these rules verbatim for every preview:
- **Zero DOM Cloning:** Never write one HTML layout and swap `:root` CSS variables 4 times. Each file must implement its own assigned `entry_mode`:
  - `live-utility-first`: **No marketing hero.** The first viewport *is* a working interactive domain tool, filterable index, calculator, schedule, or playable inspector.
  - `editorial-argument-lead`: Sharp domain thesis paired immediately above the fold with verifiable proof, annotated specs, or primary data.
  - `focal-canvas-hud`: 70%–85% viewport interactive custom SVG schematic/diagram/specimen stage with peripheral HUD controls.
  - `split-ledger-matrix`: Asymmetric proportional split pairing identity/offer against a dense interactive structured ledger.
- **Obey Assigned Navigation & Separation Laws:** Implement the exact assigned `navigation_topology` (`vertical-index-rail`, `perimeter-corner-anchors`, `bottom-command-dock`, or `dense-masthead-strip`) and `separation_law` (`hairline-ledger`, `tonal-surface-planes`, `active-negative-space`, or `machined-compound-cells`).
- **Paste Exact Font Links & `:root` Block:** Use the synthesized `html_link_tags` and `css_root_block` verbatim.
- **Real Domain Copy & Working Controls:** Write domain-accurate data, numbers, and copy. Zero `"Supercharge"`, `"Elevate"`, `"Unleash"`, `"Seamless"`, `"Next-generation"`, `"Welcome to"`, `✨`, or Lorem Ipsum.

---

### Step 3: Universal Motion & UI Craft Floor ("Polish to a Point")
Apply engineering polish across all 4 previews without flattening their distinct aesthetics:
- **Motion Physics:** Animate `transform` and `opacity` (plus explicit `color`/`background-color`/`border-color`) using `var(--ease-out)` and `var(--duration-fast)` / `var(--duration-ui)` (`90ms–260ms`). **Never** use `transition: all`, **never** use `ease-in` on entrances, **never** scale popovers from `0` (use `0.96` + origin-aware `transform-origin`), and **always** include `@media (prefers-reduced-motion: reduce)`.
- **Optical Typography:** Apply `text-wrap: balance` on display headings, `text-wrap: pretty` on body copy, `font-variant-numeric: tabular-nums` on all indices/prices/metrics/tables, and `-webkit-font-smoothing: antialiased` on dark grounds.
- **Tactile & Accessible Controls:** Minimum `44×44px` hit areas on touch controls, explicit `:focus-visible` outlines using `var(--accent)`, subtle `:active` press response, `@media (hover: hover)` guards on hover reveals, and `overflow-x: clip`.
- **Do NOT homogenize style:** Do not force drop shadows onto `hairline-ledger` or `tonal-surface-planes`, and do not round corners when `--radius: 0px`.

---

### Step 4: Deterministic Slop & Divergence Gate (Mandatory Before Presenting)
Run the auditor across all 4 previews before showing anything to the user:
```bash
python scripts/diverge.py audit <preview_dir>/preview-1.html <preview_dir>/preview-2.html <preview_dir>/preview-3.html <preview_dir>/preview-4.html
```
- The auditor deterministically fails (`exit code 1`) on quarantined cliché fonts, banned AI marketing phrases, `repeat(3, 1fr)` / `grid-cols-3` equal card rows, `background-clip: text` gradient headlines, pill badges above `<h1>`, decorative blur blobs (`>= 48px`), `transition: all`, `ease-in`, sluggish transitions (`> 450ms`), missing `prefers-reduced-motion`, font collisions, single-polarity palettes, or cloned DOM skeletons.
- Fix every reported error and re-run `audit` until `"overall_passed": true`.
- Present `compare-previews.html` (plus a 1-line summary of each quadrant's strategic bet) and ask:
  > *"Which quadrant feels closest? You can pick one (`2`), combine cues (`2's layout, warmer`), kill directions (`kill 1 and 4`), or pull another 4."*

---

### Step 5: Record Taste Memory, Compile & Build Full Site
1. When the user reacts, update continuous contextual taste weights:
   ```bash
   python scripts/diverge.py feedback --liked "<indices>" --disliked "<indices>" --note "<user reaction>"
   ```
2. Once a winning direction (`1`–`4`) is chosen, compile its locked engineering contract:
   ```bash
   python scripts/diverge.py compile <choice>
   ```
3. Build the complete multi-section website or application:
   - Carry the chosen `separation_law`, `navigation_topology`, asymmetric `--grid-main` proportions, and domain artifact mechanics through **every lower section**—never regress into symmetric 3-card feature rows or generic pricing boxes below the fold.
4. Run `python scripts/diverge.py audit <final_html_files...>` and verify rendered layout at desktop (`1440×900`) and mobile (`390×844`) before finishing.
