"""Recolours Lightman's Currency's GUI textures into the guild exchange style.

Usage, from the repo root:
  python3 -I scripts/art/build_lc_gui.py <lightmanscurrency jar> [preview dir]

The jar is the one pinned in mods/lightmans-currency.pw.toml
(`python3 scripts/find_in_jars.py --mod lightmans` puts it in the jar cache).

Design (Project Maintainer, 2026-12-12): GPT concept sheets, direction A.
Parchment panels with a gold frame and navy star corners (sheet 1), gold-rimmed
parchment buttons whose hover state is light gold (sheet 2), and the green
trade button kept green with a gold rim, because green means "buy" everywhere
else in the mod.

Nothing moves: every texture keeps its size and layout, and only colours change.
Lightman's textures use the vanilla GUI greys, so each texture is recoloured by
exact colour, with a separate map for the 4-pixel frame band at the panel edge.

Facts read from the 2.3.0.6 jar:
- Screen text is drawn in 0x404040, so the panel must stay light.
- generic_background.png is a nine-slice sprite with a 16-pixel border
  (SpriteUtil.GENERIC_BACKGROUND), so the corner ornaments must fit in 16x16.
- Buttons are nine-slice with a 3-pixel border: top half normal, bottom half
  hovered (WidgetStateSprite.lazyHoverable).
- Tabs use WidgetStateSprite.lazyActive: top half active, bottom half inactive.
  The selected tab is the inactive one (EasyClientTabbedMenuScreen: active when
  index != currentTabIndex), and its icon is drawn at half brightness
  (TabButton.renderWidget). So the selected tab is the light parchment one, the
  others are navy: a dimmed icon on navy would be hard to see.

Lightman's Currency is Apache-2.0; the recoloured textures are derived works."""

import io, sys, zipfile
from collections import deque
from pathlib import Path
from PIL import Image

OUT_DIR = Path('kubejs/assets/lightmanscurrency/textures/gui')
SRC_DIR = 'assets/lightmanscurrency/textures/gui/'


