---
name: oneshot-design
description: >
  Preset-free parametric web design, art direction, and deterministic anti-slop
  auditing skill. Use whenever creating websites, landing pages, portfolios, or
  web apps. Synthesizes 4 genuinely distinct Materiality, OKLCH Atmosphere, &
  Typographic Worlds (with `file://`-safe direct HTTPS WOFF2 `@font-face` rules
  and verified `latin-ext` č/š/ž glyphs) and enforces a hard HTML/CSS linter
  blocking broken grids, system-font fallbacks, `01/02/03` wireframe monotony,
  and AI slop.
---

# oneshot-design — 4-Way Parametric Web Design System

## MANDATORY TURN-1 GATE: ALWAYS DELIVER ALL 4 SITES FIRST — NEVER PICK 1 YOURSELF!

Even when the user asks for *"a presentation page"*, *"a landing page"*, or *"a website"* (singular):
1. **Turn 1 MUST deliver ALL 4 standalone sites** (`preview-1.html`, `preview-2.html`, `preview-3.html`, `preview-4.html`) + `compare-previews.html`.
2. **NEVER pick one of the 4 directions yourself** (e.g. never write *"Chosen direction: 2"* in `BRIEF.md` on Turn 1) and **NEVER jump straight to building a single `index.html`**.
3. **`diverge.py compile` and `audit --full-site` are physically locked in code** until all 4 preview files pass `diverge.py audit`.
4. **HARD STOP AFTER STEP 3:** Once `audit` passes on all 4 previews, open/present `compare-previews.html` and **END YOUR TURN IMMEDIATELY** so the user can inspect all 4 sites and reply with their choice (`1`, `2`, `3`, or `4`). Only run Step 4 (`compile` + full multi-section `index.html`) in the **next** turn after the user responds!

---

Never build generic centered-hero + 3-card + purple-gradient templates (**1st-order slop**).
Never swap in pre-baked named styles or build 4 flat gray `1px` wireframe tables with `01 / 02 / 03` monospace labels (**2nd-order / wireframe slop**).
Never invent broken layout gimmicks (ragged unfilled CSS grids, colliding borders, or 4 random boxes floating in viewport corners).

> **Python invocation:** Run `python3 scripts/diverge.py ...` (macOS/Linux) or `python scripts/diverge.py ...` (Windows) from this skill's directory (or pass its absolute path).

---

## Workflow (Follow Strictly in Order)

### Step 1: Parametric Synthesis & Domain Tension Brief (Do NOT build full pages yet)
1. Synthesize 4 maximally distant contracts across continuous $[0, 1]^{12}$ space:
   ```bash
   python scripts/diverge.py diverge "<user prompt>"
   ```
   Every run synthesizes **4 orthogonal Materiality, Color Atmosphere, & Typographic Worlds**:
   - **`atmospheric-depth-showcase`**: Rich dark mineral ground, ambient radial lighting (`--ambient-glow`), multi-layer `box-shadow` elevation + `inset 0 1px 0` specular rim, tactile rounded controls (`12px–16px`), `studio_grotesque` display voice, and an interactive elevated product/domain stage.
   - **`warm-editorial-publication`**: Authentic warm tinted paper (`C >= 0.020`, never cold gray), oversized `editorial_serif` headline, flowing asymmetric prose + pull-quote or captioned figure, underlined inline editorial CTAs, and **zero** rectangular card boxes or monospace UI chrome.
   - **`bold-chromatic-poster`**: Confident saturated color-blocked planes, `architectural_display` typography, custom multi-element illustrative/geometric SVG visual centerpiece, and high-contrast pill/bold action buttons.
   - **`precision-workbench-utility`**: Crisp luminous daylight workspace with an immediate working interactive tool/filter/configurator above the fold inside a **100%-row-aligned** grid (`padding >= 1.5rem`). *(This is the **ONLY** direction of the 4 permitted to use `--font-mono` UI labels or `01 / 02` tabular indices.)*

2. Write a short **Domain Tension Brief** (`BRIEF.md` or inline note) before coding:
   - List 5 predictable website clichés for *this exact subject* and ban them.
   - Define a **2×2 Domain Tension Matrix** (`Axis X` × `Axis Y` native to the subject matter) mapping Directions `1..4` to the 4 quadrants.

---

