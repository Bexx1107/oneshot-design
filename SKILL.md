---
name: oneshot-design
description: >
  Preset-free 4-way parametric web design, art direction, and deterministic
  50-tell anti-slop auditing skill. Use whenever creating websites, landing
  pages, portfolios, or web apps. Enforces 4 structurally incompatible spatial
  macro-architectures, continuous OKLCH color atmospheres, `file://`-safe direct
  HTTPS WOFF2 `latin-ext` fonts, and a hard HTML/CSS linter blocking 50 concrete
  2026 AI design tells.
---

# oneshot-design — 4-Way Parametric Web Design System (v3)

## MANDATORY TURN-1 GATE: ALWAYS DELIVER ALL 4 SITES FIRST — NEVER PICK 1 YOURSELF!

Even when the user asks for *"a presentation page"*, *"a landing page"*, or *"a website"* (singular):
1. **Turn 1 MUST deliver ALL 4 standalone sites** (`preview-1.html`, `preview-2.html`, `preview-3.html`, `preview-4.html`) + `compare-previews.html`.
2. **NEVER pick one of the 4 directions yourself** and **NEVER jump straight to building a single `index.html`**. `compile` and `audit --full-site` are physically locked in Python until all 4 preview files pass `diverge.py audit`.
3. **Read `references/50-ai-tells.md` BEFORE writing any HTML/CSS** so you don't trip the deterministic 50-tell auditor.
4. **HARD STOP AFTER STEP 3:** Once 4-file `audit` passes, present `compare-previews.html` and **END YOUR TURN IMMEDIATELY** so the user can inspect all 4 sites and pick `1`, `2`, `3`, or `4`.

> **Python invocation:** Run `python3 scripts/diverge.py ...` (macOS/Linux) or `python scripts/diverge.py ...` (Windows) from this skill's directory (or pass its absolute path).

---

## Top 2026 AI Design Tells That Will Immediately Fail `audit`

Read `references/50-ai-tells.md` for the full 50-item list. In particular, **NEVER** generate:
- **Left-Text / Right-Window 2-Column Hero Clones:** Do NOT build `[Eyebrow + Big H1 + Paragraph + 2 Buttons on Left] | [Framed Window/Box on Right]`. Every preview MUST follow its own assigned `macro_architecture`!
- **Small Text / Eyebrow / Status-Dot / `·` Triplet Above `<h1>`:** NEVER place a `<p class="kicker|eyebrow|crumb">`, pulsing/glowing `8px` status dot, pill badge, or `"Early release · v0.1.0 · Windows"` line directly above `<h1>`. Let `<h1>` lead directly!
- **Fake macOS 3-Dot Windows & Fake Hero Chat Bubbles:** NEVER draw `.winbar` titlebars with 3 `.dot` circles or simulated `.msg-user` / `.msg-ai` chat bubbles in a hero card.
- **Accent-Colored Keyword Inside `<h1>`:** NEVER wrap 1–2 words inside `<h1>` in `<em>` or `<span>` with `color: var(--accent)` or `background-clip: text`.
- **Floating Frosted-Glass Pill Navbar:** NEVER build a `border-radius: 999px` + `backdrop-filter: blur(...)` floating top capsule bar, and NEVER put `body::before` radial glow blobs or `radial-gradient` dot-matrix wallpaper on `<body>`.
- **Cloned 3-Tab Switchers & `[Solid] + [Ghost]` Dual-CTA Pairs:** At most **1** of the 4 previews may use a tabbed switcher (`[role="tablist"]` / `aria-selected`), `01 / 02 / 03` numbering, or `--font-mono` UI chrome. Use ONE decisive primary CTA button or inline underlined editorial links—not `[Solid Button] + [Ghost Button]` pairs everywhere.
- **Em-Dash (`—`) Spam & Meta-AI Bragging:** Max **1** em-dash (`—`) per preview! Write normal sentences with periods/commas, and NEVER write self-conscious meta-AI lines like *"and this page will not pretend otherwise"*, *"not a screenshot"*, or *"early and open about it"*.

---

## Workflow (Follow Strictly in Order)

