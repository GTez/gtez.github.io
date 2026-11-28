"""Trace the final GTez mark to SVG.

  uv run --python 3.12 --with vtracer --with pillow --with numpy --with resvg-py python trace_svg.py

(vtracer 0.6.x segfaults on Python 3.14, hence the pin.)

Input:  png/gtez-mark-transparent-4k.png (from make_final.py)
Output: gtez-mark.svg            full mark, 3584x4800 canvas
        gtez-mark-square.svg     same, cropped square for avatars
        gtez-gt.svg              brush GT alone
        gtez-seal-worn.svg       traced worn seal alone
        resvg check renders go to a temp folder (path printed), not the repo
"""
import os, re, tempfile
import numpy as np
from PIL import Image
import vtracer

HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = os.path.dirname(HERE)
CHECK = tempfile.mkdtemp(prefix="gtez-svg-check-")

INK = "#121010"
RED = "#961c12"


def trace(mask, speckle):
    """Trace a boolean mask (True = ink) and return the SVG path elements."""
    with tempfile.TemporaryDirectory() as td:
        src, dst = os.path.join(td, "m.png"), os.path.join(td, "m.svg")
        Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)).convert("RGB").save(src)
        vtracer.convert_image_to_svg_py(
            src, dst, colormode="binary", mode="spline",
            filter_speckle=speckle, corner_threshold=60, length_threshold=4.0,
            splice_threshold=45, path_precision=1,
        )
        svg = open(dst).read()
    paths = re.findall(r"<path[^>]*/>", svg)
    # vtracer sets its own fill; drop it so the group colour applies
    return [re.sub(r'\sfill="[^"]*"', "", p) for p in paths]


def svg_doc(w, h, body, view=None, label="GTez mark"):
    vb = view or f"0 0 {w} {h}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" '
            f'role="img" aria-label="{label}">\n{body}\n</svg>\n')


def group(paths, fill):
    return f'<g fill="{fill}">\n' + "\n".join(paths) + "\n</g>"


def render(svg_text, name, width):
    import resvg_py
    png = resvg_py.svg_to_bytes(svg_string=svg_text, width=width)
    with open(os.path.join(CHECK, name), "wb") as f:
        f.write(bytes(png))


def main():
    im = np.asarray(Image.open(os.path.join(FINAL, "png", "gtez-mark-transparent-4k.png")))
    H, W = im.shape[:2]
    a = im[..., 3] >= 128
    seal = a & (im[..., 0] > 90)
    ink = a & ~seal

    gt_paths = trace(ink, speckle=10)
    seal_paths = trace(seal, speckle=4)
    print(f"GT paths: {len(gt_paths)}, seal paths: {len(seal_paths)}")

    full = group(gt_paths, INK) + "\n" + group(seal_paths, RED)
    docs = {
        "gtez-mark.svg": svg_doc(W, H, full),
        "gtez-gt.svg": svg_doc(W, H, group(gt_paths, INK), label="GT"),
    }

    # tight boxes for the square and seal-only views
    ys, xs = np.where(a)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    half = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2 * 1.12
    docs["gtez-mark-square.svg"] = svg_doc(
        W, H, full, view=f"{cx-half:.0f} {cy-half:.0f} {2*half:.0f} {2*half:.0f}")
    sy, sx = np.where(seal)
    docs["gtez-seal-worn.svg"] = svg_doc(
        W, H, group(seal_paths, RED),
        view=f"{sx.min()-8} {sy.min()-8} {sx.max()-sx.min()+16} {sy.max()-sy.min()+16}",
        label="EZ seal")

    for name, text in docs.items():
        with open(os.path.join(FINAL, name), "w") as f:
            f.write(text)
        print(name, f"{len(text)/1024:.0f} KB")

    render(docs["gtez-mark.svg"], "mark-1200.png", 1200)
    render(docs["gtez-mark-square.svg"], "square-512.png", 512)
    render(docs["gtez-mark-square.svg"], "square-64.png", 64)
    render(docs["gtez-seal-worn.svg"], "seal-400.png", 400)
    print("check renders in", CHECK)


if __name__ == "__main__":
    main()