### Step 2: Build 4 Focused, High-Craft 1-Screen Prototypes (`<= 340` Lines Each)
Create **4 standalone files** (`preview-1.html` .. `preview-4.html`) and generate the switcher shell:
```bash
python scripts/diverge.py switcher --out <preview_dir>
```
**Mandatory Craft & Integrity Rules:**
1. **Focused Scope (`100svh–140svh`, `<= 340` lines per preview):** Spend 100% of your craft budget making each preview's hero + primary interactive centerpiece look like a **finished studio design**—never write 450-line rushed multi-section pages with broken below-the-fold Tetris grids.
2. **Verbatim Font & Token Loading (`file://`-Safe):** Paste `html_link_tags` into `<head>` AND paste `css_setup_block` (which contains direct `https://cdn.fontshare.com/...woff2` `@font-face` rules + `:root` tokens) verbatim into `<style>`. **Never** replace `@font-face` blocks with `<link href="https://api.fontshare.com/...">` (which serves protocol-relative `//` URLs that fail on `file://` and drop back to Arial/Times New Roman!).
3. **Rock-Solid Spatial & Grid Hygiene (Zero Broken Layouts):**
   - Every CSS Grid row must be cleanly occupied with aligned heights—**never** leave ragged half-empty holes or dangling boxes.
   - Every bordered or tinted container must have `padding >= var(--space-cell)` (`1.5rem–2.5rem`).
   - Section headings must have `>= 1.25rem` spacing from adjacent containers—never touch borders.
4. **Strict Visual DNA Separation:** Follow each direction's `strict_bans` verbatim. At most **1** preview may use `01 / 02 / 03` numbering or `--font-mono` UI chrome.
5. **Universal Motion & Optical Floor:**
   - Animate explicit `transform`, `opacity`, `background-color`, `color`, `border-color` using `var(--ease-out)` and `var(--duration-fast)` / `var(--duration-ui)` (`120ms–240ms`). Never `transition: all`, never `ease-in`, always include `@media (prefers-reduced-motion: reduce)`.
   - `text-wrap: balance` on headings, `text-wrap: pretty` on body prose, `44×44px` minimum touch targets, `:focus-visible` outlines, and `overflow-x: clip`.

---

### Step 3: Mandatory Deterministic Audit Gate (Before Showing User)
Run `audit` across all 4 previews together:
```bash
python scripts/diverge.py audit <preview_dir>/preview-1.html <preview_dir>/preview-2.html <preview_dir>/preview-3.html <preview_dir>/preview-4.html
```
`audit` hard-fails (`exit code 1`) on:
- Broken `file://` Fontshare `<link>`s or protocol-relative `url('//...')`
- Quarantined cliché/system-clone fonts or bland body workhorses (`Lora`, `Archivo`, etc.) used as `--font-display`
- Shared `01 / 02 / 03` numbered-list clichés or `--font-mono` overuse across `> 1` preview
- Dead-gray surface clustering (`#E7E5E5` / `#F4F5F5`), perceptual color collisions (`dE_OKLab < 0.072`), flat wireframe monotony (missing `box-shadow` depth), or uniform `--radius`
- Preview bloat (`> 340` lines), 4-corner HUD box gimmicks, `repeat(3, 1fr)` / `grid-cols-3` cards, pill badges above `<h1>`, gradient-clipped headlines, AI buzzwords/`✨`, `transition: all`, `ease-in`, missing `prefers-reduced-motion`, or cloned DOM trees

Fix every reported error and re-run `audit` until `"overall_passed": true`.

### HARD STOP — END YOUR TURN HERE!
Once `"overall_passed": true`, open/present `compare-previews.html` (with a 1-line summary of each of the 4 sites) and **STOP CALLING TOOLS / END YOUR RESPONSE**. Wait for the user to tell you which of the 4 sites (`1`–`4`) they want to expand or tweak. **DO NOT proceed to Step 4 in the same turn!**

---

### Step 4: Steer, Compile & Build the Full Website (ONLY After User Replies!)
1. Log user feedback into continuous taste memory:
   ```bash
   python scripts/diverge.py feedback --liked "<indices>" --disliked "<indices>" --note "<user note>"
   ```
2. Compile the winning direction (`1`–`4`):
   ```bash
   python scripts/diverge.py compile <choice>
   ```
3. Build the complete multi-section site/application preserving the chosen `materiality_world`, non-breaking proportional grid rhythm, `file://`-safe `@font-face` rules, and craft floor across every section.
4. Audit the finished build with `--full-site` and visually inspect at `1440×900` and `390×844`:
   ```bash
   python scripts/diverge.py audit --full-site <final_html_files...>
   ```
