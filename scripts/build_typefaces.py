#!/usr/bin/env python3
"""
Builds data/typefaces.json directly from real optical metadata exposed by:
  1. Google Fonts Metadata API (https://fonts.google.com/metadata/fonts)
  2. Indian Type Foundry Fontshare API (https://api.fontshare.com/v2/fonts)

Guarantees:
  - Full `latin-ext` (Slovene, Croatian, Czech, Polish, German, French, etc. č/š/ž/ć/đ) glyph support.
  - Direct `https://cdn.fontshare.com/...woff2` URLs stored per weight so `@font-face` works 100% on `file://`
    (avoiding `api.fontshare.com/v2/css`'s broken protocol-relative `//cdn.fontshare.com` URLs).
  - Strict separation of distinctive Display Voices (`display_voice`) vs high-legibility Body Workhorses (`can_body`),
    banning MS Office/PostScript clones (Caladea, Carlito, Arimo, Tinos, Gelasio) and bland body fonts from Display.
"""

import json
import re
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = BASE_DIR / "data" / "typefaces.json"

# Quarantine 1st-order defaults, 2nd-order AI cliches, and MS Office / PostScript metric clones
QUARANTINED_FONTS = {
    # 1st-order monoculture defaults
    "inter", "inter tight", "roboto", "roboto condensed", "roboto flex", "roboto serif", "roboto slab",
    "open sans", "lato", "montserrat", "poppins", "nunito", "nunito sans",
    "raleway", "ubuntu", "pt sans", "pt serif", "oswald", "merriweather", "merriweather sans",
    "noto sans", "noto serif",
    # 2nd-order AI / indie-hacker starter-pack cliches
    "space grotesk", "space mono", "playfair display", "fraunces",
    "plus jakarta sans", "syne", "outfit", "dm serif display",
    # MS Office / PostScript / ChromeOS metric clones (look identical to Arial, Times, Cambria, Calibri, Georgia)
    "arimo", "tinos", "cousine", "caladea", "carlito", "gelasio",
    # System / comic / script novelty
    "comic neue", "permanent marker", "pacifico", "lobster", "caveat",
    "dancing script", "satisfy", "shadows into light", "indie flower",
}

# Neutral body workhorses: excellent for body text, FORBIDDEN as hero Display fonts (except studio grotesques in product UI)
BODY_ONLY_WORKHORSES = {
    "archivo", "asap", "public sans", "source sans 3", "fira sans", "work sans",
    "hind", "mulish", "karla", "rubik", "barlow", "heebo", "cabin", "catamaran",
    "libre franklin", "encode sans", "assistant", "maven pro", "exo 2", "kanit",
    "titillium web", "IBM plex sans".lower(), "overpass", "chivo", "signika",
    "lora", "crimson pro", "crimson text", "libre baskerville", "literata",
    "source serif 4", "bitter", "domine", "arvo", "zilla slab", "slabo 27px",
    "eb garamond", "gentium book plus", "gentium plus", "amiri", "cardo",
    "neuton", "rokkitt", "kreon", "glegoo", "lusitana", "caudex", "judson",
    "noticia text", "volkhov", "tinos", "alegreya sans", "be vietnam pro",
    "red hat text", "figtree", "albert sans", "onest", "lexend", "atkinson hyperlegible",
}

# Curated high-craft studio grotesques allowed as Display ONLY in the `studio_grotesque` voice slot
STUDIO_GROTESQUES = {
    "satoshi", "switzer", "general sans", "clash grotesk", "cabinet grotesk",
    "schibsted grotesk", "familjen grotesk", "hanken grotesk", "bricolage grotesque",
    "epilogue", "sora", "geist", "supreme", "author", "ranade", "alpino", "synonym",
    "amulya", "plein", "red hat display", "urbanist", "instrument sans", "manrope", "dm sans",
}

