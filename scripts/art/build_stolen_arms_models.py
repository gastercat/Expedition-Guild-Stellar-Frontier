"""Build the models and state machines of guild guns that borrow a model of
Daffa's Arsenal (CC BY-NC 4.0, by DaffaTheOne) and open more slots than it has.
(霆鳴 and 天罰 used to be here; since 2026-12-27 they have models of their own,
build_thunder_guns.py.)

The two stolen arms guns (Project Maintainer, 2026-12-15):

熔獄機樞 · 轟鳴 (egsf:mg3) uses `migraine3`: muzzle, laser, extended mag.
- muzzle_pos sits 24 px behind the barrel tip. Nobody saw it, because the only
  muzzle parts the gun took have no model. Moved to the tip (the muzzle flash
  quads, y 12.79, z -40.73). The bone `muzzle_defaultt` is the whole barrel, so
  do not rename it to `muzzle_default`: the barrel would vanish.
- laser_pos floats above the feed cover, in front of the sights, and the cover
  opens on reload. Moved to the left side of the barrel shroud.
- its state machine never plays *_xmag_* clips, so the jar's one stays in use.

燼魂雙誓 · 叛焰 (egsf:dual_mac10) uses `makten`: scope, laser, extended mag.
- no scope_pos or laser_pos. Both go on the right-hand gun (file x -8.02:
  Bedrock mirrors x) and follow it through every animation. One model can only
  have one of each. Offsets come from the author's own `makten_single_taktis`,
  which has the same proportions (its selector is 3.74 lower and 12.04 further
  back). This gun has no rail, so the laser is 0.35 closer and the sight sits
  further back, on the folded wire stock, just clear of the bolt knob (y 17.5).
- the magazines you see are mag_standard2 and 3, which TaCZ never hides
  (mag_standard is empty), so they need no extended copies. They do not get
  longer either.

refit_*_view moves with the mount points, so the refit screen looks at them.

All files are generated from the jar; do not edit the output by hand.

    python3 -I scripts/art/build_stolen_arms_models.py <daffas_arsenal-3.8.0.2.jar>
"""
import copy, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / 'tacz/egsf_armory/assets/egsf'
JAR_BASE = 'addon/daffas/assets/daffas_arsenal/'
MAG_LEVELS = 3

GUNS = {
    'mg3': {
        'geo': 'migraine3_geo', 'lua': None,
        'rename': {},
        'move': {'muzzle_pos': {1: 12.79, 2: -40.72}, 'laser_pos': {0: 1.45, 1: 12.8, 2: -16.5},
                 'refit_muzzle_view': {2: -40.86}, 'refit_laser_view': {1: 15.0, 2: -19.1}},
        'rotate': {'laser_pos': [0, 0, 90]},
    },
    'dual_mac10': {
        'geo': 'makten_geo', 'lua': 'uji_state_machine', 'extended_mag': False,
        'rename': {},
        'move': {'refit_scope_view': {0: -0.65}, 'refit_laser_view': {0: 1.41},
                 'refit_extended_mag_view': {0: 18.0, 1: 8.0, 2: -7.6}},
        'add': [{'name': 'scope_pos', 'parent': 'ma_ca_dom_dom2', 'pivot': [-8.02, 17.8, -4.5]},
                {'name': 'laser_pos', 'parent': 'ma_ca_dom_dom2', 'pivot': [-6.75, 15.83, -12.16], 'rotation': [0, 0, 90]}],
    },
}


def build_geo(src, gun_id, gun):
    g = json.loads(src)
    geo = g['minecraft:geometry'][0]
    names = {b['name'] for b in geo['bones']}
    for need in ('mag_standard', *gun['rename'], *gun['move'], *(b['parent'] for b in gun.get('add', ()))):
        assert need in names, f'{need} missing: did the jar change?'
    assert not any(n.startswith('mag_extended') for n in names)
    for b in geo['bones']:
        b['name'] = gun['rename'].get(b['name'], b['name'])
        if 'parent' in b:
            b['parent'] = gun['rename'].get(b['parent'], b['parent'])
        for axis, value in gun['move'].get(b['name'], {}).items():
            b['pivot'][axis] = value
        if b['name'] in gun.get('rotate', {}):
            b['rotation'] = gun['rotate'][b['name']]
    for bone in gun.get('add', ()):
        assert bone['name'] not in names, f"{bone['name']} exists: did the jar change?"
        geo['bones'].append(copy.deepcopy(bone))
    geo['description']['identifier'] = f'geometry.{gun_id}'
    if gun.get('extended_mag', True):
        add_extended_mags(geo)
    return json.dumps(g, ensure_ascii=False, separators=(',', ':')) + '\n'


def add_extended_mags(geo):
    # The magazine's cubes may sit in child bones (SCAR-H: mag_standard is
    # empty, its 20 cubes are in magazine2), so copy the whole subtree. The
    # copies' children get unique names; no animation moves them (checked
    # against scarhahaha and wawan2000).
    subtree = ['mag_standard']
    for b in geo['bones']:
        if b.get('parent') in subtree:
            subtree.append(b['name'])
    mag = [b for b in geo['bones'] if b['name'] in subtree]
    assert any(b.get('cubes') for b in mag), 'magazine has no cubes: did the jar change?'
    out = []
    for b in geo['bones']:
        out.append(b)
        if b['name'] != subtree[-1]:
            continue
        for level in range(1, MAG_LEVELS + 1):
            ext_name = f'mag_extended_{level}'
            for part in mag:
                ext = copy.deepcopy(part)
                ext['name'] = ext_name if part['name'] == 'mag_standard' else f"{ext_name}_{part['name']}"
                if part['name'] != 'mag_standard':
                    ext['parent'] = ext_name if part['parent'] == 'mag_standard' else f"{ext_name}_{part['parent']}"
                out.append(ext)
    geo['bones'] = out


def build_lua(src, gun):
    header = (f"-- Generated by scripts/art/build_stolen_arms_models.py from Daffa's Arsenal\n"
              f"-- {gun['lua']}.lua (DaffaTheOne, CC BY-NC 4.0). Change: the gun's\n"
              f"-- animation has no *_xmag_* clips, so extended mags play the normal\n"
              f"-- reload and inspect clips.\n")
    out, n = re.subn(r'"(reload_empty|reload_tactical|inspect_empty|inspect)_xmag_\d+"', r'"\1"', src)
    assert n >= 8, f'only {n} xmag clips replaced: did the jar change?'
    assert '_xmag' not in out
    return (header + out).replace('\r\n', '\n')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with zipfile.ZipFile(sys.argv[1]) as jar:
        for gun_id, gun in GUNS.items():
            geo = jar.read(f"{JAR_BASE}geo_models/gun/{gun['geo']}.json").decode('utf-8')
            out_geo = PACK / f'geo_models/gun/{gun_id}_geo.json'
            out_geo.write_text(build_geo(geo, gun_id, gun), encoding='utf-8')
            print('wrote', out_geo.relative_to(ROOT))
            if gun['lua']:
                lua = jar.read(f"{JAR_BASE}scripts/{gun['lua']}.lua").decode('utf-8')
                out_lua = PACK / f'scripts/{gun_id}_state_machine.lua'
                out_lua.write_text(build_lua(lua, gun), encoding='utf-8')
                print('wrote', out_lua.relative_to(ROOT))


if __name__ == '__main__':
    main()
