# oneshot-design

An Agent Skill (`SKILL.md` + zero-dependency Python parametric synthesis & deterministic auditing engine) that prevents AI coding agents from producing:
1. **1st-Order AI Slop** (`Inter`/`Roboto`, purple gradients, centered hero + pill badge + 3 equal feature cards).
2. **2nd-OrderPreset & Wireframe Slop** (recycling 12 named JSON themes, falling back to Arial/Times on `file://`, or rendering 4 washed-out gray `1px` wireframe pages with `01 / 02 / 03` monospace lists and broken CSS Grid boxes).

## Install

```bash
npx skills@latest add Bexx1107/oneshot-design
```

---

## How v2 Works

1. **4 Orthogonal Materiality & Atmosphere Worlds (Synthesized Parametrically in OKLCH):**
   Every `diverge` run samples continuous $[0, 1]^{12}$ vectors via Latin Hypercube + Maximin sampling and synthesizes WCAG-verified (`>= 8.2:1` ink, `>= 4.75:1` muted) tokens across 4 genuinely distinct visual worlds:
   - **`atmospheric-depth-showcase`** — Deep dark mineral ground, ambient radial lighting, multi-layer `box-shadow` elevation + specular inner highlights, tactile rounded controls (`12px–16px`), and `studio_grotesque` display typography.
   - **`warm-editorial-publication`** — Authentic warm tinted paper (`C >= 0.020`, never cold gray), expressive `editorial_serif` headlines, flowing magazine prose, pull-quotes/captioned figures, underlined links, and **zero** rectangular card boxes or monospace chrome.
   - **`bold-chromatic-poster`** — Saturated color-blocked grounds, `architectural_display` faces, custom geometric/illustrative SVG centerpiece, and high-contrast pill/bold buttons.
   - **`precision-workbench-utility`** — Crisp luminous daylight workspace with an immediate interactive tool above the fold in a 100%-row-aligned grid *(the only slot allowed to use `--font-mono` UI labels or `01 / 02` indices)*.

2. **`file://`-Safe Direct HTTPS WOFF2 + Full `latin-ext` (`č / š / ž`) Coverage:**
   Compiled from **334 real `latin-ext` verified typefaces** across Google Fonts and Indian Type Foundry's Fontshare API (`data/typefaces.json`). Emits direct `https://cdn.fontshare.com/...woff2` `@font-face` rules (avoiding `api.fontshare.com/v2/css`'s protocol-relative `//` URLs that fail on `file://`), blocks MS Office clones (`Caladea`, `Carlito`, `Arimo`, `Tinos`), and bans bland workhorses (`Lora`, `Archivo`) from display headlines.

3. **Deterministic HTML/CSS Slop, Homogeneity & Broken-Layout Auditor (`audit`):**
   Hard-fails (`exit code 1`) on `file://`-incompatible font links, cliché/workhorse display fonts, `01 / 02 / 03` list monotony (`> 1` preview), `--font-mono` overuse (`> 1` preview), washed-out gray collisions (`dE_OKLab < 0.072`), missing `box-shadow` depth, uniform `--radius`, preview bloat (`> 340` lines), 4-corner HUD gimmicks, `repeat(3, 1fr)` grids, pill badges, gradient text, AI buzzwords, `transition: all`, `ease-in`, missing `prefers-reduced-motion`, and cloned DOM skeletons.

---

## CLI Reference

```bash
# 1. Synthesize 4 preset-free design contracts
python scripts/diverge.py diverge "presentation page for local desktop AI agent"

# 2. Create an interactive 1-4 keyboard + Desktop/Mobile iframe switcher
python scripts/diverge.py switcher --out ./previews

# 3. Deterministically audit all 4 previews (enforces <= 340-line focused scope & cross-preview divergence)
python scripts/diverge.py audit ./previews/preview-1.html ./previews/preview-2.html ./previews/preview-3.html ./previews/preview-4.html

# 4. Record user reaction into continuous taste memory
python scripts/diverge.py feedback --liked "2" --disliked "1,4" --note "love the warm editorial direction"

# 5. Compile winning direction & audit final full-site build
python scripts/diverge.py compile 2
python scripts/diverge.py audit --full-site ./index.html
```
