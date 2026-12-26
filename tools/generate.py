#!/usr/bin/env python3
"""
Deterministic stdlib-only generator for Bag End Study (hobbit-hole-agy-theme) Antigravity theme plugin.

Outputs:
  - themes/hobbit-hole-light.json
  - themes/hobbit-hole-dark.json
  - assets/hobbit-hole-light-home.svg
  - assets/hobbit-hole-light-chat.svg
  - assets/hobbit-hole-dark-home.svg
  - assets/hobbit-hole-dark-chat.svg
"""
import base64
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DAY = ROOT / "tools" / "source" / "bag-end-day-base.jpg"
SRC_NIGHT = ROOT / "tools" / "source" / "bag-end-night-base.jpg"
THEMES_DIR = ROOT / "themes"
ASSETS_DIR = ROOT / "assets"
SVG_BUDGET_BYTES = 400 * 1024

THEME_LIGHT = {
    "id": "hobbit-hole-light",
    "label": "Bag End Study",
    "mode": "light",
    "seeds": {
        "background": "#efe9dc",
        "foreground": "#241b13",
        "primary": "#8c481c",
        "primaryForeground": "#fbf8f2",
        "codeForeground": "#6e430e",
        "sidebar": "#e6dfd0",
        "card": "#eae3d5",
        "homeGlow": "#d48c4226",
        "border": "#42322224",
        "cardBorder": "#4232222e",
        "link": "#1b5878",
        "success": "#28633d",
        "warning": "#8a5005",
        "error": "#a62e24",
        "sidebarStrong": "#dbd2c0",
        "cardStrong": "#e1d9c8",
        "borderStrong": "#3426184a",
        "cardBorderStrong": "#34261859",
    },
    "syntax": {
        "comment": "#695d50",
        "punctuation": "#5e5347",
        "property": "#1b5878",
        "deleted": "#a62e24",
        "inserted": "#28633d",
        "tag": "#8c481c",
        "constant": "#854a0a",
        "number": "#8a5005",
        "string": "#28633d",
        "attrName": "#6e430e",
        "builtin": "#185e6b",
        "operator": "#754c24",
        "variable": "#241b13",
        "attrValue": "#28633d",
        "keyword": "#6b3c7d",
        "function": "#1b5878",
        "className": "#6e430e",
        "regex": "#9c3454",
    },
    "wallpapers": {
        "home": {
            "src": "assets/hobbit-hole-light-home.svg",
            "rendering": "auto",
            "opacity": 1,
        },
        "chat": {
            "src": "assets/hobbit-hole-light-chat.svg",
            "rendering": "auto",
            "opacity": 0.40,
        },
    },
}

THEME_DARK = {
    "id": "hobbit-hole-dark",
    "label": "Bag End Study",
    "mode": "dark",
    "seeds": {
        "background": "#110d0b",
        "foreground": "#ebe4d8",
        "primary": "#eb9438",
        "primaryForeground": "#140b04",
        "codeForeground": "#f5d082",
        "sidebar": "#17120f",
        "card": "#1d1713",
        "homeGlow": "#eb842828",
        "border": "#c9b49c1f",
        "cardBorder": "#c9b49c29",
        "link": "#88bfe6",
        "success": "#78cc92",
        "warning": "#f2bc52",
        "error": "#f07268",
        "sidebarStrong": "#0c0907",
        "cardStrong": "#241c17",
        "borderStrong": "#d9c2a845",
        "cardBorderStrong": "#e5ceb454",
    },
    "syntax": {
        "comment": "#8f8376",
        "punctuation": "#a89d90",
        "property": "#88bfe6",
        "deleted": "#f07268",
        "inserted": "#78cc92",
        "tag": "#eb9438",
        "constant": "#f2bc52",
        "number": "#f2a45c",
        "string": "#92d19c",
        "attrName": "#edd084",
        "builtin": "#7ac8d4",
        "operator": "#d6a46e",
        "variable": "#ebe4d8",
        "attrValue": "#92d19c",
        "keyword": "#c7a0eb",
        "function": "#f0a958",
        "className": "#f5d082",
        "regex": "#e38aa4",
    },
    "wallpapers": {
        "home": {
            "src": "assets/hobbit-hole-dark-home.svg",
            "rendering": "auto",
            "opacity": 1,
        },
        "chat": {
            "src": "assets/hobbit-hole-dark-chat.svg",
            "rendering": "auto",
            "opacity": 0.63,
        },
    },
}


def rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = rel_luminance(fg), rel_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_wcag(theme: dict) -> bool:
    seeds = theme["seeds"]
    syntax = theme["syntax"]
    checks = [
        ("foreground / background", seeds["foreground"], seeds["background"], 4.5),
        ("foreground / card", seeds["foreground"], seeds["card"], 4.5),
        ("primaryForeground / primary", seeds["primaryForeground"], seeds["primary"], 4.5),
        ("codeForeground / background", seeds["codeForeground"], seeds["background"], 3.0),
        ("codeForeground / card", seeds["codeForeground"], seeds["card"], 3.0),
        ("link / background", seeds["link"], seeds["background"], 3.0),
        ("link / card", seeds["link"], seeds["card"], 3.0),
        ("success / background", seeds["success"], seeds["background"], 3.0),
        ("success / card", seeds["success"], seeds["card"], 3.0),
        ("warning / background", seeds["warning"], seeds["background"], 3.0),
        ("warning / card", seeds["warning"], seeds["card"], 3.0),
        ("error / background", seeds["error"], seeds["background"], 3.0),
        ("error / card", seeds["error"], seeds["card"], 3.0),
    ]
    for token, color in syntax.items():
        for surface_key in ("background", "card", "cardStrong"):
            checks.append((f"syntax.{token} / {surface_key}", color, seeds[surface_key], 4.5))
    print(f"WCAG 2.1 Contrast Check ({theme['id']}):")
    ok = True
    failed = 0
    for name, fg, bg, req in checks:
        ratio = contrast_ratio(fg, bg)
        status = "PASS" if ratio >= req else "LOW"
        if status == "LOW":
            ok = False
            failed += 1
            print(f"  {status:4s}  {ratio:5.2f}:1 (req >= {req:.1f}:1)  {name} ({fg} on {bg})")
        elif not name.startswith("syntax."):
            print(f"  {status:4s}  {ratio:5.2f}:1 (req >= {req:.1f}:1)  {name} ({fg} on {bg})")
    if ok:
        print(f"  PASS  all {len(syntax)} syntax tokens >= 4.5:1 on background, card, cardStrong")
    else:
        print(f"  FAIL  {failed} contrast check(s) below threshold")
    return ok


def build_dust_motes(is_home: bool) -> str:
    """Visible, lazy golden dust motes sparkling through the morning sunbeam from the round window (Light mode)."""
    motes = [
        # (x, y, r, dur, delay, cls)
        (158, 268, 1.7, 13.7, -2.3, "dust-a"), (196, 305, 1.4, 17.9, -6.4, "dust-b"),
        (235, 342, 2.0, 15.1, -10.7, "dust-c"), (272, 378, 1.5, 19.3, -3.9, "dust-a"),
        (312, 415, 1.9, 16.3, -8.6, "dust-b"), (348, 452, 1.4, 18.1, -12.3, "dust-c"),
        (386, 488, 1.8, 14.9, -5.1, "dust-a"), (422, 520, 1.5, 21.1, -1.7, "dust-b"),
        (182, 368, 1.6, 16.7, -9.4, "dust-c"), (224, 412, 1.9, 14.3, -4.5, "dust-a"),
        (268, 456, 1.5, 18.7, -7.2, "dust-b"), (318, 496, 2.0, 15.7, -11.8, "dust-c"),
        (365, 535, 1.6, 17.3, -2.9, "dust-a"), (248, 286, 1.4, 19.7, -8.1, "dust-b"),
        (294, 338, 1.8, 16.1, -13.4, "dust-c"), (342, 386, 1.5, 14.7, -5.8, "dust-a"),
        (392, 434, 1.7, 18.3, -10.2, "dust-b"), (146, 332, 1.5, 17.1, -3.6, "dust-c"),
    ]
    active = motes if is_home else motes[::2]
    out = []
    for x, y, r, dur, delay, cls in active:
        out.append(
            f'<g class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
            f'<circle cx="{x}" cy="{y}" r="{r * 2.4:.1f}" fill="#ffdf85" opacity="0.34" filter="url(#blurTight)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="#fff8d6" opacity="0.92"/>'
            f"</g>"
        )
    return "\n      ".join(out)


