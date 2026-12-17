#!/usr/bin/env python3
"""
Preset-Free Parametric Design Synthesis & Deterministic Anti-Slop Auditor.
Zero external dependencies (Python 3.10+ stdlib only).

Commands:
  diverge "<prompt>" [--domain <domain>] [--seed <int>]
  feedback --liked <1..4> --disliked <1..4> [--note "<text>"]
  compile <1..4>
  switcher --out <dir>
  audit <html_file_1> [<html_file_2> ...] [--allow-font "<Font Name>"]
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

# 12 continuous parametric axes in [0, 1]^12 — NO discrete style table exists.
AXES = [
    "surface_lightness",     # 0 = deep dark ground -> 1 = high-key tinted light ground
    "hue_angle",             # 0..1 -> 0..360 deg base OKLCH hue
    "chroma_energy",         # 0 = mineral/achromatic -> 1 = high chromatic saturation
    "harmony_offset",        # 0 = monochrome, ~0.3 = analogous, ~0.65 = split, ~1.0 = complementary
    "serif_tension",         # 0 = pure grotesque/tech sans -> 0.5 = contrast pair -> 1 = full serif
    "type_scale_contrast",   # 0 = compact technical 1.20 ratio -> 1 = dramatic poster 1.80 ratio
    "spatial_density",       # 0 = expansive active negative space -> 1 = dense archival/instrument
    "edge_sharpness",        # 0 = tactile 10px radius -> 1 = razor 0px architectural cut
    "grid_asymmetry",        # 0 = balanced compound grid -> 1 = extreme off-center asymmetric ratio
    "type_expressiveness",   # 0 = restrained workhorse -> 1 = high-character display geometry
    "motion_stiffness",      # 0 = silky long-tail decel -> 1 = crisp zero-overshoot mechanical snap
    "tactile_grain",         # 0 = pure matte plane -> 1 = subtle physical grain / rule texture
]

# Mutually exclusive functional above-the-fold entry modes (CHI 2020 Scout constraint approach)
ENTRY_MODES = [
    {
        "id": "live-utility-first",
        "title": "Immediate Working Artifact (Zero Marketing Hero)",
        "directive": (
            "Eliminate the traditional marketing hero banner completely. Above the fold IS a working, "
            "interactive domain tool, filterable live directory/index, interactive calculator, booking/spec "
            "matrix, or playable product inspector with real domain records. Brand thesis sits compactly in "
            "a secondary rail or header bar—never a big centered pitch + CTA."
        ),
        "required_interactive": "working filter/calculator/configurator/table/inspector in the first viewport",
    },
    {
        "id": "editorial-argument-lead",
        "title": "Asymmetric Thesis & Verifiable Proof Fold",
        "directive": (
            "Lead with a sharp, specific editorial claim or domain manifesto paired immediately above the fold "
            "with hard evidence: an annotated data breakdown, real specification ledger, primary-source excerpt, "
            "or live benchmark comparison. Zero stock photography, zero generic feature icons."
        ),
        "required_interactive": "interactive evidence toggle, annotated spec row, or live comparison control",
    },
    {
        "id": "focal-canvas-hud",
        "title": "Dominant Interactive Stage (70%+ Viewport) + Peripheral HUD",
        "directive": (
            "Dedicate 70%-85% of the first viewport to a single custom interactive SVG schematic, spatial diagram, "
            "interactive before/after frame, or live visual specimen native to the domain. Keep the center free "
            "of stacked marketing copy; pin concise identity, coordinates/metadata, and action triggers to the "
            "peripheral HUD edges."
        ),
        "required_interactive": "cursor/click-driven interactive SVG diagram, scrubbing slider, or spatial stage",
    },
    {
        "id": "split-ledger-matrix",
        "title": "Dual-Polarity Proportional Split + Structured Ledger",
        "directive": (
            "Divide the viewport along an asymmetric proportional split (never 50/50 centered boxes): one pane "
            "anchors the brand identity, concrete offer, and direct action; the opposing pane runs a dense, "
            "scannable structured ledger (numbered rows, tabular specs, live schedule, or catalog index) that "
            "updates or previews inline on interaction."
        ),
        "required_interactive": "inline row selection/preview or live ledger sorting/filtering",
    },
]

# Mutually exclusive navigation topologies so 4 previews never share navbar geometry
NAV_TOPOLOGIES = [
    {
        "id": "vertical-index-rail",
        "directive": (
            "Sticky left or right vertical index rail (180px-230px wide on desktop; collapses to compact top drawer "
            "on <768px) with numbered section anchors and live domain metadata. NO horizontal top navbar."
        ),
    },
    {
        "id": "perimeter-corner-anchors",
        "directive": (
            "4-corner viewport perimeter frame: brand mark top-left, live domain status/context top-right, "
            "section index bottom-left, single sharp primary trigger bottom-right. NO full-width header bar."
        ),
    },
    {
        "id": "bottom-command-dock",
        "directive": (
            "Fixed bottom utility dock (compact, keyboard-accessible, anchored 16px-24px from bottom edge or "
            "flush full-width bottom status bar), leaving the top edge of the viewport 100% open to content."
        ),
    },
    {
        "id": "dense-masthead-strip",
        "directive": (
            "Ultra-compact single-row editorial/technical masthead strip (36px-44px height) integrating real "
            "domain telemetry (e.g. location/hours/edition/availability) inline with flat typographic links—"
            "NEVER [Logo] --- [Centered Links] --- [Rounded Pill Button]."
        ),
    },
]

# Mutually exclusive container & separation laws (forbids 3-card grids in all 4)
SEPARATION_LAWS = [
    {
        "id": "hairline-ledger",
        "directive": (
            "Separate content strictly with crisp 1px structural rules (--hairline) directly on --surface. "
            "Zero floating cards, zero box-shadows, zero card-in-card nesting."
        ),
    },
    {
        "id": "tonal-surface-planes",
        "directive": (
            "Separate zones via full-bleed or asymmetric tonal plane shifts (--surface vs --surface-alt) "
            "with zero visible border lines and zero drop shadows."
        ),
    },
    {
        "id": "active-negative-space",
        "directive": (
            "Separate groups purely through generous active whitespace (35%+ open canvas), strict baseline "
            "alignment shifts, and typographic scale contrast—no card boxes and minimal divider lines."
        ),
    },
    {
        "id": "machined-compound-cells",
        "directive": (
            "Use tight 1px bordered architectural cells (--surface-alt / --hairline) arranged in uneven "
            "compound column spans (e.g. 2:5 or 1:3:2)—never uniform equal-width card rows."
        ),
    },
]

# Compound proportional desktop grid ratios (Josef Muller-Brockmann modular proportions)
COMPOUND_GRIDS = [
    ("1fr 1.618fr", "Golden asymmetric split (1 : 1.618)"),
    ("1.618fr 1fr", "Reverse golden split (1.618 : 1)"),
    ("220px minmax(0, 1fr) 320px", "Fixed index rail + fluid stage + spec column"),
    ("minmax(0, 2fr) minmax(0, 3fr) minmax(0, 5fr)", "Progressive Fibonacci 2 : 3 : 5 columns"),
    ("minmax(0, 5fr) minmax(0, 2fr)", "Dominant 71% stage + 29% narrow rail (5 : 2)"),
    ("minmax(0, 3fr) minmax(0, 7fr)", "30% thesis column + 70% working ledger (3 : 7)"),
    ("minmax(0, 1fr) minmax(0, 3fr) minmax(0, 2fr)", "Asymmetric triptych (1 : 3 : 2)"),
    ("minmax(0, 4fr) 1px minmax(0, 5fr)", "Hairline-divided 4 : 5 dual tension pane"),
]

# Banned LLM marketing copy phrases enforced by `audit`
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
# Perceptual Color Science: OKLCH -> OKLab -> Linear sRGB -> Gamut-Clamped Hex
# (Bjorn Ottosson's exact equations + Matthew Strom's parabolic chroma & hue shift)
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


def oklch_to_gamut_srgb(L: float, C: float, H_deg: float) -> tuple[str, str, tuple[float, float, float]]:
    """
    Converts (L, C, H_deg) to an in-gamut sRGB hex color + CSS oklch() string
    by binary-searching maximum in-gamut chroma while preserving exact L and H.
    """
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
    return hex_str, oklch_str, (r_lin, g_lin, b_lin)


def relative_luminance(rgb_lin: tuple[float, float, float]) -> float:
    return 0.2126 * rgb_lin[0] + 0.7152 * rgb_lin[1] + 0.0722 * rgb_lin[2]


def wcag_contrast(rgb1: tuple[float, float, float], rgb2: tuple[float, float, float]) -> float:
    y1, y2 = relative_luminance(rgb1), relative_luminance(rgb2)
    lighter, darker = max(y1, y2), min(y1, y2)
    return (lighter + 0.05) / (darker + 0.05)


def parabolic_chroma(L: float, c_peak: float) -> float:
    """Matthew Strom's parabolic chroma curve: peaks at mid-lightness, tapers cleanly at extremes."""
    n = max(0.02, min(0.98, L))
    return c_peak * (-4.0 * n * n + 4.0 * n)


