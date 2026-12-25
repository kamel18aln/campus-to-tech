"""Cut the walk-cycle and teaching-pose sheets into aligned sprite strips.
Usage: py src/prep_sprites.py <walk_sheet> <pose_sheet>
Each 4x2 sheet becomes one horizontal strip of 8 equal cells: feet on the bottom edge,
head centred horizontally, white background removed by edge flood fill."""
import sys, json, pathlib
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

root = pathlib.Path(__file__).resolve().parent.parent
H_OUT = 300

def cutout(img, tol=30):
    a = np.array(img.convert("RGBA")).astype(np.int16)
    h, w = a.shape[:2]; rgb = a[:, :, :3]
    white = (rgb.min(2) > 255 - tol) & ((rgb.max(2) - rgb.min(2)) < 24)
    bg = np.zeros((h, w), bool); q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if white[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if white[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and white[ny, nx]:
                bg[ny, nx] = True; q.append((ny, nx))
    # enclosed white pockets that are tall (gaps between legs/arms) are background too;
    # flat ones (shoe soles, laces) stay.
    seen = bg.copy()
    for y0 in range(h):
        for x0 in range(w):
            if white[y0, x0] and not seen[y0, x0]:
                comp = [(y0, x0)]; seen[y0, x0] = True; i = 0
                while i < len(comp):
                    y, x = comp[i]; i += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and white[ny, nx]:
                            seen[ny, nx] = True; comp.append((ny, nx))
                ys = [c[0] for c in comp]
                if max(ys) - min(ys) > h * 0.06 and len(comp) > 150:
                    for c in comp: bg[c] = True
    alpha = Image.fromarray(np.where(bg, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    out = Image.fromarray(a.astype(np.uint8)); out.putalpha(alpha)
    return out.crop(out.getbbox())

def frames(sheet_path):
    sheet = Image.open(sheet_path).convert("RGB"); W, H = sheet.size
    cells = [sheet.crop((c * W // 4, r * H // 2, (c + 1) * W // 4, (r + 1) * H // 2)) for r in range(2) for c in range(4)]
    return [cutout(c) for c in cells]

def strip(fr, name):
    s = H_OUT / max(f.height for f in fr)
    fr = [f.resize((round(f.width * s), round(f.height * s)), Image.LANCZOS) for f in fr]
    anchors = []
    for f in fr:
        al = np.array(f)[:, :, 3]; top = al[: int(f.height * 0.2)]
        xs = np.nonzero(top > 128)[1]; anchors.append(float(xs.mean()) if len(xs) else f.width / 2)
    half = int(max(max(a, f.width - a) for f, a in zip(fr, anchors))) + 2
    cw = half * 2
    out = Image.new("RGBA", (cw * len(fr), H_OUT), (0, 0, 0, 0))
    for i, (f, a) in enumerate(zip(fr, anchors)):
        out.paste(f, (i * cw + int(round(half - a)), H_OUT - f.height), f)
    out.save(root / "assets" / f"{name}.png", optimize=True)
    return {"cell": cw, "h": H_OUT, "n": len(fr)}

meta = {"walk": strip(frames(sys.argv[1]), "kamel-walk-strip"), "pose": strip(frames(sys.argv[2]), "kamel-pose-strip")}
(root / "assets" / "sprites.json").write_text(json.dumps(meta))
print(meta)
