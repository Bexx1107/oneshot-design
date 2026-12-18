#!/usr/bin/env python3
"""
Preset-Free Parametric Design Synthesis & Deterministic 50-Tell Anti-Slop Auditor (v3).
Zero external dependencies (Python 3.10+ stdlib only).

Enforces:
  1. 4 Structurally Incompatible Macro-Architectures so previews NEVER collapse into
     `[Small Eyebrow + Big H1 + Paragraph + 2 Buttons on Left] | [Window/Card on Right]`.
  2. Deterministic detection of 2026 AI Design Tells (see `references/50-ai-tells.md`):
     - Eyebrow/kicker lines, status dots, pill badges, or `·` triplets above `<h1>`
     - Colored `<em>`/`<span>` keyword highlights inside `<h1>`
     - Fake 3-dot macOS `.winbar` windows & simulated user/AI chat bubbles
     - Floating `999px` frosted-glass pill navbars & fixed `body::before` glow blobs
     - Solid + Ghost dual-CTA pairs, `li::before` colored-dot bullet lists, `side-tab` stripes
     - Cloned 3-tab widgets across previews, >1 two-column split, dot-matrix wallpapers
     - Em-dash (`—`) addiction (>1 per preview) & self-conscious "honest AI" meta-bragging
  3. `file://`-safe direct HTTPS Fontshare WOFF2 `@font-face` rules + `latin-ext` (č/š/ž) support
     + hard 4-SITE STATE-MACHINE GATE locking `compile` until all 4 previews pass `audit`.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TYPEFACES_PATH = BASE_DIR / "data" / "typefaces.json"
TASTE_PATH = BASE_DIR / "taste.json"
SESSION_PATH = BASE_DIR / ".last_session.json"

AXES = [
    "surface_lightness",
    "hue_angle",
    "chroma_energy",
    "harmony_offset",
    "serif_tension",
    "type_scale_contrast",
    "spatial_density",
    "edge_sharpness",
    "grid_asymmetry",
    "type_expressiveness",
    "motion_stiffness",
    "tactile_grain",
]

# 4 Mutually Exclusive Spatial Macro-Architectures & Materiality Worlds.
# NONE of the 4 allow `[Eyebrow + H1 + Text + 2 Buttons on Left] | [Mockup Window on Right]`.
MATERIALITY_WORLDS = [
    {
        "id": "atmospheric-depth-showcase",
        "title": "Full-Width Interactive Stage + Compact Horizontal Plinth (Dark Tactile Depth)",
        "atmosphere_mode": "deep_dark",
        "display_voice": "studio_grotesque",
        "radius_choices": ["10px", "12px", "14px"],
        "macro_architecture": "full-width-stage-over-plinth",
        "grid_css": "minmax(0, 1.25fr) minmax(0, 1fr) auto",
        "nav_pattern": (
            "Flush full-width top bar (`border-bottom: 1px solid var(--hairline)`, `border-radius: 0`—"
            "NEVER a detached floating `999px` blurred pill navbar!)."
        ),
        "composition_directive": (
            "VERTICAL FULL-WIDTH ARCHITECTURE (NO left-text / right-window 2-column hero split!): "
            "Place a compact 3-cell horizontal header plinth across the top (`grid-template-columns: var(--grid-main)`: "
            "Cell 1 = `<h1>` headline ALONE with ZERO eyebrow/kicker above it; Cell 2 = concise 2-sentence plain summary; "
            "Cell 3 = ONE single decisive primary CTA button—NO second ghost button!). Directly beneath the plinth, "
            "span a 100%-width (`1100px+`) elevated interactive domain stage (`box-shadow: var(--shadow-elevated)`) "
            "demonstrating real domain mechanics (e.g. interactive file-diff viewer, architecture inspector, or live command builder—"
            "NEVER a fake 3-dot macOS window and NEVER simulated user/AI chat bubbles!)."
        ),
        "strict_bans": [
            "NO 2-column `[Left Text | Right Window]` hero split.",
            "NO floating `border-radius: 999px` frosted-glass pill navbar.",
            "NO small kicker/eyebrow or glowing status dot above `<h1>`.",
            "NO fake 3-dot macOS window titlebars (`.winbar`/`.dot`) and NO simulated chat bubbles.",
            "NO `[Solid Button] + [Ghost Button]` dual-CTA pair—use ONE primary trigger.",
        ],
        "allows_mono_chrome": False,
        "requires_elevation_shadow": True,
    },
    {
        "id": "warm-editorial-publication",
        "title": "Broadsheet Masthead -> Full-Width Headline -> 3-Column Magazine Spread",
        "atmosphere_mode": "warm_paper",
        "display_voice": "editorial_serif",
        "radius_choices": ["0px"],
        "macro_architecture": "broadsheet-3col-editorial",
        "grid_css": "190px minmax(0, 1.35fr) minmax(0, 0.95fr)",
        "nav_pattern": (
            "Classic print publication masthead (`border-bottom: 1px solid var(--ink)`): publication/project "
            "wordmark left, plain edition/date line right—zero pill badges."
        ),
        "composition_directive": (
            "PRINT BROADSHEET ARCHITECTURE: First, set `<h1>` across 100% of the container width at dramatic "
            "display scale (ZERO eyebrow/kicker above `<h1>`, ZERO colored `<em>`/`<span>` words inside `<h1>`). "
            "Below `<h1>`, divide into a 3-column asymmetric editorial spread (`190px minmax(0, 1.35fr) minmax(0, 0.95fr)`): "
            "Column 1 = narrow specification/colophon margin facts separated by delicate horizontal rules; "
            "Column 2 = flowing multi-paragraph editorial prose with inline underlined action links (zero boxy buttons); "
            "Column 3 = unboxed pull-quote or open typographic diagram/figure with an italic caption (NO bordered card box, NO 3-tab widget!)."
        ),
        "strict_bans": [
            "ZERO bordered card boxes (`border: 1px solid` rectangles wrapping figures or features).",
            "ZERO 3-tab switcher widgets, dashboard tabs, or monospace UI labels.",
            "ZERO CSS dot-matrix `radial-gradient` background wallpaper.",
            "ZERO eyebrows/kickers above `<h1>`.",
        ],
        "allows_mono_chrome": False,
        "requires_elevation_shadow": False,
    },
    {
        "id": "bold-chromatic-poster",
        "title": "Inverted Left-Visual / Right-Poster Color-Blocked Canvas",
        "atmosphere_mode": "chromatic_field",
        "display_voice": "architectural_display",
        "radius_choices": ["6px", "18px"],
        "macro_architecture": "inverted-left-visual-poster",
        "grid_css": "minmax(0, 1.28fr) minmax(0, 0.92fr)",
        "nav_pattern": (
            "Minimal edge-to-edge split strip integrated directly into the top of the canvas (bold wordmark left, "
            "direct link right—no hard offset sticker shadows)."
        ),
        "composition_directive": (
            "INVERTED POSTER ARCHITECTURE (`100svh` edge-to-edge color-blocked split where the VISUAL CANVAS IS ON THE LEFT "
            "and typography is on the RIGHT—breaking left-text/right-box SaaS monotony!): "
            "First child (Left `58%`, `--surface-alt` full-bleed plane) = bold custom geometric/architectural SVG poster diagram "
            "specific to the domain (NO `< />` code brackets, NO toothed gear clipart, NO 3-dot speech bubbles, NO double-nested card frames, "
            "NO 3-tab switcher!). Second child (Right `42%`, `--surface` plane with generous padding) = `<h1>` directly at the top "
            "(ZERO kicker above `<h1>`, ZERO accent-colored `<em>` inside `<h1>`!), concise plain prose, and ONE bold button (NO Gumroad `5px 5px 0` hard offset shadows!)."
        ),
        "strict_bans": [
            "VISUAL PLANE MUST BE FIRST (LEFT) IN DOM & LAYOUT—never `[Left Text | Right Box]`!",
            "NO Gumroad-clone `5px 5px 0` / `10px 10px 0` hard offset sticker shadows.",
            "NO `< />` code brackets, gear icons, or speech-bubble clipart in SVG.",
            "NO colored `<em>`/`<span>` keyword inside `<h1>` and NO `li::before` colored-dot bullet lists.",
        ],
        "allows_mono_chrome": False,
        "requires_elevation_shadow": False,
    },
    {
        "id": "precision-workbench-utility",
        "title": "Persistent Left Sidebar + Live Interactive Explorer Matrix (Zero Hero Pitch)",
        "atmosphere_mode": "crisp_daylight",
        "display_voice": "humanist_craft",
        "radius_choices": ["4px"],
        "macro_architecture": "app-shell-sidebar-workbench",
        "grid_css": "220px minmax(0, 1fr)",
        "nav_pattern": (
            "Persistent left workspace rail (`220px`, `border-right: 1px solid var(--hairline)`) with clean navigation, "
            "build requirements, and direct links (NO `inset 3px 0 0` side-tab accent stripes)."
        ),
        "composition_directive": (
            "APP-SHELL WORKBENCH ARCHITECTURE (ZERO marketing hero pitch!): Left `220px` sidebar + right fluid interactive "
            "explorer workspace. Top of workspace holds a compact functional toolbar (`<h1>` title on left—ZERO breadcrumb/eyebrow "
            "kicker above `<h1>`!—and live search input or filter controls on right). Below the toolbar is an immediate working "
            "interactive table/matrix + inline detail inspector with 100%-aligned row heights and `>= 1.5rem` cell padding."
        ),
        "strict_bans": [
            "NO breadcrumb/kicker line above `<h1>`.",
            "NO `inset 2px/3px 0 0 var(--accent)` or `border-left: 3px solid` side-tab stripes.",
            "NEVER leave ragged unfilled CSS grid cells.",
        ],
        "allows_mono_chrome": True,
        "requires_elevation_shadow": False,
    },
]

BANNED_SLOP_PHRASES = [
    "supercharge your",
    "elevate your",
    "unleash the power",
    "unleash your",
    "seamless experience",
    "seamlessly integrate",
    "next-generation",
    "cutting-edge",
    "revolutionize",
    "empower your",
    "crafted with care",
    "reimagining the future",
    "transform the way you",
    "unlock the full potential",
    "welcome to our website",
    "lorem ipsum",
    "dolor sit amet",
    # Self-conscious "honest AI" meta-bragging tells
    "will not pretend otherwise",
    "won't pretend otherwise",
    "not a screenshot",
    "no hype, no",
    "no fluff",
    "no roadmap promises",
    "early and open about it",
]


# ---------------------------------------------------------------------------
# Perceptual Color Science: OKLCH <-> OKLab -> Gamut-Clamped sRGB + WCAG
# ---------------------------------------------------------------------------

def _oklab_to_linear_srgb(L: float, a: float, b: float) -> tuple[float, float, float]:
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return r, g, bl


def _in_srgb_gamut(r: float, g: float, b: float, eps: float = 1e-4) -> bool:
    return (-eps <= r <= 1.0 + eps) and (-eps <= g <= 1.0 + eps) and (-eps <= b <= 1.0 + eps)


def _linear_to_srgb_channel(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def oklch_to_gamut_srgb(L: float, C: float, H_deg: float) -> tuple[str, str, tuple[float, float, float], float]:
    L = max(0.0, min(1.0, L))
    H_rad = math.radians(H_deg % 360.0)
    cos_h, sin_h = math.cos(H_rad), math.sin(H_rad)

    lo, hi = 0.0, max(0.0, C)
    if not _in_srgb_gamut(*_oklab_to_linear_srgb(L, hi * cos_h, hi * sin_h)):
        for _ in range(22):
            mid = 0.5 * (lo + hi)
            if _in_srgb_gamut(*_oklab_to_linear_srgb(L, mid * cos_h, mid * sin_h)):
                lo = mid
            else:
                hi = mid
        C_clamped = lo
    else:
        C_clamped = hi

    r_lin, g_lin, b_lin = _oklab_to_linear_srgb(L, C_clamped * cos_h, C_clamped * sin_h)
    r_lin, g_lin, b_lin = max(0.0, min(1.0, r_lin)), max(0.0, min(1.0, g_lin)), max(0.0, min(1.0, b_lin))

    r8 = round(_linear_to_srgb_channel(r_lin) * 255)
    g8 = round(_linear_to_srgb_channel(g_lin) * 255)
    b8 = round(_linear_to_srgb_channel(b_lin) * 255)
    return f"#{r8:02X}{g8:02X}{b8:02X}", f"oklch({L:.3f} {C_clamped:.4f} {(H_deg % 360.0):.1f})", (r_lin, g_lin, b_lin), C_clamped


def relative_luminance(rgb_lin: tuple[float, float, float]) -> float:
    return 0.2126 * rgb_lin[0] + 0.7152 * rgb_lin[1] + 0.0722 * rgb_lin[2]


def wcag_contrast(rgb1: tuple[float, float, float], rgb2: tuple[float, float, float]) -> float:
    y1, y2 = relative_luminance(rgb1), relative_luminance(rgb2)
    return (max(y1, y2) + 0.05) / (min(y1, y2) + 0.05)


def _escape_ai_neon_purple_pink(hue: float, is_dark: bool) -> float:
    """Keeps accents out of the cliche 250..348 deg indigo/purple/bubblegum-magenta SaaS band."""
    hue = hue % 360.0
    if is_dark and 248.0 <= hue <= 348.0:
        # Map cleanly across warm amber, copper, emerald, jade, or sky-cobalt (25..215 deg)
        return (32.0 + ((hue - 248.0) / 100.0) * 175.0) % 360.0
    if not is_dark and 256.0 <= hue <= 312.0:
        return (hue + 68.0) % 360.0
    return hue


def synthesize_atmosphere_palette(vec: list[float], atmosphere_mode: str) -> dict:
    v_light, v_hue, v_chroma, v_harmony = vec[0], vec[1], vec[2], vec[3]
    raw_hue = (v_hue * 360.0) % 360.0

    if atmosphere_mode == "deep_dark":
        is_dark = True
        base_hue = _escape_ai_neon_purple_pink(raw_hue, True)
        L_surf = 0.138 + 0.042 * v_light
        C_surf = 0.010 + 0.020 * v_chroma
        L_alt = L_surf + 0.046
        L_elev = L_surf + 0.084
        L_ink, L_muted, L_hair = 0.955, 0.735, L_surf + 0.130

    elif atmosphere_mode == "warm_paper":
        is_dark = False
        base_hue = 46.0 + (v_hue * 42.0)  # 46..88 deg authentic warm paper/ochre/sand
        L_surf = 0.908 + 0.022 * v_light
        C_surf = 0.028 + 0.020 * (0.35 + 0.65 * v_chroma)
        L_alt = L_surf - 0.055
        L_elev = min(0.985, L_surf + 0.032)
        L_ink, L_muted, L_hair = 0.160, 0.405, L_surf - 0.130

    elif atmosphere_mode == "chromatic_field":
        is_dark = v_light < 0.52
        base_hue = _escape_ai_neon_purple_pink(raw_hue, is_dark)
        if is_dark:
            L_surf = 0.215 + 0.062 * (v_light / 0.52)
            C_surf = 0.052 + 0.052 * (0.4 + 0.6 * v_chroma)
            L_alt = L_surf - 0.055
            L_elev = L_surf + 0.062
            L_ink, L_muted, L_hair = 0.962, 0.775, L_surf + 0.135
        else:
            L_surf = 0.872 + 0.042 * ((v_light - 0.52) / 0.48)
            C_surf = 0.042 + 0.042 * (0.4 + 0.6 * v_chroma)
            L_alt = L_surf - 0.068
            L_elev = min(0.985, L_surf + 0.055)
            L_ink, L_muted, L_hair = 0.155, 0.395, L_surf - 0.145

    else:  # crisp_daylight
        is_dark = False
        base_hue = _escape_ai_neon_purple_pink(raw_hue, False)
        L_surf = 0.982 + 0.010 * v_light
        C_surf = 0.004 + 0.007 * v_chroma
        L_alt, L_elev = 0.944, 0.996
        L_ink, L_muted, L_hair = 0.145, 0.435, 0.865

    surf_hex, surf_ok, surf_rgb, c_actual = oklch_to_gamut_srgb(L_surf, C_surf, base_hue)
    alt_hex, alt_ok, _, _ = oklch_to_gamut_srgb(L_alt, C_surf * 1.15, (base_hue + 4.0) % 360.0)
    elev_hex, elev_ok, _, _ = oklch_to_gamut_srgb(L_elev, C_surf * 0.85, base_hue)
    ink_hex, ink_ok, ink_rgb, _ = oklch_to_gamut_srgb(L_ink, min(0.024, C_surf * 0.6), base_hue)
    muted_hex, muted_ok, muted_rgb, _ = oklch_to_gamut_srgb(L_muted, min(0.032, C_surf * 0.8), base_hue)
    hair_hex, hair_ok, _, _ = oklch_to_gamut_srgb(L_hair, min(0.032, C_surf * 0.9), base_hue)

    step_dir = 0.022 if is_dark else -0.022
    for _ in range(14):
        if wcag_contrast(surf_rgb, muted_rgb) >= 4.75:
            break
        L_muted = max(0.08, min(0.95, L_muted + step_dir))
        muted_hex, muted_ok, muted_rgb, _ = oklch_to_gamut_srgb(L_muted, min(0.03, C_surf * 0.7), base_hue)

    for _ in range(12):
        if wcag_contrast(surf_rgb, ink_rgb) >= 8.2:
            break
        L_ink = max(0.05, min(0.98, L_ink + step_dir))
        ink_hex, ink_ok, ink_rgb, _ = oklch_to_gamut_srgb(L_ink, min(0.02, C_surf * 0.5), base_hue)

    harmony_angles = [28.0, 135.0, 165.0, 205.0]
    delta_h = harmony_angles[min(3, int(v_harmony * 4))] + (v_harmony * 18.0)
    accent_hue = _escape_ai_neon_purple_pink(base_hue + delta_h, is_dark)

    accent_L = 0.73 + 0.08 * v_chroma if is_dark else 0.45 + 0.09 * v_chroma
    accent_C = 0.130 + 0.075 * v_chroma
    acc_hex, acc_ok, acc_rgb, _ = oklch_to_gamut_srgb(accent_L, accent_C, accent_hue)

    acc_dir = 0.025 if is_dark else -0.025
    for _ in range(14):
        if wcag_contrast(surf_rgb, acc_rgb) >= 3.25:
            break
        accent_L = max(0.22, min(0.89, accent_L + acc_dir))
        acc_hex, acc_ok, acc_rgb, _ = oklch_to_gamut_srgb(accent_L, accent_C, accent_hue)

    _, dark_on_acc_ok, dark_on_acc_rgb, _ = oklch_to_gamut_srgb(0.13, 0.012, accent_hue)
    _, light_on_acc_ok, light_on_acc_rgb, _ = oklch_to_gamut_srgb(0.975, 0.008, accent_hue)
    acc_ink_ok = dark_on_acc_ok if wcag_contrast(acc_rgb, dark_on_acc_rgb) >= wcag_contrast(acc_rgb, light_on_acc_rgb) else light_on_acc_ok

    shadow_elev = (
        "0 24px 48px -12px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.08)"
        if is_dark
        else "0 18px 40px -14px rgba(15, 18, 24, 0.10), 0 2px 6px -1px rgba(15, 18, 24, 0.05)"
    )

    return {
        "atmosphere_mode": atmosphere_mode,
        "polarity": "dark" if is_dark else "light",
        "base_hue_deg": round(base_hue, 1),
        "accent_hue_deg": round(accent_hue, 1),
        "surface_lightness": round(L_surf, 3),
        "surface_chroma": round(c_actual, 4),
        "verified_contrast": {
            "ink_on_surface": round(wcag_contrast(surf_rgb, ink_rgb), 2),
            "muted_on_surface": round(wcag_contrast(surf_rgb, muted_rgb), 2),
            "accent_on_surface": round(wcag_contrast(surf_rgb, acc_rgb), 2),
        },
        "tokens": {
            "--surface": surf_ok,
            "--surface-hex": surf_hex,
            "--surface-alt": alt_ok,
            "--surface-elevated": elev_ok,
            "--ink": ink_ok,
            "--ink-hex": ink_hex,
            "--ink-muted": muted_ok,
            "--hairline": hair_ok,
            "--accent": acc_ok,
            "--accent-hex": acc_hex,
            "--accent-ink": acc_ink_ok,
            "--shadow-elevated": shadow_elev,
        },
    }


# ---------------------------------------------------------------------------
# `file://`-Safe Typeface Selection & Inline @font-face Generation
# ---------------------------------------------------------------------------

def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _pick_target_weights(weights: list[int]) -> list[int]:
    max_disp_w = max(w for w in weights if w <= 800) if any(w <= 800 for w in weights) else weights[-1]
    target_ws = []
    for candidate in (400, max_disp_w, 700, 500, 600, min(weights)):
        if candidate in weights and candidate not in target_ws:
            target_ws.append(candidate)
    return sorted(target_ws[:4])


def _build_font_loading_assets(selected_fonts: list[dict]) -> tuple[list[str], str]:
    gf_parts: list[str] = []
    font_face_blocks: list[str] = []
    seen: set[tuple[str, str]] = set()

    for f in selected_fonts:
        key = (f["provider"], f["family"])
        if key in seen:
            continue
        seen.add(key)

        target_ws = _pick_target_weights(sorted(set(f["weights"])))
        if f["provider"] == "google":
            w_str = ";".join(str(w) for w in target_ws)
            gf_parts.append(f"family={f['slug']}:wght@{w_str}")
        elif f["provider"] == "fontshare":
            woff_map = f.get("woff2_files") or {}
            for w in target_ws:
                url = woff_map.get(str(w))
                if url:
                    font_face_blocks.append(
                        f"@font-face {{\n"
                        f"  font-family: '{f['family']}';\n"
                        f"  src: url('{url}') format('woff2');\n"
                        f"  font-weight: {w};\n"
                        f"  font-style: normal;\n"
                        f"  font-display: swap;\n"
                        f"}}"
                    )

    link_tags = []
    if gf_parts:
        gf_url = f"https://fonts.googleapis.com/css2?{'&'.join(gf_parts)}&display=swap"
        link_tags.append(f'<link rel="stylesheet" href="{gf_url}">')

    return link_tags, "\n".join(font_face_blocks)


def select_world_font_triad(
    vec: list[float],
    target_voice: str,
    allows_mono: bool,
    pool: list[dict],
    used_families: set[str],
    recent_cooldown: set[str],
) -> dict:
    v_expr = vec[9]
    voice_pool = [
        f for f in pool
        if f.get("display_voice") == target_voice and f["family"] not in used_families
    ]
    if not voice_pool:
        voice_pool = [f for f in pool if f["can_display"] and f["family"] not in used_families]

    def score_disp(f: dict) -> float:
        m = f["metrics"]
        dist = abs(m["expressiveness"] - (0.35 + 0.55 * v_expr))
        studio_bonus = -0.22 if f["provider"] == "fontshare" else 0.0
        cooldown_pen = 0.70 if f["family"] in recent_cooldown else 0.0
        return dist + studio_bonus + cooldown_pen + random.uniform(0.0, 0.22)

    disp = min(voice_pool, key=score_disp)
    used_families.add(disp["family"])

    prefer_body_serif = target_voice == "editorial_serif" and vec[4] > 0.72
    body_pool = [
        f for f in pool
        if f["can_body"]
        and f["family"] not in used_families
        and ((f["metrics"]["serifness"] >= 0.6) if prefer_body_serif else (f["metrics"]["serifness"] < 0.4))
    ]
    if not body_pool:
        body_pool = [f for f in pool if f["can_body"] and f["family"] not in used_families]

    def score_body(f: dict) -> float:
        m = f["metrics"]
        studio_bonus = -0.15 if f["provider"] == "fontshare" else 0.0
        cooldown_pen = 0.50 if f["family"] in recent_cooldown else 0.0
        return abs(m["width"] - 0.50) + 0.6 * m["expressiveness"] + studio_bonus + cooldown_pen + random.uniform(0.0, 0.18)

    body = min(body_pool, key=score_body)
    used_families.add(body["family"])

    mono_pool = [f for f in pool if f["can_mono"] and f["family"] not in used_families]
    mono = random.choice(mono_pool[:10]) if mono_pool else body
    used_families.add(mono["family"])

    fonts_to_load = [disp, body] + ([mono] if allows_mono else [])
    link_tags, inline_faces = _build_font_loading_assets(fonts_to_load)

    if disp["category"] == "serif" and 400 in disp["weights"] and target_voice == "editorial_serif":
        disp_weight = 500 if 500 in disp["weights"] else (600 if 600 in disp["weights"] else 400)
    else:
        disp_weight = max(w for w in disp["weights"] if w <= 800) if any(w <= 800 for w in disp["weights"]) else disp["weights"][-1]

    return {
        "display_voice": target_voice,
        "display": {
            "family": disp["family"],
            "provider": disp["provider"],
            "css_stack": f"'{disp['family']}', {disp['fallback']}",
            "recommended_weight": disp_weight,
        },
        "body": {
            "family": body["family"],
            "provider": body["provider"],
            "css_stack": f"'{body['family']}', {body['fallback']}",
            "recommended_weight": 400,
        },
        "mono": {
            "family": mono["family"],
            "provider": mono["provider"],
            "css_stack": f"'{mono['family']}', monospace" if allows_mono else "ui-monospace, monospace",
            "allowed_for_ui_labels": allows_mono,
        },
        "html_link_tags": link_tags,
        "inline_font_face_css": inline_faces,
    }


def synthesize_world_geometry(vec: list[float], world: dict) -> dict:
    v_scale, v_density, v_stiff = vec[5], vec[6], vec[10]

    if world["id"] == "warm-editorial-publication":
        type_ratio = round(1.55 + 0.25 * v_scale, 3)
        hero_clamp = f"clamp(3.0rem, {round(5.8 + 2.2 * v_scale, 2)}vw, {round(5.4 + 2.0 * v_scale, 2)}rem)"
        tracking, leading = "-0.026em", "1.0"
    elif world["id"] == "bold-chromatic-poster":
        type_ratio = round(1.55 + 0.25 * v_scale, 3)
        hero_clamp = f"clamp(2.7rem, {round(5.2 + 2.2 * v_scale, 2)}vw, {round(4.8 + 2.0 * v_scale, 2)}rem)"
        tracking, leading = "-0.034em", "0.97"
    elif world["id"] == "atmospheric-depth-showcase":
        type_ratio = round(1.34 + 0.20 * v_scale, 3)
        hero_clamp = f"clamp(2.1rem, {round(3.6 + 1.4 * v_scale, 2)}vw, {round(3.3 + 1.2 * v_scale, 2)}rem)"
        tracking, leading = "-0.028em", "1.06"
    else:
        type_ratio = round(1.24 + 0.16 * v_scale, 3)
        hero_clamp = f"clamp(1.85rem, {round(2.8 + 1.0 * v_scale, 2)}vw, {round(2.65 + 0.9 * v_scale, 2)}rem)"
        tracking, leading = "-0.020em", "1.08"

    radius = random.choice(world["radius_choices"])
    ease_out = "cubic-bezier(0.16, 1, 0.3, 1)" if v_stiff > 0.68 else "cubic-bezier(0.22, 1, 0.36, 1)"
    dur_fast = "120ms" if v_stiff > 0.68 else "160ms"
    dur_ui = "180ms" if v_stiff > 0.68 else "240ms"

    return {
        "macro_architecture": world["macro_architecture"],
        "grid_template_desktop": world["grid_css"],
        "tokens": {
            "--type-ratio": str(type_ratio),
            "--text-display": hero_clamp,
            "--tracking-display": tracking,
            "--leading-display": leading,
            "--measure": f"{round(65 - 11 * v_density)}ch",
            "--space-section": f"clamp(2.0rem, {round(4.5 - 1.2 * v_density, 1)}vw, {round(4.8 - 1.2 * v_density, 1)}rem)",
            "--space-cell": "clamp(1.5rem, 2.4vw, 2.25rem)",
            "--space-gap": f"clamp(1.25rem, {round(2.3 - 0.5 * v_density, 2)}vw, 2.4rem)",
            "--grid-main": world["grid_css"],
            "--radius": radius,
            "--ease-out": ease_out,
            "--duration-fast": dur_fast,
            "--duration-ui": dur_ui,
        },
    }


def format_css_setup(palette: dict, fonts: dict, geom: dict) -> str:
    blocks = []
    if fonts["inline_font_face_css"]:
        blocks.append("/* Direct HTTPS WOFF2 @font-face (100% file:// and https:// compatible) */\n" + fonts["inline_font_face_css"])
    lines = [":root {"]
    for k, v in palette["tokens"].items():
        lines.append(f"  {k}: {v};")
    lines.append(f"  --font-display: {fonts['display']['css_stack']};")
    lines.append(f"  --font-body: {fonts['body']['css_stack']};")
    if fonts["mono"]["allowed_for_ui_labels"]:
        lines.append(f"  --font-mono: {fonts['mono']['css_stack']};")
    lines.append(f"  --weight-display: {fonts['display']['recommended_weight']};")
    for k, v in geom["tokens"].items():
        lines.append(f"  {k}: {v};")
    lines.append("}")
    blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


# ---------------------------------------------------------------------------
# Sampling & CLI Commands
# ---------------------------------------------------------------------------

def infer_domain_slug(prompt: str, explicit_domain: str | None) -> str:
    if explicit_domain:
        return re.sub(r"[^a-z0-9_-]+", "-", explicit_domain.lower().strip()).strip("-") or "general"
    words = [w for w in re.findall(r"[a-z]{3,}", prompt.lower()) if w not in {
        "build", "make", "create", "design", "website", "site", "page", "landing",
        "web", "app", "for", "the", "and", "with", "that", "modern", "clean", "new",
        "use", "skill", "presentation", "https", "github", "com",
    }]
    return "-".join(words[:2]) if words else "general"


def latin_hypercube_candidates(n_samples: int, dim: int) -> list[list[float]]:
    strata = [[(i + random.random()) / n_samples for i in range(n_samples)] for _ in range(dim)]
    for d in range(dim):
        random.shuffle(strata[d])
    return [[round(strata[d][i], 4) for d in range(dim)] for i in range(n_samples)]


def circular_hue_dist(h1: float, h2: float) -> float:
    diff = abs(h1 - h2) % 1.0
    return min(diff, 1.0 - diff) * 2.0


def vector_distance(v1: list[float], v2: list[float]) -> float:
    sq = 0.0
    for idx, (a, b) in enumerate(zip(v1, v2)):
        d = circular_hue_dist(a, b) * 1.6 if idx == 1 else (a - b)
        sq += d * d
    return math.sqrt(sq)


def sample_four_divergent_vectors(domain: str, taste: dict) -> list[list[float]]:
    candidates = latin_hypercube_candidates(n_samples=256, dim=len(AXES))
    domain_weights = taste.get("contexts", {}).get(domain, {})

    def score_affinity(vec: list[float]) -> float:
        s = sum(domain_weights.get(axis, 0.0) * (val - 0.5) * 2.0 for axis, val in zip(AXES, vec))
        return s + random.uniform(-0.22, 0.22)

    candidates.sort(key=score_affinity, reverse=True)
    selected = [candidates.pop(0)]

    while len(selected) < 4 and candidates:
        best = max(
            candidates,
            key=lambda cand: min(vector_distance(cand, s) for s in selected)
            + 0.5 * min(circular_hue_dist(cand[1], s[1]) for s in selected),
        )
        selected.append(best)
        candidates.remove(best)

    return selected


def cmd_diverge(args: argparse.Namespace) -> None:
    if args.seed is not None:
        random.seed(args.seed)

    tf_db = load_json(TYPEFACES_PATH, {})
    pool = tf_db.get("typefaces", [])
    if not pool:
        print("Error: data/typefaces.json missing. Run scripts/build_typefaces.py.", file=sys.stderr)
        sys.exit(1)

    taste = load_json(TASTE_PATH, {"contexts": {}, "recent_fonts": [], "history": []})
    domain = infer_domain_slug(args.prompt, args.domain)
    recent_cooldown = set(taste.get("recent_fonts", [])[-28:])

    vectors = sample_four_divergent_vectors(domain, taste)
    worlds = list(MATERIALITY_WORLDS)
    random.shuffle(worlds)

    quadrant_roles = [
        "Quadrant I   (Axis-X Pole A × Axis-Y Pole C)",
        "Quadrant II  (Axis-X Pole B × Axis-Y Pole D — Maximal Opposition)",
        "Quadrant III (Axis-X Pole A × Axis-Y Pole D — Orthogonal Synthesis)",
        "Quadrant IV  (Axis-X Pole B × Axis-Y Pole C — Counter-Angle)",
    ]

    used_families: set[str] = set()
    concepts = []
    newly_surfaced_fonts: list[str] = []

    for idx in range(4):
        vec = vectors[idx]
        world = worlds[idx]
        palette = synthesize_atmosphere_palette(vec, world["atmosphere_mode"])
        fonts = select_world_font_triad(
            vec,
            target_voice=world["display_voice"],
            allows_mono=world["allows_mono_chrome"],
            pool=pool,
            used_families=used_families,
            recent_cooldown=recent_cooldown,
        )
        geom = synthesize_world_geometry(vec, world)
        newly_surfaced_fonts.extend([fonts["display"]["family"], fonts["body"]["family"]])

        concepts.append({
            "index": idx + 1,
            "quadrant_role": quadrant_roles[idx],
            "materiality_world": {
                "id": world["id"],
                "title": world["title"],
                "macro_architecture": world["macro_architecture"],
                "navigation_pattern": world["nav_pattern"],
                "composition_directive": world["composition_directive"],
                "strict_bans": world["strict_bans"],
                "requires_elevation_shadow": world["requires_elevation_shadow"],
                "allows_mono_chrome": world["allows_mono_chrome"],
            },
            "vector": dict(zip(AXES, vec)),
            "palette": palette,
            "typography": fonts,
            "geometry_and_motion": geom,
            "css_setup_block": format_css_setup(palette, fonts, geom),
        })

    taste["recent_fonts"] = (taste.get("recent_fonts", []) + newly_surfaced_fonts)[-40:]
    save_json(TASTE_PATH, taste)

    session = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "prompt": args.prompt,
        "domain": domain,
        "previews_audited_and_passed": False,
        "MANDATORY_TURN_1_RULE": (
            "DO NOT PICK ONE DIRECTION YOURSELF! Deliver ALL 4 standalone sites (`preview-1.html`..`preview-4.html`) "
            "+ `compare-previews.html`, pass 4-file `audit`, show `compare-previews.html`, and STOP YOUR TURN so the "
            "user can pick 1-4. Read `references/50-ai-tells.md` before writing HTML!"
        ),
        "top_2026_ai_tells_banned_globally": [
            "NEVER put a small eyebrow/kicker/breadcrumb line, glowing status dot, or `·` triplet above `<h1>`.",
            "NEVER build `[Left Text Stack + 2 Buttons | Right Fake Window/Box]`—obey each direction's `macro_architecture`!",
            "NEVER highlight 1-2 words inside `<h1>` in `--accent` color (`<h1>...<em>word</em></h1>`).",
            "NEVER draw fake 3-dot macOS `.winbar` windows, fake user/AI chat bubbles, or `< />` + gear SVG clipart.",
            "NEVER build a floating `border-radius: 999px` blurred glass pill navbar or `body::before` radial glow blob.",
            "NEVER scatter em-dashes (`—`) in copy (max 1 per file!) or write meta-AI lines like 'will not pretend otherwise'.",
            "At most ONE preview of the 4 may use a tab-switcher group, `01/02/03` numbering, or `--font-mono` UI chrome.",
        ],
        "concepts": concepts,
    }

    save_json(SESSION_PATH, session)
    print(json.dumps(session, indent=2))


def cmd_feedback(args: argparse.Namespace) -> None:
    session = load_json(SESSION_PATH, {})
    if not session:
        print("Error: No active session found. Run `diverge` first.", file=sys.stderr)
        sys.exit(1)

    taste = load_json(TASTE_PATH, {"contexts": {}, "recent_fonts": [], "history": []})
    domain = session["domain"]
    ctx = taste["contexts"].setdefault(domain, {a: 0.0 for a in AXES})

    for a in AXES:
        ctx[a] = round(ctx.get(a, 0.0) * 0.88, 4)

    liked_ids = {int(x.strip()) for x in args.liked.split(",") if x.strip()} if args.liked else set()
    disliked_ids = {int(x.strip()) for x in args.disliked.split(",") if x.strip()} if args.disliked else set()

    lr = 0.25
    for c in session["concepts"]:
        vec_map = c["vector"]
        if c["index"] in liked_ids:
            for a in AXES:
                ctx[a] = max(-1.0, min(1.0, round(ctx[a] + lr * (vec_map[a] - 0.5) * 2.0, 4)))
        elif c["index"] in disliked_ids:
            for a in AXES:
                ctx[a] = max(-1.0, min(1.0, round(ctx[a] - lr * (vec_map[a] - 0.5) * 2.0, 4)))

    taste["history"].append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "domain": domain,
        "prompt": session["prompt"],
        "liked": sorted(liked_ids),
        "disliked": sorted(disliked_ids),
        "note": args.note or "",
    })
    taste["history"] = taste["history"][-50:]
    save_json(TASTE_PATH, taste)

    print(json.dumps({
        "status": "updated",
        "domain": domain,
        "liked": sorted(liked_ids),
        "disliked": sorted(disliked_ids),
        "updated_context_weights": ctx,
    }, indent=2))


def cmd_compile(args: argparse.Namespace) -> None:
    session = load_json(SESSION_PATH, {})
    if not session:
        print("Error: No active session found. Run `diverge` first.", file=sys.stderr)
        sys.exit(1)

    if not session.get("previews_audited_and_passed"):
        print(
            "ERROR [4-SITE GATE LOCKED]: You CANNOT run `compile` before building and passing `audit` on ALL 4 sites!\n"
            "  1. Build preview-1.html, preview-2.html, preview-3.html, and preview-4.html + run `switcher`.\n"
            "  2. Run `python scripts/diverge.py audit <dir>/preview-1.html <dir>/preview-2.html <dir>/preview-3.html <dir>/preview-4.html` until `overall_passed: true`.\n"
            "  3. Open `compare-previews.html` and STOP YOUR TURN so the user can choose 1, 2, 3, or 4!",
            file=sys.stderr,
        )
        sys.exit(1)

    matches = [c for c in session["concepts"] if c["index"] == args.choice]
    if not matches:
        print(f"Error: Choice {args.choice} not found in active session.", file=sys.stderr)
        sys.exit(1)

    chosen = matches[0]
    contract = {
        "choice_index": chosen["index"],
        "domain": session["domain"],
        "quadrant_role": chosen["quadrant_role"],
        "materiality_world": chosen["materiality_world"],
        "html_link_tags": chosen["typography"]["html_link_tags"],
        "css_setup_block": chosen["css_setup_block"],
        "verified_wcag_contrast": chosen["palette"]["verified_contrast"],
        "geometry_and_motion": chosen["geometry_and_motion"],
        "top_2026_ai_tells_banned_globally": session["top_2026_ai_tells_banned_globally"],
        "banned_slop_phrases": BANNED_SLOP_PHRASES,
    }
    print(json.dumps(contract, indent=2))


def cmd_switcher(args: argparse.Namespace) -> None:
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "compare-previews.html"
    html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>4-Way Design Divergence Comparison</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: #111; color: #eee; font: 13px/1.4 ui-monospace, SFMono-Regular, Consolas, monospace; height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
    header { height: 42px; background: #161616; border-bottom: 1px solid #2a2a2a; display: flex; align-items: center; justify-content: space-between; padding: 0 14px; gap: 12px; }
    .tabs, .viewports { display: flex; gap: 6px; align-items: center; }
    button { background: #222; color: #ccc; border: 1px solid #333; padding: 5px 11px; cursor: pointer; font: inherit; border-radius: 4px; transition: background 140ms cubic-bezier(0.23,1,0.32,1), color 140ms cubic-bezier(0.23,1,0.32,1); }
    button[aria-pressed="true"] { background: #eee; color: #111; border-color: #eee; font-weight: 600; }
    button:focus-visible { outline: 2px solid #fff; outline-offset: 2px; }
    main { flex: 1; display: grid; place-items: center; background: #0a0a0a; overflow: auto; }
    iframe { width: 100%; height: 100%; border: 0; background: #fff; transition: width 180ms cubic-bezier(0.23,1,0.32,1); }
    iframe[data-vp="mobile"] { width: 390px; height: 844px; max-height: calc(100vh - 58px); border: 1px solid #333; }
  </style>
</head>
<body>
  <header>
    <div class="tabs" role="tablist" aria-label="Concept Previews">
      <button type="button" data-src="preview-1.html" aria-pressed="true">[1] Direction 1</button>
      <button type="button" data-src="preview-2.html" aria-pressed="false">[2] Direction 2</button>
      <button type="button" data-src="preview-3.html" aria-pressed="false">[3] Direction 3</button>
      <button type="button" data-src="preview-4.html" aria-pressed="false">[4] Direction 4</button>
    </div>
    <div class="viewports">
      <span>Keys 1-4 | Viewport:</span>
      <button type="button" data-vp="desktop" aria-pressed="true">Desktop</button>
      <button type="button" data-vp="mobile" aria-pressed="false">390x844</button>
    </div>
  </header>
  <main>
    <iframe id="stage" src="preview-1.html" title="Design Preview Stage"></iframe>
  </main>
  <script>
    const stage = document.getElementById('stage');
    const srcBtns = [...document.querySelectorAll('[data-src]')];
    const vpBtns = [...document.querySelectorAll('[data-vp]')];
    function selectConcept(idx) {
      srcBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
      stage.src = srcBtns[idx].dataset.src;
    }
    srcBtns.forEach((b, i) => b.addEventListener('click', () => selectConcept(i)));
    vpBtns.forEach(b => b.addEventListener('click', () => {
      vpBtns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      stage.dataset.vp = b.dataset.vp;
    }));
    window.addEventListener('keydown', e => {
      if (['1','2','3','4'].includes(e.key)) selectConcept(Number(e.key) - 1);
    });
  </script>
</body>
</html>
"""
    target.write_text(html, encoding="utf-8")
    print(json.dumps({"status": "created", "switcher_path": str(target)}, indent=2))


