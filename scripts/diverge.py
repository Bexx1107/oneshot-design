#!/usr/bin/env python3
"""
Preset-Free Parametric Design Synthesis & Deterministic Anti-Slop Auditor (v2).
Zero external dependencies (Python 3.10+ stdlib only).

Fixes empirical failure modes observed in real LLM evaluations:
  1. Emits explicit `https://cdn.fontshare.com/...woff2` @font-face rules (never protocol-relative
     `//cdn.fontshare.com` via api.fontshare.com/v2/css, which fails on local `file://` previews
     and falls back to system Arial / Times New Roman).
  2. Guarantees `latin-ext` glyph support (Slovene/Croatian/Czech/Polish/German č, š, ž, ć, đ)
     and blocks bland body workhorses (Lora, Archivo, etc.) from hero Display slots.
  3. Eliminates washed-out dead-gray backgrounds (#E7E5E5 / #F4F5F5) and forces 4 genuinely
     distinct Materiality, Atmosphere, & Typographic Worlds—banning >1 preview from using
     `01 / 02 / 03` numbered lists, monospace UI eyebrows, or flat 1px wireframe boxes.
  4. Keeps 4-way previews tightly scoped (1–1.4 viewports, <= 340 lines) with non-breaking CSS
     grid geometry so models spend 100% of their craft budget on finished design quality.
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

# 12 continuous parametric axes in [0, 1]^12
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

# 4 Mutually Exclusive Materiality & Visual Worlds (Tokens remain 100% parametrically synthesized,
# while component vocabulary & surface physics are strictly separated so 4 previews never share DNA).
MATERIALITY_WORLDS = [
    {
        "id": "atmospheric-depth-showcase",
        "title": "Crafted Tactile Product Stage (Depth, Lighting & Physical Elevation)",
        "atmosphere_mode": "deep_dark",
        "display_voice": "studio_grotesque",
        "radius_choices": ["12px", "14px", "16px"],
        "nav_pattern": (
            "Clean minimal top header or floating translucent pill bar (`backdrop-filter: blur(12px)`, "
            "subtle 1px inner border) with brand lockup, 3 concise links, and 1 tactile primary CTA."
        ),
        "composition_directive": (
            "Build a rich, layered dark-mode product showcase with real physical depth: subtle ambient radial "
            "surface lighting (`--ambient-glow`), multi-layered card elevation (`--shadow-elevated` + "
            "`inset 0 1px 0` top highlight), and an interactive live product/domain stage (e.g. interactive "
            "app preview, live interactive demo widget, or stateful switcher) alongside a concise value thesis."
        ),
        "strict_bans": [
            "NO `01 / 02 / 03` numbered rows or index prefixes anywhere.",
            "NO raw `0px` flat wireframe tables or spreadsheet ledgers.",
            "NO uppercase monospace section eyebrows above headings.",
        ],
        "allows_mono_chrome": False,
        "requires_elevation_shadow": True,
    },
    {
        "id": "warm-editorial-publication",
        "title": "Expressive Print / Essay Monograph (Warm Tinted Paper, Zero Boxes)",
        "atmosphere_mode": "warm_paper",
        "display_voice": "editorial_serif",
        "radius_choices": ["0px"],
        "nav_pattern": (
            "Editorial publication masthead: clean typographic title + subtle issue/context line separated by "
            "generous whitespace or a single delicate horizontal rule—no pill buttons in the header."
        ),
        "composition_directive": (
            "Compose like an award-winning cultural magazine or book press (e.g. Stripe Press / Readymag): "
            "oversized expressive serif display headline on warm tinted paper, asymmetric 2-column editorial "
            "flow (`1.35fr 1fr` or `1fr 1.5fr`), fluid prose with a pull-quote or large framed visual figure "
            "with an italic caption, and inline underlined editorial action links instead of boxy buttons."
        ),
        "strict_bans": [
            "ZERO rectangular card boxes—do NOT wrap paragraphs or features in bordered rectangles.",
            "ZERO monospace UI labels, telemetry bars, HUD boxes, or dashboard tabs.",
            "ZERO `01 / 02 / 03` numbered list markers.",
        ],
        "allows_mono_chrome": False,
        "requires_elevation_shadow": False,
    },
    {
        "id": "bold-chromatic-poster",
        "title": "Confident Chromatic Color-Field & Custom Visual Centerpiece",
        "atmosphere_mode": "chromatic_field",
        "display_voice": "architectural_display",
        "radius_choices": ["8px", "24px", "999px"],
        "nav_pattern": (
            "Bold split header integrated directly onto the chromatic canvas (high-contrast brand wordmark left, "
            "clean direct action trigger right—zero cluttered metadata)."
        ),
        "composition_directive": (
            "Lead with unmistakable color confidence and graphic scale: full-bleed chromatic color-blocked planes "
            "(`--surface` paired with a contrasting `--surface-alt` zone), oversized architectural display typography, "
            "a custom multi-element illustrative/geometric SVG visual centerpiece (NOT a gray box diagram!), "
            "and bold high-contrast pill or rounded action buttons with crisp press feedback."
        ),
        "strict_bans": [
            "NO washed-out neutral gray surfaces.",
            "NO `1px` wireframe spec tables or tiny technical metadata rows.",
            "NO `01 / 02 / 03` numbered rows or monospace eyebrows.",
        ],
        "allows_mono_chrome": False,
        "requires_elevation_shadow": False,
    },
    {
        "id": "precision-workbench-utility",
        "title": "Luminous Interactive Workbench (Immediate Working Tool Above the Fold)",
        "atmosphere_mode": "crisp_daylight",
        "display_voice": "humanist_craft",
        "radius_choices": ["4px", "6px"],
        "nav_pattern": (
            "Clean left sidebar navigation rail (`210px` sticky) OR compact top workspace bar with live filter/state "
            "controls integrated cleanly."
        ),
        "composition_directive": (
            "Skip marketing fluff—make the first screen a clean, genuinely useful interactive domain workbench "
            "(live filterable explorer, interactive capability matrix, live configurator, or command/config builder). "
            "Every grid row MUST be 100% filled with aligned cell heights and generous internal padding (`>= 1.5rem`)—"
            "NEVER ragged misaligned Tetris boxes! (This is the ONLY preview allowed to use `--font-mono` badges or tabular indices.)"
        ),
        "strict_bans": [
            "NEVER build ragged unfilled CSS grid rows where neighboring cells dangle at uneven heights.",
            "NEVER cram text closer than `1.25rem` to a border.",
        ],
        "allows_mono_chrome": True,
        "requires_elevation_shadow": False,
    },
]

# Clean, non-breaking desktop grid proportions (every option naturally aligns without Tetris holes)
CLEAN_PROPORTIONAL_GRIDS = [
    ("minmax(0, 1.15fr) minmax(0, 0.85fr)", "Balanced asymmetric 58 / 42 two-column stage"),
    ("minmax(0, 0.82fr) minmax(0, 1.18fr)", "41% narrative lead + 59% interactive showcase"),
    ("minmax(0, 1.45fr) minmax(0, 1fr)", "60% editorial/visual canvas + 40% structured column"),
    ("220px minmax(0, 1fr)", "Sticky 220px navigation rail + fluid workspace stage"),
    ("minmax(0, 1fr) minmax(0, 1.35fr)", "42% thesis & controls + 58% live artifact"),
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
]


# ---------------------------------------------------------------------------
# Perceptual Color Science: OKLCH <-> OKLab -> Gamut-Clamped sRGB + WCAG
# ---------------------------------------------------------------------------

def _oklab_to_linear_srgb(L: float, a: float, b: float) -> tuple[float, float, float]:
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b

    l = l_ * l_ * l_
    m = m_ * m_ * m_
    s = s_ * s_ * s_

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
    r_lin = max(0.0, min(1.0, r_lin))
    g_lin = max(0.0, min(1.0, g_lin))
    b_lin = max(0.0, min(1.0, b_lin))

    r8 = round(_linear_to_srgb_channel(r_lin) * 255)
    g8 = round(_linear_to_srgb_channel(g_lin) * 255)
    b8 = round(_linear_to_srgb_channel(b_lin) * 255)
    hex_str = f"#{r8:02X}{g8:02X}{b8:02X}"
    oklch_str = f"oklch({L:.3f} {C_clamped:.4f} {(H_deg % 360.0):.1f})"
    return hex_str, oklch_str, (r_lin, g_lin, b_lin), C_clamped


def relative_luminance(rgb_lin: tuple[float, float, float]) -> float:
    return 0.2126 * rgb_lin[0] + 0.7152 * rgb_lin[1] + 0.0722 * rgb_lin[2]


def wcag_contrast(rgb1: tuple[float, float, float], rgb2: tuple[float, float, float]) -> float:
    y1, y2 = relative_luminance(rgb1), relative_luminance(rgb2)
    return (max(y1, y2) + 0.05) / (min(y1, y2) + 0.05)


def synthesize_atmosphere_palette(vec: list[float], atmosphere_mode: str) -> dict:
    """
    Synthesizes a guaranteed-accessible, rich OKLCH palette for one of the 4 distinct
    atmosphere modes (`deep_dark`, `warm_paper`, `chromatic_field`, `crisp_daylight`)
    so 4 previews NEVER collapse into 3 washed-out concrete grays (#E7E5E5 / #F4F5F5).
    """
    v_light, v_hue, v_chroma, v_harmony = vec[0], vec[1], vec[2], vec[3]
    raw_hue = (v_hue * 360.0) % 360.0

    if atmosphere_mode == "deep_dark":
        is_dark = True
        base_hue = raw_hue
        L_surf = 0.135 + 0.045 * v_light
        C_surf = 0.012 + 0.024 * v_chroma
        L_alt = L_surf + 0.048
        L_elev = L_surf + 0.088
        L_ink = 0.955
        L_muted = 0.735
        L_hair = L_surf + 0.130

    elif atmosphere_mode == "warm_paper":
        is_dark = False
        # Constrain paper ground to authentic warm parchment/sand/terracotta-cream hues (42..88 deg)
        base_hue = 44.0 + (v_hue * 44.0)
        L_surf = 0.908 + 0.022 * v_light
        C_surf = 0.028 + 0.020 * (0.35 + 0.65 * v_chroma)  # Guaranteed visible warm paper tint, unmistakably distinct from crisp white!
        L_alt = L_surf - 0.055
        L_elev = min(0.985, L_surf + 0.032)
        L_ink = 0.160
        L_muted = 0.405
        L_hair = L_surf - 0.130

    elif atmosphere_mode == "chromatic_field":
        # Either deep saturated jewel/mineral ground OR bold chromatic daylight poster ground
        is_dark = v_light < 0.52
        base_hue = raw_hue
        if 258.0 <= base_hue <= 302.0:
            base_hue = (base_hue + 62.0) % 360.0
        if is_dark:
            L_surf = 0.215 + 0.065 * (v_light / 0.52)
            C_surf = 0.055 + 0.055 * (0.4 + 0.6 * v_chroma)
            L_alt = L_surf - 0.055
            L_elev = L_surf + 0.065
            L_ink = 0.962
            L_muted = 0.775
            L_hair = L_surf + 0.135
        else:
            L_surf = 0.875 + 0.045 * ((v_light - 0.52) / 0.48)
            C_surf = 0.042 + 0.045 * (0.4 + 0.6 * v_chroma)
            L_alt = L_surf - 0.068
            L_elev = min(0.985, L_surf + 0.055)
            L_ink = 0.155
            L_muted = 0.395
            L_hair = L_surf - 0.145

    else:  # crisp_daylight
        is_dark = False
        base_hue = raw_hue
        L_surf = 0.980 + 0.012 * v_light
        C_surf = 0.004 + 0.008 * v_chroma
        L_alt = 0.942
        L_elev = 0.996
        L_ink = 0.145
        L_muted = 0.435
        L_hair = 0.865

    surf_hex, surf_ok, surf_rgb, c_actual = oklch_to_gamut_srgb(L_surf, C_surf, base_hue)
    alt_hex, alt_ok, _, _ = oklch_to_gamut_srgb(L_alt, C_surf * 1.15, (base_hue + 4.0) % 360.0)
    elev_hex, elev_ok, _, _ = oklch_to_gamut_srgb(L_elev, C_surf * 0.85, base_hue)
    ink_hex, ink_ok, ink_rgb, _ = oklch_to_gamut_srgb(L_ink, min(0.025, C_surf * 0.6), base_hue)
    muted_hex, muted_ok, muted_rgb, _ = oklch_to_gamut_srgb(L_muted, min(0.035, C_surf * 0.8), base_hue)
    hair_hex, hair_ok, _, _ = oklch_to_gamut_srgb(L_hair, min(0.035, C_surf * 0.9), base_hue)

    # Enforce strict WCAG contrast >= 4.75:1 on muted ink and >= 8.2:1 on primary ink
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

    # Harmonic accent hue
    harmony_angles = [28.0, 135.0, 165.0, 205.0]
    delta_h = harmony_angles[min(3, int(v_harmony * 4))] + (v_harmony * 18.0)
    accent_hue = (base_hue + delta_h) % 360.0
    if 256.0 <= accent_hue <= 306.0:
        accent_hue = (accent_hue + 58.0) % 360.0

    accent_L = 0.72 + 0.09 * v_chroma if is_dark else 0.46 + 0.09 * v_chroma
    accent_C = 0.135 + 0.085 * v_chroma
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

    # Surface elevation & ambient lighting tokens
    if is_dark:
        shadow_elev = "0 24px 48px -12px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.09)"
        ambient_glow = f"radial-gradient(circle at 72% 18%, oklch({min(0.45, L_surf + 0.16):.2f} 0.07 {accent_hue:.1f} / 0.24), transparent 58%)"
    else:
        shadow_elev = "0 18px 40px -14px rgba(15, 18, 24, 0.11), 0 2px 6px -1px rgba(15, 18, 24, 0.05)"
        ambient_glow = f"radial-gradient(circle at 78% 14%, oklch({max(0.82, L_surf - 0.06):.2f} 0.05 {accent_hue:.1f} / 0.22), transparent 55%)"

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
            "--ambient-glow": ambient_glow,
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
    """
    Returns:
      1. `html_link_tags` for Google Fonts (which always serve explicit https://fonts.gstatic.com URLs).
      2. `inline_font_face_css` for Fontshare studio fonts using direct `https://cdn.fontshare.com/...woff2`
         URLs so local `file://` HTML previews NEVER fail on protocol-relative `//cdn.fontshare.com`!
    """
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
    """
    Selects a genuinely distinctive Display font from `target_voice` (`editorial_serif`,
    `architectural_display`, `studio_grotesque`, `humanist_craft`), pairs it with a high-legibility
    `latin-ext` Body workhorse (NEVER Display == Body except clean studio_grotesque if needed,
    here strictly distinct Display != Body so typographic contrast is unmistakable), plus Mono.
    """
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

    # Pair contrasting high-legibility body font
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


# ---------------------------------------------------------------------------
# Geometry, Rhythm & Motion Synthesis
# ---------------------------------------------------------------------------

def synthesize_world_geometry(vec: list[float], world: dict, grid_choice: tuple[str, str]) -> dict:
    v_scale, v_density, v_stiff = vec[5], vec[6], vec[10]

    if world["id"] == "warm-editorial-publication":
        type_ratio = round(1.52 + 0.28 * v_scale, 3)
        hero_clamp = f"clamp(2.75rem, {round(5.2 + 2.4 * v_scale, 2)}vw, {round(4.8 + 2.4 * v_scale, 2)}rem)"
        tracking = "-0.025em"
        leading = "1.02"
    elif world["id"] == "bold-chromatic-poster":
        type_ratio = round(1.58 + 0.25 * v_scale, 3)
        hero_clamp = f"clamp(2.9rem, {round(5.8 + 2.6 * v_scale, 2)}vw, {round(5.2 + 2.6 * v_scale, 2)}rem)"
        tracking = "-0.036em"
        leading = "0.96"
    elif world["id"] == "atmospheric-depth-showcase":
        type_ratio = round(1.36 + 0.22 * v_scale, 3)
        hero_clamp = f"clamp(2.35rem, {round(4.2 + 1.8 * v_scale, 2)}vw, {round(3.8 + 1.6 * v_scale, 2)}rem)"
        tracking = "-0.030em"
        leading = "1.05"
    else:  # precision-workbench-utility
        type_ratio = round(1.24 + 0.16 * v_scale, 3)
        hero_clamp = f"clamp(1.95rem, {round(3.0 + 1.2 * v_scale, 2)}vw, {round(2.85 + 1.0 * v_scale, 2)}rem)"
        tracking = "-0.022em"
        leading = "1.08"

    radius = random.choice(world["radius_choices"])
    ease_out = "cubic-bezier(0.16, 1, 0.3, 1)" if v_stiff > 0.68 else "cubic-bezier(0.22, 1, 0.36, 1)"
    dur_fast = "120ms" if v_stiff > 0.68 else "160ms"
    dur_ui = "180ms" if v_stiff > 0.68 else "240ms"

    return {
        "grid_template_desktop": grid_choice[0],
        "grid_proportion_note": grid_choice[1],
        "tokens": {
            "--type-ratio": str(type_ratio),
            "--text-display": hero_clamp,
            "--tracking-display": tracking,
            "--leading-display": leading,
            "--measure": f"{round(66 - 12 * v_density)}ch",
            "--space-section": f"clamp(2.5rem, {round(5.5 - 1.5 * v_density, 1)}vw, {round(6.0 - 1.5 * v_density, 1)}rem)",
            "--space-cell": "clamp(1.5rem, 2.4vw, 2.5rem)",
            "--space-gap": f"clamp(1.25rem, {round(2.4 - 0.6 * v_density, 2)}vw, 2.5rem)",
            "--grid-main": grid_choice[0],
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
        # Enforce wide hue separation (>= 50 deg) across the 4 vectors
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
    grids = random.sample(CLEAN_PROPORTIONAL_GRIDS, k=4)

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
        geom = synthesize_world_geometry(vec, world, grids[idx])
        newly_surfaced_fonts.extend([fonts["display"]["family"], fonts["body"]["family"]])

        concepts.append({
            "index": idx + 1,
            "quadrant_role": quadrant_roles[idx],
            "materiality_world": {
                "id": world["id"],
                "title": world["title"],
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
            "DO NOT PICK ONE DIRECTION YOURSELF! Even if the user asked for 'a page' or 'a website', "
            "your Turn 1 deliverable MUST be ALL 4 standalone sites (preview-1.html, preview-2.html, "
            "preview-3.html, preview-4.html) + compare-previews.html. Pass 4-file `audit`, show "
            "compare-previews.html to the user, and STOP YOUR TURN to wait for their choice (1-4). "
            "`compile` is locked until 4-file `audit` passes."
        ),
        "preview_scope_law": (
            "CRITICAL: Each preview-1..4.html MUST be a focused, ultra-polished 1-screen to 1.4-screen "
            "(100svh-140svh, <= 340 lines) prototype—NOT a rushed 500-line multi-section page! Spend 100% "
            "of your craft budget making each preview look like a finished design studio hero + interactive centerpiece."
        ),
        "layout_integrity_laws": [
            "NEVER build ragged, partially filled CSS grids where adjacent cells end at mismatched heights.",
            "Every bordered or tinted container MUST have >= 1.5rem (var(--space-cell)) internal padding.",
            "Section headings MUST have >= 1.25rem breathing room from adjacent containers—never collide with borders.",
            "Paste `css_setup_block` (including direct https:// @font-face rules) verbatim so `file://` fonts NEVER fall back to Arial or Times New Roman.",
            "ONLY the single `precision-workbench-utility` preview may use `01 / 02 / 03` numbered lists or `--font-mono` UI labels.",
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
            "  3. Open `compare-previews.html` and STOP YOUR TURN so the user can choose 1, 2, 3, or 4 — NEVER pick a direction yourself!",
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
        "layout_integrity_laws": session["layout_integrity_laws"],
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
# Deterministic HTML/CSS Slop, `file://` Font, & Cross-Preview Homogeneity Auditor
# ---------------------------------------------------------------------------

class _DOMInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.top_landmarks: list[str] = []
        self.depth = 0
        self.in_body = False
        self.in_style = False
        self.in_script = False
        self.styles: list[str] = []
        self.stylesheets: list[str] = []
        self.classes: list[str] = []
        self.text_chunks: list[str] = []
        self.has_viewport_meta = False
        self.prev_tag_before_h1: tuple[str, str] | None = None
        self.last_open_tag: tuple[str, str] | None = None
        self.interactive_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        cls = attr_map.get("class", "")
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
        elif t == "style":
            self.in_style = True
        elif t == "script":
            self.in_script = True
        elif self.in_body:
            self.depth += 1
            self.tags.append(t)
            if self.depth <= 2 and t in {"header", "nav", "main", "aside", "section", "footer", "div", "article", "form", "table"}:
                self.top_landmarks.append(f"{t}@d{self.depth}")
            if t == "h1" and self.last_open_tag:
                self.prev_tag_before_h1 = self.last_open_tag
            if t in {"button", "input", "select", "details", "summary"} or attr_map.get("role") in {"tab", "slider", "switch", "button"}:
                self.interactive_count += 1
            if t not in {"br", "hr", "img", "input", "meta", "link", "source", "path", "circle", "rect", "line"}:
                self.last_open_tag = (t, cls + " " + attr_map.get("style", ""))

        if t in {"br", "hr", "img", "input", "meta", "link", "source", "path", "circle", "rect", "line"} and self.in_body:
            self.depth = max(0, self.depth - 1)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "style":
            self.in_style = False
        elif t == "script":
            self.in_script = False
        elif t == "body":
            self.in_body = False
        elif self.in_body:
            self.depth = max(0, self.depth - 1)

    def handle_data(self, data: str) -> None:
        if self.in_style:
            self.styles.append(data)
        elif not self.in_script:
            cleaned = data.strip()
            if cleaned:
                self.text_chunks.append(cleaned)


def _extract_css_var(css: str, var_name: str) -> str:
    m = re.search(rf"{re.escape(var_name)}\s*:\s*([^;}}]+)", css)
    return m.group(1).strip() if m else ""


def _parse_oklch_tuple(val: str) -> tuple[float, float, float] | None:
    m = re.search(r"oklch\(\s*([0-9.]+)(%?)\s+([0-9.]+)\s+([0-9.]+)", val, re.IGNORECASE)
    if m:
        L = float(m.group(1)) / (100.0 if m.group(2) == "%" else 1.0)
        C = float(m.group(3))
        H = float(m.group(4))
        return L, C, H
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

    # 1. Preview Scope & Viewport
    if is_preview_batch and line_count > 340:
        errors.append(
            f"Preview bloat ({line_count} lines > 340 max): previews MUST be focused 1-to-1.4-screen "
            "high-craft prototypes, not rushed multi-section pages with broken lower grids."
        )
    if not parser.has_viewport_meta:
        errors.append("Missing `<meta name=\"viewport\" ...>` tag.")
    for req_var in ("--surface", "--ink", "--accent", "--font-display", "--font-body"):
        if req_var not in full_css and req_var not in raw_html:
            errors.append(f"Missing required design contract CSS variable `{req_var}`.")

    # 2. CRITICAL `file://` Broken Fontshare Link Detector
    for href in parser.stylesheets:
        if "api.fontshare.com" in href.lower():
            errors.append(
                f"Broken `file://` Fontshare `<link>` detected (`{href}`): `api.fontshare.com/v2/css` serves "
                "protocol-relative `//cdn.fontshare.com` URLs that FAIL on `file://` and fall back to Arial/Times! "
                "Paste the direct `https://cdn.fontshare.com/...woff2` `@font-face` rules from `css_setup_block`."
            )
    if re.search(r"url\(\s*['\"]?//", full_css):
        errors.append("Protocol-relative `url('//...')` detected in CSS—breaks on `file://`. Always use explicit `https://`.")

    # 3. Quarantined Cliche Fonts & Bland Workhorse Display Check
    css_and_links = (full_css + " " + " ".join(parser.stylesheets)).lower()
    for qf in sorted(quarantined_fonts - allowed_fonts):
        slug_plus = qf.replace(" ", "+")
        if re.search(rf"['\"]{re.escape(qf)}['\"]", css_and_links) or f"family={slug_plus}" in css_and_links:
            errors.append(f"Quarantined cliché/system-clone font detected: `{qf}`.")

    font_disp_raw = _extract_css_var(full_css, "--font-display")
    font_disp_primary = font_disp_raw.split(",")[0].strip().strip("'\"").lower()
    if font_disp_primary in (body_only_fonts - allowed_fonts):
        errors.append(
            f"Bland body workhorse `{font_disp_primary}` used as `--font-display`! "
            "Use the synthesized distinctive display voice so headlines don't look like default Times/Arial."
        )

    # 4. Banned AI Slop Copy & Emoji Sparkles
    for phrase in BANNED_SLOP_PHRASES:
        if phrase in lower_text:
            errors.append(f"Banned AI marketing cliché phrase detected: \"{phrase}\".")
    if "✨" in full_text or "🚀" in full_text:
        errors.append("AI emoji trope (`✨` or `🚀`) detected in rendered copy.")

    # 5. Structural Slop & Broken-Grid Detectors
    if re.search(r"grid-template-columns\s*:\s*repeat\(\s*3\s*,\s*(1fr|minmax\()", full_css) or re.search(r"\b(md:|lg:)?grid-cols-3\b", all_classes):
        errors.append("Slop layout detected: symmetric 3-equal-column grid (`repeat(3, 1fr)` / `grid-cols-3`).")
    if re.search(r"(-webkit-)?background-clip\s*:\s*text", full_css) or "bg-clip-text" in all_classes:
        errors.append("Slop headline trope detected: `background-clip: text` gradient-clipped typography.")
    if parser.prev_tag_before_h1:
        prev_tag, prev_meta = parser.prev_tag_before_h1
        if re.search(r"(999px|9999px|rounded-full|pill|badge)", prev_meta, re.IGNORECASE):
            errors.append(f"Slop hero trope detected: pill/badge element (`<{prev_tag}>`) placed directly above `<h1>`.")
    for blur_m in re.finditer(r"blur\(\s*(\d+)px\s*\)", full_css):
        if int(blur_m.group(1)) >= 48:
            errors.append(f"Decorative AI blur-blob detected (`blur({blur_m.group(1)}px)` >= 48px).")
    if re.search(r"top\s*:\s*1[0-6]px[^}]*left\s*:\s*1[0-6]px", full_css) and re.search(r"bottom\s*:\s*1[0-6]px[^}]*right\s*:\s*1[0-6]px", full_css):
        errors.append("Broken 4-corner floating HUD box gimmick detected. Use clean, cohesive navigation.")

    # 6. Motion & Craft Floor
    if re.search(r"transition\s*:\s*all\b", full_css) or "transition-all" in all_classes:
        errors.append("Motion anti-pattern: `transition: all` detected. Specify explicit properties.")
    if re.search(r"(transition|animation)[^;{}]*\bease-in\b(?!-out)", full_css):
        errors.append("Motion anti-pattern: `ease-in` used on transition/animation. Use `var(--ease-out)`.")
    for dur_m in re.finditer(r"transition(?:-duration)?\s*:[^;{}]*?\b(\d+)(ms|s)\b", full_css):
        val = int(dur_m.group(1)) * (1000 if dur_m.group(2) == "s" else 1)
        if val > 450:
            errors.append(f"Sluggish UI transition duration ({val}ms > 450ms). Keep micro-interactions 90ms-260ms.")
    if ("transition" in full_css or "@keyframes" in full_css) and "prefers-reduced-motion" not in full_css:
        errors.append("Missing `@media (prefers-reduced-motion: reduce)`.")

    # Fingerprint metrics for Cross-Preview Homogeneity Gate
    surf_val = _extract_css_var(full_css, "--surface")
    oklch_tup = _parse_oklch_tuple(surf_val)
    radius_val = _extract_css_var(full_css, "--radius")
    numbered_markers = sum(1 for chunk in parser.text_chunks if re.match(r"^0[1-6](\b|\s|/|\.)", chunk))
    has_01_02_03 = all(any(re.match(rf"^0{n}(\b|\s|/|\.)", c) for c in parser.text_chunks) for n in (1, 2, 3))
    mono_rule_uses = len(re.findall(r"var\(\s*--font-mono\s*\)", full_css))
    has_real_box_shadow = bool(re.search(r"box-shadow\s*:\s*(?!none\b)[^;{}]+", full_css))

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
            "numbered_marker_count": numbered_markers,
            "mono_css_uses": mono_rule_uses,
            "has_box_shadow": has_real_box_shadow,
            "top_landmarks": parser.top_landmarks[:10],
            "tag_counts": dict(Counter(parser.tags).most_common(8)),
        },
    }


def audit_cross_preview_divergence(reports: list[dict]) -> list[str]:
    """Blocks shared component tropes, dead-gray clustering, and DOM/font cloning across previews."""
    cross_errors: list[str] = []
    if len(reports) < 2:
        return cross_errors

    # 1. Zero duplicate display fonts
    disp_fonts = [r["fingerprint"]["font_display"] for r in reports if r["fingerprint"]["font_display"]]
    dupes = [f for f, cnt in Counter(disp_fonts).items() if cnt > 1 and f]
    if dupes:
        cross_errors.append(f"Cross-preview font collision: multiple previews share `--font-display` {dupes}.")

    # 2. Anti-`01 / 02 / 03` Numbered List Monotony (at most 1 preview may use 01/02/03 index markers!)
    numbered_files = [r["file"] for r in reports if r["fingerprint"]["has_01_02_03_numbering"]]
    if len(numbered_files) > 1:
        cross_errors.append(
            f"Shared `01 / 02 / 03` numbered-list cliché across {len(numbered_files)} previews ({numbered_files})! "
            "At most ONE preview (`precision-workbench-utility`) may use `01/02/03` index markers."
        )

    # 3. Anti-Monospace Chrome Monotony (at most 1 preview may use heavy `--font-mono` UI styling!)
    heavy_mono_files = [r["file"] for r in reports if r["fingerprint"]["mono_css_uses"] >= 3]
    if len(heavy_mono_files) > 1:
        cross_errors.append(
            f"Monospace UI chrome overused across {len(heavy_mono_files)} previews ({heavy_mono_files})! "
            "Only ONE preview may use `--font-mono` for UI labels/navigation/tables."
        )

    # 4. Perceptual OKLab Distance & Anti-Dead-Gray Clustering
    oklchs = [(r["file"], r["fingerprint"]["surface_oklch"]) for r in reports if r["fingerprint"]["surface_oklch"]]
    dead_grays = [
        fname for fname, tup in oklchs
        if tup and (0.72 < tup[0] < 0.975) and tup[1] < 0.014
    ]
    if len(dead_grays) > 1:
        cross_errors.append(
            f"Washed-out dead-gray background cliché detected across multiple previews ({dead_grays})! "
            "Use warm tinted paper (`C >= 0.018`), bold chromatic grounds (`C >= 0.042`), and deep dark surfaces."
        )

    for i in range(len(oklchs)):
        for j in range(i + 1, len(oklchs)):
            f1, t1 = oklchs[i]
            f2, t2 = oklchs[j]
            lab1 = _oklch_to_oklab(*t1)
            lab2 = _oklch_to_oklab(*t2)
            dist = math.sqrt(sum((a - b) ** 2 for a, b in zip(lab1, lab2)))
            if dist < 0.055:
                cross_errors.append(
                    f"Surface color collision (`dE_OKLab = {dist:.3f} < 0.055`) between `{f1}` and `{f2}`!"
                )

    # 5. Shape (`--radius`) & Surface Depth (`box-shadow`) Diversity across 4 previews
    if len(reports) >= 4:
        radii = {r["fingerprint"]["radius"] for r in reports if r["fingerprint"]["radius"]}
        if len(radii) < 3:
            cross_errors.append(
                f"Shape homogeneity: all previews use nearly identical `--radius` ({sorted(radii)}). "
                "Span sharp editorial (`0px`), machined (`4px-6px`), tactile (`12px-16px`), and pill/poster radii."
            )
        if not any(r["fingerprint"]["has_box_shadow"] for r in reports):
            cross_errors.append(
                "Flat wireframe monotony: ZERO previews use layered `box-shadow` elevation! "
                "The `atmospheric-depth-showcase` preview must render real physical depth & elevation."
            )

    # 6. DOM Clone Check
    for i in range(len(reports)):
        for j in range(i + 1, len(reports)):
            fp1, fp2 = reports[i]["fingerprint"], reports[j]["fingerprint"]
            if fp1["top_landmarks"] == fp2["top_landmarks"] and fp1["tag_counts"] == fp2["tag_counts"] and len(fp1["top_landmarks"]) >= 2:
                cross_errors.append(
                    f"DOM clone detected: `{reports[i]['file']}` and `{reports[j]['file']}` share identical DOM trees!"
                )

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
                    f"got {len(args.files)}. Build all 4 divergent sites first! "
                    "(Only pass `--full-site` AFTER the user has reviewed the 4 previews and chosen 1-4.)"
                ),
            }, indent=2),
        )
        sys.exit(1)

    session = load_json(SESSION_PATH, {})
    if args.full_site and session and not session.get("previews_audited_and_passed"):
        print(
            json.dumps({
                "overall_passed": False,
                "fatal": (
                    "4-SITE GATE VIOLATION: `--full-site` cannot be audited before the 4 previews "
                    "(`preview-1.html` .. `preview-4.html`) have been built, audited, and shown to the user!"
                ),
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
    parser = argparse.ArgumentParser(description="Preset-Free Parametric Design Divergence & Anti-Slop Auditor (v2)")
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

    p_aud = sub.add_parser("audit", help="Deterministically audit HTML/CSS files for slop, broken fonts, and homogeneity")
    p_aud.add_argument("files", nargs="+", help="One or more HTML files")
    p_aud.add_argument("--allow-font", action="append", default=[], help="Permit a specific font requested by user")
    p_aud.add_argument("--full-site", action="store_true", help="Disable 340-line preview scope cap for final build")
    p_aud.set_defaults(func=cmd_audit)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
