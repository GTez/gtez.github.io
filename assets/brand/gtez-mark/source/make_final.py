"""Build the final GTez mark: 4K brush GT + a hand-drawn EZ seal.

Run from anywhere:
  uv run --with pillow --with numpy --with scipy python make_final.py

Input:   source/gt-brush-4k.png  (4K clean brush GT, 3584x4800; .jpg is a lighter copy)
Outputs: png/  (paper, transparent, flat, square avatars, icon, seal)
         ez-seal.svg  (clean seal geometry)
"""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "png")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

SEAL_RED = (150, 28, 18)
FLAT_PAPER = (244, 240, 230)
INK = (20, 18, 18)
DARK_BG = (31, 30, 29)      # #1f1e1d
DARK_RED = (232, 83, 74)    # cinnabar #e8534a
PAPER_INK = (244, 240, 230) # #f4f0e6

# ---- seal geometry, in a 0..100 unit square --------------------------------
# White (carved) shapes. Letters touch the frame, as on a real seal.
# A solid red border (~11 units) frames both letters, as in option 4.
E = [
    [(18, 17), (26, 17), (26, 83), (18, 83)],              # spine
    [(18, 17), (46, 17), (45, 25), (18, 25)],              # top arm
    [(18, 46), (41, 45.5), (40, 53), (18, 53.5)],          # middle arm
    [(18, 75), (46, 75), (47, 83), (18, 83)],              # bottom arm
]
Z = [
    [(53, 17), (83, 17), (83, 25), (54, 25)],              # top bar
    [(74, 17), (83, 17), (63, 83), (54, 83)],              # diagonal
    [(54, 75), (83, 75), (84, 83), (54, 83)],              # bottom bar
    [(60, 48.5), (77, 45.5), (78, 51.5), (61, 54.5)],      # cross stroke
]
BODY = (6, 6, 94, 94)


def seal_svg():
    def poly(p):
        return '<polygon points="%s"/>' % " ".join(f"{x:g},{y:g}" for x, y in p)
    shapes = "\n    ".join(poly(p) for p in E + Z)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-label="EZ seal">
  <rect x="{BODY[0]}" y="{BODY[1]}" width="{BODY[2]-BODY[0]}" height="{BODY[3]-BODY[1]}" rx="2" fill="#{SEAL_RED[0]:02x}{SEAL_RED[1]:02x}{SEAL_RED[2]:02x}"/>
  <g fill="#fff">
    {shapes}
  </g>
