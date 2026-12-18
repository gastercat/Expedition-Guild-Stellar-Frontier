"""Turns the GPT sheet of the repair kits and the guild repair bench into textures.

Usage, from the repo root:
  python3 -I scripts/art/build_repair_art.py <sheet.png> [preview.png]

Design: GPT sheet given by the Project Maintainer on 2026-12-19 (not in the
repo), 1536x1024: three kits on the top row (iron, rift, dragonbone), the
bench below with its top face and front panel as close-ups. The Project
Maintainer asked for the rift kit in blue instead of the sheet's purple.

How (the same idea as build_stolen_arms_icons.py):
- Each kit is traced by hand (OUTLINES) so the swirls and sparkles around it
  stay out; inside the outline, the sheet's background colour is dropped too.
- Each texel takes the most common colour of the pixels it covers (colours
  bucketed, then averaged inside the winning bucket), which keeps the pixel
  art crisp where a plain mean would turn it grey. A dark outline goes back on.
- The rift kit's saturated purples are turned blue; its dark body stays.
- The bench faces are square panels on the sheet: cropped and sampled the
  same way to 32x32 (KubeJS block textures, egsf:block/<name>).
- The sheet has no bottom face. The Project Maintainer asked for the steel of
  the bench's feet, so the bottom is drawn here: four riveted plates in the
  feet's colours (FOOT_FACE is sampled from the front of the left foot).
"""
import colorsys
import sys
from collections import Counter
from PIL import Image, ImageDraw

ITEM_TEX = 'kubejs/assets/egsf/textures/item'
BLOCK_TEX = 'kubejs/assets/egsf/textures/block'
SIZE = 32
LINE = (10, 10, 24, 255)
# name -> (crop box on the sheet, outline inside that crop)
KITS = {
    'repair_kit_iron': ((60, 70, 520, 420), [
        (86, 40), (140, 20), (172, 56), (198, 38), (324, 38), (338, 92), (372, 108), (404, 108), (440, 120),
        (440, 228), (404, 236), (402, 302), (330, 310), (196, 306), (192, 330), (64, 330), (52, 290), (74, 258),
        (72, 180), (68, 130), (110, 102), (94, 72)]),
    'repair_kit_rift': ((530, 70, 1000, 420), [
        (50, 98), (88, 40), (122, 52), (132, 88), (176, 80), (176, 46), (306, 38), (320, 90), (360, 108),
        (392, 112), (424, 146), (418, 220), (404, 236), (384, 250), (388, 320), (300, 326), (270, 300), (150, 302),
        (134, 330), (96, 334), (92, 300), (68, 262), (80, 200), (66, 150), (56, 120)]),
    'repair_kit_dragon': ((1010, 70, 1480, 420), [
        (158, 60), (184, 44), (302, 42), (320, 82), (352, 96), (342, 56), (370, 36), (376, 92), (410, 100),
        (432, 138), (430, 206), (412, 232), (418, 268), (402, 300), (392, 334), (280, 338), (262, 304), (152, 304),
        (136, 336), (96, 334), (78, 290), (66, 240), (76, 140), (106, 110), (148, 98)]),
}
# bench face -> crop box on the sheet (square panels on the right)
FACES = {
    'guild_repair_bench_top': (742, 497, 932, 670),
    'guild_repair_bench_side': (727, 697, 942, 885),
}


def is_background(c):
    r, g, b = c[:3]
    return 22 <= r <= 46 and 22 <= g <= 44 and 42 <= b <= 72 and b - r >= 10


def to_blue(c):
    h, s, v = colorsys.rgb_to_hsv(*(t / 255 for t in c[:3]))
    if 0.66 <= h <= 0.86 and s > 0.3 and v > 0.35:
        h = 0.58
    return tuple(round(t * 255) for t in colorsys.hsv_to_rgb(h, s, v))


