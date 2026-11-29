# GTez mark

A brush-ink **GT** with a red **EZ** seal stamp — together, GTez.

![GTez mark](png/gtez-mark-square-512.png)

Two strokes make the glyph: the G sweeps round and runs straight out into the
T's crossbar, and the T's stem slashes down-left into a long dry-brush tail.
The "ez" lives in the seal, the way a calligrapher's name stamp sits beside the
character.

## Fetching it

Everything here is served from **`https://gtez.com/assets/brand/gtez-mark/`**,
so other sites and bots can link or download the files directly:

- `https://gtez.com/assets/brand/gtez-mark/gtez-mark.svg` (primary, vector)
- `https://gtez.com/assets/brand/gtez-mark/gtez-mark-square.svg` (square)
- `https://gtez.com/assets/brand/gtez-mark/png/gtez-mark-square-transparent-2048.png` (square raster)

[`manifest.json`](manifest.json) lists every file with its URL, role, type,
size, dimensions, transparency and lossless/lossy format, plus the preferred
file for each use and the colours. Regenerate it with
`uv run --with pillow python source/make_manifest.py`.

## Files

**Vector** (preferred wherever SVG works)

| File | Use |
|---|---|
| `gtez-mark.svg` | Full mark on its original 3:4 canvas |
| `gtez-mark-square.svg` | Same paths, square crop, for avatars and icons |
| `gtez-gt.svg` | The brush GT alone |
| `gtez-seal-worn.svg` | The seal alone, with stamp wear |
| `ez-seal.svg` | The seal as clean geometry, best at very small sizes |
| `gtez-mark-dark.svg` | Full mark for dark backgrounds: paper-coloured GT, cinnabar seal |
| `gtez-gt-paper.svg` | The brush GT alone, paper-coloured, for dark backgrounds |
| `gtez-seal-worn-dark.svg` / `ez-seal-dark.svg` | The seals in cinnabar, for dark backgrounds |

The SVGs are traced, so ink is solid (no soft edges). Each colour is set once on
a `<g fill>`: change it there to recolour (for example white ink on dark).

**Raster** (`png/`) — every raster has a lossless PNG; JPEGs are only lighter copies.

| File | Use |
|---|---|
| `gtez-mark-paper-4k.png` | On the original rice-paper photo, 3584×4800 (`.jpg` copy alongside) |
| `gtez-mark-flat-4k.png` | On flat off-white, 3584×4800 |
| `gtez-mark-transparent-4k.png` | Transparent background, 3584×4800 |
| `gtez-mark-square-flat-2048.png` / `-transparent-2048.png` | Square avatar |
| `gtez-mark-square-512.png` | Small square |
| `gtez-mark-square-dark-2048.png` | Square avatar for dark mode, on charcoal `#1f1e1d` |
| `gtez-mark-64.png` | Icon size |
| `ez-seal-1024.png` | Seal alone, transparent |

## Colours

| | Hex |
|---|---|
| Ink | `#121010` |
| Seal red | `#961c12` |
| Paper | `#f4f0e6` |
| Seal red, dark mode (cinnabar) | `#e8534a` |
| Dark background | `#1f1e1d` |

The seal sits on the GT's 3:4 canvas at 54% from the left, 62% from the top, 15% of the width.

## Rebuilding

`source/gt-brush-4k.png` is the clean brush GT (lossless master; the `.jpg` is a
lighter copy). Everything else is generated from it:

```bash
cd source
uv run --with pillow --with numpy --with scipy python make_final.py
uv run --python 3.12 --with vtracer --with pillow --with numpy --with resvg-py python trace_svg.py
```

`make_final.py` draws the seal (its letter shapes are coordinates near the top
of the file), stamps it onto the GT, and writes `png/` and `ez-seal.svg`.
`trace_svg.py` traces the transparent PNG into the SVGs. It is pinned to
Python 3.12 because vtracer 0.6 crashes on 3.14.

## How it was made

The brush work was generated and refined with Gemini image models over eleven
rounds, steered by hand-drawn layout guides and one rough sketch; the seal was
drawn in code. Contact sheets for each round are in `process/` (PNG, with JPEG
copies), along with the original sketch. The path went
from a literal stacked G-T-e-z, through several fused kanji-like versions (an E
hidden in the T, the z sharing the T's stem), to the realisation that the bare
GT was the strongest mark and the "ez" belonged in the stamp.
