#!/usr/bin/env python3
"""
Builds data/typefaces.json directly from real optical metadata exposed by:
  1. Google Fonts Metadata API (https://fonts.google.com/metadata/fonts)
  2. Indian Type Foundry Fontshare API (https://api.fontshare.com/v2/fonts)

Filters out non-Latin localization clones, icon/symbol fonts, comic/script/novelty faces,
and both 1st-order defaults and 2nd-order AI cliche fonts. Stores exact available weights
and measured optical metrics so runtime pairing never 404s and never uses hardcoded presets.
"""

import json
import re
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = BASE_DIR / "data" / "typefaces.json"

# Quarantine both 1st-order defaults and 2nd-order "AI anti-slop" cliche fonts
QUARANTINED_FONTS = {
    # 1st-order monoculture defaults
    "inter", "inter tight", "roboto", "roboto condensed", "roboto flex",
    "open sans", "lato", "montserrat", "poppins", "nunito", "nunito sans",
    "raleway", "ubuntu", "pt sans", "oswald", "merriweather",
    # 2nd-order AI / indie-hacker starter-pack cliches
    "space grotesk", "space mono", "playfair display", "fraunces",
    "plus jakarta sans", "syne", "outfit", "dm serif display",
    # System / comic / novelty
    "comic neue", "permanent marker", "pacifico", "lobster", "caveat",
    "dancing script", "satisfy", "shadows into light", "indie flower",
}

NOVELTY_NAME_PATTERNS = re.compile(
    r"\b(pixel|press start|silkscreen|vt323|bitcount|bungee|creepster|butcherman|"
    r"nosifer|eater|honk|nabla|kablammo|rubik\s+\w+|inline|shadow|outline|"
    r"stencil|sketch|doodle|crafty|mystery|pirata|almendra|averia|bellota|"
    r"alkatra|arima|baloo|fredoka|comfortaa|quicksand|sniglet|chewy|bangers|"
    r"luckiest|boogaloo|carter|fugaz|racing|audiowide|orbitron|chakra|"
    r"sharpie|striper|zerone|kola|rx100|array|kihim|boxing|zina|pally)\b",
    re.IGNORECASE,
)


def fetch_json(url: str, strip_xssi: bool = False) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
    if strip_xssi:
        raw = raw.lstrip(")]}'\n ")
    return json.loads(raw)


def clamp01(val: float) -> float:
    return round(max(0.0, min(1.0, val)), 3)