# ---------------------------------------------------------------------------
# Deterministic 50-Tell HTML/CSS Slop & Cross-Preview Homogeneity Auditor (v3)
# ---------------------------------------------------------------------------

VOID_TAGS = {"br", "hr", "img", "input", "meta", "link", "source", "path", "circle", "rect", "line", "polygon", "polyline"}


class _DOMInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.top_landmarks: list[str] = []
        self.depth = 0
        self.in_body = False
        self.in_style = False
        self.in_script = False
        self.in_h1 = False
        self.h1_child_tags: list[tuple[str, str]] = []
        self.styles: list[str] = []
        self.stylesheets: list[str] = []
        self.classes: list[str] = []
        self.text_chunks: list[str] = []
        self.has_viewport_meta = False
        self.interactive_count = 0

        # Parent stack to detect sibling elements immediately preceding <h1> (Tell #2/#3/#4/#5)
        self.parent_stack: list[list[tuple[str, str, str]]] = []
        self.current_text_buf: list[str] = []
        self.sibling_before_h1: tuple[str, str, str] | None = None

        # Detect macOS 3-dot window bars, tab switchers, and chat bubbles
        self.dot_span_count = 0
        self.tab_control_count = 0
        self.has_fake_winbar = False
        self.has_fake_chat_bubbles = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        cls = attr_map.get("class", "")
        cls_low = cls.lower()
        if cls:
            self.classes.append(cls)

        if t == "meta" and attr_map.get("name", "").lower() == "viewport":
            self.has_viewport_meta = True
        if t == "link" and "stylesheet" in attr_map.get("rel", "").lower():
            href = attr_map.get("href", "")
            if href:
                self.stylesheets.append(href)

        if t == "body":
            self.in_body = True
            self.parent_stack.append([])
        elif t == "style":
            self.in_style = True
        elif t == "script":
            self.in_script = True
        elif self.in_body:
            self.depth += 1
            self.tags.append(t)

            if self.depth <= 2 and t in {"header", "nav", "main", "aside", "section", "footer", "div", "article", "form", "table"}:
                self.top_landmarks.append(f"{t}@d{self.depth}")

            if t == "h1":
                self.in_h1 = True
                if self.parent_stack and self.parent_stack[-1]:
                    self.sibling_before_h1 = self.parent_stack[-1][-1]
            elif self.in_h1 and t in {"em", "span", "mark", "strong", "i", "b"}:
                self.h1_child_tags.append((t, cls + " " + attr_map.get("style", "")))

            # Fake macOS window & chat bubble class tells
            if any(k in cls_low for k in ("winbar", "window-bar", "titlebar", "traffic-light", "macos")):
                self.has_fake_winbar = True
            if re.search(r"\bdot\b", cls_low):
                self.dot_span_count += 1
            if any(k in cls_low for k in ("msg-user", "msg-ai", "msg-bot", "chat-bubble", "bubble-user")):
                self.has_fake_chat_bubbles = True

            # Tab switcher controls
            if "aria-selected" in attr_map or attr_map.get("role") == "tab" or any(
                k in attr_map for k in ("data-tab", "data-view", "data-plate", "data-pane")
            ):
                self.tab_control_count += 1

            if t in {"button", "input", "select", "details", "summary"} or attr_map.get("role") in {"tab", "slider", "switch", "button"}:
                self.interactive_count += 1

            if t not in VOID_TAGS:
                self.parent_stack.append([])
                self.current_text_buf.append("")
            else:
                self.depth = max(0, self.depth - 1)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "style":
            self.in_style = False
        elif t == "script":
            self.in_script = False
        elif t == "body":
            self.in_body = False
            if self.parent_stack:
                self.parent_stack.pop()
        elif self.in_body and t not in VOID_TAGS:
            if t == "h1":
                self.in_h1 = False
            txt = self.current_text_buf.pop().strip() if self.current_text_buf else ""
            if self.parent_stack:
                self.parent_stack.pop()
            if self.parent_stack:
                last_cls = self.classes[-1] if self.classes else ""
                self.parent_stack[-1].append((t, last_cls, txt[:120]))
            self.depth = max(0, self.depth - 1)

    def handle_data(self, data: str) -> None:
        if self.in_style:
            self.styles.append(data)
        elif not self.in_script:
            cleaned = data.strip()
            if cleaned:
                self.text_chunks.append(cleaned)
                if self.current_text_buf:
                    self.current_text_buf[-1] += " " + cleaned


