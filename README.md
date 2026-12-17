# oneshot-design

An Agent Skill (`SKILL.md` + zero-dependency Python parametric synthesis & deterministic auditing engine) that stops AI coding agents from generating **both**:
1. **1st-Order AI Slop** (`Inter`/`Roboto`, purple-indigo gradients, centered hero + pill badge + 3 equal feature cards).
2. **2nd-Order "Indie Preset" Slop** (recycling the same 10–12 hardcoded named styles like *"Swiss Editorial"*, *"Neo-Brutalist Zine"*, *"Retro OS98"*, or overexposed starter-pack fonts like `Space Grotesk`, `Playfair Display`, `Fraunces`, and `Plus Jakarta Sans`).

## Install

```bash
npx skills@latest add Bexx1107/oneshot-design
```

---

## How It Works (Zero Hardcoded Style Presets)

Instead of picking 4 options out of a static 12-theme JSON table, `scripts/diverge.py` synthesizes **4 genuinely distinct website contracts** on every run:

1. **Continuous 12-Axis Latin Hypercube + Maximin Sampling:** Samples 4 maximally separated vectors in $[0, 1]^{12}$ conditioned on per-domain taste memory (`taste.json`) with exploration jitter.
2. **Procedural Perceptual Color Science (OKLCH + WCAG Solver):** Computes tinted neutrals and harmonic accents directly in `oklch()` using parabolic chroma scaling and lightness-linked hue shifting, binary-searching sRGB gamut bounds and mathematically verifying WCAG contrast ratios (`>= 8:1` primary ink, `>= 4.65:1` muted ink).
3. **Metric-Driven Typeface Pairing (400+ Real Measured Fonts):** Pairs `Display` + `Body` + `Mono` typefaces from `data/typefaces.json`—compiled directly from **Google Fonts** (`fonts.google.com/metadata/fonts`) and **Indian Type Foundry's Fontshare API** (`api.fontshare.com/v2/fonts`) optical metrics, with exact valid weights (zero 404 font links), cliché font quarantine, and a 36-font rolling cooldown.
4. **Orthogonal Functional & Structural Constraints:** Assigns 4 mutually exclusive **Above-the-Fold Entry Modes** (`live-utility-first`, `editorial-argument-lead`, `focal-canvas-hud`, `split-ledger-matrix`), 4 distinct **Navigation Topologies**, 4 **Separation Laws**, and compound proportional grids—guided by a **2×2 Domain Tension Matrix** native to the subject matter.
5. **Deterministic HTML/CSS Slop & DOM-Clone Auditor (`audit`):** Statically parses generated HTML/CSS files and fails (`exit code 1`) on cliché fonts, AI marketing buzzwords, `repeat(3, 1fr)` / `grid-cols-3` card rows, gradient-clipped headlines, pill badges above `<h1>`, `transition: all`, `ease-in`, missing `prefers-reduced-motion`, or isomorphic DOM cloning across the 4 previews.

---

## CLI Reference

```bash
# 1. Synthesize 4 preset-free design contracts
python scripts/diverge.py diverge "bespoke acoustic guitar luthier in Granada"

# 2. Create an interactive 1-4 keyboard/mobile-toggle iframe comparison shell
python scripts/diverge.py switcher --out ./previews

# 3. Deterministically audit all 4 previews for slop, craft bugs, and DOM cloning
python scripts/diverge.py audit ./previews/preview-1.html ./previews/preview-2.html ./previews/preview-3.html ./previews/preview-4.html

# 4. Update continuous contextual taste memory from user reactions
python scripts/diverge.py feedback --liked "2" --disliked "1,4" --note "prefer high-contrast light ground"

# 5. Compile winning direction into a locked full-build contract
python scripts/diverge.py compile 2

# (Optional) Refresh data/typefaces.json from live Google Fonts + Fontshare APIs
python scripts/build_typefaces.py
```

## Structure

```text
.
├── SKILL.md                   # Agent instructions & 5-step workflow
├── README.md                  # Documentation & CLI reference
├── data/
│   └── typefaces.json         # 400+ real measured Google Fonts & Fontshare optical records
└── scripts/
    ├── diverge.py             # Stdlib-only parametric synthesizer, switcher & HTML/CSS auditor
    └── build_typefaces.py     # Live API compiler for data/typefaces.json
```