def build_google_fonts() -> list[dict]:
    payload = fetch_json("https://fonts.google.com/metadata/fonts", strip_xssi=True)
    families = payload.get("familyMetadataList", [])
    records = []

    for f in families:
        name = f.get("family", "").strip()
        if not name or name.lower() in QUARANTINED_FONTS:
            continue
        if name.endswith(" SC") or NOVELTY_NAME_PATTERNS.search(name):
            continue
        if f.get("isNoto") or f.get("isBrandFont") or f.get("colorCapabilities"):
            continue
        if f.get("primaryScript") not in ("", None, "Latn"):
            continue
        subsets = f.get("subsets") or []
        if "latin" not in subsets:
            continue
        cat = f.get("category", "")
        if cat not in ("Sans Serif", "Serif", "Display", "Monospace"):
            continue
        clss = set(f.get("classifications") or [])
        if clss.intersection({"Handwriting", "Symbols"}):
            continue

        fonts_map = f.get("fonts") or {}
        upright_weights = sorted(
            int(k) for k in fonts_map.keys() if k.isdigit() and 100 <= int(k) <= 900
        )
        italic_weights = sorted(
            int(k[:-1]) for k in fonts_map.keys() if k.endswith("i") and k[:-1].isdigit()
        )
        axes = [a.get("tag") for a in (f.get("axes") or []) if a.get("tag")]
        has_wght_axis = "wght" in axes

        if not upright_weights:
            continue

        # Quality bar: exclude 1-weight novelty Google Display fonts; require multi-weight or variable
        if cat == "Display" and len(upright_weights) < 4 and not has_wght_axis:
            continue
        if cat == "Sans Serif" and len(upright_weights) < 3 and not has_wght_axis:
            continue
        if cat in ("Serif", "Monospace") and len(upright_weights) < 2 and not has_wght_axis:
            continue

        # Skip ultra-overexposed top-18 global popularity defaults
        pop = int(f.get("popularity") or 999)
        if pop <= 18:
            continue

        ref_metrics = fonts_map.get("400") or fonts_map.get(str(upright_weights[0])) or {}
        thickness = float(ref_metrics.get("thickness") or 5.0)  # typically 1..10
        width = float(ref_metrics.get("width") or 5.0)          # typically 1..10
        line_height = float(ref_metrics.get("lineHeight") or 1.2)

        stroke = f.get("stroke") or cat
        if cat == "Monospace":
            role_cat = "mono"
            serifness = 0.2
        elif stroke == "Slab Serif":
            role_cat = "slab"
            serifness = 0.6
        elif cat == "Serif" or stroke == "Serif":
            role_cat = "serif"
            serifness = 1.0
        elif cat == "Display":
            role_cat = "display"
            serifness = 0.5 if stroke == "Serif" else 0.1
        else:
            role_cat = "sans"
            serifness = 0.0

        max_w = max(upright_weights)
        min_w = min(upright_weights)
        weight_span = (max_w - min_w) / 800.0

        width_norm = clamp01((width - 2.0) / 7.0)
        thickness_norm = clamp01((thickness - 2.0) / 7.0)
        expressiveness = clamp01(
            (0.45 if role_cat == "display" else 0.15 if role_cat in ("serif", "slab") else 0.05)
            + 0.25 * abs(width_norm - 0.5) * 2.0
            + 0.15 * ("opsz" in axes or "wdth" in axes)
            + 0.20 * clamp01(pop / 800.0)
        )

        is_display_serif = bool(re.search(r"\b(cormorant|bodoni|cinzel|prata|italiana|rozha|yeseva|chonburi|castoro titling)\b", name, re.I))
        can_body = (
            not is_display_serif
            and role_cat in ("sans", "serif", "slab")
            and 400 in upright_weights
            and any(w in upright_weights for w in (500, 600, 700))
            and 4.0 <= width <= 7.2
            and 4.0 <= thickness <= 6.2
            and line_height <= 1.42
        )
        can_display = (
            role_cat != "mono"
            and (max_w >= 600 or role_cat in ("serif", "slab", "display"))
            and (weight_span >= 0.25 or role_cat in ("serif", "display"))
        )
        can_mono = role_cat == "mono" and 400 in upright_weights

        if not (can_body or can_display or can_mono):
            continue

        records.append({
            "family": name,
            "provider": "google",
            "slug": name.replace(" ", "+"),
            "category": role_cat,
            "fallback": "monospace" if can_mono else ("serif" if serifness >= 0.6 else "sans-serif"),
            "weights": upright_weights,
            "has_italic": 400 in italic_weights,
            "variable_axes": axes,
            "can_body": can_body,
            "can_display": can_display,
            "can_mono": can_mono,
            "metrics": {
                "serifness": round(serifness, 2),
                "width": width_norm,
                "thickness": thickness_norm,
                "expressiveness": expressiveness,
                "line_height": round(line_height, 3),
            },
        })
    return records