def synthesize_palette(vec: list[float]) -> dict:
    """
    Synthesizes a complete, guaranteed-accessible perceptual color system directly from
    continuous vector coordinates (surface_lightness, hue_angle, chroma_energy, harmony_offset).
    """
    v_light, v_hue, v_chroma, v_harmony = vec[0], vec[1], vec[2], vec[3]
    base_hue = (v_hue * 360.0) % 360.0

    # Map v_light to dark or light polarity while avoiding low-contrast mid-gray mud
    is_dark = v_light < 0.42
    if is_dark:
        t = v_light / 0.42
        L_surf = 0.135 + 0.095 * t             # 0.135 .. 0.230 (rich deep ink/mineral darks, never #000)
        L_alt = L_surf + 0.048
        L_elev = L_surf + 0.092
        L_ink = 0.945 - 0.025 * (1.0 - t)
        L_muted = 0.715 + 0.035 * t
        L_hair = L_surf + 0.135
    else:
        t = (v_light - 0.42) / 0.58
        L_surf = 0.885 + 0.098 * t             # 0.885 .. 0.983 (tinted paper/stone/chalk, never sterile #FFF)
        L_alt = L_surf - 0.048
        L_elev = min(0.992, L_surf + 0.015)
        L_ink = 0.145 + 0.045 * (1.0 - t)
        L_muted = 0.435 - 0.035 * (1.0 - t)
        L_hair = L_surf - 0.135

    # Neutral tint chroma (tinted neutrals via Strom's parabola + lightness-linked hue shift)
    neutral_c_peak = 0.004 + 0.052 * (v_chroma ** 1.35)
    hue_shift = 7.5  # degrees of perceptual warmth/coolness shift across lightness scale

    def neutral_at(L_val: float) -> tuple[str, str, tuple[float, float, float]]:
        h = (base_hue + hue_shift * (1.0 - L_val)) % 360.0
        c = parabolic_chroma(L_val, neutral_c_peak)
        return oklch_to_gamut_srgb(L_val, c, h)

    surf_hex, surf_ok, surf_rgb = neutral_at(L_surf)
    alt_hex, alt_ok, _ = neutral_at(L_alt)
    elev_hex, elev_ok, _ = neutral_at(L_elev)
    ink_hex, ink_ok, ink_rgb = neutral_at(L_ink)
    muted_hex, muted_ok, muted_rgb = neutral_at(L_muted)
    hair_hex, hair_ok, _ = neutral_at(L_hair)

    # Guarantee >= 4.6:1 contrast on --ink-muted by nudging L_muted if needed
    step_dir = 0.02 if is_dark else -0.02
    for _ in range(12):
        if wcag_contrast(surf_rgb, muted_rgb) >= 4.65:
            break
        L_muted = max(0.08, min(0.94, L_muted + step_dir))
        muted_hex, muted_ok, muted_rgb = neutral_at(L_muted)

    # Guarantee >= 8.0:1 contrast on primary --ink
    for _ in range(10):
        if wcag_contrast(surf_rgb, ink_rgb) >= 8.0:
            break
        L_ink = max(0.05, min(0.97, L_ink + step_dir))
        ink_hex, ink_ok, ink_rgb = neutral_at(L_ink)

    # Accent hue harmony (continuous mapping across monochrome, analogous, split-comp, complementary)
    if v_harmony < 0.22:
        delta_h = (v_harmony / 0.22) * 14.0
    elif v_harmony < 0.52:
        delta_h = 24.0 + ((v_harmony - 0.22) / 0.30) * 32.0
    elif v_harmony < 0.80:
        delta_h = 125.0 + ((v_harmony - 0.52) / 0.28) * 30.0
    else:
        delta_h = 168.0 + ((v_harmony - 0.80) / 0.20) * 24.0

    accent_hue = (base_hue + delta_h) % 360.0
    # Avoid cliche default AI purple-indigo (258..304 deg) unless user taste explicitly steered there
    if 258.0 <= accent_hue <= 304.0:
        accent_hue = (accent_hue + 54.0) % 360.0

    accent_L = 0.68 + 0.12 * v_chroma if is_dark else 0.46 + 0.12 * v_chroma
    accent_C = 0.055 + 0.185 * (0.25 + 0.75 * v_chroma)
    acc_hex, acc_ok, acc_rgb = oklch_to_gamut_srgb(accent_L, accent_C, accent_hue)

    # Ensure accent stands out visibly from surface (>= 3.1:1 non-text/UI contrast)
    acc_dir = 0.025 if is_dark else -0.025
    for _ in range(12):
        if wcag_contrast(surf_rgb, acc_rgb) >= 3.15:
            break
        accent_L = max(0.22, min(0.88, accent_L + acc_dir))
        acc_hex, acc_ok, acc_rgb = oklch_to_gamut_srgb(accent_L, accent_C, accent_hue)

    # Pick high-contrast foreground ink for solid accent buttons/tags
    _, dark_on_acc_ok, dark_on_acc_rgb = oklch_to_gamut_srgb(0.13, 0.01, accent_hue)
    _, light_on_acc_ok, light_on_acc_rgb = oklch_to_gamut_srgb(0.97, 0.008, accent_hue)
    if wcag_contrast(acc_rgb, dark_on_acc_rgb) >= wcag_contrast(acc_rgb, light_on_acc_rgb):
        acc_ink_hex, acc_ink_ok, _ = oklch_to_gamut_srgb(0.13, 0.01, accent_hue)
    else:
        acc_ink_hex, acc_ink_ok, _ = oklch_to_gamut_srgb(0.97, 0.008, accent_hue)

    return {
        "polarity": "dark" if is_dark else "light",
        "base_hue_deg": round(base_hue, 1),
        "accent_hue_deg": round(accent_hue, 1),
        "surface_lightness": round(L_surf, 3),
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
        },
    }