def build_kettle_steam(is_dark: bool, is_home: bool) -> str:
    """Subtle, slow wisps of steam curling up from the cast-iron kettle spout at (946, 480)."""
    col = "#c8d0dc" if is_dark else "#f5f2ec"
    if is_home:
        op = "0.28" if is_dark else "0.38"
    else:
        op = "0.20" if is_dark else "0.28"
    all_puffs = [
        (13.1, -1.2, 4.0),
        (15.7, -5.3, 4.8),
        (17.9, -9.8, 4.4),
        (21.1, -14.7, 5.1),
    ]
    active = all_puffs if is_home else all_puffs[:2]
    puffs = [
        f'<circle cx="0" cy="0" r="{r:.1f}" fill="{col}" class="steam-wisp" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for dur, delay, r in active
    ]
    return f'<g transform="translate(946,480)" opacity="{op}" filter="url(#steamBlur)">' + "".join(puffs) + "</g>"


def build_window_firework(cx: int, cy: int, dur_s: float, delay_s: float, c1: str, c2: str) -> str:
    """Rare distant firework flashing far outside in the night sky through the round Hobbit window."""
    arcs = [
        (0, -12, c1), (9, -8, c2), (12, 1, c1), (8, 9, c2),
        (-1, 12, c1), (-10, 8, c2), (-12, -2, c1), (-8, -10, c2),
    ]
    sparks = "\n          ".join(
        f'<circle cx="{sx}" cy="{sy}" r="1.2" fill="{sc}"/>' for sx, sy, sc in arcs
    )
    return f"""
        <g transform="translate({cx},{cy})">
          <g class="win-fw" style="animation-duration:{dur_s:.1f}s;animation-delay:{delay_s:.1f}s">
            <circle cx="0" cy="0" r="18" fill="url(#fwGlow)"/>
            {sparks}
            <circle cx="0" cy="0" r="2.2" fill="#fffbe6"/>
          </g>
        </g>"""


