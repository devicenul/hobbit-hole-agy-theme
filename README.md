# Bag End Study

A paired **Light & Dark** Antigravity UI theme set inside Bilbo's cozy, cluttered study at Bag End — curved oak beams, warm hearth embers, a steaming iron kettle, an open leather-bound chronicle by the round window, and a few quiet Middle-earth Easter eggs tucked into the shadows.

| Light Mode | Dark Mode |
| :---: | :---: |
| ![Bag End Study — Light](docs/preview-light.jpg) | ![Bag End Study — Dark](docs/preview-dark.jpg) |

*Static previews — inside Antigravity, dust motes float in the morning window light, the hearth kettle steams gently, distant fireworks pop outside after dark, and a certain plain gold ring on the mantel occasionally remembers its old script.*

## What's Inside

- **Light Mode (`hobbit-hole-light`)** — Grounded warm oak-parchment (`#efe9dc`), deep walnut ink (`#241b13`), Shire-hearth rust-bronze primary (`#8c481c`), inkwell-amber inline code (`#6e430e`), and forest-moss accents (`#28633d`).
  - Golden morning sunlight streaming through the round window with lazy floating dust motes.
  - Dying hearth embers pulsing with a gentle red-orange ripple beneath a subtly steaming cast-iron tea kettle.
- **Dark Mode (`hobbit-hole-dark`)** — Deep cozy hearth-oak (`#110d0b`), warm parchment-ivory text (`#ebe4d8`), glowing ember-gold primary (`#eb9438`), candlelight-gold inline code (`#f5d082`), and cool moonlit-window links (`#88bfe6`).
  - Cool silver moonlight pouring through the round window onto Bilbo's open book, paired with a softly flickering desk candle.
  - **Distant Fireworks:** Once in a long while, a tiny flash of colorful fireworks bursts far outside in the night sky through the round window panes.
- **Hidden Easter Eggs (Both Modes):**
  - Look closely among the knick-knacks on the fireplace mantel: a small plain gold ring sits quietly in the clutter — until, very infrequently, a faint fiery red script ripples across the band before fading away.
  - Bilbo's open Red Book, quill & inkwell, partially unrolled map, wooden churchwarden pipe, and Sting tucked quietly beside the hearth.

All color pairs pass WCAG 2.1 contrast checks automatically, all four SVGs stay under `400 KiB` (zero JS), and `@media (prefers-reduced-motion: reduce)` pauses every animation cleanly.

## How to Install

### Option 1: From a Release Zip (Easiest)

1. Download `hobbit-hole-theme.zip` from the [Releases](https://github.com/devicenul/hobbit-hole-agy-theme/releases) page (or get it bundled in [lotr-agy-theme](https://github.com/devicenul/lotr-agy-theme)).
2. Unzip it into your Antigravity plugins folder so you end up with `~/.gemini/config/plugins/hobbit-hole/`.

### Option 2: Straight from This Repo

```bash
git clone https://github.com/devicenul/hobbit-hole-agy-theme.git
mkdir -p ~/.gemini/config/plugins/hobbit-hole
cp -r hobbit-hole-agy-theme/{plugin.json,README.md,themes,assets} ~/.gemini/config/plugins/hobbit-hole/
```

## Applying & Reverting

- **Apply:** Open **Plugins** in Antigravity, enable **Bag End Study**, and click **Apply** (or pick **Bag End Study** under **Settings > Appearance > Preset**).
- **Revert:** Switch back to `Default` under **Settings > Appearance > Preset**, or remove `~/.gemini/config/plugins/hobbit-hole/`.

## Tweaking & Rebuilding

Built deterministically with stdlib Python 3 — no external packages needed:

```bash
python3 -B tools/generate.py
```

This regenerates both theme JSONs and all four animated SVGs while enforcing WCAG contrast, XML well-formedness, and the `<= 400 KiB` SVG budget (identical to [CI](.github/workflows/build.yml)).