# ---------------------------------------------------------------------------
# Metric-Based Algorithmic Typeface Pairing (over 400+ Real Measured Fonts)
# ---------------------------------------------------------------------------

def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _build_font_css_urls(selected_fonts: list[dict]) -> list[str]:
    """Constructs guaranteed-valid Google Fonts and Fontshare stylesheet URLs using exact weights."""
    gf_parts = []
    fs_parts = []
    seen = set()

    for f in selected_fonts:
        key = (f["provider"], f["family"])
        if key in seen:
            continue
        seen.add(key)

        weights = sorted(set(f["weights"]))
        # Always include 400, 500/600, 700, and recommended display weight <= 800 so --weight-display is always loaded
        max_disp_w = max(w for w in weights if w <= 800) if any(w <= 800 for w in weights) else weights[-1]
        target_ws = []
        for candidate in (400, max_disp_w, 700, 500, 600, min(weights)):
            if candidate in weights and candidate not in target_ws:
                target_ws.append(candidate)
        target_ws = sorted(target_ws[:4])

        if f["provider"] == "google":
            w_str = ";".join(str(w) for w in target_ws)
            gf_parts.append(f"family={f['slug']}:wght@{w_str}")
        elif f["provider"] == "fontshare":
            w_str = ",".join(str(w) for w in target_ws)
            fs_parts.append(f"f[]={f['slug']}@{w_str}")

    urls = []
    if gf_parts:
        urls.append(f"https://fonts.googleapis.com/css2?{'&'.join(gf_parts)}&display=swap")
    if fs_parts:
        urls.append(f"https://api.fontshare.com/v2/css?{'&'.join(fs_parts)}&display=swap")
    return urls