def c(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# vanilla GUI greys
V_BG, V_LIGHT, V_SHADOW, V_SLOT, V_SLOT_DARK, V_BLACK = (
    c('C6C6C6'), c('FFFFFF'), c('555555'), c('8B8B8B'), c('373737'), c('000000'))

# guild palette (gold and navy from the 星輝幣, scripts/art/build_star_coin.py)
OUTLINE = c('4A2E12')
GOLD_LIGHT, GOLD, GOLD_DARK = c('FFD65C'), c('E8AC38'), c('B07420')
NAVY, NAVY_DARK, NAVY_LIGHT = c('22406C'), c('0A1A33'), c('4E72A6')
STAR, STAR_CORE = c('FFD65C'), c('FFF0B3')
PARCH, PARCH_LIGHT, PARCH_SHADOW = c('F2E2BE'), c('FFF6DE'), c('A58A5C')
# navy slots: they sit on parchment and on the dark plates
SLOT, SLOT_DARK, SLOT_LIGHT = c('1C2338'), c('0B0F1C'), c('4A5574')

FRAME = {V_BLACK: OUTLINE, V_LIGHT: GOLD_LIGHT, V_SHADOW: GOLD_DARK, V_BG: GOLD}
# one more gold line inside the bevel, so the frame reads as gold and not as a bevel
FRAME_INNER = {V_BG: GOLD}
INTERIOR = {V_BG: PARCH, V_LIGHT: PARCH_LIGHT, V_SHADOW: PARCH_SHADOW,
            V_SLOT: SLOT, V_SLOT_DARK: SLOT_DARK}

# panels: recoloured with the frame band; the ones in CORNER_BOXES get star corners
# transaction_register.png is left alone: it is drawn as a white receipt on purpose.
PANELS = [
    'generic_background.png', 'notifications.png', 'teammanager.png',
    'container/atm.png', 'container/trader.png', 'container/network_terminal.png',
    'container/player_trading.png', 'container/player_trading_chat.png',
    'container/player_trading_money.png', 'container/coin_chest.png',
    'container/item_filter.png', 'container/item_variant.png',
    'container/block_variant.png',
]

# Screens that float beside their block (kubejs/client_scripts/eg_shop_scene.js,
# Project Maintainer, 2026-12-26): the see-through plate of the guild counters
# (GT_PLATE_SAY / GT_EDGE in eg_guild_talk_scene.js). Their 0x404040 text is
# turned light by kubejs/assets/minecraft/shaders/core/rendertype_text.*.
# Value: the panel's own box; what lies outside it on the sheet stays as it is.
# The player trade's two arrows out there are tinted by the game, so they must be white.
FLOATING = {
    'container/atm.png': (0, 0, 176, 243), 'container/trader.png': (0, 0, 206, 236),
    'container/network_terminal.png': (0, 0, 100, 100), 'container/player_trading.png': (0, 0, 176, 222),
    'container/player_trading_chat.png': (0, 0, 176, 222), 'container/player_trading_money.png': (0, 0, 176, 222),
    # these do not float, but share buttons and lists with those that do
    'generic_background.png': (0, 0, 256, 256), 'notifications.png': (0, 0, 200, 200), 'teammanager.png': (0, 0, 200, 200),
}
FLOAT_PLATE = (0x10, 0x10, 0x1E, 200)
FLOAT_EDGE = (0x8A, 0x6A, 0x1F, 255)
FLOAT_INTERIOR = {V_BG: FLOAT_PLATE, V_LIGHT: SLOT_LIGHT + (255,), V_SHADOW: SLOT_LIGHT + (255,),
                  V_SLOT: SLOT + (255,), V_SLOT_DARK: SLOT_DARK + (255,), V_BLACK: SLOT_DARK + (220,)}

BUTTON_HOVER = {c('74AAFF'): c('FFE08A'), V_LIGHT: c('FFF4C2'),
                c('003C9A'): c('A06A18'), c('3B87FF'): GOLD}
# trades, exchanges, shops in the terminal, players in a list, dropdowns: all on dark plates
NAVY_BUTTON = {V_BG: c('1E2A4A'), V_LIGHT: GOLD_DARK, V_SHADOW: GOLD_DARK, V_SLOT: GOLD_DARK}
NAVY_HOVER = {c('74AAFF'): c('2F4C86'), V_LIGHT: GOLD_LIGHT, c('003C9A'): GOLD_LIGHT, c('3B87FF'): GOLD_LIGHT}
# the little grey pieces: navy with gold signs, a gold knob on a navy rail
SMALL = {V_BG: c('1E2A4A'), V_LIGHT: GOLD_LIGHT, V_SHADOW: GOLD_DARK, V_SLOT: GOLD_DARK, V_SLOT_DARK: GOLD_LIGHT, **NAVY_HOVER}
KNOB = {V_BG: GOLD, V_LIGHT: GOLD_LIGHT, V_SHADOW: OUTLINE, V_SLOT: GOLD_DARK, V_SLOT_DARK: OUTLINE}
RAIL = {V_BG: SLOT, V_SLOT: SLOT, V_LIGHT: SLOT_LIGHT, V_SLOT_DARK: SLOT_DARK, V_SHADOW: SLOT_DARK}
PIECES = {
    **{f'common/widgets/{n}.png': SMALL for n in (
        'button_bigarrow_up', 'button_bigarrow_down', 'button_bigarrow_left', 'button_bigarrow_right', 'button_freetoggle',
        'button_quick_extract', 'button_quick_insert', 'button_sign_minus', 'button_sign_plus', 'stack_size_area')},
    **{f'common/widgets/scrollbar_{n}.png': KNOB for n in (
        'horiz_knob', 'horiz_slider', 'horiz_smallknob', 'vert_knob', 'vert_smallknob')},
    **{f'common/widgets/{n}.png': RAIL for n in (
        'scrollbar_horiz_background', 'scrollbar_vert_background', 'button_toggle', 'button_colored_toggle_on', 'button_colored_toggle_off')},
    **{f'common/widgets/button_checkbox_{n}.png': {V_BLACK: SLOT_LIGHT} for n in ('on', 'off')},
    'common/widgets/player_display.png': {V_BLACK: SLOT_DARK, V_LIGHT: SLOT_LIGHT},
    'common/widgets/misc_arrow.png': {V_SLOT: GOLD_DARK},
    'common/container/search_icon.png': {V_BG: SLOT},
}
BUTTONS = {
    # file: (normal-half map, hovered-half map)
    'common/widgets/button_gray.png': (NAVY_BUTTON, NAVY_HOVER),
    'common/widgets/dropdown_main.png': (NAVY_BUTTON, NAVY_HOVER),
    'common/widgets/dropdown_entry.png': (NAVY_BUTTON, NAVY_HOVER),
    'common/widgets/button_brown.png': ({c('A09172'): c('1E2A4A'), c('E0CA9F'): GOLD_DARK, c('544C3B'): GOLD_DARK}, NAVY_HOVER),
    # green stays green: only the lit edge turns gold
    'common/widgets/button_green.png': ({V_LIGHT: GOLD_LIGHT}, {V_LIGHT: GOLD_LIGHT}),
    'common/widgets/button_trade_green.png': ({V_LIGHT: GOLD_LIGHT}, {V_LIGHT: GOLD_LIGHT}),
}

# top half: active (not selected) -> navy; bottom half: selected -> parchment
TAB_ACTIVE = {V_BG: NAVY, V_LIGHT: NAVY_LIGHT, V_SHADOW: NAVY_DARK, V_BLACK: OUTLINE,
              V_SLOT: NAVY}
TAB_SELECTED = {V_SLOT: PARCH, V_LIGHT: GOLD_LIGHT, V_SHADOW: GOLD_DARK, V_BLACK: OUTLINE,
                V_BG: PARCH}
TABS = [f'common/widgets/{d}/normal_{s}.png'
        for d in ('tabs', 'small_tabs') for s in ('top', 'bottom', 'left', 'right')]
# alert tabs keep their colour, only the outline matches the rest
ALERT_TABS = [f'common/widgets/{d}/{k}_{s}.png' for d in ('tabs', 'small_tabs')
              for k in ('yellow', 'red') for s in ('top', 'bottom', 'left', 'right')]

SLOTS = {
    'common/container/slot_normal.png': {**INTERIOR, V_LIGHT: SLOT_LIGHT},
    'common/container/slot_green.png': {V_LIGHT: PARCH_LIGHT},
    'common/container/slot_yellow.png': {V_LIGHT: PARCH_LIGHT},
    'common/container/search_field.png': INTERIOR,
}

# star corner, top-left orientation: n navy, d navy edge, s star, o star core
CORNER = [
    'nnnnnnd',
    'nnsnnd.',
    'nsosd..',
    'nnsd...',
    'nnd....',
    'nd.....',
    'd......',
]
CORNER_COLOURS = {'n': NAVY, 'd': NAVY_DARK, 's': STAR, 'o': STAR_CORE}
CORNER_INSET = 3  # just inside the outline and the 2-pixel bevel
# where the main panel sits in each sheet. Several sheets hold more sprites next
# to or under the panel (arrows, notification strips, the terminal's list
# background), so the box is written out instead of guessed. Sheets left out
# (network_terminal, item_filter, the variant screens) are recoloured only.
CORNER_BOXES = {
    'generic_background.png': (0, 0, 256, 256),
    'notifications.png': (0, 0, 200, 200),
    'teammanager.png': (0, 0, 200, 200),
    'container/atm.png': (0, 0, 176, 243),
    'container/coin_chest.png': (0, 0, 176, 243),
    'container/trader.png': (0, 0, 206, 236),
    'container/player_trading.png': (0, 0, 176, 222),
    'container/player_trading_chat.png': (0, 0, 176, 222),
    'container/player_trading_money.png': (0, 0, 176, 222),
}


def remap(im, box, table):
    px = im.load()
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            if a and (r, g, b) in table:
                px[x, y] = table[(r, g, b)] + (a,)


def edge_distance(im):
    """4-neighbour distance from each opaque pixel to the outside (transparent or off-image)."""
    w, h = im.size
    alpha = im.getchannel('A').load()
    dist = [[0] * w for _ in range(h)]
    q = deque()
    for y in range(h):
        for x in range(w):
            if not alpha[x, y]:
                continue
            if x in (0, w - 1) or y in (0, h - 1) or any(
                    not alpha[nx, ny] for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                dist[y][x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and alpha[nx, ny] and not dist[ny][nx]:
                dist[ny][nx] = dist[y][x] + 1
                q.append((nx, ny))
    return dist


def draw_corners(im, box):
    px = im.load()
    x0, y0, x1, y1 = box
    n = len(CORNER)
    for cy, row in enumerate(CORNER):
        for cx, ch in enumerate(row):
            if ch == '.':
                continue
            col = CORNER_COLOURS[ch] + (255,)
            for fx, fy in ((False, False), (True, False), (False, True), (True, True)):
                x = (x1 - 1 - CORNER_INSET - cx) if fx else (x0 + CORNER_INSET + cx)
                y = (y1 - 1 - CORNER_INSET - cy) if fy else (y0 + CORNER_INSET + cy)
                px[x, y] = col
    assert n + CORNER_INSET <= 16  # fits the nine-slice border


def build_panel(im, name):
    dist = edge_distance(im)
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if not a:
                continue
            d = dist[y][x]
            if name in FLOATING:
                x0, y0, x1, y1 = FLOATING[name]
                inside = x0 <= x < x1 and y0 <= y < y1
                if inside:
                    d = min(d, x - x0 + 1, y - y0 + 1, x1 - x, y1 - y)
                    px[x, y] = (FLOAT_EDGE if d == 1 else FLOAT_PLATE if d <= 4
                                else FLOAT_INTERIOR.get((r, g, b), (r, g, b, a)))
                elif name == 'container/network_terminal.png':     # the ground behind the shops' buttons
                    px[x, y] = FLOAT_EDGE if (r, g, b) != V_BLACK else SLOT_DARK + (150,)
                if inside or 'notifications' not in name:
                    continue
            table = FRAME if d <= 3 else (FRAME_INNER if d == 4 else INTERIOR)
            if (r, g, b) in table:
                px[x, y] = table[(r, g, b)] + (a,)
    if name in CORNER_BOXES and name not in FLOATING:
        draw_corners(im, CORNER_BOXES[name])


def build_halves(im, top, bottom):
    w, h = im.size
    remap(im, (0, 0, w, h // 2), top)
    remap(im, (0, h // 2, w, h), bottom)


def text_buttons():
    """The three states of the game's own button, 200 by 20 each, as in widgets.png from row 46:
    off, on, under the mouse. eg_shop_scene.js puts them there while a shop is open."""
    im = Image.new('RGBA', (200, 60))
    for i, (edge, top, fill, low) in enumerate((
            (c('3A3A48'), c('1A1E2E'), c('141827'), c('0F1220')),
            (GOLD_DARK, c('34508A'), c('22406C'), c('182C4C')),
            (GOLD_LIGHT, c('5A82C4'), c('34508A'), c('22406C')))):
        for y in range(20):
            for x in range(200):
                d = min(x, 199 - x, y, 19 - y)
                col = edge if d == 0 else top if y == 1 else low if y >= 17 else fill
                im.putpixel((x, i * 20 + y), col + (255,))
    return im


def main():
    jar = zipfile.ZipFile(sys.argv[1])
    preview = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    built = {}

    def load(name):
        return Image.open(io.BytesIO(jar.read(SRC_DIR + name))).convert('RGBA')

    for name in PANELS:
        im = load(name)
        build_panel(im, name)
        built[name] = im
    for name, (top, bottom) in BUTTONS.items():
        im = load(name)
        build_halves(im, top, bottom)
        built[name] = im
    for name in TABS:
        im = load(name)
        build_halves(im, TAB_ACTIVE, TAB_SELECTED)
        built[name] = im
    for name in ALERT_TABS:
        im = load(name)
        remap(im, (0, 0) + im.size, {V_BLACK: OUTLINE})
        built[name] = im
    for name, table in SLOTS.items():
        im = load(name)
        remap(im, (0, 0) + im.size, table)
        built[name] = im

    for name, table in PIECES.items():
        im = load(name)
        remap(im, (0, 0) + im.size, table)
        built[name] = im
    text_buttons().save('kubejs/assets/egsf/textures/gui/shop_buttons.png')

    for name, im in built.items():
        out = OUT_DIR / name
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out)
    print(f'wrote {len(built)} textures to {OUT_DIR}')

    if preview:
        preview.mkdir(parents=True, exist_ok=True)
        for name, im in built.items():
            big = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
            big.save(preview / name.replace('/', '__'))


if __name__ == '__main__':
    main()