def _extract_css_var(css: str, var_name: str) -> str:
    m = re.search(rf"{re.escape(var_name)}\s*:\s*([^;}}]+)", css)
    return m.group(1).strip() if m else ""


def _parse_oklch_tuple(val: str) -> tuple[float, float, float] | None:
    m = re.search(r"oklch\(\s*([0-9.]+)(%?)\s+([0-9.]+)\s+([0-9.]+)", val, re.IGNORECASE)
    if m:
        L = float(m.group(1)) / (100.0 if m.group(2) == "%" else 1.0)
        return L, float(m.group(3)), float(m.group(4))
    return None


def _oklch_to_oklab(L: float, C: float, H_deg: float) -> tuple[float, float, float]:
    rad = math.radians(H_deg)
    return L, C * math.cos(rad), C * math.sin(rad)


def audit_single_file(
    path: Path,
    quarantined_fonts: set[str],
    body_only_fonts: set[str],
    allowed_fonts: set[str],
    is_preview_batch: bool,
) -> dict:
    raw_html = path.read_text(encoding="utf-8", errors="replace")
    line_count = raw_html.count("\n") + 1
    parser = _DOMInspector()
    parser.feed(raw_html)

    css_blobs = list(parser.styles)
    for href in parser.stylesheets:
        if not href.startswith(("http://", "https://", "//")):
            local_css = (path.parent / href.split("?")[0]).resolve()
            if local_css.exists():
                css_blobs.append(local_css.read_text(encoding="utf-8", errors="replace"))
    full_css = "\n".join(css_blobs)
    full_text = " ".join(parser.text_chunks)
    lower_text = full_text.lower()
    all_classes = " ".join(parser.classes)

    errors: list[str] = []
    warnings: list[str] = []

    # 1. Scope & Contract Basics
    if is_preview_batch and line_count > 340:
        errors.append(f"Preview bloat ({line_count} lines > 340 max): keep previews focused (1-1.4 screens).")
    if not parser.has_viewport_meta:
        errors.append("Missing `<meta name=\"viewport\" ...>` tag.")
    for req_var in ("--surface", "--ink", "--accent", "--font-display", "--font-body"):
        if req_var not in full_css and req_var not in raw_html:
            errors.append(f"Missing required CSS variable `{req_var}`.")

    # 2. `file://` Broken Fontshare Link Detector
    for href in parser.stylesheets:
        if "api.fontshare.com" in href.lower():
            errors.append(
                f"Broken `file://` Fontshare `<link>` (`{href}`): paste direct `https://cdn.fontshare.com/...woff2` "
                "`@font-face` rules from `css_setup_block` instead."
            )
    if re.search(r"url\(\s*['\"]?//", full_css):
        errors.append("Protocol-relative `url('//...')` breaks on `file://`. Use explicit `https://`.")

    # 3. Fonts: Quarantined Cliches, Novelty LCD, & Bland Workhorse Display
    css_and_links = (full_css + " " + " ".join(parser.stylesheets)).lower()
    for qf in sorted((quarantined_fonts | {"segment", "orbitron", "audiowide", "vt323", "silkscreen"}) - allowed_fonts):
        slug_plus = qf.replace(" ", "+")
        if re.search(rf"['\"]{re.escape(qf)}['\"]", css_and_links) or f"family={slug_plus}" in css_and_links:
            errors.append(f"Quarantined cliché or novelty font detected: `{qf}`.")

    font_disp_primary = _extract_css_var(full_css, "--font-display").split(",")[0].strip().strip("'\"").lower()
    if font_disp_primary in (body_only_fonts - allowed_fonts):
        errors.append(f"Bland body workhorse `{font_disp_primary}` used as `--font-display`.")

    # 4. 2026 HERO & MOCKUP AI TELLS (Tells #2-#8, #11-#12, #22, #26, #29, #32, #42, #44, #50)

    # Tell #2/#3/#4/#5: Eyebrow / Kicker / Status-Dot / `·` Triplet directly above <h1>
    if parser.sibling_before_h1:
        sib_tag, sib_cls, sib_txt = parser.sibling_before_h1
        if sib_tag in {"p", "span", "div", "small"} and len(sib_txt) < 110:
            errors.append(
                f"AI Tell #2/#4 (Eyebrow/Kicker above `<h1>`): `<{sib_tag}>` (\"{sib_txt}\") placed directly above `<h1>`! "
                "Remove small eyebrow/kicker text above `<h1>`—let the headline lead directly."
            )
    if re.search(r"\.(kicker|eyebrow|pill|badge)[^{]*::before\s*\{[^}]*border-radius\s*:\s*50%", full_css):
        errors.append("AI Tell #3 (Glowing status-dot before kicker/eyebrow) detected in CSS.")

    # Tell #7: Colored keyword <em>/<span> inside <h1> + gradient text
    if parser.h1_child_tags:
        if re.search(r"h1\s+(em|span|mark)\s*\{[^}]*color\s*:\s*var\(\s*--accent", full_css) or any(
            "color" in meta.lower() for _, meta in parser.h1_child_tags
        ):
            errors.append(
                "AI Tell #7 (Accent-colored keyword inside `<h1>`): Do NOT colorize 1-2 words inside `<h1>` "
                "with `<em>` or `<span>` in `--accent`."
            )
    if re.search(r"(-webkit-)?background-clip\s*:\s*text", full_css) or "bg-clip-text" in all_classes:
        errors.append("AI Tell #7 (`background-clip: text` gradient headline) detected.")

    # Tell #8: Floating Frosted-Glass Pill Navbar
    for nav_rule in re.finditer(r"(\.nav\b|nav\b)[^{]*\{([^}]+)\}", full_css):
        body_rule = nav_rule.group(2)
        if ("999px" in body_rule or "9999px" in body_rule) and "backdrop-filter" in body_rule:
            errors.append(
                "AI Tell #8 (Floating `border-radius: 999px` frosted-glass pill navbar) detected! "
                "Use a flush structural header, editorial masthead, or workspace sidebar."
            )

    # Tell #11 & #12: Fake macOS 3-dot window & simulated hero chat bubbles
    if parser.has_fake_winbar or parser.dot_span_count >= 3:
        errors.append(
            "AI Tell #11 (Fake macOS 3-dot window titlebar `.winbar`/`.dot`) detected! "
            "Build a real interactive domain artifact, never a fake OS window frame with traffic-light dots."
        )
    if parser.has_fake_chat_bubbles:
        errors.append(
            "AI Tell #12 (Simulated user/AI chat bubbles `.msg-user`/`.msg-ai` in hero) detected! "
            "Show real domain capabilities/diffs/architecture instead of fake hero chat bubbles."
        )

    # Tell #19: Symmetric 3-equal-card grid
    if re.search(r"grid-template-columns\s*:\s*repeat\(\s*3\s*,\s*(1fr|minmax\()", full_css) or re.search(r"\b(md:|lg:)?grid-cols-3\b", all_classes):
        errors.append("AI Tell #19: Symmetric 3-equal-column card grid (`repeat(3, 1fr)` / `grid-cols-3`).")

    # Tell #22: Side-tab left accent border stripe (`impeccable` side-tab rule)
    if re.search(r"inset\s+[2-6]px\s+0\s+0\s+var\(\s*--accent", full_css) or re.search(r"border-left\s*:\s*[2-6]px\s+solid\s+var\(\s*--accent", full_css):
        errors.append("AI Tell #22 (`side-tab` left accent stripe `inset 3px 0 0` / `border-left: 3px solid --accent`) detected.")

    # Tell #24: 4-corner floating HUD boxes
    if re.search(r"top\s*:\s*1[0-6]px[^}]*left\s*:\s*1[0-6]px", full_css) and re.search(r"bottom\s*:\s*1[0-6]px[^}]*right\s*:\s*1[0-6]px", full_css):
        errors.append("AI Tell #24: Broken 4-corner floating HUD box gimmick detected.")

    # Tell #26: Gumroad-clone hard offset sticker shadows spammed across multiple rules
    hard_offset_shadows = len(re.findall(r"box-shadow\s*:\s*\d+px\s+\d+px\s+0(?:px)?\s+var\(\s*--ink", full_css))
    if hard_offset_shadows >= 3:
        errors.append(
            f"AI Tell #26 (Gumroad-clone hard offset `Npx Npx 0 var(--ink)` shadow spammed {hard_offset_shadows} times)!"
        )

    # Tell #29 & #32: Fixed ambient glow overlay & CSS dot-matrix wallpaper
    if re.search(r"body::before\s*\{[^}]*position\s*:\s*fixed[^}]*radial-gradient", full_css) or any(
        int(m.group(1)) >= 48 for m in re.finditer(r"blur\(\s*(\d+)px\s*\)", full_css)
    ):
        errors.append("AI Tell #29 (Fixed full-viewport ambient glow blob / `blur(>=48px)`) detected.")
    if re.search(r"body\s*\{[^}]*background-image\s*:\s*radial-gradient\([^)]*1px", full_css) or re.search(
        r"body\s*\{[^}]*background-size\s*:\s*([2-9]|1\d|2[0-4])px\s+\1px", full_css
    ):
        errors.append("AI Tell #32 (CSS dot-matrix `radial-gradient` wallpaper on `<body>`) detected.")

    # Tell #42, #43, #44, #46: Em-dash addiction, buzzwords, "honest AI" meta-copy, emojis
    em_dash_count = full_text.count("—")
    max_em_dashes = 1 if is_preview_batch else 3
    if em_dash_count > max_em_dashes:
        errors.append(
            f"AI Tell #42 (Em-dash `—` addiction): {em_dash_count} em-dashes found in copy (max {max_em_dashes} allowed)! "
            "Use normal periods, colons, or commas."
        )
    for phrase in BANNED_SLOP_PHRASES:
        if phrase in lower_text:
            errors.append(f"AI Tell #43/#44 (Banned cliché or self-conscious meta-AI phrase): \"{phrase}\".")
    if any(em in full_text for em in ("✨", "🚀", "⚡", "🔥")):
        errors.append("AI Tell #46: Emoji crutch (`✨`, `🚀`, `⚡`, `🔥`) detected in copy.")

    # Tell #50: Custom colored-dot `li::before` bullet list
    if re.search(r"li::before\s*\{[^}]*border-radius\s*:\s*50%[^}]*background\s*:\s*var\(\s*--accent", full_css):
        errors.append("AI Tell #50 (Custom `li::before` accent-dot bullet list) detected.")

    # 5. Motion & Craft Floor
    if re.search(r"transition\s*:\s*all\b", full_css) or "transition-all" in all_classes:
        errors.append("Motion Tell #48: `transition: all` detected. Specify explicit properties.")
    if re.search(r"(transition|animation)[^;{}]*\bease-in\b(?!-out)", full_css):
        errors.append("Motion Tell #48: `ease-in` used on transition/animation. Use `var(--ease-out)`.")
    for dur_m in re.finditer(r"transition(?:-duration)?\s*:[^;{}]*?\b(\d+)(ms|s)\b", full_css):
        val = int(dur_m.group(1)) * (1000 if dur_m.group(2) == "s" else 1)
        if val > 450:
            errors.append(f"Motion Tell #48: Sluggish transition ({val}ms > 450ms).")
    if ("transition" in full_css or "@keyframes" in full_css) and "prefers-reduced-motion" not in full_css:
        errors.append("Missing `@media (prefers-reduced-motion: reduce)`.")

    # Fingerprints for Cross-Preview Homogeneity Gate
    surf_val = _extract_css_var(full_css, "--surface")
    oklch_tup = _parse_oklch_tuple(surf_val)
    radius_val = _extract_css_var(full_css, "--radius")
    has_01_02_03 = all(any(re.match(rf"^0{n}(\b|\s|/|\.)", c) for c in parser.text_chunks) for n in (1, 2, 3))
    mono_rule_uses = len(re.findall(r"var\(\s*--font-mono\s*\)", full_css))
    has_real_box_shadow = bool(re.search(r"box-shadow\s*:\s*(?!none\b)(?!0\s+0\s+0)[^;{}]+", full_css))
    has_dual_ghost_cta = bool(re.search(r"\.(btn-ghost|btn-outline|pill\.outline)\b", full_css))
    has_two_col_hero_split = bool(re.search(
        r"\.(hero|poster|feature)\s*\{[^}]*grid-template-columns\s*:\s*(?:var\(--grid-main\)|minmax\([^)]+\)\s+minmax\([^)]+\)|\d*\.?\d+fr\s+\d*\.?\d+fr)\s*;",
        full_css
    ))

    return {
        "file": str(path.name),
        "lines": line_count,
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "fingerprint": {
            "font_display": font_disp_primary,
            "font_body": _extract_css_var(full_css, "--font-body").split(",")[0].strip().strip("'\"").lower(),
            "surface_token": surf_val,
            "surface_oklch": oklch_tup,
            "radius": radius_val,
            "has_01_02_03_numbering": has_01_02_03,
            "mono_css_uses": mono_rule_uses,
            "has_box_shadow": has_real_box_shadow,
            "tab_switcher_controls": parser.tab_control_count,
            "has_dual_ghost_cta": has_dual_ghost_cta,
            "has_two_col_hero_split": has_two_col_hero_split,
            "top_landmarks": parser.top_landmarks[:10],
            "tag_counts": dict(Counter(parser.tags).most_common(8)),
        },
    }