def select_font_triad(
    vec: list[float],
    pool: list[dict],
    used_families: set[str],
    recent_cooldown: set[str],
) -> dict:
    """
    Pairs Display + Body + Mono algorithmically using optical metrics:
      vec[4] = serif_tension, vec[9] = type_expressiveness, vec[6] = spatial_density
    Enforces zero overlap across the 4 previews and penalizes recently used fonts.
    """
    v_serif = vec[4]
    v_expr = vec[9]
    v_density = vec[6]

    # Target optical coordinates
    if v_serif < 0.28:
        disp_target_serif, body_target_serif = 0.0, 0.0
    elif v_serif < 0.58:
        disp_target_serif, body_target_serif = 0.9, 0.0   # High-contrast serif/slab display + crisp sans body
    elif v_serif < 0.80:
        disp_target_serif, body_target_serif = 0.0, 0.9   # Architectural grotesque display + editorial serif body
    else:
        disp_target_serif, body_target_serif = 1.0, 1.0   # Full literary/editorial serif hierarchy

    target_width = 0.35 if v_density > 0.65 else (0.65 if v_expr > 0.65 else 0.50)

    display_candidates = [f for f in pool if f["can_display"] and f["family"] not in used_families]
    body_candidates = [f for f in pool if f["can_body"] and f["family"] not in used_families]
    mono_candidates = [f for f in pool if f["can_mono"] and f["family"] not in used_families]

    def score_display(f: dict) -> float:
        m = f["metrics"]
        dist = (
            1.5 * abs(m["serifness"] - disp_target_serif)
            + 1.1 * abs(m["expressiveness"] - v_expr)
            + 0.7 * abs(m["width"] - target_width)
        )
        studio_bonus = -0.14 if f["provider"] == "fontshare" else 0.0
        cooldown_pen = 0.65 if f["family"] in recent_cooldown else 0.0
        return dist + studio_bonus + cooldown_pen + random.uniform(0.0, 0.16)

    disp = min(display_candidates, key=score_display)
    used_families.add(disp["family"])

    # Superfamily option when both targets share classification and display font is also body-capable
    use_superfamily = (
        abs(disp_target_serif - body_target_serif) < 0.15
        and v_expr < 0.32
        and disp["can_body"]
    )

    if use_superfamily:
        body = disp
    else:
        rem_body = [f for f in body_candidates if f["family"] not in used_families]

        def score_body(f: dict) -> float:
            m = f["metrics"]
            # Match optical thickness/line-height compatibility while respecting target classification
            dist = (
                1.6 * abs(m["serifness"] - body_target_serif)
                + 0.9 * abs(m["width"] - 0.50)
                + 0.8 * m["expressiveness"]  # workhorse body: prefer lower expressiveness
            )
            studio_bonus = -0.10 if f["provider"] == "fontshare" else 0.0
            cooldown_pen = 0.55 if f["family"] in recent_cooldown else 0.0
            return dist + studio_bonus + cooldown_pen + random.uniform(0.0, 0.14)

        body = min(rem_body, key=score_body)
        used_families.add(body["family"])

    def score_mono(f: dict) -> float:
        cooldown_pen = 0.60 if f["family"] in recent_cooldown else 0.0
        return abs(f["metrics"]["width"] - 0.5) + cooldown_pen + random.uniform(0.0, 0.25)

    mono = min(mono_candidates, key=score_mono)
    used_families.add(mono["family"])

    urls = _build_font_css_urls([disp, body, mono])
    disp_weight = max(w for w in disp["weights"] if w <= 800) if any(w <= 800 for w in disp["weights"]) else disp["weights"][-1]
    if disp["category"] == "serif" and 400 in disp["weights"] and v_expr > 0.55:
        disp_weight = 400 if 500 not in disp["weights"] else 500

    return {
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
            "css_stack": f"'{mono['family']}', monospace",
            "recommended_weight": 400,
        },
        "stylesheet_urls": urls,
        "html_link_tags": [f'<link rel="stylesheet" href="{u}">' for u in urls],
    }


# ---------------------------------------------------------------------------
# Continuous Spatial, Typographic Rhythm & Motion Physics Synthesis
# ---------------------------------------------------------------------------