### Step 1: Parametric Synthesis & Domain Tension Brief
1. Run:
   ```bash
   python scripts/diverge.py diverge "<user prompt>"
   ```
   Each of the 4 directions receives a **mutually exclusive Spatial Macro-Architecture + Materiality World**:
   - **`full-width-stage-over-plinth` (`atmospheric-depth-showcase`)**: Flush top bar (`0px` radius) -> compact 3-cell horizontal header plinth (`[H1 alone] | [2-sentence plain summary] | [1 single CTA button]`) -> **100%-width** elevated interactive domain stage below (`box-shadow: var(--shadow-elevated)`).
   - **`broadsheet-3col-editorial` (`warm-editorial-publication`)**: Print masthead -> **100%-width** oversized `editorial_serif` `<h1>` -> **3-column** asymmetric magazine spread (`190px` margin colophon | central flowing prose + inline underlined links | unboxed pull-quote or open typographic figure).
   - **`inverted-left-visual-poster` (`bold-chromatic-poster`)**: Edge-to-edge color-blocked canvas where the **LEFT 58% (`--surface-alt` first child)** holds a custom architectural/domain SVG diagram (zero `< />`/gear/speech-bubble clipart, zero Gumroad `5px 5px 0` sticker shadows!) and the **RIGHT 42%** holds `<h1>` directly + concise prose + 1 bold button.
   - **`app-shell-sidebar-workbench` (`precision-workbench-utility`)**: Persistent `220px` left workspace rail + immediate full-height interactive filterable explorer/matrix with live search/filter controls (zero marketing hero pitch).

2. Write a short **Domain Tension Brief** (`BRIEF.md`) mapping Directions `1..4` across a **2×2 Domain Tension Matrix** native to the subject matter.

---

### Step 2: Build 4 Focused, High-Craft 1-Screen Sites (`<= 340` Lines Each) + Switcher
Create `preview-1.html` .. `preview-4.html` and run:
```bash
python scripts/diverge.py switcher --out <preview_dir>
```
- **Paste `html_link_tags` and `css_setup_block` verbatim** (keeps direct `https://cdn.fontshare.com/...woff2` `@font-face` rules intact so `file://` never falls back to Arial/Times, with full `latin-ext` `č/š/ž` glyph coverage).
- **4 Distinct Interaction Mechanics:** Give each preview a different real interaction (e.g. live search/filter matrix, interactive file-diff / architecture layer toggle, interactive command/config builder, range parameter inspector)—never clone the same 3-tab widget across 3 files!
- **Grid & Motion Craft Floor:** Every grid row cleanly filled (`padding >= var(--space-cell)`), `text-wrap: balance` on headings, `text-wrap: pretty` on prose, `44×44px` hit targets, `:focus-visible`, explicit `transform`/`opacity`/`background-color`/`color` transitions (`120ms–240ms` `var(--ease-out)`), and `@media (prefers-reduced-motion: reduce)`.

---

### Step 3: Mandatory Deterministic 50-Tell Audit Gate & HARD STOP
Run:
```bash
python scripts/diverge.py audit <preview_dir>/preview-1.html <preview_dir>/preview-2.html <preview_dir>/preview-3.html <preview_dir>/preview-4.html
```
Fix every reported violation and re-run `audit` until `"overall_passed": true`.

**HARD STOP — END YOUR TURN HERE!** Present `compare-previews.html` (with a 1-line summary of each of the 4 sites) and wait for the user to reply with their choice (`1`–`4`). **DO NOT run `compile` in this turn!**

---

### Step 4: Steer, Compile & Build the Full Website (ONLY After User Replies!)
1. Record user feedback:
   ```bash
   python scripts/diverge.py feedback --liked "<indices>" --disliked "<indices>" --note "<user note>"
   ```
2. Compile the user's chosen direction (`1`–`4`):
   ```bash
   python scripts/diverge.py compile <choice>
   ```
3. Build the complete multi-section site obeying the chosen `macro_architecture`, `materiality_world`, and `references/50-ai-tells.md`, then run final audit + `1440×900` / `390×844` visual QA:
   ```bash
   python scripts/diverge.py audit --full-site <final_html_files...>
   ```