def audit_cross_preview_divergence(reports: list[dict]) -> list[str]:
    cross_errors: list[str] = []
    if len(reports) < 2:
        return cross_errors

    # 1. Duplicate display fonts
    disp_fonts = [r["fingerprint"]["font_display"] for r in reports if r["fingerprint"]["font_display"]]
    dupes = [f for f, cnt in Counter(disp_fonts).items() if cnt > 1 and f]
    if dupes:
        cross_errors.append(f"Cross-preview font collision: multiple previews share `--font-display` {dupes}.")

    # 2. Tell #1: Repeated 2-column `[Left Text | Right Box]` Hero Split across >1 preview
    two_col_splits = [r["file"] for r in reports if r["fingerprint"]["has_two_col_hero_split"]]
    if len(two_col_splits) > 1:
        cross_errors.append(
            f"AI Tell #1 (Repeated 2-column hero split across {len(two_col_splits)} previews: {two_col_splits})! "
            "Use the 4 distinct macro-architectures (full-width vertical stage + 3-cell plinth, 3-column broadsheet, "
            "inverted left-visual poster, and 220px sidebar workbench)."
        )

    # 3. Tell #13: Cloned 3-Tab Switcher Widget across >1 preview
    tab_files = [r["file"] for r in reports if r["fingerprint"]["tab_switcher_controls"] >= 2]
    if len(tab_files) > 1:
        cross_errors.append(
            f"AI Tell #13 (Cloned tab-switcher widget across {len(tab_files)} previews: {tab_files})! "
            "At most ONE preview may use a tabbed switcher—vary interaction mechanics (live search filter, "
            "range scrubber, inline disclosure, or continuous scroll/diagram)."
        )

    # 4. Tell #6: Solid + Ghost Dual-Button Pair repeated across >1 preview
    dual_cta_files = [r["file"] for r in reports if r["fingerprint"]["has_dual_ghost_cta"]]
    if len(dual_cta_files) > 1:
        cross_errors.append(
            f"AI Tell #6 (`[Solid CTA] + [Ghost/Outline CTA]` button pair repeated in {dual_cta_files})! "
            "Use a single primary button or inline underlined editorial text links."
        )

    # 5. Tell #23 & #39: `01/02/03` numbering & Monospace UI overuse
    numbered_files = [r["file"] for r in reports if r["fingerprint"]["has_01_02_03_numbering"]]
    if len(numbered_files) > 1:
        cross_errors.append(f"AI Tell #23 (`01 / 02 / 03` numbering in {numbered_files}): allowed in at most ONE preview.")
    heavy_mono_files = [r["file"] for r in reports if r["fingerprint"]["mono_css_uses"] >= 3]
    if len(heavy_mono_files) > 1:
        cross_errors.append(f"AI Tell #39 (`--font-mono` UI chrome in {heavy_mono_files}): allowed in at most ONE preview.")

    # 6. Perceptual OKLab Distance & Anti-Dead-Gray Clustering
    oklchs = [(r["file"], r["fingerprint"]["surface_oklch"]) for r in reports if r["fingerprint"]["surface_oklch"]]
    dead_grays = [fname for fname, tup in oklchs if tup and (0.72 < tup[0] < 0.975) and tup[1] < 0.014]
    if len(dead_grays) > 1:
        cross_errors.append(f"AI Tell #31 (Washed-out dead-gray surfaces in {dead_grays}).")

    for i in range(len(oklchs)):
        for j in range(i + 1, len(oklchs)):
            f1, t1 = oklchs[i]
            f2, t2 = oklchs[j]
            dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(_oklch_to_oklab(*t1), _oklch_to_oklab(*t2))))
            if dist < 0.055:
                cross_errors.append(f"Surface color collision (`dE_OKLab = {dist:.3f} < 0.055`) between `{f1}` and `{f2}`!")

    # 7. Shape & Depth Diversity across 4 previews
    if len(reports) >= 4:
        radii = {r["fingerprint"]["radius"] for r in reports if r["fingerprint"]["radius"]}
        if len(radii) < 3:
            cross_errors.append(f"Shape homogeneity: `--radius` values too uniform ({sorted(radii)}).")
        if not any(r["fingerprint"]["has_box_shadow"] for r in reports):
            cross_errors.append("Flat wireframe monotony: at least 1 preview must use layered `box-shadow` elevation.")

    # 8. DOM Clone Check
    for i in range(len(reports)):
        for j in range(i + 1, len(reports)):
            fp1, fp2 = reports[i]["fingerprint"], reports[j]["fingerprint"]
            if fp1["top_landmarks"] == fp2["top_landmarks"] and fp1["tag_counts"] == fp2["tag_counts"] and len(fp1["top_landmarks"]) >= 2:
                cross_errors.append(f"DOM clone detected between `{reports[i]['file']}` and `{reports[j]['file']}`!")

    return cross_errors


