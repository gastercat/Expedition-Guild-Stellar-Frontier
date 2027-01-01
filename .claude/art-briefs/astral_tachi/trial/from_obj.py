"""python3 from_obj.py <model folder> <pack folder>   the tachi after the brief's 第四輪 as items egsf:undertow_1..3 and egsf:undertow_case for Epic Fight."""
import json, re, shutil, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
src, out = Path(sys.argv[1]), Path(sys.argv[2])
SIZE, HAND, MOUTH = .53, 4.5, 1.3                 # the hand just behind the guard
LEAN, TURN = (float(v) for v in (sys.argv[3:5] or (-2.6, 0)))    # degrees the sheath is turned about its side and about its height, to lie along the blade
DEEP = .6                                         # px: how much further in the sheath sits, so the guard meets its mouth
T, R = np.array([-.45, -9.7, -2.7]), Rot.from_euler('XYZ', [71.91, 87.25, -10.41], degrees=True)     # Epic Fight's own sheath picture
place = lambda p: T + R.apply((np.array(p, float) - 8) * [1.8, 1.8, 1.3])
mouth, tip = place([11.75, 12.75, 8]), place([6.25, 6.25, 8]); way = (tip - mouth) / np.linalg.norm(tip - mouth); side = R.apply([0, 0, 1.]); up = np.cross(way, side)
S = np.stack([-side, up, -way], 1)
Q = Rot.from_rotvec(np.radians(LEAN) * side) * Rot.from_rotvec(np.radians(TURN) * up); S, way = Q.as_matrix() @ S, Q.apply(way)                                # shape axes x, y, z
B = (Rot.from_euler('x', -8.5, degrees=True) * Rot.from_euler('x', 90, degrees=True)).as_matrix()
B = Rot.from_euler('x', -8.5, degrees=True).as_matrix() @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
puts = {'blade': (B, lambda p: (B @ (p - [0, 0, HAND])) * SIZE + [0, 0, .7]), 'sheath': (S, lambda p: mouth + way * DEEP + S @ (p + [0, 0, MOUTH]) * SIZE)}
puts['star'] = puts['sheath']; assert all(np.linalg.det(m) > .99 for m, _ in puts.values())
M, X, K, C = (out / 'kubejs' / q for q in ('assets/egsf/models/item', 'assets/egsf/textures/item', 'assets/egsf/item_skins', 'data/egsf/capabilities/weapons'))
for d in (M / 'undertow', X, K, C): d.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).parent)); from read_obj import read
faces = {(f, k): read(src, f, k) for f in puts for k in (1, 2, 3)}
def write(file, f, parts, skin, own=.2):
    """Some parts of one OBJ, on one of the three pictures."""
    k = int(skin[-1])
    turn, put = puts[f]; L, n, last = [f'mtllib {file}.mtl', f'o {file}'], 0, None
    for part, p, nn, uv, glow in faces[f, k]:
        if parts and part not in parts: continue
        if part == 'core_1' and not glow and np.ptp(p[:, 0]) < 1e-3 and abs(p[0, 0]) > .262: continue     # the dark groove: beside a line one pixel high it broke the line into dashes
        if glow != last: L.append('usemtl ' + ('glow' if glow else 'body')); last = glow
        for q, m, t in zip(p, nn, uv): L += ['v %.5f %.5f %.5f' % tuple(put(q) / 16), 'vt %.5f %.5f' % tuple(t), 'vn %.4f %.4f %.4f' % tuple(turn @ m)]
        L.append('f ' + ' '.join(f'{n + i + 1}/{n + i + 1}/{n + i + 1}' for i in range(len(p)))); n += len(p)
    assert n, file
    (M / f'undertow/{file}.obj').write_text('\n'.join(L) + '\n')
    (M / f'undertow/{file}.mtl').write_text(''.join(f'newmtl {k}\nKa {a} {a} {a}\nKd 1 1 1\nmap_Kd egsf:item/{skin}\n' for k, a in (('body', own), ('glow', 1))))
    return lambda kind: {'loader': 'forge:obj', 'model': f'egsf:models/item/undertow/{file}.obj', 'flip_v': True, 'automatic_culling': False, 'render_type': f'minecraft:{kind}', 'transform': {'translation': [.5, .5, .5]}, 'textures': {'particle': f'egsf:item/{skin}'}}
def item(name, children, slot):
    (M / f'{name}.json').write_text(json.dumps({'loader': 'forge:separate_transforms', 'gui_light': 'front', 'base': {'loader': 'forge:composite', 'textures': {'particle': f'egsf:item/{slot}'}, 'children': children, 'item_render_order': list(children)},
        'perspectives': {k: {'parent': 'item/generated', 'textures': {'layer0': 'egsf:item/undertow_slot'}} for k in ('gui', 'fixed', 'ground')}}, indent=1))
ROOT = Path(__file__).resolve().parents[4]; shutil.copyfile(ROOT / '.claude/handoffs/astral-tachi/pack/kubejs/assets/egsf/textures/melee/slot/tachi.png', X / 'undertow_slot.png')
OWN = {1: .2, 2: .6, 3: 1}                       # the blade's own light: the last tier shines at night
TRAIL = {1: ([214, 222, 236], 4), 2: ([150, 236, 240], 5), 3: ([92, 225, 230], 8)}
for k in (1, 2, 3):
    shutil.copyfile(src / f'tachi_{k}.png', X / f'undertow_skin_{k}.png'); skin = f'undertow_skin_{k}'
    solid, shell = write(f'solid_{k}', 'blade', ('hilt', f'core_{k}'), skin), write(f'shell_{k}', 'blade', ('shell',), skin, OWN[k])
    item(f'undertow_{k}', {'solid': solid('solid'), 'shell': shell('solid' if k == 1 else 'translucent')}, skin)
    (C / f'undertow_{k}.json').write_text(json.dumps({'attributes': {'common': {'impact': 1.2, 'max_strikes': 6}}, 'type': 'efn:hf_blade', 'collider': {'number': 5, 'center': [0., 0., -.95], 'size': [.4, .4, .95]}}, indent=1))
    (K / f'undertow_{k}.json').write_text(json.dumps({'renderer': 'epicfight:uchigatana', 'sheath': 'egsf:undertow_case', 'trail': {'color': TRAIL[k][0], 'begin_pos': [0, 0, -.25], 'end_pos': [0, -.3, -1.65], 'lifetime': TRAIL[k][1], 'interpolations': 6,
        'texture_path': 'epicfight:textures/particle/swing_trail.png', 'particle_type': 'epicfight:swing_trail'}, 'transforms': {'offhand': {'Chest': {'translation': [.155, .165, .145], 'rotation': [-50., -86., 3.], 'scale': [1, 1, 1]}}}}, indent=1))
item('undertow_case', {'sheath': write('case', 'sheath', None, 'undertow_skin_1')('solid'), 'star': write('star', 'star', None, 'undertow_skin_1')('solid')}, 'undertow_skin_1')
