"""Checks the transforming weapon's files without starting the game.

  python3 .claude/skills/transforming-weapon/check_form.py [--windows]

Needs numpy; run from the repo root of a checkout that has the weapon.
- every model a file points at exists;
- the overrides of each form pick the right step for every tier and every form
  it can come from (path() in scripts/art/build_triform.py);
- how much of the middle of the screen each change covers in first person, with
  the parts listed in VM_FIRST (kubejs/client_scripts/eg_vanguard_forms_morph.js);
- the average damage multiplier of each form's swings is 1.
--windows prints a new VM_FIRST line from the models instead of failing on it.
"""
import glob
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, 'scripts/art')
import build_triform as forms                                      # noqa: E402
from build_triform_poses import rx, ry, rz                         # noqa: E402

ITEMS = 'kubejs/assets/egsf/models/item/'
MORPH = 'kubejs/client_scripts/eg_vanguard_forms_morph.js'
LIMIT = 10                      # percent of the middle of the screen
EYE = np.array([.56, -.52, -.72])                                  # vanilla's main hand
problems = []
seen = {}


def load(path):
    with open(path) as f:
        return json.load(f)


def covered(name):
    """Share of the middle of a 16:9 view at 70 degrees that the model hides."""
    if name in seen:
        return seen[name]
    model = load(f'{ITEMS}triform/{name}.json')
    view = model['display']['firstperson_righthand']
    x, y, z = (math.radians(a) for a in view['rotation'])
    turn, hit, focal = rx(x) @ ry(y) @ rz(z), np.zeros((90, 160), bool), 1 / math.tan(math.radians(35))
    for e in model['elements']:
        low, high = np.array(e['from'], float), np.array(e['to'], float)
        axes = [np.linspace(a, b, max(2, int((b - a) * 5) + 1)) for a, b in zip(low, high)]
        points = np.stack(np.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3)
        if e.get('rotation'):
            origin = np.array(e['rotation']['origin'])
            own = {'x': rx, 'y': ry, 'z': rz}[e['rotation']['axis']](math.radians(e['rotation']['angle']))
            points = (points - origin) @ own.T + origin
        points = ((points - 8) * view['scale'][0] @ turn.T + view['translation']) / 16 + EYE
        points = points[points[:, 2] < -.05]
        col = ((points[:, 0] / -points[:, 2] * focal / (16 / 9) + 1) * 80).astype(int)
        row = ((1 - points[:, 1] / -points[:, 2] * focal) * 45).astype(int)
        inside = (col >= 0) & (col < 160) & (row >= 0) & (row < 90)
        hit[row[inside], col[inside]] = True
    seen[name] = round(100 * hit[25:65, 50:110].mean())
    return seen[name]


def picked(item, **now):
    """The model the game shows: the last override whose conditions all hold."""
    found = None
    for o in load(f'{ITEMS}{item}.json')['overrides']:
        if all(now.get(k.split(':')[1], 0) >= v for k, v in o['predicate'].items()):
            found = o['model'].split('triform/')[-1]
    return found


def check_models():
    files = glob.glob(ITEMS + 'triform_*.json') + glob.glob(ITEMS + 'triform/**/*.json', recursive=True)
    for path in files:
        model = load(path)
        for name in [model.get('parent')] + [o['model'] for o in model.get('overrides', [])]:
            if name and name.startswith('egsf:') and not os.path.exists(f"kubejs/assets/egsf/models/{name.split(':')[1]}.json"):
                problems.append(f'{path} points at {name}, which is missing')
        used = [v for e in model.get('elements', []) for v in e['from'] + e['to']]
        if used and not -16 <= min(used) <= max(used) <= 32:
            problems.append(f'{path} leaves the -16 to 32 box')
    print(len(files), 'models')


def check_changes():
    count = len(forms.GAME_FORMS)
    for to, (name, item, _) in enumerate(forms.GAME_FORMS):
        for n, tier in enumerate(forms.OPEN):
            for start in range(count):
                if start == to:
                    continue
                want = [forms.coloured(m, n) for m in forms.path(start, to)]
                got = [picked(item.split(':')[1], form_tier=n / 10, form_from=start / 10, form_morph=s / 15) for s in range(1, 15)]
                if want != got:
                    problems.append(f'{start}>{to} tier {tier}: wrong steps')
    # the off hand: in place between 永晝 and 晨昏, away during every other change
    for item, to, other in (('triform_dusk', 7, 0), ('triform_shield', 0, 7)):
        for n, tier in enumerate(forms.OPEN):
            for start in range(count):
                if start == to:
                    continue
                want = [forms.coloured(f'twin_swap_dusk_{s if to == 7 else 15 - s}' if start == other else 'nothing', n) for s in range(1, 15)]
                got = [picked(item, form_tier=n / 10, form_from=start / 10, form_morph=s / 15) for s in range(1, 15)]
                if want != got:
                    problems.append(f'{item} from {start} tier {tier}: wrong steps')


def check_view():
    source = open(MORPH).read()
    line = re.search(r'const VM_FIRST = \{(.*)\}', source).group(1)
    now = {k: (float(a), float(b)) for k, a, b in re.findall(r"'(\d>\d)': \[([\d.]+), ([\d.]+)\]", line)}
    new = {}
    for a in range(len(forms.GAME_FORMS)):
        for b in range(len(forms.GAME_FORMS)):
            if a == b:
                continue
            hidden = [covered(m) for m in forms.path(a, b)]
            # what is bound to the off hand flies in at the start, or off at the end:
            # keep the longest stretch without it
            if max(hidden) > LIMIT:
                clear = [[]]
                for i, v in enumerate(hidden):
                    if v > LIMIT:
                        clear.append([])
                    else:
                        clear[-1].append(i)
                run = max(clear, key=len)
                new[f'{a}>{b}'] = (.07 if run[0] == 0 else round((run[0] + 1) / 15 - .01, 2), 1 if run[-1] == 13 else round((run[-1] + 2) / 15 - .03, 2))
            low, high = now.get(f'{a}>{b}', (.07, 1))
            worst = max((v for i, v in enumerate(hidden, 1) if i / 15 + 1 / 15 - .02 > low and i / 15 - .02 < high), default=0)
            print(f'{a}>{b}: {worst}% of the middle at most')
            if worst > LIMIT and '--windows' not in sys.argv:
                problems.append(f'{a}>{b} covers {worst}% of the middle in first person; see --windows')
    if '--windows' in sys.argv:
        print('const VM_FIRST = { ' + ', '.join(f"'{k}': [{a}, {b}]" for k, (a, b) in new.items()) + ' }')


def check_off_hand():
    worst = max(covered(f'twin_swap_dusk_{s}') for s in range(1, 15))
    print(f'shield to dusk: {worst}% of the middle at most')
    if worst > LIMIT:
        problems.append(f'shield to dusk covers {worst}% of the middle in first person')


def check_swings():
    for path in sorted(glob.glob('kubejs/data/egsf/weapon_attributes/triform_*.json')):
        swings = load(path)['attributes'].get('attacks')
        if not swings:              # it shoots instead
            continue
        mean = sum(s['damage_multiplier'] for s in swings) / len(swings)
        print(os.path.basename(path), 'average multiplier', round(mean, 3))
        if abs(mean - 1) > .01:
            problems.append(f'{path}: the average multiplier is {mean:.2f}, not 1')


def main():
    check_models()
    check_changes()
    check_view()
    check_off_hand()
    check_swings()
    for p in problems:
        print('PROBLEM', p)
    print('OK' if not problems else f'{len(problems)} problem(s)')
    sys.exit(bool(problems))


if __name__ == '__main__':
    main()