def synthesize_geometry_and_motion(vec: list[float], grid_choice: tuple[str, str]) -> dict:
    v_scale = vec[5]
    v_density = vec[6]
    v_sharp = vec[7]
    v_stiff = vec[10]
    v_grain = vec[11]

    type_ratio = round(1.18 + 0.62 * v_scale, 3)  # 1.180 .. 1.800
    hero_min_rem = round(2.1 + 1.1 * v_scale, 2)
    hero_vw = round(3.4 + 4.8 * v_scale, 2)
    hero_max_rem = round(3.2 + 4.6 * v_scale, 2)
    tracking_display = f"{round(-0.015 - 0.032 * v_scale, 3)}em"
    lh_display = round(1.08 - 0.14 * v_scale, 2)

    pad_section = f"clamp({round(2.5 - 1.0 * v_density, 2)}rem, {round(6.5 - 3.2 * v_density, 1)}vw, {round(7.5 - 3.8 * v_density, 2)}rem)"
    gap_grid = f"clamp({round(0.75 + 0.75 * (1 - v_density), 2)}rem, {round(2.4 - 1.2 * v_density, 2)}vw, {round(2.75 - 1.5 * v_density, 2)}rem)"
    measure_ch = f"{round(68 - 16 * v_density)}ch"

    if v_sharp > 0.72:
        radius = "0px"
    elif v_sharp > 0.45:
        radius = "2px"
    elif v_sharp > 0.20:
        radius = "6px"
    else:
        radius = "10px"

    # Emil-grade motion engineering calibrated "to a point" by motion_stiffness
    # Universal law: NEVER ease-in for UI entrances; keep micro-interactions <= 260ms
    if v_stiff > 0.75:
        ease_out = "cubic-bezier(0.16, 1, 0.3, 1)" if v_stiff < 0.9 else "cubic-bezier(0.2, 0, 0, 1)"
        dur_fast = "90ms"
        dur_ui = "150ms"
        motion_character = "Crisp mechanical zero-overshoot snap (compositor transform/opacity only)"
    elif v_stiff > 0.35:
        ease_out = "cubic-bezier(0.23, 1, 0.32, 1)"
        dur_fast = "130ms"
        dur_ui = "200ms"
        motion_character = "Responsive strong ease-out deceleration (origin-aware, sub-220ms)"
    else:
        ease_out = "cubic-bezier(0.22, 1, 0.36, 1)"
        dur_fast = "160ms"
        dur_ui = "250ms"
        motion_character = "Silky high-inertia ease-out deceleration (subtle 8px-12px travel max)"

    grain_opacity = round(0.035 * v_grain, 3) if v_grain > 0.38 else 0.0

    return {
        "grid_template_desktop": grid_choice[0],
        "grid_proportion_note": grid_choice[1],
        "motion_character": motion_character,
        "grain_opacity": grain_opacity,
        "tokens": {
            "--type-ratio": str(type_ratio),
            "--text-display": f"clamp({hero_min_rem}rem, {hero_vw}vw, {hero_max_rem}rem)",
            "--tracking-display": tracking_display,
            "--leading-display": str(lh_display),
            "--measure": measure_ch,
            "--space-section": pad_section,
            "--space-gap": gap_grid,
            "--grid-main": grid_choice[0],
            "--radius": radius,
            "--ease-out": ease_out,
            "--duration-fast": dur_fast,
            "--duration-ui": dur_ui,
        },
    }


# ---------------------------------------------------------------------------
# Latin Hypercube + Maximin Farthest-Point Sampling in [0, 1]^12
# ---------------------------------------------------------------------------

def infer_domain_slug(prompt: str, explicit_domain: str | None) -> str:
    if explicit_domain:
        return re.sub(r"[^a-z0-9_-]+", "-", explicit_domain.lower().strip()).strip("-") or "general"
    words = [w for w in re.findall(r"[a-z]{3,}", prompt.lower()) if w not in {
        "build", "make", "create", "design", "website", "site", "page", "landing",
        "web", "app", "for", "the", "and", "with", "that", "modern", "clean", "new",
    }]
    return "-".join(words[:2]) if words else "general"


def latin_hypercube_candidates(n_samples: int, dim: int) -> list[list[float]]:
    strata = [[(i + random.random()) / n_samples for i in range(n_samples)] for _ in range(dim)]
    for d in range(dim):
        random.shuffle(strata[d])
    return [[round(strata[d][i], 4) for d in range(dim)] for i in range(n_samples)]


def circular_hue_dist(h1: float, h2: float) -> float:
    diff = abs(h1 - h2) % 1.0
    return min(diff, 1.0 - diff) * 2.0  # normalized to [0, 1]


def vector_distance(v1: list[float], v2: list[float]) -> float:
    sq = 0.0
    for idx, (a, b) in enumerate(zip(v1, v2)):
        if idx == 1:  # hue_angle is circular
            d = circular_hue_dist(a, b) * 1.35
        elif idx in (0, 4, 5, 6):  # weight polarity, serif tension, scale, density higher
            d = (a - b) * 1.30
        else:
            d = a - b
        sq += d * d
    return math.sqrt(sq)


def score_taste_affinity(vec: list[float], domain_weights: dict[str, float]) -> float:
    score = 0.0
    for axis, val in zip(AXES, vec):
        w = domain_weights.get(axis, 0.0)
        score += w * (val - 0.5) * 2.0
    return score + random.uniform(-0.22, 0.22)


def sample_four_divergent_vectors(domain: str, taste: dict) -> list[list[float]]:
    candidates = latin_hypercube_candidates(n_samples=256, dim=len(AXES))
    domain_weights = taste.get("contexts", {}).get(domain, {})

    # Concept 1: highest taste-affinity + exploration jitter
    candidates.sort(key=lambda v: score_taste_affinity(v, domain_weights), reverse=True)
    selected = [candidates.pop(0)]

    # Concepts 2..4: Maximin farthest-point sampling with polarity diversity bonus
    while len(selected) < 4 and candidates:
        has_dark = any(s[0] < 0.42 for s in selected)
        light_count = sum(1 for s in selected if s[0] >= 0.42)

        def min_dist_score(cand: list[float]) -> float:
            base_min = min(vector_distance(cand, s) for s in selected)
            polarity_bonus = 0.0
            if not has_dark and cand[0] < 0.42:
                polarity_bonus = 0.45
            elif light_count < 2 and cand[0] >= 0.42:
                polarity_bonus = 0.35
            return base_min + polarity_bonus

        best = max(candidates, key=min_dist_score)
        selected.append(best)
        candidates.remove(best)

    return selected


# ---------------------------------------------------------------------------
# Commands: diverge, feedback, compile, switcher, audit
# ---------------------------------------------------------------------------

def format_css_root(palette: dict, fonts: dict, geom: dict) -> str:
    lines = [":root {"]
    for k, v in palette["tokens"].items():
        lines.append(f"  {k}: {v};")
    lines.append(f"  --font-display: {fonts['display']['css_stack']};")
    lines.append(f"  --font-body: {fonts['body']['css_stack']};")
    lines.append(f"  --font-mono: {fonts['mono']['css_stack']};")
    lines.append(f"  --weight-display: {fonts['display']['recommended_weight']};")
    for k, v in geom["tokens"].items():
        lines.append(f"  {k}: {v};")
    lines.append("}")
    return "\n".join(lines)