</svg>
'''


def seal_mask(px):
    """Alpha mask (0..1) of red ink for a seal px wide, with stamp wear."""
    s = px / 100.0
    big = Image.new("L", (px, px), 0)
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([BODY[0]*s, BODY[1]*s, BODY[2]*s, BODY[3]*s], radius=2*s, fill=255)
    for p in E + Z:
        d.polygon([(x*s, y*s) for x, y in p], fill=0)
    m = np.asarray(big).astype(float) / 255

    # soften the carved edges a touch, then roughen every edge with noise
    m = ndimage.gaussian_filter(m, s * 0.35)
    n = ndimage.gaussian_filter(rng.standard_normal((px, px)), s * 0.6)
    n /= np.abs(n).max()
    m = np.clip((m - 0.5 + 0.22 * n) * 6 + 0.5, 0, 1)

    # worn outer border: knock chunks out near the frame edge
    yy, xx = np.mgrid[0:px, 0:px] / s
    edge = np.minimum.reduce([xx - BODY[0], BODY[2] - xx, yy - BODY[1], BODY[3] - yy])
    wear = ndimage.gaussian_filter(rng.standard_normal((px, px)), s * 1.2)
    wear /= np.abs(wear).max()
    m *= np.where((edge < 2.2) & (wear > 0.35), 0, 1)

    # paper showing through: fine speckles and uneven ink density
    speck = rng.random((px, px)) < 0.0025
    speck = ndimage.binary_dilation(speck, iterations=max(1, int(s * 0.25)))
    m *= np.where(speck, 0.15, 1)
    density = 0.86 + 0.14 * ndimage.gaussian_filter(rng.random((px, px)), s * 2) / 0.5
    return np.clip(m * np.clip(density, 0, 1), 0, 1)


def ink_alpha(rgb):
    """Opaque-ish alpha for black ink on paper, keeping dry-brush texture."""
    L = np.asarray(rgb.convert("L")).astype(float)
    # local paper brightness: close over the ink at 1/8 scale, so shading and
    # vignetting in the photo don't read as faint ink
    small = np.asarray(rgb.convert("L").resize((L.shape[1] // 8, L.shape[0] // 8))).astype(float)
    bg = ndimage.grey_closing(small, size=(61, 61))
    bg = ndimage.gaussian_filter(bg, 8)
    bg = np.asarray(Image.fromarray(bg.astype(np.uint8)).resize((L.shape[1], L.shape[0]), Image.BILINEAR)).astype(float)
    a = np.clip((bg - L - 12) / (bg - 60), 0, 1) ** 0.8
    a[a < 0.15] = 0
    # drop paper-fibre specks: keep only ink near the large connected strokes
    q = 4
    solid = ndimage.zoom(a, 1 / q, order=1) > 0.5
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    main = np.isin(lab, 1 + np.flatnonzero(sizes > 2000))
    near = ndimage.binary_dilation(main, iterations=12)
    near = np.asarray(Image.fromarray(near.astype(np.uint8) * 255).resize((L.shape[1], L.shape[0]))) > 127
    return a * near


def main():
    gt = Image.open(os.path.join(HERE, "gt-brush-4k.png")).convert("RGB")
    W, H = gt.size                                   # 3584 x 4800
    # Seal placement as fractions of the 3:4 GT canvas (moved closer and smaller, 2026-11-28)
    x0, y0, size = int(0.54 * W), int(0.62 * H), int(0.15 * W)

    mask = seal_mask(size)
    with open(os.path.join(ROOT, "ez-seal.svg"), "w") as f:
        f.write(seal_svg())

    # 1) on the original paper: multiply the seal in like real ink
    paper = np.asarray(gt).astype(float)
    region = paper[y0:y0+size, x0:x0+size]
    red = np.array(SEAL_RED, float) / 255
    region[:] = region * (1 - mask[..., None]) + region * red * mask[..., None]
    paper_img = Image.fromarray(paper.astype(np.uint8))
    paper_img.save(os.path.join(OUT, "gtez-mark-paper-4k.png"))
    paper_img.save(os.path.join(OUT, "gtez-mark-paper-4k.jpg"), quality=92)

    # 2) transparent: solid ink colour + seal layer
    a = ink_alpha(gt)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = INK
    rgba[..., 3] = (a * 255).astype(np.uint8)
    seal_rgba = np.zeros((size, size, 4), np.uint8)
    seal_rgba[..., :3] = SEAL_RED
    seal_rgba[..., 3] = (mask * 255).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA")
    out.alpha_composite(Image.fromarray(seal_rgba, "RGBA"), (x0, y0))
    out.save(os.path.join(OUT, "gtez-mark-transparent-4k.png"))

    # 3) flat paper (clean background, no shading)
    flat = Image.new("RGBA", (W, H), FLAT_PAPER + (255,))
    flat.alpha_composite(out)
    flat.convert("RGB").save(os.path.join(OUT, "gtez-mark-flat-4k.png"))

    # 4) square avatar, cropped to the mark's bounding box with padding
    alpha = np.asarray(out)[..., 3]
    ys, xs = np.where(alpha > 128)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    half = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2 * 1.18
    box = (int(cx - half), int(cy - half), int(cx + half), int(cy + half))
    for name, img in (("flat", flat), ("transparent", out)):
        sq = Image.new("RGBA", (box[2]-box[0], box[3]-box[1]),
                       FLAT_PAPER + (255,) if name == "flat" else (0, 0, 0, 0))
        sq.alpha_composite(img.crop(box))
        sq.resize((2048, 2048), Image.LANCZOS).save(os.path.join(OUT, f"gtez-mark-square-{name}-2048.png"))
        if name == "flat":
            sq.resize((512, 512), Image.LANCZOS).convert("RGB").save(os.path.join(OUT, "gtez-mark-square-512.png"))
            sq.resize((64, 64), Image.LANCZOS).convert("RGB").save(os.path.join(OUT, "gtez-mark-64.png"))

        if name == "transparent":
            # dark-mode square: paper-coloured GT, cinnabar seal, on the site's charcoal
            dark = Image.new("RGBA", sq.size, DARK_BG + (255,))
            g = np.asarray(sq).copy()
            seal_px = np.all(np.abs(g[..., :3].astype(int) - SEAL_RED) < 40, axis=-1)
            g[..., :3] = np.where(seal_px[..., None], DARK_RED, PAPER_INK)
            dark.alpha_composite(Image.fromarray(g, "RGBA"))
            dark.resize((2048, 2048), Image.LANCZOS).convert("RGB").save(os.path.join(OUT, "gtez-mark-square-dark-2048.png"))

    # 5) seal alone, high-res
    Image.fromarray(seal_rgba, "RGBA").resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, "ez-seal-1024.png"))
    print("seal at", (x0, y0, size), "square box", box)


if __name__ == "__main__":
    main()
