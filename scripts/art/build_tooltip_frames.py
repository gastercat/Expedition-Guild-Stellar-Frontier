"""Draw the guild tier tooltip frames for Legendary Tooltips.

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

Frames (Project Maintainer, 2026-12-08): one per guild rank letter of the
gear handed out so far, plus one for guild-made legendary gear.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'kubejs/assets/egsf/textures/gui/tooltip_frames.png'


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


# Each frame: palette, top-left corner (8x8), top ornament (rows 0-6 of 48),
# bottom ornament (rows 1-5 of 48). '.' is transparent.
FRAMES = {
    # E 餘燼: embers rising from a coal line
    'ember': {
        'pal': {'d': '#7A2E12', 'm': '#E06D3B', 'l': '#FFA55C', 'h': '#FFE2A0'},
        'corner': [
            '........',
            '.h......',
            '..l.....',
            '...mmml.',
            '...m....',
            '...m....',
            '...d....',
            '........',
        ],
        'top': [
            '........................h.......................',
            '.................l.....lhl.....l................',
            '......................mlhlm.....................',
            '..............d......mmlhlmm......d.............',
            '.....................dmllllmd...................',
            '..........d...m...m.dmmmlmmmd.m...m...d.........',
            '......ddmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmdd...',
        ],
        'bottom': [
            '..........ddmmmmmmmmmmmmmmmmmmmmmmmmmmmdd.......',
            '.....................dmlhlmd....................',
            '...............d.......dmd.......d..............',
            '........................d.......................',
            '................................................',
        ],
    },
    # D 弦月: a crescent moon between two small stars
    'crescent': {
        'pal': {'d': '#24707A', 'm': '#5CE1E6', 'l': '#B8F6F8', 'w': '#FFFFFF'},
        'corner': [
            '.ll.....',
            'l.......',
            'l.......',
            '...mmmm.',
            '...m....',
            '...m....',
            '...d....',
            '........',
        ],
        'top': [
            '.......................ll.......................',
            '..............l.......lw.........w..............',
            '.............lwl.....lw.........lwl.............',
            '..............l......lw..........l..............',
            '......................lw........................',
            '.........d.....d.......ll.......d.....d.........',
            '......dmmmmmlmmmmmlmmmmmmmmmmmmmmmlmmmmmlmmmmmd.',
        ],
        'bottom': [
            '............dmmmmmlmmmmmmmmmmmmmmlmmmmmd........',
            '......................dlwld.....................',
            '.......................dld......................',
            '................................................',
            '................................................',
        ],
    },
    # C 曜星: an eight-point star with rays along the border
    'star': {
        'pal': {'d': '#A8761E', 'm': '#FFD166', 'l': '#FFF0B3', 'w': '#FFFFFF'},
        'corner': [
            '.l......',
            'lwl.....',
            '.l......',
            '...mmmm.',
            '...m....',
            '...m....',
            '...d....',
            '........',
        ],
        'top': [
            '........................w.......................',
            '.....................l..l..l....................',
            '.............l.........lwl.........l............',
            '............lwl......llwwwll......lwl...........',
            '.............l.........lwl.........l............',
            '.....................l..l..l....................',
            '......dmmmmllmmmmmmmmmmmwmmmmmmmmmmmllmmmmd.....',
        ],
        'bottom': [
            '...........dmmmmmmmmmmmlwlmmmmmmmmmmmd..........',
            '........................l.......................',
            '...................d....w....d..................',
            '........................d.......................',
            '................................................',
        ],
    },
    # 神裝 (guild-made legendary, e.g. 日冕聖裁): a sun corona in flames
    'corona': {
        'pal': {'d': '#8E1E10', 'r': '#E83A1E', 'o': '#FF8C2A', 'g': '#FFD54A', 'w': '#FFF6C8'},
        'corner': [
            '.r......',
            '.or.....',
            '..go....',
            '...gggo.',
            '...g....',
            '...o....',
            '...r....',
            '........',
        ],
        'top': [
            '..................r....o....r...................',
            '...................o...g...o....................',
            '...............r....oggwggo....r................',
            '................o..ogwwwwwgo..o.................',
            '..........r......ogwwwwwwwwgo......r............',
            '.....d.r..o..o.rogwwwwwwwwwwgor.o..o..r.d.......',
            '...ddrrooggggggggggggggggggggggggggggggoorrdd...',
        ],
        'bottom': [
            '.......ddrrooggggggggggggggggggggggoorrdd.......',
            '................r.ooggwwwwwggoo.r...............',
            '..................r.oogggggoo.r.................',
            '....................r.ooooo.r...................',
            '.......................rrr......................',
        ],
    },
}
ORDER = ['ember', 'crescent', 'star', 'corona']  # frame index 0..3


def paint(img, ox, oy, rows, pal, flip_x=False, flip_y=False):
    h = len(rows)
    w = len(rows[0])
    for y, row in enumerate(rows):
        assert len(row) == w, (row, w)
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            px = ox + (w - 1 - x if flip_x else x)
            py = oy + (h - 1 - y if flip_y else y)
            img.putpixel((px, py), hexc(pal[ch]))


def build_sheet():
    sheet = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    for i, name in enumerate(ORDER):
        f = FRAMES[name]
        v = i * 16
        pal = f['pal']
        paint(sheet, 0, v, f['corner'], pal)
        paint(sheet, 56, v, f['corner'], pal, flip_x=True)
        paint(sheet, 0, v + 8, f['corner'], pal, flip_y=True)
        paint(sheet, 56, v + 8, f['corner'], pal, flip_x=True, flip_y=True)
        assert len(f['top']) == 7 and len(f['bottom']) == 5
        paint(sheet, 8, v, f['top'], pal)
        paint(sheet, 8, v + 9, f['bottom'], pal)
    return sheet


# Border and background colours, the same as frame_definitions.json.
COLORS = {
    'ember': ('#FFA55C', '#7A2E12', '#F01A0D08'),
    'crescent': ('#B8F6F8', '#24707A', '#F0081418'),
    'star': ('#FFF0B3', '#A8761E', '#F016120A'),
    'corona': ('#FFD54A', '#E83A1E', '#F01C0A06'),
}
SAMPLE = {
    'ember': ('MP5A5', '裝備等級：E · 餘燼', '公會權限要求：銃士 · E · 餘燼 以上', '#E06D3B'),
    'crescent': ('日炎', '裝備等級：D★ · 弦月', '公會權限要求：前鋒 · D · 弦月 以上', '#5CE1E6'),
    'star': ('神聖胸甲', '裝備等級：C · 曜星', '公會權限要求：前鋒 · D★ · 弦月 以上', '#FFD166'),
    'corona': ('日冕聖裁 · 焚天', '裝備等級：C · 曜星', '公會權限要求：奧術師 · D★ · 弦月 以上', '#FFD54A'),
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


def preview(sheet, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    f = font()
    tiles = []
    for i, name in enumerate(ORDER):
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
    sheet_big = Image.new('RGBA', (tiles[0].width * 2, tiles[0].height * 2), (40, 40, 40, 255))
    for i, t in enumerate(tiles):
        sheet_big.alpha_composite(t, ((i % 2) * t.width, (i // 2) * t.height))
    sheet_big.save(out_dir / 'tooltip_frames_preview.png')
    sheet.resize((512, 512), Image.NEAREST).save(out_dir / 'tooltip_frames_sheet_x8.png')


if __name__ == '__main__':
    sheet = build_sheet()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT)
    if len(sys.argv) > 1:
        preview(sheet, Path(sys.argv[1]))
    print('wrote', OUT.relative_to(ROOT))
