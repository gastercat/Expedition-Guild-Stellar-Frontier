"""The gun pack files of 墜星 and of its ammunition, 軌道星核.

    python3 -I scripts/art/build_falling_star_gun.py

Writes into tacz/egsf_armory. The gun itself has nothing to see: the cannon is
120 blocks long and kubejs/client_scripts/eg_falling_star.js draws it. The core's
pictures are rena's (.claude/art-briefs/falling_star/gear): CORE picks which.
Numbers that a script or the design has to know as well are at the top.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / 'tacz/egsf_armory'
A, D = PACK / 'assets/egsf', PACK / 'data/egsf'
ART = ROOT / '.claude/art-briefs/falling_star'
CORE = 'b'                         # rena_core_a or rena_core_b

SHOTS = 120                        # one core: 6 seconds, one shot every tick. PER_CORE in falling_star_logic.lua
CORES = 4                          # as many as the cells on its belly
DAMAGE = 45                        # docs/design/11 §9
ICONS = {'supernova_prism': 'prism_icon', 'recoil_wings': 'wings_icon'}     # rena's, in ART/mods
COOLDOWN = 45                      # seconds from as hot as it gets to cold; in ticks in the .lua as well
UNFOLD = 7
MODS = (('supernova_prism', 'muzzle'), ('recoil_wings', 'stock'))     # what they do: kubejs/server_scripts/eg_falling_star_mods.js
RPM = 1500                         # one shot every tick. At 1200, exactly a tick apart, any that comes late misses its tick


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, Image.Image):
        data.save(path, optimize=True)
    else:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def gun():
    still = [{'time': 0, 'value': [0, 0]}, {'time': .3, 'value': [0, 0]}]
    cooling = round(SHOTS / COOLDOWN / 20, 4)
    put(D / 'index/guns/falling_star.json', {'name': 'egsf.gun.falling_star.name', 'display': 'egsf:falling_star_display', 'data': 'egsf:falling_star_data',
                                             'tooltip': 'egsf.gun.falling_star.desc', 'type': 'egsf_wonder', 'sort': 900})      # its name is tacz.type.egsf_wonder.name; no creative tab has it, so eg_falling_star.js puts the gun in one
    put(D / 'data/guns/falling_star_data.json', {
        'ammo': 'egsf:star_core', 'ammo_amount': SHOTS * CORES, 'bolt': 'open_bolt', 'rpm': RPM, 'can_slide': False, 'can_crawl': False,
        'script': 'egsf:falling_star_logic',
        'bullet': {'life': .5, 'bullet_amount': 1, 'damage': DAMAGE,
                   'extra_damage': {'armor_ignore': .5, 'head_shot_multiplier': 1, 'damage_adjust': [{'distance': 'infinite', 'damage': DAMAGE}]},
                   'speed': 1000, 'gravity': 0, 'knockback': 0, 'friction': 0, 'pierce': 100, 'ignite': False},
        # one core is exactly as much as it takes: a whole beam always ends overheated
        'heat': {'max': SHOTS, 'per_shot': 1, 'inventory_cooling_per_tick': cooling, 'cooling_multiplier': 0, 'cooling_delay': 0, 'over_heat_time': 0,
                 'min_inaccuracy': 1, 'max_inaccuracy': 1, 'min_rpm_mod': 1, 'max_rpm_mod': 1},
        'charging': {'auto': {'type': 'auto', 'increase_per_tick': 5, 'decrease_per_tick': 10, 'decrease_on_fire': 0, 'max_charge': 100,
                              'fire_threshold': 100, 'charge_during_cooldown': False}},
        'reload': {'type': 'magazine', 'feed': {'empty': 3.5, 'tactical': 3.5}, 'cooldown': {'empty': 4, 'tactical': 4}},
        'draw_time': UNFOLD, 'put_away_time': .6, 'aim_time': .3, 'sprint_time': .4, 'weight': 20, 'movement_speed': {'base': -.25, 'aim': -.4, 'reload': -.4},
        'fire_mode': ['auto'], 'recoil': {'pitch': still, 'yaw': still}, 'inaccuracy': {'stand': 0, 'move': 0, 'sneak': 0, 'lie': 0, 'aim': 0},
        'melee': {'distance': 1, 'cooldown': 1, 'default': {'animation_type': 'melee_stock', 'distance': 2, 'range_angle': 60, 'damage': 6, 'knockback': 1.5, 'prep': .1}},
        'allow_attachment_types': [kind for _, kind in MODS]})
    put(A / 'display/guns/falling_star_display.json', {
        'model': 'egsf:gun/falling_star_geo', 'texture': 'egsf:gun/uv/falling_star', 'hud': 'egsf:gun/hud/falling_star', 'slot': 'egsf:gun/slot/falling_star',
        'animation': 'egsf:falling_star', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
        'player_animator_3rd': 'egsf:falling_star.player_animation', 'state_machine': 'tacz:default_state_machine', 'ammo_count_style': 'percent',
        'iron_zoom': 1.4, 'zoom_model_fov': 60, 'muzzle_flash': {'texture': 'tacz:flash/common_muzzle_flash', 'scale': .0001}, 'sounds': {}})


def nothing():
    """A model without anything to see, with the bones TaCZ asks for."""
    def bone(name, parent=None, at=(0, 0, 0), **more):
        return {'name': name, **({'parent': parent} if parent else {}), 'pivot': list(at), **more}

    put(A / 'geo_models/gun/falling_star_geo.json', {'format_version': '1.12.0', 'minecraft:geometry': [{
        'description': {'identifier': 'geometry.falling_star', 'texture_width': 16, 'texture_height': 16,
                        'visible_bounds_width': 2, 'visible_bounds_height': 2, 'visible_bounds_offset': [0, 0, 0]},
        'bones': [bone('root', at=(0, 8, 0), cubes=[{'origin': [0, 8, 0], 'size': [.01, .01, .01], 'uv': [0, 0]}]),
                  bone('muzzle_flash', 'root', (0, 8, -10)), bone('muzzle_pos', 'root', (0, 8, -10)), bone('constraint', 'root', (0, 8, -8)),
                  bone('views', at=(2, 12, 12)), bone('idle_view', 'views', (1.5, 11, 12.75)), bone('iron_view', 'views', (0, 9.2, 9.5)),
                  bone('refit_view', 'views', (20, 6, 2)), bone('refit_muzzle_view', 'views', (20, 6, 2)), bone('refit_stock_view', 'views', (20, 6, 2)),
                  bone('stock_pos', 'root', (0, 8, 4)), bone('camera', at=(1.5, 11, 12.75)), bone('positioning'),
                  bone('fixed', 'positioning', (1.35, 5.3, 3)), bone('ground', 'positioning', (0, 0, 2)), bone('thirdperson_hand', 'positioning', (0, 4.8, 2.4))]}]})
    still = lambda length, **more: {'animation_length': length, 'bones': {'root': {'rotation': [0, 0, 0]}}, **more}
    put(A / 'animations/falling_star.animation.json', {'format_version': '1.8.0', 'animations': {
        'static_idle': still(.1, loop=True), 'static_bolt_caught': still(.1, loop=True), 'draw': still(6.9), 'put_away': still(.5, loop='hold_on_last_frame'),
        'reload_tactical': still(3.9), 'reload_empty': still(3.9), 'inspect': still(1), 'inspect_empty': still(1), 'shoot': still(.05)}})
    put(A / 'textures/gun/uv/falling_star.png', Image.new('RGBA', (16, 16)))
    # both hands up at the thing on the right shoulder
    arms = {'right_arm': {'rotation': [-172, 0, -14]}, 'left_arm': {'rotation': [-152, 0, -30]}}
    pose = lambda bones: {'loop': True, 'animation_length': 1, 'bones': bones}
    put(A / 'player_animator/falling_star.player_animation.json', {'format_version': '1.8.0', 'animations': {
        **{f'{n}_upper': pose(arms) for n in ('hold', 'walk', 'run', 'aim', 'crouch_walk', 'normal_fire', 'aim_fire')},
        **{f'{n}_lower': pose({}) for n in ('hold', 'walk', 'run', 'crouch', 'crouch_walk')}, 'empty': pose({})}})


def pictures():
    side = np.asarray(Image.open(ART / 'preview.png').convert('RGB').crop((100, 0, 2000, 640))).astype(int)
    seen = np.abs(side - [128, 134, 142]).max(2) > 6
    side = Image.fromarray(np.dstack([side, seen * 255]).astype('uint8'))
    put(A / 'textures/gun/hud/falling_star.png', side.resize((128, 43), 1))
    slot, leaning = Image.new('RGBA', (128, 128)), side.resize((150, 50), 1).rotate(35, expand=True, resample=2)
    slot.paste(leaning, ((128 - leaning.width) // 2, (128 - leaning.height) // 2), leaning)
    put(A / 'textures/gun/slot/falling_star.png', slot)


def core():
    """The core: an upright drum. Its texture is rena's view from above (left) and from the side (right)."""
    put(D / 'index/ammo/star_core.json', {'name': 'egsf.ammo.star_core.name', 'display': 'egsf:star_core_display', 'stack_size': 16, 'sort': 900})
    put(A / 'display/ammo/star_core_display.json', {
        'model': 'egsf:ammo/star_core', 'texture': 'egsf:ammo/uv/star_core', 'slot': 'egsf:ammo/slot/star_core', 'tracer_color': '#FF69C8',
        'transform': {'scale': {'thirdperson': [.6, .6, .6], 'ground': [.8, .8, .8], 'fixed': [1, 1, 1]}}})
    put(A / 'textures/ammo/slot/star_core.png', Image.open(ART / f'gear/rena_core_{CORE}_32.png').convert('RGBA'))
    views = Image.open(ART / f'gear/rena_core_{CORE}_views.png').convert('RGBA')
    views = views.resize((views.width // 16, views.height // 16), 0)                       # 68x32: 16 to a pixel in the drawing
    sheet = Image.new('RGBA', (128, 64))
    sheet.paste(views, (0, 0))
    put(A / 'textures/ammo/uv/star_core.png', sheet)
    alpha = np.asarray(views)[..., 3] > 0
    def extent(x0, x1):
        ys, xs = np.nonzero(alpha[:, x0:x1])
        return x0 + xs.min(), ys.min(), x0 + xs.max() + 1, ys.max() + 1
    (tx0, ty0, tx1, ty1), (sx0, sy0, sx1, sy1) = extent(0, 32), extent(36, 68)
    wide, tall, unit = int(tx1 - tx0), int(sy1 - sy0), 1 / 3
    middle, about = (int(tx0 + tx1) / 2, int(ty0 + ty1) / 2), int(sx0 + sx1) / 2

    def box(w, d, h):                                                                      # pixels; three of these make an eight-sided drum
        top = {'uv': [middle[0] - w / 2, middle[1] - d / 2], 'uv_size': [w, d]}
        round_it = lambda n: {'uv': [about - n / 2, int(sy0) + (tall - h) / 2], 'uv_size': [n, h]}
        return {'origin': [round(-w / 2 * unit, 4), round((tall - h) / 2 * unit, 4), round(-d / 2 * unit, 4)], 'size': [round(v * unit, 4) for v in (w, h, d)],
                'uv': {'up': top, 'down': top, 'north': round_it(w), 'south': round_it(w), 'east': round_it(d), 'west': round_it(d)}}

    a, b, c = wide, round(wide * .5), round(wide * .78)
    put(A / 'geo_models/ammo/star_core.json', {'format_version': '1.12.0', 'minecraft:geometry': [{
        'description': {'identifier': 'geometry.star_core', 'texture_width': 128, 'texture_height': 64,
                        'visible_bounds_width': 2, 'visible_bounds_height': 2, 'visible_bounds_offset': [0, 0, 0]},
        'bones': [{'name': 'root', 'pivot': [0, 0, 0], 'cubes': [box(a, b, tall), box(b, a, tall), box(c, c, tall)]}]}]})


def mods():
    """The attachments. Like the gun they have nothing to see in the hand: the cannon wears them."""
    for name, kind in MODS:
        put(D / f'index/attachments/{name}.json', {'name': f'egsf.attachment.{name}.name', 'tooltip': f'egsf.attachment.{name}.desc', 'display': f'egsf:{name}_display',
                                                   'data': f'egsf:{name}_data', 'type': kind, 'sort': 900})
        put(D / f'data/attachments/{name}_data.json', {'weight': 0})
        put(A / f'display/attachments/{name}_display.json', {
            'slot': f'egsf:attachment/slot/{name}', 'model': 'egsf:attachment/nothing_geo', 'texture': 'egsf:gun/uv/falling_star',
            'sounds': {'install': 'tacz:attachments/attachment_general_a', 'uninstall': 'tacz:attachments/attachment_general_uninstall'}})
        put(A / f'textures/attachment/slot/{name}.png', Image.open(ART / f'mods/{ICONS[name]}.png').convert('RGBA'))
    put(A / 'geo_models/attachment/nothing_geo.json', {'format_version': '1.12.0', 'minecraft:geometry': [{
        'description': {'identifier': 'geometry.nothing', 'texture_width': 16, 'texture_height': 16, 'visible_bounds_width': 1, 'visible_bounds_height': 1,
                        'visible_bounds_offset': [0, 0, 0]},
        'bones': [{'name': 'root', 'pivot': [0, 0, 0], 'cubes': [{'origin': [0, 0, 0], 'size': [.01, .01, .01], 'uv': [0, 0]}]}]}]})
    put(D / 'tacz_tags/attachments/allow_attachments/falling_star.json', [f'egsf:{name}' for name, _ in MODS])


if __name__ == '__main__':
    gun()
    nothing()
    mods()
    pictures()
    core()
