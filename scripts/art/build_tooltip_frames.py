"""Put together the guild tier tooltip frames for Legendary Tooltips.

Writes kubejs/assets/egsf/textures/gui/tooltip_frames.png and, with a
preview directory, mock tooltips at 4x for review:

    python3 -I scripts/art/build_tooltip_frames.py <preview dir>

Layout (LegendaryTooltips 1.4.5, TooltipDecor#drawBorder, javap): frame
`index` i takes the 64x16 cell at u = (i / 8) * 64, v = (i * 16) % height.
In a cell:
- (0,0) 8x8 top-left, (56,0) top-right, (0,8) bottom-left, (56,8)
  bottom-right corner, drawn 6 px outside the tooltip; the border corner is
  pixel (3,3) of the top-left corner.
- (8,0) 48x8 top ornament, centred, row 6 lies on the top border line.
- (8,8) 48x8 bottom ornament, row 1 lies on the bottom border line.
The ornaments are only drawn when the tooltip is at least 48 px wide.
Pixels are drawn in their own colours (shader colour is white).

Frames: one for each guild rank letter, and one for gear the guild forged itself
(Project Maintainer, 2026-12-08). All eight are drawn by rena (2026-12-24), in
.claude/art-briefs/tier_tooltips and falling_star/gear; this only puts them together.

A second sheet, tooltip_frames_forged.png, has the guild's frame again in the
colours of what the gear is made of: its flames did not go with the blue of 凜冬
(Project Maintainer, 2026-12-24).
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'kubejs/assets/egsf/textures/gui/tooltip_frames.png'
FORGED = OUT.with_name('tooltip_frames_forged.png')



def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


# In this order they are the `index` in frame_definitions.json: add new ones at
# the end, eight fit in the sheet.
ORDER = ('e', 'd', 'c', 'guild', 's', 'b', 'a', 'f')


def drawing(name):
    folder = 'falling_star/gear' if name == 's' else 'tier_tooltips'
    image = Image.open(ROOT / '.claude/art-briefs' / folder / f'rena_frame_{name}.png').convert('RGBA')
    assert image.size == (64, 16) and set(image.tobytes()[3::4]) <= {0, 255}, name
    return image


def build_sheet():
    sheet = Image.new('RGBA', (64, 128), (0, 0, 0, 0))
    for i, name in enumerate(ORDER):
        sheet.paste(drawing(name), (0, i * 16))
    return sheet


# The guild's frame in other colours: from its darkest to its lightest pixel. With
# more than one of these they go from the left to the right.
VARIANTS = {
    'ice': [('#1C4F96', '#2F8FE0', '#7FDCFF', '#F4FCFF')],
    'thunder': [('#4A22B8', '#7A4DFF', '#6FE3FF', '#F6F2FF')],
    'dragon': [('#1C4F96', '#2F8FE0', '#7FDCFF', '#F4FCFF'), ('#4A22B8', '#8E5BFF', '#C9A8FF', '#FBF6FF'), ('#A82A12', '#F0641E', '#FFB04A', '#FFF3D0')],
}


def along(stops, t):
    k = min(int(t * (len(stops) - 1)), len(stops) - 2)
    return mix(stops[k], stops[k + 1], t * (len(stops) - 1) - k)


def recoloured(ramps):
    image, out = drawing('guild'), Image.new('RGBA', (64, 16))
    light = lambda c: .3 * c[0] + .59 * c[1] + .11 * c[2]
    seen = sorted({light(image.getpixel((x, y))) for x in range(64) for y in range(16) if image.getpixel((x, y))[3]})
    for x in range(64):
        for y in range(16):
            colour = image.getpixel((x, y))
            if colour[3]:
                t = (light(colour) - seen[0]) / (seen[-1] - seen[0])
                shades = [along([hexc(h) for h in ramp], t) for ramp in ramps]
                out.putpixel((x, y), along(shades, x / 63) if len(shades) > 1 else shades[0])
    return out


def build_forged():
    sheet = Image.new('RGBA', (64, 64))
    for i, ramps in enumerate(VARIANTS.values()):
        sheet.paste(recoloured(ramps), (0, i * 16))
    return sheet


# Border and background colours, the same as frame_definitions.json.
COLORS = {
    'e': ('#FFA55C', '#7A2E12', '#F01A0D08'),
    'd': ('#B8F6F8', '#24707A', '#F0081418'),
    'c': ('#FFF0B3', '#A8761E', '#F016120A'),
    'guild': ('#FFD54A', '#E83A1E', '#F01C0A06'),
    's': ('#9D4EDD', '#FFE66D', '#F0090516'),
    'ice': ('#7FDCFF', '#2F7DD1', '#F0061220'),
    'thunder': ('#7A4DFF', '#5CE1FF', '#F00A0C1E'),
    'dragon': ('#5FC4FF', '#FF9A48', '#F00E0A1E'),
    'b': ('#FF8FA3', '#8C1C33', '#F01A070C'),
    'a': ('#C77DFF', '#FF70A6', '#F0130818'),
    'f': ('#C4C8D0', '#555A66', '#F0101114'),
}
SAMPLE = {
    'e': ('MP5A5', '裝備等級：E · 餘燼', '公會權限要求：銃士 · E · 餘燼 以上', '#E06D3B'),
    'd': ('日炎', '裝備等級：D★ · 弦月', '公會權限要求：前鋒 · D · 弦月 以上', '#5CE1E6'),
    'c': ('神聖胸甲', '裝備等級：C · 曜星', '公會權限要求：前鋒 · D★ · 弦月 以上', '#FFD166'),
    'guild': ('日冕聖裁 · 焚天', '裝備等級：C · 曜星', '公會權限要求：奧術師 · D★ · 弦月 以上', '#FFD54A'),
    's': ('天穹裁決 · 墜星', '裝備等級：S · 奇點', '公會權限要求：銃士 · A · 超新星 以上', '#7AF5DE'),
    'ice': ('霜淵聖諭 · 凜冬', '裝備等級：C★ · 曜星', '公會權限要求：奧術師 · C · 曜星 以上', '#7FDCFF'),
    'thunder': ('蒼雷天威 · 霆鳴', '裝備等級：C★ · 曜星', '公會權限要求：銃士 · C · 曜星 以上', '#A98BFF'),
    'dragon': ('曜星龍魂盔', '裝備等級：C★ · 曜星', '公會權限要求：全職業 · C · 曜星 以上', '#B084FF'),
    'b': ('（第 8 章起）', '裝備等級：B · 輝日', '公會權限要求：前鋒 · C★★ · 曜星 以上', '#FF4D6D'),
    'a': ('（第 10 章）', '裝備等級：A · 超新星', '公會權限要求：前鋒 · B★ · 輝日 以上', '#C77DFF'),
    'f': ('（還沒有裝備）', '裝備等級：F · 微塵', '公會權限要求：全職業 · F · 微塵 以上', '#A0A5B1'),
}


def font():
    for path in ('/System/Library/Fonts/STHeiti Medium.ttc', '/System/Library/Fonts/PingFang.ttc',
                 '/System/Library/Fonts/Hiragino Sans GB.ttc'):
        try:
            return ImageFont.truetype(path, 8)
        except OSError:
            pass
    return ImageFont.load_default()


def mix(a, b, t):
    return tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(4))


def preview(sheet, forged, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    f = font()
    tiles = []
    cells = [(sheet, i, n) for i, n in enumerate(ORDER)] + [(forged, i, n) for i, n in enumerate(VARIANTS)]
    for sheet, i, name in cells:
        title, l1, l2, tcol = SAMPLE[name]
        w, h = 150, 44
        canvas = Image.new('RGBA', (w + 40, h + 40), (60, 60, 60, 255))
        x, y = 20, 20
        start, end, bg = COLORS[name]
        bgc = hexc(bg[3:])[:3] + (int(bg[1:3], 16),)
        d = ImageDraw.Draw(canvas)
        d.rectangle((x - 3, y - 4, x + w + 2, y + h + 3), fill=bgc)
        d.rectangle((x - 4, y - 3, x + w + 3, y + h + 2), fill=bgc)
        for yy in range(y - 3, y + h + 3):
            c = mix(hexc(start), hexc(end), (yy - (y - 3)) / (h + 5))
            canvas.putpixel((x - 3, yy), c)
            canvas.putpixel((x + w + 2, yy), c)
        for xx in range(x - 3, x + w + 3):
            canvas.putpixel((xx, y - 3), hexc(start))
            canvas.putpixel((xx, y + h + 2), hexc(end))
        d.text((x + w // 2, y + 1), title, font=f, fill=hexc(tcol), anchor='mt')
        d.line((x, y + 12, x + w - 1, y + 12), fill=mix(hexc(start), hexc(end), 0.3))
        d.text((x + 1, y + 17), l1, font=f, fill=(170, 170, 170, 255))
        d.text((x + 1, y + 29), l2, font=f, fill=(170, 170, 170, 255))
        u, v = 0, i * 16
        canvas.alpha_composite(sheet.crop((u, v, u + 8, v + 8)), (x - 6, y - 6))
        canvas.alpha_composite(sheet.crop((u + 56, v, u + 64, v + 8)), (x + w - 2, y - 6))
        canvas.alpha_composite(sheet.crop((u, v + 8, u + 8, v + 16)), (x - 6, y + h - 2))
        canvas.alpha_composite(sheet.crop((u + 56, v + 8, u + 64, v + 16)), (x + w - 2, y + h - 2))
        canvas.alpha_composite(sheet.crop((u + 8, v, u + 56, v + 8)), (x + w // 2 - 24, y - 9))
        canvas.alpha_composite(sheet.crop((u + 8, v + 8, u + 56, v + 16)), (x + w // 2 - 24, y + h + 1))
        tiles.append(canvas.resize((canvas.width * 4, canvas.height * 4), Image.NEAREST))
    sheet_big = Image.new('RGBA', (tiles[0].width * 2, tiles[0].height * 6), (40, 40, 40, 255))
    for i, t in enumerate(tiles):
        sheet_big.alpha_composite(t, ((i % 2) * t.width, (i // 2) * t.height))
    sheet_big.save(out_dir / 'tooltip_frames_preview.png')


if __name__ == '__main__':
    sheet = build_sheet()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT)
    forged = build_forged()
    forged.save(FORGED)
    if len(sys.argv) > 1:
        preview(sheet, forged, Path(sys.argv[1]))
    print('wrote', OUT.relative_to(ROOT))
