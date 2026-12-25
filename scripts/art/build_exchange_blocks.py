"""Builds the guild exchange's blocks (Lightman's Currency, restyled) from rena's sheets.

Usage, from the repo root, with Pillow:
  python3 -I scripts/art/build_exchange_blocks.py

Designs: .claude/art-briefs/guild_exchange/rena_atm_sheet_a.png (Project
Maintainer picked A, 2026-12-26) and rena_exchange_sheet.png. Both are drawn in
texels, 2 to a model unit, so the textures are read straight from them and every
face of a model takes the piece of the view it covers. The second sheet has
front views only: sides and backs of the vending machines are the ATM's boards,
stretched between its corners.

The files replace the models Lightman's own blockstates name, so nothing else
changes. A block's front is south. forge_data on a face makes it glow (Forge
47.4, ForgeFaceData).

Where the goods hang is data too (lightmanscurrency/item_position_data): the
machines trade 6 and 12 things in rows of 2 and 4, so they have three shelves
where the sheet has four."""

import json
from pathlib import Path
from PIL import Image

ART = Path('.claude/art-briefs/guild_exchange')
OUT = Path('kubejs/assets/lightmanscurrency')
SIZE = 256
GLOW = {'block_light': 15, 'sky_light': 15}
C = {
    'wood': (0x3D, 0x2A, 0x1C), 'wood_dark': (0x2A, 0x1A, 0x12), 'wood_light': (0x5A, 0x3E, 0x28),
    'brass': (0xE8, 0xAC, 0x38), 'brass_dark': (0xB0, 0x74, 0x20), 'brass_light': (0xFF, 0xD6, 0x5C),
    'navy': (0x0A, 0x1A, 0x33), 'navy_mid': (0x22, 0x40, 0x6C), 'navy_light': (0x4E, 0x72, 0xA6),
    'star': (0xC4, 0xE8, 0xFF), 'core': (0xF2, 0xE2, 0xBE),
}
BACKGROUND = (0x40, 0x42, 0x48)
SIDES = ('south', 'north', 'east', 'west')
# where each view lies in the atlas; the floor is always row 64
FRONT, SIDE, BACK, TOP, GLASS = (0, 0), (64, 0), (0, 64), (64, 64), (128, 0)
SWATCH = {name: (200, 4 * i) for i, name in enumerate(C)}