def cmd_diverge(args: argparse.Namespace) -> None:
    if args.seed is not None:
        random.seed(args.seed)

    tf_db = load_json(TYPEFACES_PATH, {})
    pool = tf_db.get("typefaces", [])
    if not pool:
        print("Error: data/typefaces.json missing or empty. Run scripts/build_typefaces.py.", file=sys.stderr)
        sys.exit(1)

    taste = load_json(TASTE_PATH, {"contexts": {}, "recent_fonts": [], "history": []})
    domain = infer_domain_slug(args.prompt, args.domain)
    recent_cooldown = set(taste.get("recent_fonts", [])[-24:])

    vectors = sample_four_divergent_vectors(domain, taste)

    # Permute orthogonal structural constraints so every preview gets a unique tuple
    entries = list(ENTRY_MODES)
    navs = list(NAV_TOPOLOGIES)
    seps = list(SEPARATION_LAWS)
    grids = random.sample(COMPOUND_GRIDS, k=4)
    random.shuffle(entries)
    random.shuffle(navs)
    random.shuffle(seps)

    quadrant_roles = [
        "Quadrant I   (Axis-X Pole A × Axis-Y Pole C)",
        "Quadrant II  (Axis-X Pole B × Axis-Y Pole D — Maximal Opposition)",
        "Quadrant III (Axis-X Pole A × Axis-Y Pole D — Orthogonal Synthesis)",
        "Quadrant IV  (Axis-X Pole B × Axis-Y Pole C — Subversive Tension)",
    ]

    used_families: set[str] = set()
    concepts = []
    newly_surfaced_fonts: list[str] = []

    for idx in range(4):
        vec = vectors[idx]
        palette = synthesize_palette(vec)
        fonts = select_font_triad(vec, pool, used_families, recent_cooldown)
        geom = synthesize_geometry_and_motion(vec, grids[idx])
        newly_surfaced_fonts.extend([fonts["display"]["family"], fonts["body"]["family"]])

        concepts.append({
            "index": idx + 1,
            "quadrant_role": quadrant_roles[idx],
            "vector": dict(zip(AXES, vec)),
            "palette": palette,
            "typography": fonts,
            "geometry_and_motion": geom,
            "structural_constraints": {
                "entry_mode": entries[idx],
                "navigation_topology": navs[idx],
                "separation_law": seps[idx],
            },
            "css_root_block": format_css_root(palette, fonts, geom),
        })

    # Track surfaced fonts for multi-session cooldown variety
    taste["recent_fonts"] = (taste.get("recent_fonts", []) + newly_surfaced_fonts)[-36:]
    save_json(TASTE_PATH, taste)

    session = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "prompt": args.prompt,
        "domain": domain,
        "quarantined_cliche_fonts": tf_db.get("quarantined_cliches", []),
        "domain_tension_protocol": {
            "step_a_quarantine_typicality": (
                "Before writing HTML, explicitly list 5 predictable website clichés for THIS specific prompt/industry "
                "(both generic corporate templates AND trendy indie redesign tropes) and ban all 5."
            ),
            "step_b_derive_2x2_tension_axes": (
                "Identify two genuine strategic tensions INSIDE this subject matter (Axis X: Pole A <-> Pole B; "
                "Axis Y: Pole C <-> Pole D). Assign Concept 1..4 to the 4 quadrants and anchor each to a real, "
                "domain-native non-web physical or historical artifact—NEVER a generic retro/zine costume."
            ),
        },
        "universal_craft_floor": [
            "Compositor-only motion (transform, opacity); NEVER transition: all; NEVER ease-in on UI entrances.",
            "Include @media (prefers-reduced-motion: reduce) disabling non-essential movement.",
            "text-wrap: balance on headings, text-wrap: pretty on body copy, font-variant-numeric: tabular-nums on numbers.",
            "Minimum 44x44px interactive touch targets, visible :focus-visible outline using --accent, tactile :active state.",
            "Zero repeat(3, 1fr) equal feature cards, zero pill badges above <h1>, zero gradient-clipped headline spans.",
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

    matches = [c for c in session["concepts"] if c["index"] == args.choice]
    if not matches:
        print(f"Error: Choice {args.choice} not found in active session.", file=sys.stderr)
        sys.exit(1)

    chosen = matches[0]
    contract = {
        "choice_index": chosen["index"],
        "domain": session["domain"],
        "quadrant_role": chosen["quadrant_role"],
        "html_link_tags": chosen["typography"]["html_link_tags"],
        "css_root_block": chosen["css_root_block"],
        "verified_wcag_contrast": chosen["palette"]["verified_contrast"],
        "structural_constraints": chosen["structural_constraints"],
        "geometry_and_motion": chosen["geometry_and_motion"],
        "universal_craft_floor": session["universal_craft_floor"],
        "banned_slop_phrases": BANNED_SLOP_PHRASES,
    }
    print(json.dumps(contract, indent=2))


def cmd_switcher(args: argparse.Namespace) -> None:
    """Generates a lightweight iframe comparison shell for preview-1.html .. preview-4.html."""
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
    button { background: #222; color: #ccc; border: 1px solid #333; padding: 5px 11px; cursor: pointer; font: inherit; transition: background 140ms cubic-bezier(0.23,1,0.32,1), color 140ms cubic-bezier(0.23,1,0.32,1); }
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
      <button type="button" data-src="preview-1.html" aria-pressed="true">[1] Quadrant I</button>
      <button type="button" data-src="preview-2.html" aria-pressed="false">[2] Quadrant II</button>
      <button type="button" data-src="preview-3.html" aria-pressed="false">[3] Quadrant III</button>
      <button type="button" data-src="preview-4.html" aria-pressed="false">[4] Quadrant IV</button>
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
# Deterministic HTML/CSS Slop & Cross-Preview Homogeneity Auditor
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
        self.svg_or_canvas_count = 0
        self.table_or_dl_count = 0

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
            if t in {"svg", "canvas"}:
                self.svg_or_canvas_count += 1
            if t in {"table", "dl"}:
                self.table_or_dl_count += 1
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


def _parse_oklch_lightness(val: str) -> float | None:
    m = re.search(r"oklch\(\s*([0-9.]+)(%?)", val, re.IGNORECASE)
    if m:
        num = float(m.group(1))
        return num / 100.0 if m.group(2) == "%" else num
    m_hex = re.search(r"#([0-9a-fA-F]{6})\b", val)
    if m_hex:
        h = m_hex.group(1)
        r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
        return round(0.2126 * r + 0.7152 * g + 0.0722 * b, 3)
    return None


def audit_single_file(path: Path, quarantined_fonts: set[str], allowed_fonts: set[str]) -> dict:
    raw_html = path.read_text(encoding="utf-8", errors="replace")
    parser = _DOMInspector()
    parser.feed(raw_html)

    # Load any local relative CSS files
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

    # 1. Viewport & Contract Tokens
    if not parser.has_viewport_meta:
        errors.append("Missing `<meta name=\"viewport\" ...>` tag.")
    for req_var in ("--surface", "--ink", "--accent", "--font-display", "--font-body"):
        if req_var not in full_css and req_var not in raw_html:
            errors.append(f"Missing required design contract CSS variable `{req_var}`.")

    # 2. Quarantined 1st-order & 2nd-order Cliche Fonts
    css_and_links = (full_css + " " + " ".join(parser.stylesheets)).lower()
    for qf in sorted(quarantined_fonts - allowed_fonts):
        slug_plus = qf.replace(" ", "+")
        if re.search(rf"['\"]{re.escape(qf)}['\"]", css_and_links) or f"family={slug_plus}" in css_and_links:
            errors.append(f"Quarantined cliché font detected: `{qf}`.")

    # 3. Banned AI Slop Copy & Emoji Sparkles
    for phrase in BANNED_SLOP_PHRASES:
        if phrase in lower_text:
            errors.append(f"Banned AI marketing cliché phrase detected in copy: \"{phrase}\".")
    if "✨" in full_text or "🚀" in full_text:
        errors.append("AI emoji trope (`✨` or `🚀`) detected in rendered copy.")

    # 4. Structural Slop Signatures (3-equal-card rows, gradient text spans, pill badges, giant blur blobs)
    if re.search(r"grid-template-columns\s*:\s*repeat\(\s*3\s*,\s*(1fr|minmax\()", full_css) or re.search(r"\b(md:|lg:)?grid-cols-3\b", all_classes):
        errors.append("Slop layout detected: symmetric 3-equal-column grid (`repeat(3, 1fr)` / `grid-cols-3`). Use asymmetric compound proportions.")
    if re.search(r"(-webkit-)?background-clip\s*:\s*text", full_css) or "bg-clip-text" in all_classes:
        errors.append("Slop headline trope detected: `background-clip: text` gradient-clipped typography.")
    if parser.prev_tag_before_h1:
        prev_tag, prev_meta = parser.prev_tag_before_h1
        if re.search(r"(999px|9999px|rounded-full|pill|badge)", prev_meta, re.IGNORECASE):
            errors.append(f"Slop hero trope detected: pill/badge element (`<{prev_tag}>`) placed directly above `<h1>`.")
    for blur_m in re.finditer(r"blur\(\s*(\d+)px\s*\)", full_css):
        if int(blur_m.group(1)) >= 48:
            errors.append(f"Decorative AI blur-blob detected (`blur({blur_m.group(1)}px)` >= 48px).")

    # 5. Motion & Polish Craft Laws (Emil-grade engineering floor)
    if re.search(r"transition\s*:\s*all\b", full_css) or "transition-all" in all_classes:
        errors.append("Motion anti-pattern: `transition: all` detected. Transition explicit properties (`transform`, `opacity`, `background-color`, `color`, `border-color`).")
    if re.search(r"(transition|animation)[^;{}]*\bease-in\b(?!-out)", full_css):
        errors.append("Motion anti-pattern: `ease-in` used on transition/animation. Use `--ease-out` (`cubic-bezier(...)`).")
    for dur_m in re.finditer(r"transition(?:-duration)?\s*:[^;{}]*?\b(\d+)(ms|s)\b", full_css):
        val = int(dur_m.group(1)) * (1000 if dur_m.group(2) == "s" else 1)
        if val > 450:
            errors.append(f"Sluggish UI transition duration detected ({val}ms > 450ms). Keep interactive UI transitions crisp (90ms-260ms).")
    if ("transition" in full_css or "@keyframes" in full_css) and "prefers-reduced-motion" not in full_css:
        errors.append("Accessibility/motion floor: CSS uses transitions/keyframes without `@media (prefers-reduced-motion: reduce)`.")
    if "text-wrap" not in full_css and "text-balance" not in all_classes:
        warnings.append("Polish recommendation: add `text-wrap: balance` on headings and `text-wrap: pretty` on body copy.")
    if parser.interactive_count == 0:
        warnings.append("Zero interactive controls (`<button>`, `<input>`, `<details>`, interactive roles) detected in DOM.")

    font_disp = _extract_css_var(full_css, "--font-display")
    font_body = _extract_css_var(full_css, "--font-body")
    surf_val = _extract_css_var(full_css, "--surface") or _extract_css_var(full_css, "--surface-hex")
    surf_L = _parse_oklch_lightness(surf_val)

    return {
        "file": str(path.name),
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "fingerprint": {
            "font_display": font_disp,
            "font_body": font_body,
            "surface_token": surf_val,
            "surface_lightness_est": surf_L,
            "top_landmarks": parser.top_landmarks[:10],
            "tag_counts": dict(Counter(parser.tags).most_common(8)),
            "interactive_count": parser.interactive_count,
            "svg_or_canvas_count": parser.svg_or_canvas_count,
            "table_or_dl_count": parser.table_or_dl_count,
        },
    }


def audit_cross_preview_divergence(reports: list[dict]) -> list[str]:
    """Verifies that multiple preview files are genuinely divergent in font, color polarity, and DOM structure."""
    cross_errors: list[str] = []
    if len(reports) < 2:
        return cross_errors

    # 1. Zero duplicate primary display fonts
    disp_fonts = [r["fingerprint"]["font_display"].split(",")[0].strip().lower() for r in reports if r["fingerprint"]["font_display"]]
    dupes = [f for f, cnt in Counter(disp_fonts).items() if cnt > 1 and f]
    if dupes:
        cross_errors.append(f"Cross-preview font collision: multiple previews share `--font-display` {dupes}.")

    # 2. Polarity & lightness spread across >= 3 previews
    lightnesses = [r["fingerprint"]["surface_lightness_est"] for r in reports if r["fingerprint"]["surface_lightness_est"] is not None]
    if len(lightnesses) >= 3:
        has_dark = any(L < 0.38 for L in lightnesses)
        has_light = any(L > 0.72 for L in lightnesses)
        if not (has_dark and has_light):
            cross_errors.append(
                f"Cross-preview color homogeneity: all previews share the same lightness polarity ({lightnesses}). "
                "Include both dark and light/tinted-ground concepts."
            )

    # 3. Structural DOM isomorphism check (catches swapping CSS variables on identical HTML)
    for i in range(len(reports)):
        for j in range(i + 1, len(reports)):
            fp1, fp2 = reports[i]["fingerprint"], reports[j]["fingerprint"]
            same_landmarks = fp1["top_landmarks"] == fp2["top_landmarks"] and len(fp1["top_landmarks"]) >= 2
            same_tags = fp1["tag_counts"] == fp2["tag_counts"]
            if same_landmarks and same_tags:
                cross_errors.append(
                    f"DOM clone detected: `{reports[i]['file']}` and `{reports[j]['file']}` have identical DOM structure! "
                    "Each preview must implement its own distinct Entry Mode, Navigation Topology, and DOM architecture."
                )

    return cross_errors


def cmd_audit(args: argparse.Namespace) -> None:
    tf_db = load_json(TYPEFACES_PATH, {})
    quarantined = {x.lower() for x in tf_db.get("quarantined_cliches", [])}
    allowed = {x.lower().strip() for x in (args.allow_font or [])}

    reports = []
    for raw_p in args.files:
        p = Path(raw_p).resolve()
        if not p.exists():
            print(json.dumps({"passed": False, "fatal": f"File not found: {p}"}), file=sys.stderr)
            sys.exit(1)
        reports.append(audit_single_file(p, quarantined, allowed))

    cross_errors = audit_cross_preview_divergence(reports)
    overall_passed = all(r["passed"] for r in reports) and len(cross_errors) == 0

    result = {
        "overall_passed": overall_passed,
        "files_audited": len(reports),
        "cross_preview_errors": cross_errors,
        "file_reports": reports,
    }
    print(json.dumps(result, indent=2))
    sys.exit(0 if overall_passed else 1)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Preset-Free Parametric Design Divergence & Anti-Slop Auditor")
    sub = parser.add_subparsers(dest="command", required=True)

    p_div = sub.add_parser("diverge", help="Synthesize 4 maximally distant, preset-free design contracts")
    p_div.add_argument("prompt", help="User's website or product prompt")
    p_div.add_argument("--domain", default=None, help="Optional domain slug for contextual taste memory")
    p_div.add_argument("--seed", type=int, default=None, help="Optional RNG seed")
    p_div.set_defaults(func=cmd_diverge)

    p_fb = sub.add_parser("feedback", help="Record liked/disliked concepts into continuous taste memory")
    p_fb.add_argument("--liked", default="", help="Comma-separated liked indices (1..4)")
    p_fb.add_argument("--disliked", default="", help="Comma-separated disliked indices (1..4)")
    p_fb.add_argument("--note", default="", help="Optional qualitative user note")
    p_fb.set_defaults(func=cmd_feedback)

    p_cmp = sub.add_parser("compile", help="Compile winning concept index (1..4) into full-build contract")
    p_cmp.add_argument("choice", type=int, help="Winning concept index (1-4)")
    p_cmp.set_defaults(func=cmd_compile)

    p_sw = sub.add_parser("switcher", help="Generate compare-previews.html iframe switcher for preview-1..4.html")
    p_sw.add_argument("--out", default=".", help="Directory containing preview-1.html .. preview-4.html")
    p_sw.set_defaults(func=cmd_switcher)

    p_aud = sub.add_parser("audit", help="Deterministically audit HTML/CSS files for slop, craft bugs, and DOM cloning")
    p_aud.add_argument("files", nargs="+", help="One or more HTML files (e.g. preview-1.html .. preview-4.html)")
    p_aud.add_argument("--allow-font", action="append", default=[], help="Explicitly permit a quarantined font requested by user")
    p_aud.set_defaults(func=cmd_audit)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
