#!/usr/bin/env python3
"""盤點 server mods 資料夾裡每個 jar 的結構與戰利品來源，套上 repo 的 kubejs/data 覆寫。

    python3 -I .claude/skills/loot-gate/audit_loot.py <WORK_DIR>/mods [--mod <jar 名稱片段>] [--items <regex>]

輸出三段：
- S：結構、它的 biomes、是否已被 repo 關掉（biome tag 清空，或結構 biomes 為空）。
- L：箱子／考古戰利品表，列出符合 --items 的物品。
- M：loot modifier，列出它掛在哪些表上（讀 conditions 裡的 loot_table_id），
  以及它塞進去的表（key／lootTable／table 欄位）。

只讀 jar，不改任何檔案。物品清單只抓直接寫在表裡的 item；引用其他表的 entry 印成 `->表名`，要再往下查。
"""
import argparse, json, os, re, sys, zipfile

DEFAULT_ITEMS = (r'enchanted_golden_apple|netherite|elytra|totem_of_undying|diamond_(sword|chestplate|helmet|leggings|boots)'
                 r'|_ink$|:scroll$|upgrade_orb|spell_book|staff|trophy|ring|amulet|pendant|charm|talisman|necklace')

ap = argparse.ArgumentParser()
ap.add_argument('mods'); ap.add_argument('--mod', default=''); ap.add_argument('--items', default=DEFAULT_ITEMS)
ap.add_argument('--repo', default=os.path.join(os.path.dirname(__file__), '..', '..', '..'))
a = ap.parse_args()
risky = re.compile(a.items)
kd = os.path.join(a.repo, 'kubejs')

def repo_json(path):
    p = os.path.join(kd, path)  # path 從 data/ 開始
    if os.path.exists(p):
        try: return json.load(open(p))
        except Exception: return {}
    return None

def loose(raw):
    try: return json.loads(raw)
    except Exception:
        # Minecraft 用寬鬆的 JSON：允許 // 註解與尾逗號（Iron's 的結構檔就有）
        text = re.sub(r'^\s*//.*$', '', raw.decode(), flags=re.M)
        try: return json.loads(re.sub(r',(\s*[}\]])', r'\1', text))
        except Exception: return None

def walk(o, items, refs):
    if isinstance(o, dict):
        t, n = o.get('type'), o.get('name')
        if isinstance(n, str) and t in ('minecraft:item', 'item', None) and ':' in n: items.add(n)
        if isinstance(n, str) and t == 'minecraft:loot_table': refs.add(n)
        for v in o.values(): walk(v, items, refs)
    elif isinstance(o, list):
        for v in o: walk(v, items, refs)

def targets(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('loot_table_id', 'table_id') and isinstance(v, str): out.append(v)
            else: targets(v, out)
    elif isinstance(o, list):
        for v in o: targets(v, out)
    return out

S = re.compile(r'^data/([^/]+)/worldgen/structure/(.+)\.json$')
L = re.compile(r'^data/([^/]+)/loot_tables/((?:chests|archaeology|inject)/.+|.*chest.*)\.json$')
M = re.compile(r'^data/([^/]+)/loot_modifiers/(.+)\.json$')

for jar in sorted(os.listdir(a.mods)):
    if not jar.endswith('.jar') or a.mod.lower() not in jar.lower(): continue
    try: z = zipfile.ZipFile(os.path.join(a.mods, jar))
    except Exception: continue
    names = z.namelist()
    for n in names:
        if m := S.match(n):
            d = repo_json(n) or loose(z.read(n)) or {}
            b = d.get('biomes')
            off = b == []
            if isinstance(b, str) and b.startswith('#'):
                ns, path = b[1:].split(':')
                t = repo_json(f'data/{ns}/tags/worldgen/biome/{path}.json')
                off = bool(t is not None and t.get('replace') and not t.get('values'))
            print(f"S {jar[:30]:30} {m[1]}:{m[2]:45} {b}{'  [OFF]' if off else ''}")
    for n in names:
        if m := L.match(n):
            over = repo_json(n)
            d = over if over is not None else loose(z.read(n))
            items, refs = set(), set()
            walk(d, items, refs)
            hit = sorted(i for i in items if risky.search(i))
            if hit or refs:
                print(f"L {jar[:30]:30} {m[1]}:{m[2]}{'  [OVERRIDDEN]' if over is not None else ''}\n    {', '.join(hit)} {' '.join('->'+r for r in sorted(refs))}")
        elif (m := M.match(n)) and 'global_loot_modifiers' not in n:
            d = loose(z.read(n)) or {}
            inj = d.get('key') or d.get('lootTable') or d.get('table') or d.get('loot_table') or ''
            print(f"M {jar[:30]:30} {m[1]}:{m[2]} type={d.get('type')} inject={inj}\n    on: {', '.join(targets(d.get('conditions', []), [])) or '(no loot_table_id condition: read the file)'}")
