"""Write manifest.json: a machine-readable index of the GTez mark files.

  uv run --with pillow python make_manifest.py

Lets other sites and bots find the right logo file by role and size without
guessing file names. Re-run after adding, removing or regenerating files.
"""
import json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = "https://gtez.com/assets/brand/gtez-mark/"

ROLES = {
    "gtez-mark.svg": "primary",
    "gtez-mark-square.svg": "square",
    "gtez-gt.svg": "glyph-only",
    "gtez-seal-worn.svg": "seal",
    "ez-seal.svg": "seal-simple",
    "gtez-mark-dark.svg": "primary-dark",
    "gtez-gt-paper.svg": "glyph-only-dark",
    "gtez-seal-worn-dark.svg": "seal-dark",
    "ez-seal-dark.svg": "seal-simple-dark",
    "png/gtez-mark-transparent-4k.png": "primary",
    "png/gtez-mark-flat-4k.png": "primary-on-paper-flat",
    "png/gtez-mark-paper-4k.png": "primary-on-paper-photo",
    "png/gtez-mark-paper-4k.jpg": "primary-on-paper-photo",
    "png/gtez-mark-square-transparent-2048.png": "square",
    "png/gtez-mark-square-flat-2048.png": "square-on-paper-flat",
    "png/gtez-mark-square-512.png": "square-on-paper-flat",
    "png/gtez-mark-64.png": "icon",
    "png/gtez-mark-square-dark-2048.png": "square-dark",
    "png/ez-seal-1024.png": "seal",
}
TYPES = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg"}


def main():
    files = []
    for rel, role in ROLES.items():
        path = os.path.join(ROOT, rel)
        ext = os.path.splitext(rel)[1]
        entry = {"url": BASE + rel, "role": role, "type": TYPES[ext],
                 "bytes": os.path.getsize(path)}
        if ext == ".svg":
            entry["format"] = "vector"
        else:
            with Image.open(path) as im:
                entry["width"], entry["height"] = im.size
                entry["transparent"] = im.mode in ("RGBA", "LA")
            entry["format"] = "lossy" if ext == ".jpg" else "lossless"
        files.append(entry)

    manifest = {
        "name": "GTez mark",
        "description": "Brush-ink GT with a red EZ seal stamp: the mark for GTez (Jesse Houston).",
        "homepage": "https://gtez.com",
        "base_url": BASE,
        "preferred": {
            "vector": BASE + "gtez-mark.svg",
            "square_vector": BASE + "gtez-mark-square.svg",
            "raster": BASE + "png/gtez-mark-transparent-4k.png",
            "square_raster": BASE + "png/gtez-mark-square-transparent-2048.png",
            "icon": BASE + "png/gtez-mark-64.png",
        },
        "colors": {"ink": "#121010", "seal": "#961c12", "paper": "#f4f0e6"},
        "files": files,
    }
    with open(os.path.join(ROOT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print(f"manifest.json: {len(files)} files")


if __name__ == "__main__":
    main()