def build_fontshare() -> list[dict]:
    payload = fetch_json("https://api.fontshare.com/v2/fonts?per_page=150", strip_xssi=False)
    families = payload.get("fonts", [])
    records = []

    for f in families:
        name = (f.get("name") or "").strip()
        slug = (f.get("slug") or "").strip()
        if not name or not slug or name.lower() in QUARANTINED_FONTS:
            continue
        if f.get("script") != "latin":
            continue
        raw_cat = f.get("category") or ""
        if any(bad in raw_cat for bad in ("Handwritten", "Script", "Blackletter")):
            continue
        if NOVELTY_NAME_PATTERNS.search(name):
            continue

        styles = f.get("styles") or []
        upright_weights = sorted({
            int(s["weight"]["number"])
            for s in styles
            if not s.get("is_italic") and s.get("weight") and s["weight"].get("number")
        })
        italic_weights = sorted({
            int(s["weight"]["number"])
            for s in styles
            if s.get("is_italic") and s.get("weight") and s["weight"].get("number")
        })
        if not upright_weights:
            continue

        # Extract optical properties from regular or default style
        default_style = next((s for s in styles if s.get("default")), styles[0])
        props = default_style.get("properties") or {}
        cap_h = float(props.get("cap_height") or 720.0)
        x_h = float(props.get("x_height") or 510.0)
        max_cw = float(props.get("max_char_width") or 1350.0)
        x_ratio = x_h / max(cap_h, 1.0)  # typically 0.64 .. 0.78

        if re.search(r"\b(mono|code|tabular)\b", name, re.IGNORECASE):
            role_cat = "mono"
            serifness = 0.2
        elif "Slab" in raw_cat:
            role_cat = "slab"
            serifness = 0.6
        elif "Serif" in raw_cat and "Display" in raw_cat:
            role_cat = "serif"
            serifness = 1.0
        elif "Serif" in raw_cat:
            role_cat = "serif"
            serifness = 1.0
        elif "Display" in raw_cat and len(upright_weights) <= 2:
            role_cat = "display"
            serifness = 0.1
        else:
            role_cat = "sans"
            serifness = 0.0

        width_norm = clamp01((max_cw - 950.0) / 900.0)
        expressiveness = clamp01(
            (0.55 if "Display" in raw_cat else 0.25 if serifness >= 0.6 else 0.18)
            + 0.25 * abs(x_ratio - 0.71) * 4.0
        )

        can_mono = role_cat == "mono" and 400 in upright_weights
        can_body = (
            role_cat in ("sans", "serif", "slab")
            and "Display" not in raw_cat
            and 400 in upright_weights
            and len(upright_weights) >= 4
            and 0.64 <= x_ratio <= 0.79
        )
        can_display = (
            role_cat != "mono"
            and len(upright_weights) >= 1
            and (max(upright_weights) >= 500 or "Display" in raw_cat or serifness >= 0.6)
        )

        records.append({
            "family": name,
            "provider": "fontshare",
            "slug": slug,
            "category": role_cat,
            "fallback": "monospace" if can_mono else ("serif" if serifness >= 0.6 else "sans-serif"),
            "weights": upright_weights,
            "has_italic": 400 in italic_weights,
            "variable_axes": [a.get("tag") for a in (f.get("axes") or []) if isinstance(a, dict) and a.get("tag")],
            "can_body": can_body,
            "can_display": can_display,
            "can_mono": can_mono,
            "metrics": {
                "serifness": round(serifness, 2),
                "width": width_norm,
                "thickness": 0.5,
                "expressiveness": expressiveness,
                "line_height": round(1.15 + (0.75 - min(0.75, max(0.60, x_ratio))), 3),
            },
        })
    return records


def main() -> None:
    gf = build_google_fonts()
    fs = build_fontshare()

    # Deduplicate preferring Fontshare studio releases if names collide
    seen = set()
    merged = []
    for item in fs + gf:
        key = item["family"].lower()
        if key not in seen:
            seen.add(key)
            merged.append(item)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "total": len(merged),
        "fontshare_count": sum(1 for x in merged if x["provider"] == "fontshare"),
        "google_count": sum(1 for x in merged if x["provider"] == "google"),
        "display_capable": sum(1 for x in merged if x["can_display"]),
        "body_capable": sum(1 for x in merged if x["can_body"]),
        "mono_capable": sum(1 for x in merged if x["can_mono"]),
        "quarantined_cliches": sorted(QUARANTINED_FONTS),
        "typefaces": merged,
    }
    OUT_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"Compiled {summary['total']} real typefaces "
        f"(Fontshare: {summary['fontshare_count']}, Google: {summary['google_count']}) -> {OUT_PATH}\n"
        f"Roles: display={summary['display_capable']}, body={summary['body_capable']}, mono={summary['mono_capable']}"
    )


if __name__ == "__main__":
    main()