def render_svg(b64_img: str, variant: str, surface: str) -> str:
    is_dark = variant == "dark"
    is_home = surface == "home"
    y_shift = -38 if is_home else 0

    base_bg = "#110d0b" if is_dark else "#efe9dc"
    img_filter = "" if is_dark else ' filter="url(#dayRichness)"'

    extra_fade = (
        '<rect x="0" y="555" width="1344" height="201" fill="url(#homeBottomFade)"/>'
        if is_home
        else '<rect x="0" y="0" width="1344" height="756" fill="url(#chatVignette)"/>'
    )

    # Conditional <defs> per (variant, surface)
    defs_parts = [
        """    <filter id="blurSoft" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="7"/>
    </filter>
    <filter id="blurTight" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.4"/>
    </filter>
    <filter id="steamBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3.8"/>
    </filter>"""
    ]
    if not is_dark:
        defs_parts.append(
            """    <filter id="dayRichness" color-interpolation-filters="sRGB">
      <feColorMatrix type="saturate" values="1.18" result="sat"/>
      <feComponentTransfer in="sat">
        <feFuncR type="linear" slope="0.84" intercept="-0.02"/>
        <feFuncG type="linear" slope="0.84" intercept="-0.02"/>
        <feFuncB type="linear" slope="0.83" intercept="-0.02"/>
      </feComponentTransfer>
    </filter>
    <!-- Sunlight Window Shafts -->
    <linearGradient id="sunBeamGrad" x1="20%" y1="0%" x2="70%" y2="100%">
      <stop offset="0%" stop-color="#ffefc2" stop-opacity="0.22"/>
      <stop offset="48%" stop-color="#ffd98a" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#ffc866" stop-opacity="0"/>
    </linearGradient>"""
        )
    else:
        if is_home:
            defs_parts.append(
                """    <radialGradient id="fwGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff2bd" stop-opacity="0.88"/>
      <stop offset="45%" stop-color="#ffaa3b" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#ff6a1a" stop-opacity="0"/>
    </radialGradient>"""
            )
        defs_parts.append(
            """    <!-- Moonlight Shaft & Desk Candle -->
    <linearGradient id="moonBeamGrad" x1="20%" y1="0%" x2="70%" y2="100%">
      <stop offset="0%" stop-color="#cce4ff" stop-opacity="0.24"/>
      <stop offset="50%" stop-color="#8cb4e0" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#587ca8" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="candleHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffd67a" stop-opacity="0.54"/>
      <stop offset="48%" stop-color="#e88a24" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#9e3c08" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="candleCore" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff8d6" stop-opacity="0.92"/>
      <stop offset="55%" stop-color="#ffba4d" stop-opacity="0.50"/>
      <stop offset="100%" stop-color="#e67214" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="bookCandleBounce" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffcf78" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="#e68a2e" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#8f3808" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="stingMoonGlint" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#d8f0ff" stop-opacity="0.95"/>
      <stop offset="40%" stop-color="#8ac8f5" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#3c78b8" stop-opacity="0"/>
    </radialGradient>"""
        )

    defs_parts.append(
        f"""    <!-- Hearth Embers -->
    <radialGradient id="emberGlow" cx="50%" cy="55%" r="50%">
      <stop offset="0%" stop-color="#ff8c2e" stop-opacity="0.88"/>
      <stop offset="42%" stop-color="#e63208" stop-opacity="0.52"/>
      <stop offset="80%" stop-color="#8a1002" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#3a0400" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hearthWash" cx="50%" cy="68%" r="52%">
      <stop offset="0%" stop-color="#ff6a1a" stop-opacity="{"0.32" if is_dark else "0.17"}"/>
      <stop offset="60%" stop-color="#b82406" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#4a0800" stop-opacity="0"/>
    </radialGradient>"""
    )

    if is_home:
        defs_parts.append(
            f"""    <clipPath id="roundWindowClip">
      <circle cx="182" cy="290" r="126"/>
    </clipPath>
    <radialGradient id="ringFireGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ff942e" stop-opacity="0.95"/>
      <stop offset="42%" stop-color="#ff2e06" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#8a0800" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="homeBottomFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="0"/>
      <stop offset="48%" stop-color="{base_bg}" stop-opacity="0.72"/>
      <stop offset="84%" stop-color="{base_bg}" stop-opacity="0.98"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="1"/>
    </linearGradient>"""
        )
    else:
        defs_parts.append(
            f"""    <radialGradient id="chatVignette" cx="50%" cy="48%" r="74%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="{0.28 if is_dark else 0.04}"/>
      <stop offset="72%" stop-color="{base_bg}" stop-opacity="{0.36 if is_dark else 0.10}"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="{0.58 if is_dark else 0.22}"/>
    </radialGradient>"""
        )
    defs_xml = "\n".join(defs_parts)

    # Conditional <style> per (variant, surface)
    style_parts = [
        """    @keyframes beamBreathe {
      0%, 100% { opacity: 0.68; }
      50% { opacity: 0.96; }
    }
    /* Desynced Hearth Wash + 3 Coal Clusters */
    @keyframes hearthWashPulse {
      0%, 100% { opacity: 0.56; transform: scale(0.97); }
      44% { opacity: 0.92; transform: scale(1.04); }
      76% { opacity: 0.66; transform: scale(0.99); }
    }
    @keyframes emberRippleA {
      0%, 100% { opacity: 0.48; transform: scale(0.94); }
      35% { opacity: 0.94; transform: scale(1.06); }
      68% { opacity: 0.60; transform: scale(0.98); }
    }
    @keyframes emberRippleB {
      0%, 100% { opacity: 0.78; transform: scale(1.02); }
      42% { opacity: 0.42; transform: scale(0.92); }
      78% { opacity: 0.96; transform: scale(1.08); }
    }
    @keyframes emberRippleC {
      0%, 100% { opacity: 0.62; transform: scale(0.98); }
      28% { opacity: 0.92; transform: scale(1.05); }
      62% { opacity: 0.44; transform: scale(0.93); }
      84% { opacity: 0.84; transform: scale(1.02); }
    }
    /* Subtle Steam Curling Up from the Hanging Cast-Iron Kettle (S-curve mid-rise curl) */
    @keyframes steamWisp {
      0%, 32% { transform: translate(0px, 0px) scale(0.48); opacity: 0; }
      48% { transform: translate(6px, -18px) scale(0.95); opacity: 0.76; }
      74% { transform: translate(-4px, -44px) scale(1.52); opacity: 0.34; }
      100% { transform: translate(11px, -68px) scale(2.1); opacity: 0; }
    }
    /* Occasional Hearth Ember-Pop Sparks Crackling Upward Inside the Grate */
    @keyframes emberSparkA {
      0%, 87% { transform: translate(0px, 0px) scale(0.4); opacity: 0; }
      89% { transform: translate(2px, -8px) scale(1.15); opacity: 1; }
      93% { transform: translate(-4px, -24px) scale(0.95); opacity: 0.85; }
      97% { transform: translate(5px, -40px) scale(0.6); opacity: 0.35; }
      100% { transform: translate(3px, -50px) scale(0.2); opacity: 0; }
    }
    @keyframes emberSparkB {
      0%, 91% { transform: translate(0px, 0px) scale(0.4); opacity: 0; }
      92.5% { transform: translate(-3px, -10px) scale(1.2); opacity: 1; }
      95.5% { transform: translate(5px, -28px) scale(0.9); opacity: 0.82; }
      98.2% { transform: translate(-2px, -44px) scale(0.55); opacity: 0.32; }
      100% { transform: translate(-4px, -54px) scale(0.2); opacity: 0; }
    }
    .beam-breathe { animation: beamBreathe 19.3s ease-in-out infinite -6.4s; }
    .hearth-wash { transform-box: fill-box; transform-origin: center; animation: hearthWashPulse 8.3s ease-in-out infinite -3.1s; }
    .ember-a { transform-box: fill-box; transform-origin: center; animation: emberRippleA 5.3s ease-in-out infinite -1.7s; }
    .ember-b { transform-box: fill-box; transform-origin: center; animation: emberRippleB 7.1s ease-in-out infinite -2.9s; }
    .ember-c { transform-box: fill-box; transform-origin: center; animation: emberRippleC 6.7s ease-in-out infinite -4.1s; }
    .ember-spark-a { transform-box: fill-box; transform-origin: center; animation: emberSparkA 17.3s ease-out infinite -4.7s; }
    .ember-spark-b { transform-box: fill-box; transform-origin: center; animation: emberSparkB 29.7s ease-out infinite -16.3s; }
    .steam-wisp { animation: steamWisp 15.7s ease-out infinite; }"""
    ]
    reduced_parts = [
        "      * { animation: none !important; }",
        "      .hearth-wash, .ember-a, .ember-b, .ember-c { opacity: 0.78; }",
        "      .ember-spark-a, .ember-spark-b { opacity: 0; }",
        "      .steam-wisp { opacity: 0; }",
    ]

    if not is_dark:
        style_parts.append(
            """    /* 3 Distinct Curved Dust Mote Drift Paths (Light Mode) */
    @keyframes dustFloatA {
      0%, 100% { transform: translate(0px, 0px) scale(0.82); opacity: 0.24; }
      36% { transform: translate(16px, 16px) scale(1.14); opacity: 0.95; }
      72% { transform: translate(-9px, 31px) scale(0.94); opacity: 0.56; }
    }
    @keyframes dustFloatB {
      0%, 100% { transform: translate(0px, 0px) scale(0.86); opacity: 0.28; }
      32% { transform: translate(-13px, 14px) scale(1.10); opacity: 0.88; }
      68% { transform: translate(12px, 28px) scale(0.98); opacity: 0.62; }
    }
    @keyframes dustFloatC {
      0%, 100% { transform: translate(0px, 0px) scale(0.80); opacity: 0.22; }
      42% { transform: translate(11px, 22px) scale(1.16); opacity: 0.92; }
      78% { transform: translate(-6px, 12px) scale(0.90); opacity: 0.48; }
    }
    .dust-a { transform-box: fill-box; transform-origin: center; animation: dustFloatA 16.3s ease-in-out infinite; }
    .dust-b { transform-box: fill-box; transform-origin: center; animation: dustFloatB 18.1s ease-in-out infinite; }
    .dust-c { transform-box: fill-box; transform-origin: center; animation: dustFloatC 15.1s ease-in-out infinite; }"""
        )
        if is_home:
            style_parts.append(
                """    /* Rare Soft-Edged Passing Hobbit Silhouette Outside the Round Window (prime 97s, -61s delay, ~3.5s pass) */
    @keyframes windowSilhouettePass {
      0%, 93.8% { transform: translate(34px, 344px); opacity: 0; }
      94.4% { transform: translate(78px, 341px); opacity: 0.22; }
      95.8% { transform: translate(182px, 338px); opacity: 0.26; }
      97.0% { transform: translate(284px, 341px); opacity: 0.20; }
      97.6%, 100% { transform: translate(328px, 344px); opacity: 0; }
    }
    .win-silhouette { animation: windowSilhouettePass 97s linear infinite -61s; }"""
            )
            reduced_parts.append("      .win-silhouette { opacity: 0; }")
    else:
        style_parts.append(
            """    /* Desynced Desk Candle Halo, Core and 6-Stop Draft Flame (Dark Mode) */
    @keyframes candleHaloFlicker {
      0%, 100% { opacity: 0.76; transform: scale(0.96); }
      23% { opacity: 0.98; transform: scale(1.04); }
      51% { opacity: 0.82; transform: scale(0.98); }
      77% { opacity: 1.00; transform: scale(1.05); }
    }
    @keyframes candleCoreFlicker {
      0%, 100% { opacity: 0.84; transform: scale(0.97); }
      31% { opacity: 0.72; transform: scale(0.94); }
      58% { opacity: 1.00; transform: scale(1.06); }
      84% { opacity: 0.80; transform: scale(0.98); }
    }
    @keyframes candleFlameDraft {
      0%, 100% { transform: scaleX(0.95) scaleY(1.00) rotate(-1.5deg); }
      14% { transform: scaleX(1.04) scaleY(1.08) rotate(2.6deg); }
      33% { transform: scaleX(0.92) scaleY(0.97) rotate(-2.8deg); }
      52% { transform: scaleX(1.07) scaleY(1.10) rotate(1.2deg); }
      71% { transform: scaleX(0.96) scaleY(1.02) rotate(-3.4deg); }
      88% { transform: scaleX(1.02) scaleY(1.05) rotate(1.9deg); }
    }
    .candle-halo { transform-box: fill-box; transform-origin: center; animation: candleHaloFlicker 4.7s ease-in-out infinite -1.9s; }
    .candle-core { transform-box: fill-box; transform-origin: center; animation: candleCoreFlicker 3.7s ease-in-out infinite -1.1s; }
    .candle-flame { transform-box: fill-box; transform-origin: center bottom; animation: candleFlameDraft 2.37s ease-in-out infinite -0.9s; }
    /* Faint Cool Blue-Silver Moonlight Glint on Sting Beside the Hearth (Dark Mode, 43s coprime cycle) */
    @keyframes stingGlint {
      0%, 100% { opacity: 0.06; }
      46% { opacity: 0.14; }
      72% { opacity: 0.08; }
    }
    .sting-glint { animation: stingGlint 43s ease-in-out infinite -13.7s; }"""
        )
        reduced_parts.extend([
            "      .candle-halo, .candle-core { opacity: 0.90; }",
            "      .sting-glint { opacity: 0.06; }",
        ])
        if is_home:
            style_parts.append(
                """    /* Rare Distant Fireworks Outside the Round Window (coprime 89s and 113s cycles, Home-only) */
    @keyframes winFw {
      0%, 92% { transform: scale(0.1); opacity: 0; }
      94.5% { transform: scale(1.0); opacity: 0.95; }
      97.5% { transform: scale(1.45); opacity: 0.65; }
      100% { transform: scale(1.7); opacity: 0; }
    }
    .win-fw { transform-box: fill-box; transform-origin: center; animation: winFw 89s ease-out infinite; }"""
            )
            reduced_parts.append("      .win-fw { opacity: 0; }")

    if is_home:
        style_parts.append(
            """    /* Infrequent Fiery Red Script Rippling Across the One Ring on the Mantel (prime 83s, -52s delay -> ~17.7s first flash) */
    @keyframes ringScriptCycle {
      0%, 84% { opacity: 0; }
      88% { opacity: 0.95; }
      93% { opacity: 0.88; }
      97%, 100% { opacity: 0; }
    }
    @keyframes ringScriptRipple {
      from { stroke-dashoffset: 24; }
      to { stroke-dashoffset: 0; }
    }
    .ring-script-wrap { animation: ringScriptCycle 83s ease-in-out infinite -52s; }
    .ring-script-dash { stroke-dasharray: 4 3 3 2; animation: ringScriptRipple 4.5s linear infinite; }"""
        )
        reduced_parts.append("      .ring-script-wrap { opacity: 0.35; }")

    style_xml = "\n\n".join(style_parts) + "\n\n    @media (prefers-reduced-motion: reduce) {\n" + "\n".join(reduced_parts) + "\n    }"

    hearth_op = "1" if is_home else "0.78"
    if is_dark:
        candle_op = "1" if is_home else "0.78"
        book_op = "0.85" if is_home else "0.55"
        sting_op = "1" if is_home else "0.58"
        win_fw_xml = (
            f"""      <g clip-path="url(#roundWindowClip)">
        {build_window_firework(142, 224, 89.0, -21.0, "#ffd86b", "#6ee7b7")}
        {build_window_firework(232, 212, 113.0, -67.0, "#ffb86c", "#f472b6")}
      </g>"""
            if is_home
            else ""
        )
        window_fx = f"""
    <!-- 2. Night Round Window: Moonlight Shaft + Rare Distant Fireworks Outside (Home-only) -->
    <g id="window-night-fx" style="mix-blend-mode:screen">
{win_fw_xml}
      <!-- Cool silver moonlight streaming across Bilbo's open book and desk -->
      <polygon points="118,168 278,225 468,610 115,610" fill="url(#moonBeamGrad)" class="beam-breathe" filter="url(#blurSoft)"/>
    </g>

    <!-- 3. Bilbo's Flickering Desk Candle + Faint Warm Bounce on the Open Red Book (wick at 409, 397) -->
    <g id="desk-candle" opacity="{candle_op}" style="mix-blend-mode:screen">
      <g opacity="{book_op}">
        <ellipse cx="342" cy="468" rx="68" ry="26" fill="url(#bookCandleBounce)" class="candle-halo"/>
      </g>
      <circle cx="409" cy="396" r="68" fill="url(#candleHalo)" class="candle-halo"/>
      <circle cx="409" cy="396" r="22" fill="url(#candleCore)" class="candle-core"/>
      <ellipse cx="409" cy="393" rx="2.6" ry="5.6" fill="#fff4c4" class="candle-flame" filter="url(#blurTight)"/>
    </g>

    <!-- 3b. Faint Cool Blue-Silver Moonlight Glint on Sting Beside the Hearth (1142, 468 -> 1156, 508) -->
    <g id="sting-moonlight-glint" opacity="{sting_op}" style="mix-blend-mode:screen">
      <g class="sting-glint">
        <ellipse cx="1149" cy="490" rx="22" ry="34" fill="url(#stingMoonGlint)" transform="rotate(-17 1149 490)"/>
        <line x1="1144" y1="471" x2="1156" y2="508" stroke="#e6f6ff" stroke-width="1.35" stroke-linecap="round" filter="url(#blurTight)"/>
        <circle cx="1142" cy="469" r="3.4" fill="url(#stingMoonGlint)"/>
      </g>
    </g>"""
    else:
        win_silhouette_xml = (
            """
    <!-- 1b. Rare Passing Hobbit Silhouette Outside the Round Window (Light Home-only) -->
    <g id="window-passing-silhouette" clip-path="url(#roundWindowClip)" style="mix-blend-mode:multiply">
      <g class="win-silhouette">
        <g filter="url(#steamBlur)">
          <!-- Soft traveling hat brim, crown & shoulders -->
          <ellipse cx="0" cy="-26" rx="28" ry="6" fill="#2a241c"/>
          <path d="M -14 -27 Q -4 -50 12 -46 Q 15 -36 14 -27 Z" fill="#2a241c"/>
          <ellipse cx="0" cy="-14" rx="12" ry="11" fill="#2a241c"/>
          <path d="M -30 48 Q -28 2 -12 -4 L 12 -4 Q 28 2 30 48 Z" fill="#2a241c"/>
        </g>
      </g>
    </g>"""
            if is_home
            else ""
        )
        window_fx = f"""{win_silhouette_xml}
    <!-- 2. Golden Morning Sunbeam Split into 2 Muntin-Cast Shafts + Crisp Sparkle Dust Motes -->
    <g id="window-day-fx" style="mix-blend-mode:screen">
      <g filter="url(#blurSoft)">
        <polygon points="118,168 194,195 316,625 112,625" fill="url(#sunBeamGrad)" class="beam-breathe"/>
        <polygon points="208,200 278,225 480,625 334,625" fill="url(#sunBeamGrad)" class="beam-breathe" style="animation-duration:23.7s;animation-delay:-14.1s" opacity="0.88"/>
      </g>
      <g id="dust-motes">
        {build_dust_motes(is_home)}
      </g>
    </g>"""

    spark_op = "0.92" if is_home else "0.42"
    ember_sparks_xml = (
        """      <g opacity="0.92">
        <g transform="translate(984,560)">
          <g class="ember-spark-a">
            <circle cx="0" cy="0" r="3.2" fill="#ff942e" opacity="0.45" filter="url(#blurTight)"/>
            <circle cx="0" cy="0" r="1.15" fill="#fff4c4"/>
          </g>
        </g>
        <g transform="translate(1004,558)">
          <g class="ember-spark-b">
            <circle cx="0" cy="0" r="2.8" fill="#ff7a24" opacity="0.42" filter="url(#blurTight)"/>
            <circle cx="0" cy="0" r="1.0" fill="#ffebc2"/>
          </g>
        </g>
      </g>"""
        if is_home
        else f"""      <g opacity="{spark_op}">
        <g transform="translate(1004,558)">
          <g class="ember-spark-b">
            <circle cx="0" cy="0" r="2.6" fill="#ff7a24" opacity="0.40" filter="url(#blurTight)"/>
            <circle cx="0" cy="0" r="0.95" fill="#ffebc2"/>
          </g>
        </g>
      </g>"""
    )

    ring_fx = (
        """
    <!-- 6. Easter Egg (Home-only): The One Ring on the Mantel (926, 281) — Rare Fiery Red Script Ripple -->
    <g id="one-ring-easter-egg" class="ring-script-wrap" style="mix-blend-mode:screen">
      <ellipse cx="926" cy="281" rx="18" ry="10" fill="url(#ringFireGlow)"/>
      <ellipse cx="926" cy="281" rx="8.5" ry="3.2" fill="none" stroke="#ff3808" stroke-width="1.6" filter="url(#blurTight)"/>
      <path d="M 918.5 281.5 Q 926 284.5 933.5 281.5" fill="none" stroke="#ffcf5c" stroke-width="1.15" stroke-linecap="round" class="ring-script-dash"/>
    </g>"""
        if is_home
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1344 756" preserveAspectRatio="xMidYMid slice">
  <defs>
{defs_xml}
  </defs>

  <style>
{style_xml}
  </style>

  <rect width="1344" height="756" fill="{base_bg}"/>

  <g transform="translate(0, {y_shift})">
    <!-- 1. Photorealistic Bag End Study Matte Painting Base -->
    <image href="data:image/jpeg;base64,{b64_img}" x="0" y="0" width="1344" height="756" preserveAspectRatio="none"{img_filter}/>
    {window_fx}

    <!-- 4. Dying Hearth Embers with Desynced Red-Orange Ripples -->
    <g id="hearth-embers" opacity="{hearth_op}" style="mix-blend-mode:screen">
      <ellipse cx="992" cy="542" rx="110" ry="72" fill="url(#hearthWash)" class="hearth-wash"/>
      <ellipse cx="978" cy="566" rx="42" ry="18" fill="url(#emberGlow)" class="ember-a"/>
      <ellipse cx="1008" cy="562" rx="38" ry="16" fill="url(#emberGlow)" class="ember-b"/>
      <ellipse cx="992" cy="570" rx="28" ry="10" fill="#ff9436" opacity="0.58" class="ember-c" filter="url(#blurTight)"/>
{ember_sparks_xml}
    </g>

    <!-- 5. Subtly Steaming Cast-Iron Kettle on the Hearth Hook -->
    {build_kettle_steam(is_dark, is_home)}{ring_fx}
  </g>

  {extra_fade}
</svg>
"""


def main() -> int:
    for src in (SRC_DAY, SRC_NIGHT):
        if not src.is_file():
            print(f"ERROR: Missing source matte painting: {src}", file=sys.stderr)
            return 1

    for theme in (THEME_LIGHT, THEME_DARK):
        if not check_wcag(theme):
            print(f"ERROR: WCAG contrast check failed for {theme['id']}!", file=sys.stderr)
            return 1

    THEMES_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    for theme in (THEME_LIGHT, THEME_DARK):
        theme_path = THEMES_DIR / f"{theme['id']}.json"
        theme_json = json.dumps(theme, indent=2) + "\n"
        theme_path.write_text(theme_json, encoding="utf-8")
        assert len(theme_json.encode("utf-8")) <= 64 * 1024
        print(f"Wrote {theme_path.relative_to(ROOT)} ({len(theme_json.encode('utf-8')):,} bytes)")

    b64_day = base64.b64encode(SRC_DAY.read_bytes()).decode("ascii")
    b64_night = base64.b64encode(SRC_NIGHT.read_bytes()).decode("ascii")

    for b64_img, variant, surface, fname in [
        (b64_day, "light", "home", "hobbit-hole-light-home.svg"),
        (b64_day, "light", "chat", "hobbit-hole-light-chat.svg"),
        (b64_night, "dark", "home", "hobbit-hole-dark-home.svg"),
        (b64_night, "dark", "chat", "hobbit-hole-dark-chat.svg"),
    ]:
        svg = render_svg(b64_img, variant, surface)
        out_path = ASSETS_DIR / fname
        out_path.write_text(svg, encoding="utf-8")
        sz = out_path.stat().st_size
        assert sz <= SVG_BUDGET_BYTES, f"{fname} exceeds {SVG_BUDGET_BYTES} bytes: {sz}"
        assert "<!DOCTYPE" not in svg and "<script" not in svg.lower()
        assert "prefers-reduced-motion" in svg
        root = ET.fromstring(svg)
        assert root.tag == "{http://www.w3.org/2000/svg}svg"
        print(f"Wrote {out_path.relative_to(ROOT)} ({sz:,} bytes / {sz / 1024:.1f} KiB) - XML OK")

    print("All checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