# ---- textures
def read(sheet, left, top, cell, wide, high):
    """A view of the sheet, one pixel for each texel; the background is transparent."""
    im = Image.new('RGBA', (wide, high))
    for y in range(high):
        for x in range(wide):
            px = sheet.getpixel((left + x * cell + cell // 2, top + y * cell + cell // 2))
            im.putpixel((x, y), px + (0 if px == BACKGROUND else 255,))
    return im


def boards(wide, deep=32):
    """A top: boards from side to side, brass on the corners."""
    im = Image.new('RGBA', (wide, deep))
    for y in range(deep):
        for x in range(wide):
            col = C['wood_dark'] if y % 6 == 5 else C['wood_light'] if (y // 6) % 2 else C['wood']
            edge = (min(x, wide - 1 - x), min(y, deep - 1 - y))
            if max(edge) < 5:
                col = C['brass_dark'] if 4 in edge else C['brass']
            im.putpixel((x, y), col + (255,))
    return im


def rows(im, order):
    out = Image.new('RGBA', (im.width, len(order)))
    for y, row in enumerate(order):
        out.paste(im.crop((0, row, im.width, row + 1)), (0, y))
    return out


def atlas(front, side, back, glass=None):
    im = Image.new('RGBA', (SIZE, SIZE), C['wood_dark'] + (255,))
    for view, at in ((front, FRONT), (side, SIDE), (back, BACK)):
        im.paste(view, (at[0], at[1] + 64 - view.height), view)
    top = boards(front.width)
    im.paste(top, TOP)
    im.paste((0, 0, 0, 0), (*GLASS, GLASS[0] + 64, 64))
    if glass:
        im.paste(glass, (GLASS[0], 64 - glass.height))
    for name, (x, y) in SWATCH.items():
        im.paste(C[name] + (255,), (x, y, x + 4, y + 4))
    return im


# ---- models
class Model:
    def __init__(self, wide=16, around=False):
        self.wide = wide        # of the whole block, in units
        self.around = around    # the same view on all four sides
        self.parts = []

    def add(self, name, a, b, mats=None, only=None, glow=False, sheet=None):
        """mats: a swatch for the whole part, or for single faces. The rest shows its view."""
        if isinstance(mats, str):
            mats = {f: mats for f in (*SIDES, 'up', 'down')}
        self.parts.append(dict(name=name, a=a, b=b, mats={'down': 'wood_dark', **(mats or {})},
                               only=only or (*SIDES, 'up', 'down'), glow=glow, sheet=sheet))

    def ring(self, name, x0, x1, y0, y1, z0, z1, **more):
        """The same part on all four sides: (x0..x1, y0..y1) from z0 to z1, z1 outside."""
        w = 16
        self.add(name, (x0, y0, z0), (x1, y1, z1), **self.face('south', more))
        self.add(name, (w - x1, y0, w - z1), (w - x0, y1, w - z0), **self.face('north', more))
        self.add(name, (z0, y0, w - x1), (z1, y1, w - x0), **self.face('east', more))
        self.add(name, (w - z1, y0, x0), (w - z0, y1, x1), **self.face('west', more))

    @staticmethod
    def face(side, more):
        return {**more, 'only': (side,)} if more.get('only') else more

    def uv(self, face, a, b, sheet):
        (x0, y0, z0), (x1, y1, z1) = a, b
        if face in ('up', 'down'):
            box, at = (x0 * 2, z0 * 2, x1 * 2, z1 * 2), TOP
        else:
            left, right = {'south': (x0, x1), 'north': (self.wide - x1, self.wide - x0),
                           'east': (16 - z1, 16 - z0), 'west': (z0, z1)}[face]
            if face == 'west' and not self.around:    # one side view, mirrored: the front stays the front
                left, right = 16 - z0, 16 - z1
            box = (left * 2, 64 - y1 * 2, right * 2, 64 - y0 * 2)
            at = sheet or (FRONT if self.around else {'south': FRONT, 'north': BACK}.get(face, SIDE))
        return [round((v + at[i % 2]) * 16 / SIZE, 4) for i, v in enumerate(box)]

    def elements(self, low=(0, 0), high=(99, 99)):
        """The parts between two corners (x, y), cut there and moved to the block's own corner."""
        out = []
        for p in self.parts:
            a, b = list(p['a']), list(p['b'])
            for i in (0, 1):
                a[i], b[i] = max(a[i], low[i]), min(b[i], high[i])
            if a[0] >= b[0] or a[1] >= b[1]:
                continue
            faces = {}
            for face in p['only']:
                axis, end = {'west': (0, 0), 'east': (0, 1), 'down': (1, 0), 'up': (1, 1)}.get(face, (2, 0))
                if axis < 2 and (a, b)[end][axis] != p['ab'[end]][axis]:
                    continue                     # inside, where the part was cut
                if face in p['mats']:
                    x, y = SWATCH[p['mats'][face]]
                    box = [round(v * 16 / SIZE, 4) for v in (x + 1, y + 1, x + 3, y + 3)]
                else:
                    box = self.uv(face, a, b, p['sheet'])
                faces[face] = {'uv': box, 'texture': '#main', **({'forge_data': GLOW} if p['glow'] else {})}
            move = lambda v: [round(v[0] - low[0], 4), round(v[1] - low[1], 4), v[2]]
            out.append({'name': p['name'], 'from': move(a), 'to': move(b),
                        **({'shade': False} if p['glow'] else {}), 'faces': faces})
        return out


BRASS = {'east': 'brass_dark', 'west': 'brass_dark', 'up': 'brass', 'down': 'brass_dark', 'north': 'brass_dark'}


def feet(m, front=15):
    for x in (0.5, m.wide - 2.5):
        for z in (0.5, front - 2):
            m.add('foot', (x, 0, z), (x + 2, 1, z + 2))


def atm():
    m = Model()
    feet(m)
    m.add('base', (0, 1, 0), (16, 2.5, 15.5))
    m.add('safe', (0.5, 2.5, 0.5), (15.5, 12.5, 14.5))
    m.add('ledge', (0, 12.5, 0), (16, 14, 15.5))
    m.add('cabinet', (0.5, 14, 0.5), (15.5, 30, 14.5))
    m.add('cap', (0, 30, 0), (16, 32, 15.5))
    for x in (0.5, 13.5):
        for y0, y1 in ((2.5, 12.5), (14, 30)):
            m.add('post', (x, y0, 14.5), (x + 2, y1, 15))
    m.add('panel', (3, 19.5, 14.5), (13, 28.5, 14.55), only=('south',), glow=True)
    for name, a, b in (
            ('frame_top', (2.5, 28.5, 14.5), (13.5, 29, 15)), ('frame_bottom', (2.5, 19, 14.5), (13.5, 19.5, 15)),
            ('frame_left', (2.5, 19.5, 14.5), (3, 28.5, 15)), ('frame_right', (13, 19.5, 14.5), (13.5, 28.5, 15)),
            ('coin_slot', (3, 14, 14.5), (6, 18.5, 15.25)), ('tray', (6.5, 14, 14.5), (13.5, 16, 16)),
            ('hinge', (1.5, 9, 15), (5, 11.5, 15.5)), ('hinge', (1.5, 3.5, 15), (5, 6, 15.5)),
            ('dial', (6.5, 4.5, 14.5), (9.5, 10.5, 15.5)), ('dial', (5, 6, 14.5), (6.5, 9, 15.5)),
            ('dial', (9.5, 6, 14.5), (11, 9, 15.5)), ('handle', (11, 5, 14.5), (12.5, 10, 15.5))):
        m.add(name, a, b, mats=BRASS)
    return m


# the machines' doors, in units: (left, right) of the glass and its frame
DOORS = {16: [(2, 11)], 32: [(2, 13.5), (15.5, 27)]}
SHELVES = (7.5, 15, 22.5)       # what stands on: the floor and two shelves


def machine(wide):
    m = Model(wide)
    end = wide - 0.5
    column = DOORS[wide][-1][1]           # the panel and the coin slot are right of the last door
    feet(m)
    m.add('base', (0, 1, 0), (wide, 2.5, 15.5))
    m.add('grille', (0.5, 2.5, 0.5), (end, 5.5, 15))
    m.add('ledge', (0, 5.5, 0), (wide, 7, 15.5))
    m.add('cap', (0, 30.5, 0), (wide, 32, 15.5))
    m.add('back', (0.5, 7, 0.5), (end, 30.5, 1.5), mats={'south': 'navy'})
    m.add('wall', (0.5, 7, 1.5), (2, 30.5, 15), mats={'east': 'wood'})
    m.add('column', (column, 7, 1.5), (end, 30.5, 15), mats={'west': 'wood'})
    if wide == 32:
        m.add('mullion', (13.5, 7, 13), (15.5, 30.5, 15), mats={'east': 'wood', 'west': 'wood', 'north': 'wood'})
    m.add('ceiling', (2, 30, 1.5), (column, 30.5, 15), mats={'down': 'wood'})
    m.add('floor', (2, 7, 1.5), (column, 7.5, 15), mats={'up': 'wood_light'})
    for y in SHELVES[1:]:
        m.add('shelf', (2, y - 0.5, 1.5), (column, y, 12), mats={'south': 'brass_dark', 'up': 'wood_light', 'down': 'wood_dark'})
    for left, right in DOORS[wide]:
        m.add('door', (left, 7.5, 14.5), (left + 0.5, 30, 15), mats='navy_light')
        m.add('door', (right - 0.5, 7.5, 14.5), (right, 30, 15), mats='navy_mid')
        m.add('glass', (left + 0.5, 7.5, 14.7), (right - 0.5, 30, 14.7), only=('south',), sheet=GLASS)
        for y in (28, 9.5):
            m.add('hinge', (left - 0.5, y, 14.5), (left + 1, y + 1, 15.5), mats=BRASS)
        m.add('handle', (right - 1, 16.5, 14.5), (right, 20.5, 15.5), mats=BRASS)
    m.add('panel', (column, 23.5, 15), (column + 3.5, 28.5, 15.05), only=('south',), glow=True)
    m.add('coin_slot', (column + 0.5, 17, 15), (column + 3.5, 21, 15.5), mats=BRASS)
    m.add('lip', (column, 12, 15), (column + 3.5, 12.5, 15.75), mats=BRASS)
    return m


def machine_atlas(front, atm_side, atm_back):
    order = [0, 1, 3, *range(4, 14), *[14 + i % 14 for i in range(29)], *range(28, 36), 36, 37, 38, *range(45, 51), *range(59, 64)]
    side, back = rows(atm_side, order), rows(atm_back, order)
    if front.width == 64:
        wide = Image.new('RGBA', (64, 64))
        for x, (a, b) in ((0, (0, 16)), (16, (8, 24)), (32, (8, 24)), (48, (16, 32))):
            wide.paste(back.crop((a, 0, b, 64)), (x, 0))
        back = wide
    # the shine on the panes, once for each shelf
    glass = Image.new('RGBA', (front.width, 64))
    for left, _ in DOORS[front.width // 2]:
        shine = front.crop((int(left * 2) + 1, 4, int(left * 2) + 12, 10))
        for y in range(shine.height):
            for x in range(shine.width):
                if shine.getpixel((x, y))[:3] == C['navy']:
                    shine.putpixel((x, y), (0, 0, 0, 0))
        for top in (30, *[y - 0.5 for y in SHELVES[1:]]):
            glass.paste(shine, (int(left * 2) + 1, int(64 - top * 2) + 1))
    return atlas(front, side, back, glass)


def case():
    m = Model(around=True)
    feet(m, 15.5)
    m.add('base', (0.25, 1, 0.25), (15.75, 2.5, 15.75))
    m.add('box', (0.5, 2.5, 0.5), (15.5, 4, 15.5))
    m.add('ledge', (0.25, 4, 0.25), (15.75, 5.5, 15.75))
    m.add('cloth', (0.5, 5.5, 0.5), (15.5, 6, 15.5), mats={**{f: 'navy_mid' for f in SIDES}, 'up': 'navy'})
    m.ring('plate', 5.5, 11, 1.5, 5, 15.5, 15.95, mats={'up': 'brass', 'down': 'brass_dark'})
    m.ring('star', 6, 10.5, 1.5, 5, 15.95, 15.97, only=('south',), glow=True)
    for x in (0.5, 15):
        for z in (0.5, 15):
            m.add('edge', (x, 6, z), (x + 0.5, 16, z + 0.5), mats='navy_light')
        m.add('edge', (x, 15.5, 1), (x + 0.5, 16, 15), mats='navy_light')
        m.add('edge', (1, 15.5, x), (15, 16, x + 0.5), mats='navy_light')
    m.ring('glass', 1, 15, 6, 15.5, 15.2, 15.2, only=('south',), sheet=GLASS)
    return m


def auction():
    m = Model(around=True)
    m.add('foot', (3, 0, 3), (13, 1, 13))
    m.add('base', (0, 1, 0), (16, 2.5, 16))
    m.add('column', (2.5, 2.5, 2.5), (13.5, 9.5, 13.5))
    m.add('table', (0, 9.5, 0), (16, 11, 16))
    m.add('cloth', (1.5, 11, 1.5), (14.5, 11.5, 14.5), mats='navy_mid')
    m.add('cloth', (2, 11.5, 2), (14, 12, 14), mats='navy')
    m.ring('plate', 5, 11, 3, 9.5, 13.5, 14, mats={'down': 'brass_dark'})
    m.ring('star', 5.5, 10.5, 3.5, 9.5, 14, 14.02, only=('south',), glow=True)
    # beside the thing on sale, which floats over the middle
    m.add('hammer', (2.75, 12, 10.75), (5.25, 14.5, 13.25), mats={**{f: 'brass' for f in SIDES}, 'up': 'brass_light'})
    m.add('hammer', (5.25, 12.75, 11.5), (11, 13.75, 12.5), mats='wood_light')
    m.add('hammer', (11, 12.65, 11.4), (12, 13.85, 12.6), mats='brass')
    return m


def terminal(front):
    m = Model()
    feet(m, 15.5)
    m.add('base', (0, 1, 0), (16, 2.5, 16))
    m.add('box', (0.5, 2.5, 0.5), (15.5, 3, 15.5))
    m.add('ledge', (0, 3, 0), (16, 4.5, 16))
    m.add('cloth', (2.5, 4.5, 2.5), (13.5, 5, 13.5), mats='navy_mid')
    # the ring and its star, a slab for each run of texels
    glow = (C['star'], C['core'])
    runs = {}
    for y in range(22):
        x = 0
        while x < 32:
            px = front.getpixel((x, y))
            kind = None if not px[3] else 'star' if px[:3] in glow else 'ring'
            start = x
            while x < 32 and (None if not front.getpixel((x, y))[3] else 'star' if front.getpixel((x, y))[:3] in glow else 'ring') == kind:
                x += 1
            if kind:
                key = (kind, start, x)
                if runs.get(key, [0, -1])[1] == y:
                    runs[key][1] = y + 1
                else:
                    if key in runs:
                        emit(m, key, runs[key])
                    runs[key] = [y, y + 1]
    for key, span in runs.items():
        emit(m, key, span)
    return m


def emit(m, key, span):
    kind, x0, x1 = key
    a, b = (x0 / 2, 16 - span[1] / 2), (x1 / 2, 16 - span[0] / 2)
    if kind == 'ring':
        m.add('ring', (*a, 7), (*b, 9), mats={'east': 'brass_dark', 'west': 'brass_dark', 'up': 'brass_light', 'down': 'brass_dark'})
    else:
        m.add('star', (*a, 7.5), (*b, 8.5), mats={f: 'star' for f in ('east', 'west', 'up', 'down')}, glow=True)


# ---- files
def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + '\n')


def save(im, name):
    path = OUT / f'textures/block/{name}.png'
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def model(name, texture, elements, parent='minecraft:block/block'):
    write(OUT / f'models/block/{name}.json', {
        'parent': parent, 'render_type': 'minecraft:cutout',
        'textures': {'main': f'lightmanscurrency:block/{texture}', 'particle': '#main'}, 'elements': elements})
    print(f'{name}: {len(elements)} parts')


def positions(name, points, scale, **more):
    write(OUT / f'lightmanscurrency/item_position_data/{name}.json', {
        'Entries': [{'Position': dict(zip('xyz', (round(v / 16, 5) for v in p)))} for p in points], 'Scale': scale, **more})


WALLETS = ['leather', 'copper', 'iron', 'gold', 'emerald', 'diamond', 'netherite', 'nether_star', 'ender_dragon']


def items():
    """The nine wallets and the portable ATM. On the hip a wallet wears its own item picture:
    loops in rows 0-1, the purse in rows 2-13. WalletLayer hangs a 2 by 4 by 4 box there, x outwards."""
    out = OUT / 'textures/item'
    out.mkdir(parents=True, exist_ok=True)
    Image.open(ART / 'rena_portable_atm.png').save(out / 'portable_atm.png')
    sheet = Image.open(ART / 'rena_wallet_icons.png').convert('RGBA')

    def box(name, a, b, u0, v0, u1, v1):
        side = {'uv': [1, 4, 2, 5], 'texture': '#main'}      # plain leather
        front = {'uv': [u0, v0, u1, v1], 'texture': '#main'}
        back = {'uv': [u1, v0, u0, v1], 'texture': '#main'}
        return {'name': name, 'from': a, 'to': b, 'faces': {
            'east': front, 'west': back, 'north': side, 'south': side, 'up': side, 'down': side}}
    write(OUT / 'models/item/wallet_hip/wallet_base.json', {'textures': {'particle': '#main'}, 'elements': [
        box('purse', [0.25, 0, -0.5], [1.75, 3.6, 4.5], 0, 2, 16, 14),
        box('flap', [0, 1.8, -0.6], [2, 3.7, 4.6], 0, 2, 16, 8),
        box('clasp', [-0.15, 1.2, 1.375], [2.15, 3.3, 2.625], 6, 3, 10, 10),
        box('loop', [0.6, 3.7, 0.45], [1.4, 4.3, 1.4], 3, 0, 6, 2),
        box('loop', [0.6, 3.7, 2.6], [1.4, 4.3, 3.55], 10, 0, 13, 2)]})
    for i, name in enumerate(WALLETS):
        sheet.crop((i * 16, 0, i * 16 + 16, 16)).save(out / f'wallet_{name}.png')
        write(OUT / f'models/item/wallet_hip/wallet_{name}.json', {
            'parent': 'lightmanscurrency:item/wallet_hip/wallet_base', 'textures': {'main': f'lightmanscurrency:item/wallet_{name}'}})


def strip(name, high=16):
    """The square pictures of one of rena's strips, from left to right."""
    im = Image.open(ART / f'{name}.png').convert('RGBA')
    return [im.crop((x, 0, x + high, high)) for x in range(0, im.width, high)]


# Lightman's icon -> its place in rena_gui_icons.png, or in the menu's first two strips
ICONS = ['collect_coins', 'store_coins', 'coin', 'price_fluctuation', 'demand_pricing', 'daily_trades', 'free_sample', 'player_head',
         'wallet_exchange', 'wallet_auto_exchange', 'checkmark', 'sign_plus', 'sign_minus', 'sign_x', 'arrow_back']
MENU_ICONS = {'trade_list': 7, 'settings': 12, 'counting': 13, 'auction_house': 14, 'trader_alt': 16}
# name, width and height of one state: as wide as the picture they replace, the state under the mouse below
SMALL_BUTTONS = [('open_wallet', 10), ('team_manager', 9), ('notifications', 9), ('notifications_unseen', 9), ('ejection_menu', 10)]


def icons():
    menu = strip('rena_shop_menu_icons') + strip('rena_shop_menu_icons_2') + strip('rena_shop_menu_icons_3')
    panel = strip('rena_gui_icons')
    # one sheet for the menu, its numbers are the ones in eg_shop_scene.js
    sheet = Image.new('RGBA', (16 * (len(menu) + len(panel)), 16))
    for i, im in enumerate(menu + panel):
        sheet.paste(im, (i * 16, 0))
    sheet.save('kubejs/assets/egsf/textures/gui/shop_menu_icons.png')
    out = OUT / 'textures/gui/icons'
    out.mkdir(parents=True, exist_ok=True)
    for name, im in [*zip(ICONS, panel), *((name, menu[i]) for name, i in MENU_ICONS.items())]:
        im.save(out / f'{name}.png')
    for name, im in zip(('portable_terminal', 'trading_core', 'empty_coin_slot', 'empty_wallet_slot'), strip('rena_exchange_items')):
        im.save(OUT / f'textures/item/{name}.png')
    write(OUT / 'models/item/trading_core.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'lightmanscurrency:item/trading_core'}})
    buttons = Image.open(ART / 'rena_small_buttons.png').convert('RGBA')
    for i, (name, size) in enumerate(SMALL_BUTTONS):
        im = Image.new('RGBA', (size, size * 2))
        for state in (0, 1):
            im.paste(buttons.crop((i * 10, state * 10, i * 10 + size, state * 10 + size)), (0, state * size))
        im.save(OUT / f'textures/gui/common/widgets/button_{name}.png')


def main():
    items()
    icons()
    a = Image.open(ART / 'rena_atm_sheet_a.png').convert('RGB')
    b = Image.open(ART / 'rena_exchange_sheet.png').convert('RGB')
    low, top = ((0, 0), (16, 16)), ((0, 16), (16, 32))

    front, side, back = (read(a, x, 42, 8, 32, 64) for x in (598, 916, 1234))
    save(atlas(front, side, back), 'atm')
    m = atm()
    model('atm', 'atm', m.elements(), 'lightmanscurrency:block/block1_2')
    model('atm_bottom', 'atm', m.elements(*low))
    model('atm_top', 'atm', m.elements(*top))

    for wide, left, name in ((16, 55, 'vending_machine'), (32, 593, 'large_vending_machine')):
        save(machine_atlas(read(b, left, 104, 7, wide * 2, 64), side, back), f'{name}/guild')
        m = machine(wide)
        here = f'{name}/guild'
        if wide == 16:
            model(f'{name}/white_bottom', here, m.elements(*low))
            model(f'{name}/white_top', here, m.elements(*top))
        else:
            for part, x in (('left', 0), ('right', 16)):
                model(f'{name}/white_bottom_{part}', here, m.elements((x, 0), (x + 16, 16)))
                model(f'{name}/white_top_{part}', here, m.elements((x, 16), (x + 16, 32)))
        model(f'{name}/white_item', here, m.elements(), f'lightmanscurrency:block/block{wide // 16}_2')
        # two things behind each door, on every shelf
        across = [x for l, r in DOORS[wide] for x in (l + (r - l) * 0.27, l + (r - l) * 0.73)]
        scale = 0.25 if wide == 16 else 0.3
        positions(name, [(x, y + 8 * scale + 0.1, 5) for y in reversed(SHELVES) for x in across], scale,
                  ExtraCount=2, MinLight=10, RotationType={'type': 'lightmanscurrency:facing'},
                  offsetX=1.0E-4, offsetY=1.0E-4, offsetZ=0.2)

    spin = {'RotationType': {'type': 'lightmanscurrency:spinning', 'speed': 2.0}}
    front = read(b, 36, 706, 6, 32, 32)
    glass = Image.new('RGBA', (32, 32))
    for y in range(20):
        for x in range(2, 30):
            if front.getpixel((x, y))[:3] in (C['star'], C['navy_light']):
                glass.putpixel((x, y), front.getpixel((x, y)))
    save(atlas(front, front, front, glass), 'displaycase/guild')
    model('display_case/white', 'displaycase/guild', case().elements(), 'lightmanscurrency:block/block')
    positions('display_case', [(8, 10.75, 8)], 0.6, **spin)

    front = read(b, 536, 706, 6, 32, 32)
    save(atlas(front, front, front), 'auction_stand/guild')
    model('auction_stand/oak', 'auction_stand/guild', auction().elements(), 'lightmanscurrency:block/block')
    write(OUT / 'lightmanscurrency/item_position_data/auction_stand.json',
          {'Entries': [{'Position': {'x': 0.5, 'y': 1.15, 'z': 0.5}, **spin, 'Scale': 0.5}]})

    front = read(b, 1036, 706, 6, 32, 32)
    save(atlas(front, front, front.transpose(Image.Transpose.FLIP_LEFT_RIGHT)), 'terminal')
    model('terminal', 'terminal', terminal(front).elements(), 'lightmanscurrency:block/block')


if __name__ == '__main__':
    main()