def sample(pixels):
    """Most common colour bucket, averaged."""
    buckets = Counter((r // 24, g // 24, b // 24) for r, g, b in pixels)
    key = buckets.most_common(1)[0][0]
    chosen = [p for p in pixels if (p[0] // 24, p[1] // 24, p[2] // 24) == key]
    return tuple(sum(p[i] for p in chosen) // len(chosen) for i in range(3))


def kit_icon(sheet, box, outline, recolor):
    img = sheet.crop(box).convert('RGB')
    if recolor:
        img.putdata([to_blue(img.getpixel((x, y))) for y in range(img.size[1]) for x in range(img.size[0])])
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).polygon(outline, fill=255)
    px, m = img.load(), mask.load()
    cells = {(x, y) for x in range(img.size[0]) for y in range(img.size[1]) if m[x, y] and not is_background(px[x, y])}
    x0, x1 = min(x for x, _ in cells), max(x for x, _ in cells) + 1
    y0, y1 = min(y for _, y in cells), max(y for _, y in cells) + 1
    step = max(x1 - x0, y1 - y0) / (SIZE - 2)
    cols, rows = round((x1 - x0) / step), round((y1 - y0) / step)
    ox, oy = (SIZE - cols) // 2, (SIZE - rows) // 2
    out = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    o = out.load()
    for i in range(cols):
        for j in range(rows):
            pts = [px[x, y] for x in range(int(x0 + i * step), int(x0 + (i + 1) * step))
                   for y in range(int(y0 + j * step), int(y0 + (j + 1) * step)) if (x, y) in cells]
            if len(pts) < (step * step) * 0.45:
                continue
            o[ox + i, oy + j] = sample(pts) + (255,)
    # dark outline around the silhouette
    solid = {(x, y) for x in range(SIZE) for y in range(SIZE) if o[x, y][3]}
    for x, y in solid:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < SIZE and 0 <= n[1] < SIZE and n not in solid:
                o[n] = LINE
    return out


def face(sheet, box):
    img = sheet.crop(box).convert('RGB')
    px = img.load()
    out = Image.new('RGBA', (SIZE, SIZE))
    o = out.load()
    sx, sy = img.size[0] / SIZE, img.size[1] / SIZE
    for i in range(SIZE):
        for j in range(SIZE):
            pts = [px[x, y] for x in range(int(i * sx), max(int((i + 1) * sx), int(i * sx) + 1))
                   for y in range(int(j * sy), max(int((j + 1) * sy), int(j * sy) + 1))]
            o[i, j] = sample(pts) + (255,)
    return out


# the flat front of the bench's left foot on the sheet
FOOT_FACE = (152, 825, 185, 870)


def bottom(sheet):
    crop = sheet.crop(FOOT_FACE)
    pixels = [crop.getpixel((x, y)) for y in range(crop.size[1]) for x in range(crop.size[0])]
    base = tuple(sum(p[i] for p in pixels) // len(pixels) for i in range(3))
    light = tuple(min(255, int(c * 1.9)) for c in base)
    shade = tuple(int(c * 0.6) for c in base)
    seam = tuple(int(c * 0.38) for c in base)
    out = Image.new('RGBA', (SIZE, SIZE))
    o = out.load()
    half = SIZE // 2
    for x in range(SIZE):
        for y in range(SIZE):
            lx, ly = x % half, y % half
            if lx == half - 1 or ly == half - 1:
                c = seam
            elif lx == 0 or ly == 0:
                c = light
            elif lx == half - 2 or ly == half - 2:
                c = shade
            else:
                # a faint diagonal grain so the plate is not one flat colour
                c = base if (x + 2 * y) % 7 else tuple(int(v * 0.9) for v in base)
            o[x, y] = c + (255,)
    for px0 in (0, half):
        for py0 in (0, half):
            for rx, ry in ((3, 3), (half - 5, 3), (3, half - 5), (half - 5, half - 5)):
                o[px0 + rx, py0 + ry] = light + (255,)
                o[px0 + rx + 1, py0 + ry + 1] = seam + (255,)
                o[px0 + rx + 1, py0 + ry] = shade + (255,)
                o[px0 + rx, py0 + ry + 1] = shade + (255,)
    return out


def main():
    sheet = Image.open(sys.argv[1]).convert('RGB')
    made = {}
    for name, (box, outline) in KITS.items():
        made[name] = kit_icon(sheet, box, outline, name == 'repair_kit_rift')
        made[name].save(f'{ITEM_TEX}/{name}.png')
    for name, box in FACES.items():
        made[name] = face(sheet, box)
        made[name].save(f'{BLOCK_TEX}/{name}.png')
    made['guild_repair_bench_bottom'] = bottom(sheet)
    made['guild_repair_bench_bottom'].save(f'{BLOCK_TEX}/guild_repair_bench_bottom.png')
    if len(sys.argv) > 2:
        scale = 8
        preview = Image.new('RGBA', (len(made) * (SIZE * scale + 10) + 10, SIZE * scale + 20), (40, 40, 52, 255))
        for n, img in enumerate(made.values()):
            big = img.resize((SIZE * scale, SIZE * scale), Image.NEAREST)
            preview.paste(big, (10 + n * (SIZE * scale + 10), 10), big)
        preview.save(sys.argv[2])
    print('wrote', ', '.join(made))


if __name__ == '__main__':
    main()