NOVELTY_NAME_PATTERNS = re.compile(
    r"\b(pixel|press start|silkscreen|vt323|bitcount|bungee|creepster|butcherman|"
    r"nosifer|eater|honk|nabla|kablammo|rubik\s+\w+|inline|shadow|outline|"
    r"stencil|sketch|doodle|crafty|mystery|pirata|almendra|averia|bellota|"
    r"alkatra|arima|baloo|fredoka|comfortaa|quicksand|sniglet|chewy|bangers|"
    r"luckiest|boogaloo|carter|fugaz|racing|audiowide|orbitron|chakra|"
    r"sharpie|striper|zerone|kola|rx100|array|kihim|boxing|zina|pally|roundo|"
    r"chillax|pilcrow|pramukh|paquito|hoover|quilon|nippo|excon|styro|"
    r"segment|technor|stardom|expose|bonny|telma|aktura|comico|kalam)\b",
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


def classify_display_voice(name: str, role_cat: str, width_norm: float, expressiveness: float, axes: list[str]) -> str | None:
    """
    Assigns every display-worthy font to one of 4 orthogonal typographic voice buckets,
    or None if it is too generic/bland for display headlines.
    """
    low = name.lower()
    if low in BODY_ONLY_WORKHORSES:
        return None
    if low in STUDIO_GROTESQUES:
        return "studio_grotesque"
    if role_cat == "mono":
        return None
    if role_cat == "serif":
        # Distinguish high-contrast editorial serifs vs warm literary serifs
        if expressiveness >= 0.36 or "opsz" in axes or any(
            k in low for k in ("bodoni", "cormorant", "instrument serif", "gambarino", "boska", "zodiak", "melodrama", "new title", "young serif", "prata", "castoro", "dm serif", "yeseva", "rozha")
        ):
            return "editorial_serif"
        return "humanist_craft"
    if role_cat == "slab":
        return "architectural_display"
    if role_cat == "display":
        return "architectural_display"
    # Remaining sans-serifs: only qualify as architectural_display if genuinely distinctive in width/weight/axes
    if abs(width_norm - 0.5) >= 0.16 or "wdth" in axes or expressiveness >= 0.42:
        return "architectural_display"
    return None


def build_google_fonts() -> list[dict]:
    payload = fetch_json("https://fonts.google.com/metadata/fonts", strip_xssi=True)
    families = payload.get("familyMetadataList", [])
    records = []

    for f in families:
        name = f.get("family", "").strip()
        low = name.lower()
        if not name or low in QUARANTINED_FONTS:
            continue
        if name.endswith(" SC") or NOVELTY_NAME_PATTERNS.search(name):
            continue
        if f.get("isNoto") or f.get("isBrandFont") or f.get("colorCapabilities"):
            continue
        if f.get("primaryScript") not in ("", None, "Latn"):
            continue

        # CRITICAL: Require BOTH latin AND latin-ext so č, š, ž, ć, đ, ä, ö, ü, é NEVER fall back!
        subsets = set(f.get("subsets") or [])
        if not {"latin", "latin-ext"}.issubset(subsets):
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

        if cat == "Display" and len(upright_weights) < 4 and not has_wght_axis and "Instrument Serif" not in name and "Young Serif" not in name:
            continue
        if cat == "Sans Serif" and len(upright_weights) < 3 and not has_wght_axis:
            continue
        if cat in ("Serif", "Monospace") and len(upright_weights) < 2 and not has_wght_axis and "Instrument Serif" not in name:
            continue

        pop = int(f.get("popularity") or 999)
        if pop <= 18:
            continue

        ref_metrics = fonts_map.get("400") or fonts_map.get(str(upright_weights[0])) or {}
        thickness = float(ref_metrics.get("thickness") or 5.0)
        width = float(ref_metrics.get("width") or 5.0)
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

        width_norm = clamp01((width - 2.0) / 7.0)
        thickness_norm = clamp01((thickness - 2.0) / 7.0)
        expressiveness = clamp01(
            (0.45 if role_cat == "display" else 0.20 if role_cat in ("serif", "slab") else 0.08)
            + 0.28 * abs(width_norm - 0.5) * 2.0
            + 0.18 * ("opsz" in axes or "wdth" in axes)
            + 0.16 * clamp01(pop / 800.0)
        )

        is_unfit_for_body = bool(re.search(
            r"\b(cormorant|bodoni|cinzel|prata|italiana|rozha|yeseva|chonburi|castoro|"
            r"instrument serif|young serif|dm serif|condensed|narrow|compressed|expanded|"
            r"smooch|josefin|dosis|rajdhani|teko|yanone|abel|cuprum|francois|fjalla|"
            r"pathway|oswald|anton|antonio|big shoulders|alumni|advent|amatic|poiret|saira condensed)\b",
            name, re.I
        ))
        can_body = (
            not is_unfit_for_body
            and role_cat in ("sans", "serif")
            and 400 in upright_weights
            and any(w in upright_weights for w in (500, 600, 700))
            and 4.5 <= width <= 6.4
            and 4.2 <= thickness <= 5.8
            and line_height <= 1.38
        )
        can_mono = role_cat == "mono" and 400 in upright_weights
        disp_voice = classify_display_voice(name, role_cat, width_norm, expressiveness, axes)
        can_display = disp_voice is not None

        if not (can_body or can_display or can_mono):
            continue

        records.append({
            "family": name,
            "provider": "google",
            "slug": name.replace(" ", "+"),
            "category": role_cat,
            "display_voice": disp_voice,
            "fallback": "monospace" if can_mono else ("serif" if serifness >= 0.6 else "sans-serif"),
            "weights": upright_weights,
            "woff2_files": {},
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
        low = name.lower()
        if not name or not slug or low in QUARANTINED_FONTS:
            continue
        if f.get("script") != "latin":
            continue
        # CRITICAL: Require Central European / Slovene diacritic coverage
        langs = f.get("languages") or ""
        if "Slovene" not in langs or "Czech" not in langs:
            continue
        raw_cat = f.get("category") or ""
        if any(bad in raw_cat for bad in ("Handwritten", "Script", "Blackletter")):
            continue
        if NOVELTY_NAME_PATTERNS.search(name):
            continue

        styles = f.get("styles") or []
        woff2_files: dict[str, str] = {}
        upright_set: set[int] = set()
        italic_set: set[int] = set()

        for s in styles:
            w_obj = s.get("weight") or {}
            w_num = int(w_obj.get("number") or 0)
            # Exclude Fontshare's `1` variable pseudo-weight entry so weights are strict CSS 100..900
            if not (100 <= w_num <= 900):
                continue
            file_path = s.get("file") or ""
            if not file_path:
                continue
            https_woff2 = ("https:" + file_path if file_path.startswith("//") else file_path) + ".woff2"
            if s.get("is_italic"):
                italic_set.add(w_num)
            else:
                upright_set.add(w_num)
                woff2_files[str(w_num)] = https_woff2

        upright_weights = sorted(upright_set)
        if not upright_weights:
            continue

        default_style = next((s for s in styles if s.get("default")), styles[0])
        props = default_style.get("properties") or {}
        cap_h = float(props.get("cap_height") or 720.0)
        x_h = float(props.get("x_height") or 510.0)
        max_cw = float(props.get("max_char_width") or 1350.0)
        x_ratio = x_h / max(cap_h, 1.0)

        if re.search(r"\b(mono|code|tabular)\b", name, re.IGNORECASE):
            role_cat = "mono"
            serifness = 0.2
        elif "Slab" in raw_cat:
            role_cat = "slab"
            serifness = 0.6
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
            (0.55 if "Display" in raw_cat else 0.32 if serifness >= 0.6 else 0.22)
            + 0.25 * abs(x_ratio - 0.71) * 4.0
        )

        axes = [a.get("tag") for a in (f.get("axes") or []) if isinstance(a, dict) and a.get("tag")]
        can_mono = role_cat == "mono" and 400 in upright_weights
        can_body = (
            role_cat in ("sans", "serif")
            and "Display" not in raw_cat
            and 400 in upright_weights
            and len(upright_weights) >= 4
            and 0.65 <= x_ratio <= 0.78
        )
        disp_voice = classify_display_voice(name, role_cat, width_norm, expressiveness, axes)
        if disp_voice is None and role_cat != "mono" and low not in BODY_ONLY_WORKHORSES:
            # Studio Fontshare releases that aren't generic Google mirrors earn studio/architectural voice
            disp_voice = "editorial_serif" if serifness >= 0.8 else "architectural_display"
        can_display = disp_voice is not None

        if not (can_body or can_display or can_mono):
            continue

        records.append({
            "family": name,
            "provider": "fontshare",
            "slug": slug,
            "category": role_cat,
            "display_voice": disp_voice,
            "fallback": "monospace" if can_mono else ("serif" if serifness >= 0.6 else "sans-serif"),
            "weights": upright_weights,
            "woff2_files": woff2_files,
            "has_italic": 400 in italic_set,
            "variable_axes": axes,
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

    # Prefer Google Fonts when a family is mirrored on both (e.g. Lora, Archivo, Work Sans) because GF serves subsetted woff2
    gf_names = {x["family"].lower() for x in gf}
    merged = [x for x in fs if x["family"].lower() not in gf_names] + gf

    voices = {}
    for x in merged:
        v = x.get("display_voice")
        if v:
            voices[v] = voices.get(v, 0) + 1

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "total": len(merged),
        "fontshare_studio_exclusive": sum(1 for x in merged if x["provider"] == "fontshare"),
        "google_latin_ext": sum(1 for x in merged if x["provider"] == "google"),
        "display_voices": voices,
        "display_capable": sum(1 for x in merged if x["can_display"]),
        "body_capable": sum(1 for x in merged if x["can_body"]),
        "mono_capable": sum(1 for x in merged if x["can_mono"]),
        "quarantined_cliches": sorted(QUARANTINED_FONTS),
        "body_only_workhorses": sorted(BODY_ONLY_WORKHORSES),
        "typefaces": merged,
    }
    OUT_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"Compiled {summary['total']} latin-ext verified typefaces "
        f"(Fontshare Studio: {summary['fontshare_studio_exclusive']}, Google: {summary['google_latin_ext']})\n"
        f"Display voices: {voices} | Body: {summary['body_capable']} | Mono: {summary['mono_capable']}"
    )


if __name__ == "__main__":
    main()
