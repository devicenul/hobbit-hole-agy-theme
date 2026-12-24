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
            "opacity": 0.54,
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
            "opacity": 0.76,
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
        ("syntax.comment / background", syntax["comment"], seeds["background"], 3.0),
        ("syntax.comment / card", syntax["comment"], seeds["card"], 3.0),
    ]
    print(f"WCAG 2.1 Contrast Check ({theme['id']}):")
    ok = True
    for name, fg, bg, req in checks:
        ratio = contrast_ratio(fg, bg)
        status = "PASS" if ratio >= req else "LOW"
        if status == "LOW":
            ok = False
        print(f"  {status:4s}  {ratio:5.2f}:1 (req >= {req:.1f}:1)  {name} ({fg} on {bg})")
    return ok


def build_dust_motes() -> str:
    """Visible, lazy golden dust motes sparkling through the morning sunbeam from the round window (Light mode)."""
    motes = [
        (158, 268, 1.7, 14.5, -2.0), (196, 305, 1.4, 17.8, -6.2),
        (235, 342, 2.0, 15.9, -10.4), (272, 378, 1.5, 19.2, -3.8),
        (312, 415, 1.9, 16.4, -8.5), (348, 452, 1.4, 18.1, -12.1),
        (386, 488, 1.8, 15.2, -5.0), (422, 520, 1.5, 20.0, -1.6),
        (182, 368, 1.6, 16.8, -9.3), (224, 412, 1.9, 14.2, -4.4),
        (268, 456, 1.5, 18.7, -7.1), (318, 496, 2.0, 15.4, -11.6),
        (365, 535, 1.6, 17.3, -2.9), (248, 286, 1.4, 19.5, -8.0),
        (294, 338, 1.8, 16.1, -13.2), (342, 386, 1.5, 14.8, -5.7),
        (392, 434, 1.7, 18.4, -10.1), (146, 332, 1.5, 17.0, -3.5),
    ]
    out = []
    for x, y, r, dur, delay in motes:
        out.append(
            f'<g class="dust-float" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
            f'<circle cx="{x}" cy="{y}" r="{r * 2.4:.1f}" fill="#ffdf85" opacity="0.32" filter="url(#blurTight)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="#fff8d6" opacity="0.92"/>'
            f"</g>"
        )
    return "\n      ".join(out)


