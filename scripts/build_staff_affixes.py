#!/usr/bin/env python3
"""Writes the staff affixes and the staff gem bonuses for Apotheosis.

Staffs have their own loot category, egsf_staff
(kubejs/startup_scripts/eg_reforge_rules.js). This writes:
- kubejs/data/egsf/affixes/staff/: the affixes a staff can roll.
- kubejs/data/<mod>/gems/: the gems with a sword bonus, with staffs added to
  that bonus, so gems socketed before the split keep working. Modern
  Ragnarok's amr_gem_injections would be shorter, but two injections for one
  gem overwrite each other, and its own ones carry the gun bonuses
  (server probe, 2026-12-13).

Usage: python3 scripts/build_staff_affixes.py <mods folder with the jars>
Run it again after upgrading Apotheosis or Modern Ragnarok.
"""
import glob
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AFFIXES = ROOT / 'kubejs/data/egsf/affixes/staff'
STAFF = 'egsf_staff'
# Nothing hands out common or ancient, but Apotheosis throws when an item has
# no affix to roll, so the stats cover both ends.
RARITIES = ('common', 'uncommon', 'rare', 'epic', 'mythic', 'ancient')

# attribute, operation, steps, then (lowest, highest) per rarity. A rare staff
# rolls three of these five: about +11% casting output on average.
STATS = {
    'spell_power': ('irons_spellbooks:spell_power', 'MULTIPLY_BASE', 4, (.02, .04), (.04, .06), (.06, .09), (.09, .13), (.12, .16), (.16, .20)),
    'cooldown': ('irons_spellbooks:cooldown_reduction', 'MULTIPLY_BASE', 4, (.02, .03), (.03, .04), (.04, .07), (.07, .10), (.09, .13), (.13, .16)),
    'cast_time': ('irons_spellbooks:cast_time_reduction', 'MULTIPLY_BASE', 4, (.02, .03), (.03, .04), (.04, .07), (.07, .10), (.09, .13), (.13, .16)),
    'mana_regen': ('irons_spellbooks:mana_regen', 'MULTIPLY_BASE', 5, (.03, .05), (.05, .10), (.10, .15), (.15, .20), (.20, .30), (.30, .35)),
    'mana': ('irons_spellbooks:max_mana', 'ADDITION', 5, (10, 20), (25, 35), (40, 60), (60, 85), (85, 120), (120, 150)),
}
# effect, (seconds, amplifier, cooldown in seconds) for rare, epic, mythic.
# HURT_SELF: the holder gets the effect when hit, like Apotheosis' armor ones.
EFFECTS = {
    'absorption': ('minecraft:absorption', (8, 0, 40), (10, 1, 40), (12, 2, 40)),
    'speed': ('minecraft:speed', (5, 0, 30), (6, 1, 30), (8, 1, 25)),
    'regeneration': ('minecraft:regeneration', (5, 0, 40), (6, 1, 40), (8, 1, 35)),
}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def affixes():
    for name, (attribute, operation, steps, *ranges) in STATS.items():
        values = {r: {'min': lo, 'steps': steps, 'step': round((hi - lo) / steps, 5)} for r, (lo, hi) in zip(RARITIES, ranges)}
        write(AFFIXES / f'attribute/{name}.json', {
            'type': 'apotheosis:attribute', 'attribute': attribute, 'operation': operation, 'values': values, 'types': [STAFF]})
    for name, (effect, *levels) in EFFECTS.items():
        values = {r: {'duration': s * 20, 'amplifier': a, 'cooldown': c * 20} for r, (s, a, c) in zip(RARITIES[2:], levels)}
        write(AFFIXES / f'mob_effect/{name}.json', {
            'type': 'apotheosis:mob_effect', 'mob_effect': effect, 'target': 'HURT_SELF', 'values': values, 'types': [STAFF]})


def gems(mods):
    jars = [p for pattern in ('Apotheosis-1.20.1-*.jar', 'apotheosis_modern_ragnarok-*.jar') for p in glob.glob(f'{mods}/{pattern}')]
    if len(jars) != 2:
        sys.exit(f'need exactly one Apotheosis and one Modern Ragnarok jar in {mods}, found {jars}')
    count = 0
    for jar in jars:
        with zipfile.ZipFile(jar) as z:
            for entry in sorted(z.namelist()):
                parts = entry.split('/')
                if parts[0] != 'data' or len(parts) < 4 or parts[2] != 'gems' or not entry.endswith('.json'):
                    continue
                gem = json.loads(z.read(entry))
                # Bonuses without a gem_class pick their own items in code.
                swords = [b['gem_class'] for b in gem['bonuses'] if 'sword' in b.get('gem_class', {}).get('types', [])]
                for gem_class in swords:
                    gem_class['types'].append(STAFF)
                if swords:
                    write(ROOT / 'kubejs' / entry, gem)
                    count += 1
    return count


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    shutil.rmtree(AFFIXES, ignore_errors=True)
    affixes()
    print(f'{len(STATS) + len(EFFECTS)} affixes, {gems(sys.argv[1])} gems')