def cmd_audit(args: argparse.Namespace) -> None:
    tf_db = load_json(TYPEFACES_PATH, {})
    quarantined = {x.lower() for x in tf_db.get("quarantined_cliches", [])}
    body_only = {x.lower() for x in tf_db.get("body_only_workhorses", [])}
    allowed = {x.lower().strip() for x in (args.allow_font or [])}

    if not args.full_site and len(args.files) != 4:
        print(
            json.dumps({
                "overall_passed": False,
                "fatal": (
                    f"4-SITE GATE: Preview audit requires ALL 4 files (`preview-1.html` .. `preview-4.html`), "
                    f"got {len(args.files)}. Build all 4 divergent sites first!"
                ),
            }, indent=2),
        )
        sys.exit(1)

    session = load_json(SESSION_PATH, {})
    if args.full_site and session and not session.get("previews_audited_and_passed"):
        print(
            json.dumps({
                "overall_passed": False,
                "fatal": "4-SITE GATE VIOLATION: `--full-site` locked until all 4 previews pass `audit`!",
            }, indent=2),
        )
        sys.exit(1)

    is_preview_batch = not args.full_site
    reports = []
    for raw_p in args.files:
        p = Path(raw_p).resolve()
        if not p.exists():
            print(json.dumps({"passed": False, "fatal": f"File not found: {p}"}), file=sys.stderr)
            sys.exit(1)
        reports.append(audit_single_file(p, quarantined, body_only, allowed, is_preview_batch))

    cross_errors = audit_cross_preview_divergence(reports)
    overall_passed = all(r["passed"] for r in reports) and len(cross_errors) == 0

    if is_preview_batch and overall_passed and session:
        session["previews_audited_and_passed"] = True
        session["verified_preview_files"] = [str(Path(f).resolve()) for f in args.files]
        save_json(SESSION_PATH, session)

    result = {
        "overall_passed": overall_passed,
        "files_audited": len(reports),
        "cross_preview_errors": cross_errors,
        "file_reports": reports,
        "next_required_action": (
            "Open compare-previews.html and STOP YOUR TURN NOW. Ask the user to pick 1, 2, 3, or 4. DO NOT run `compile` until the user replies!"
            if (is_preview_batch and overall_passed)
            else ("Fix all errors above and re-run 4-file `audit`." if not overall_passed else "Full-site audit passed.")
        ),
    }
    print(json.dumps(result, indent=2))
    sys.exit(0 if overall_passed else 1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Preset-Free Parametric Design Divergence & 50-Tell Anti-Slop Auditor (v3)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_div = sub.add_parser("diverge", help="Synthesize 4 maximally distant, preset-free design worlds")
    p_div.add_argument("prompt", help="User's website or product prompt")
    p_div.add_argument("--domain", default=None, help="Optional domain slug")
    p_div.add_argument("--seed", type=int, default=None, help="Optional RNG seed")
    p_div.set_defaults(func=cmd_diverge)

    p_fb = sub.add_parser("feedback", help="Record liked/disliked directions into continuous taste memory")
    p_fb.add_argument("--liked", default="", help="Comma-separated liked indices (1..4)")
    p_fb.add_argument("--disliked", default="", help="Comma-separated disliked indices (1..4)")
    p_fb.add_argument("--note", default="", help="Optional qualitative user note")
    p_fb.set_defaults(func=cmd_feedback)

    p_cmp = sub.add_parser("compile", help="Compile winning direction index (1..4) into full-build contract")
    p_cmp.add_argument("choice", type=int, help="Winning direction index (1-4)")
    p_cmp.set_defaults(func=cmd_compile)

    p_sw = sub.add_parser("switcher", help="Generate compare-previews.html iframe switcher")
    p_sw.add_argument("--out", default=".", help="Directory containing preview-1.html .. preview-4.html")
    p_sw.set_defaults(func=cmd_switcher)

    p_aud = sub.add_parser("audit", help="Deterministically audit HTML/CSS files against 50 AI design tells")
    p_aud.add_argument("files", nargs="+", help="4 preview HTML files (or final files with --full-site)")
    p_aud.add_argument("--allow-font", action="append", default=[], help="Permit a specific font requested by user")
    p_aud.add_argument("--full-site", action="store_true", help="Audit final full-site build (after 4-preview gate passes)")
    p_aud.set_defaults(func=cmd_audit)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