def build_kettle_steam(is_dark: bool) -> str:
    """Subtle, slow wisps of steam curling up from the cast-iron kettle spout at (946, 480)."""
    col = "#c8d0dc" if is_dark else "#f5f2ec"
    op = "0.28" if is_dark else "0.38"
    puffs = []
    for i, (dur, delay, r) in enumerate([(13.5, -1.2, 4.2), (15.8, -6.4, 5.0), (18.2, -11.9, 4.6)]):
        puffs.append(
            f'<circle cx="0" cy="0" r="{r:.1f}" fill="{col}" class="steam-wisp" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )
    return f'<g transform="translate(946,480)" opacity="{op}" filter="url(#steamBlur)">' + "".join(puffs) + "</g>"


def build_window_firework(cx: int, cy: int, delay_s: float, c1: str, c2: str) -> str:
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
          <g class="win-fw" style="animation-delay:{delay_s:.1f}s">
            <circle cx="0" cy="0" r="18" fill="url(#fwGlow)" filter="url(#blurGlow)"/>
            {sparks}
            <circle cx="0" cy="0" r="2.2" fill="#fffbe6"/>
          </g>
        </g>"""


def render_svg(b64_img: str, variant: str, surface: str, synthetic_night: bool = False) -> str:
    is_dark = variant == "dark"
    y_shift = -38 if surface == "home" else 0

    base_bg = "#110d0b" if is_dark else "#efe9dc"
    if is_dark:
        img_filter = ' filter="url(#nightGrade)"' if synthetic_night else ""
    else:
        img_filter = ' filter="url(#dayRichness)"'

    extra_fade = (
        '<rect x="0" y="555" width="1344" height="201" fill="url(#homeBottomFade)"/>'
        if surface == "home"
        else '<rect x="0" y="0" width="1344" height="756" fill="url(#chatVignette)"/>'
    )

    if is_dark:
        window_fx = f"""
    <!-- 2. Night Round Window: Moonlight Shaft + Rare Distant Fireworks Outside -->
    <g id="window-night-fx" style="mix-blend-mode:screen">
      <g clip-path="url(#roundWindowClip)">
        {build_window_firework(142, 224, -18.0, "#ffd86b", "#6ee7b7")}
        {build_window_firework(232, 212, -59.0, "#ffb86c", "#f472b6")}
      </g>
      <!-- Cool silver moonlight streaming across Bilbo's open book and desk -->
      <polygon points="118,168 278,225 468,610 115,610" fill="url(#moonBeamGrad)" class="beam-breathe" filter="url(#blurSoft)"/>
    </g>

    <!-- 3. Bilbo's Flickering Desk Candle illuminating the Red Book (wick at 409, 397) -->
    <g id="desk-candle" style="mix-blend-mode:screen">
      <circle cx="409" cy="396" r="68" fill="url(#candleHalo)" class="candle-flicker" filter="url(#blurSoft)"/>
      <circle cx="409" cy="396" r="22" fill="url(#candleCore)" class="candle-flicker" filter="url(#blurGlow)"/>
      <ellipse cx="409" cy="393" rx="2.6" ry="5.6" fill="#fff4c4" class="candle-flame" filter="url(#blurTight)"/>
    </g>"""
    else:
        window_fx = f"""
    <!-- 2. Golden Morning Sunbeam Streaming Through the Round Window + Lazy Dust Motes -->
    <g id="window-day-fx" style="mix-blend-mode:screen">
      <polygon points="118,168 278,225 480,625 112,625" fill="url(#sunBeamGrad)" class="beam-breathe" filter="url(#blurSoft)"/>
      <g filter="url(#blurTight)">
        {build_dust_motes()}
      </g>
    </g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1344 756" preserveAspectRatio="xMidYMid slice">
  <defs>
    <filter id="blurSoft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="16"/>
    </filter>
    <filter id="blurGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="5.5"/>
    </filter>
    <filter id="blurTight" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.4"/>
    </filter>
    <filter id="steamBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3.8"/>
    </filter>
    <filter id="dayRichness" color-interpolation-filters="sRGB">
      <feColorMatrix type="saturate" values="1.18" result="sat"/>
      <feComponentTransfer in="sat">
        <feFuncR type="linear" slope="0.84" intercept="-0.02"/>
        <feFuncG type="linear" slope="0.84" intercept="-0.02"/>
        <feFuncB type="linear" slope="0.83" intercept="-0.02"/>
      </feComponentTransfer>
    </filter>
    <filter id="nightGrade" color-interpolation-filters="sRGB">
      <feColorMatrix type="matrix"
        values="0.34 0.08 0.04 0 -0.02
                0.08 0.30 0.08 0 -0.02
                0.04 0.12 0.38 0  0.00
                0    0    0    1  0"/>
    </filter>

    <clipPath id="roundWindowClip">
      <circle cx="182" cy="290" r="126"/>
    </clipPath>

    <!-- Sunlight & Moonlight Window Beams -->
    <linearGradient id="sunBeamGrad" x1="20%" y1="0%" x2="70%" y2="100%">
      <stop offset="0%" stop-color="#ffefc2" stop-opacity="0.22"/>
      <stop offset="48%" stop-color="#ffd98a" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#ffc866" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="moonBeamGrad" x1="20%" y1="0%" x2="70%" y2="100%">
      <stop offset="0%" stop-color="#cce4ff" stop-opacity="0.24"/>
      <stop offset="50%" stop-color="#8cb4e0" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#587ca8" stop-opacity="0"/>
    </linearGradient>

    <!-- Hearth Embers, Desk Candle & One Ring Red Script -->
    <radialGradient id="emberGlow" cx="50%" cy="55%" r="50%">
      <stop offset="0%" stop-color="#ff8c2e" stop-opacity="0.88"/>
      <stop offset="42%" stop-color="#e63208" stop-opacity="0.52"/>
      <stop offset="80%" stop-color="#8a1002" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#3a0400" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hearthWash" cx="50%" cy="68%" r="52%">
      <stop offset="0%" stop-color="#ff6a1a" stop-opacity="{"0.34" if is_dark else "0.18"}"/>
      <stop offset="60%" stop-color="#b82406" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#4a0800" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="candleHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffd67a" stop-opacity="0.56"/>
      <stop offset="48%" stop-color="#e88a24" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#9e3c08" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="candleCore" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff8d6" stop-opacity="0.92"/>
      <stop offset="55%" stop-color="#ffba4d" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="#e67214" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ringFireGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ff942e" stop-opacity="0.95"/>
      <stop offset="42%" stop-color="#ff2e06" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#8a0800" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="fwGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff2bd" stop-opacity="0.88"/>
      <stop offset="45%" stop-color="#ffaa3b" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#ff6a1a" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="homeBottomFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="0"/>
      <stop offset="48%" stop-color="{base_bg}" stop-opacity="0.72"/>
      <stop offset="84%" stop-color="{base_bg}" stop-opacity="0.98"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="1"/>
    </linearGradient>
    <radialGradient id="chatVignette" cx="50%" cy="48%" r="74%">
      <stop offset="0%" stop-color="{base_bg}" stop-opacity="{0.14 if is_dark else 0.04}"/>
      <stop offset="72%" stop-color="{base_bg}" stop-opacity="{0.24 if is_dark else 0.10}"/>
      <stop offset="100%" stop-color="{base_bg}" stop-opacity="{0.54 if is_dark else 0.22}"/>
    </radialGradient>
  </defs>

  <style>
    @keyframes beamBreathe {{
      0%, 100% {{ opacity: 0.68; }}
      50% {{ opacity: 0.96; }}
    }}
    @keyframes dustFloat {{
      0%, 100% {{ transform: translate(0px, 0px) scale(0.8); opacity: 0.25; }}
      38% {{ transform: translate(16px, 18px) scale(1.15); opacity: 0.96; }}
      75% {{ transform: translate(-10px, 32px) scale(0.95); opacity: 0.60; }}
    }}
    /* Subtle Red-Orange Ripple Across Dying Hearth Embers */
    @keyframes emberRippleA {{
      0%, 100% {{ opacity: 0.48; transform: scale(0.94); }}
      35% {{ opacity: 0.94; transform: scale(1.06); }}
      68% {{ opacity: 0.60; transform: scale(0.98); }}
    }}
    @keyframes emberRippleB {{
      0%, 100% {{ opacity: 0.78; transform: scale(1.02); }}
      42% {{ opacity: 0.42; transform: scale(0.92); }}
      78% {{ opacity: 0.96; transform: scale(1.08); }}
    }}
    /* Subtle Steam Curling Up from the Hanging Cast-Iron Kettle */
    @keyframes steamWisp {{
      0%, 35% {{ transform: translate(0px, 0px) scale(0.5); opacity: 0; }}
      48% {{ opacity: 0.78; }}
      82% {{ opacity: 0.30; }}
      100% {{ transform: translate(10px, -68px) scale(2.1); opacity: 0; }}
    }}
    /* Desk Candle Flicker (Dark Mode) */
    @keyframes candleFlicker {{
      0%, 100% {{ opacity: 0.78; transform: scale(0.96); }}
      28% {{ opacity: 0.98; transform: scale(1.04); }}
      56% {{ opacity: 0.84; transform: scale(0.98); }}
      82% {{ opacity: 1.00; transform: scale(1.05); }}
    }}
    @keyframes candleFlame {{
      0%, 100% {{ transform: scaleX(0.94) scaleY(1.00) rotate(-2deg); }}
      50% {{ transform: scaleX(1.06) scaleY(1.08) rotate(2deg); }}
    }}
    /* Rare Distant Fireworks Outside the Round Window (92s cycle) */
    @keyframes winFw {{
      0%, 92% {{ transform: scale(0.1); opacity: 0; }}
      94.5% {{ transform: scale(1.0); opacity: 0.95; }}
      97.5% {{ transform: scale(1.45); opacity: 0.65; }}
      100% {{ transform: scale(1.7); opacity: 0; }}
    }}
    /* Very Infrequent Fiery Red Script Rippling Across the One Ring on the Mantel (78s cycle!) */
    @keyframes ringScriptCycle {{
      0%, 84% {{ opacity: 0; }}
      88% {{ opacity: 0.95; }}
      93% {{ opacity: 0.88; }}
      97%, 100% {{ opacity: 0; }}
    }}
    @keyframes ringScriptRipple {{
      from {{ stroke-dashoffset: 24; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    .beam-breathe {{ animation: beamBreathe 18s ease-in-out infinite; }}
    .dust-float {{ transform-box: fill-box; transform-origin: center; animation: dustFloat 16s ease-in-out infinite; }}
    .ember-a {{ transform-box: fill-box; transform-origin: center; animation: emberRippleA 5.7s ease-in-out infinite; }}
    .ember-b {{ transform-box: fill-box; transform-origin: center; animation: emberRippleB 7.3s ease-in-out infinite -2.1s; }}
    .steam-wisp {{ animation: steamWisp 15s ease-out infinite; }}
    .candle-flicker {{ transform-box: fill-box; transform-origin: center; animation: candleFlicker 4.4s ease-in-out infinite; }}
    .candle-flame {{ transform-box: fill-box; transform-origin: center bottom; animation: candleFlame 1.8s ease-in-out infinite; }}
    .win-fw {{ transform-box: fill-box; transform-origin: center; animation: winFw 92s ease-out infinite; }}
    .ring-script-wrap {{ animation: ringScriptCycle 78s ease-in-out infinite; }}
    .ring-script-dash {{ stroke-dasharray: 4 3 3 2; animation: ringScriptRipple 4.5s linear infinite; }}

    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .ember-a, .ember-b {{ opacity: 0.78; }}
      .candle-flicker {{ opacity: 0.92; }}
      .ring-script-wrap {{ opacity: 0.35; }}
    }}
  </style>

  <rect width="1344" height="756" fill="{base_bg}"/>

  <g transform="translate(0, {y_shift})">
    <!-- 1. Photorealistic Bag End Study Matte Painting Base -->
    <image href="data:image/jpeg;base64,{b64_img}" x="0" y="0" width="1344" height="756" preserveAspectRatio="none"{img_filter}/>
    {window_fx}

    <!-- 4. Dying Hearth Embers with Subtle Red-Orange Ripple -->
    <g id="hearth-embers" style="mix-blend-mode:screen">
      <ellipse cx="992" cy="542" rx="110" ry="72" fill="url(#hearthWash)" class="ember-a" filter="url(#blurSoft)"/>
      <ellipse cx="978" cy="566" rx="42" ry="18" fill="url(#emberGlow)" class="ember-a" filter="url(#blurGlow)"/>
      <ellipse cx="1008" cy="562" rx="38" ry="16" fill="url(#emberGlow)" class="ember-b" filter="url(#blurGlow)"/>
      <ellipse cx="992" cy="570" rx="28" ry="10" fill="#ff9436" opacity="0.58" class="ember-a" style="animation-delay:-1.4s" filter="url(#blurTight)"/>
    </g>

    <!-- 5. Subtly Steaming Cast-Iron Kettle on the Hearth Hook -->
    {build_kettle_steam(is_dark)}

    <!-- 6. Easter Egg: The One Ring on the Mantel (926, 281) — Rare Fiery Red Script Ripple -->
    <g id="one-ring-easter-egg" class="ring-script-wrap" style="mix-blend-mode:screen">
      <ellipse cx="926" cy="281" rx="18" ry="10" fill="url(#ringFireGlow)" filter="url(#blurGlow)"/>
      <ellipse cx="926" cy="281" rx="8.5" ry="3.2" fill="none" stroke="#ff3808" stroke-width="1.6" filter="url(#blurTight)"/>
      <path d="M 918.5 281.5 Q 926 284.5 933.5 281.5" fill="none" stroke="#ffcf5c" stroke-width="1.15" stroke-linecap="round" class="ring-script-dash"/>
    </g>
  </g>

  {extra_fade}
</svg>
"""


def main() -> int:
    if not SRC_DAY.is_file():
        print(f"ERROR: Missing source matte painting: {SRC_DAY}", file=sys.stderr)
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
    has_night = SRC_NIGHT.is_file()
    b64_night = base64.b64encode(SRC_NIGHT.read_bytes()).decode("ascii") if has_night else b64_day

    for b64_img, variant, surface, fname in [
        (b64_day, "light", "home", "hobbit-hole-light-home.svg"),
        (b64_day, "light", "chat", "hobbit-hole-light-chat.svg"),
        (b64_night, "dark", "home", "hobbit-hole-dark-home.svg"),
        (b64_night, "dark", "chat", "hobbit-hole-dark-chat.svg"),
    ]:
        svg = render_svg(b64_img, variant, surface, synthetic_night=(variant == "dark" and not has_night))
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
