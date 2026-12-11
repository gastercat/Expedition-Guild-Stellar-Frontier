---
name: loot-gate
description: 擋住會讓玩家跳章的世界戰利品時使用：盤點 mod 的結構、箱子表與 loot modifier，判斷哪些在章節到達之前就拿得到，再從三種做法（關結構、覆寫戰利品表、改 mod config）挑一種，最後用探針在本機 server 抽樣驗證。新增 mod 之後，或懷疑某個結構的戰利品太強時用。
---

# /loot-gate

擋世界戰利品的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，新增 mod 的流程照 [`/add-mod`](../add-mod/SKILL.md)，`kubejs/data/` 的寫法與本機驗證照 [`/kubejs`](../kubejs/SKILL.md)。已經處理過哪些 mod、還剩哪些，看 [`PROGRESS.md`](../../../PROGRESS.md) 的「結構與戰利品盤點」。

目標不是把東西藏起來，而是讓強的東西在對的章節才出現：主世界 Ch0 就到得了，下界 Ch3（Naga 之後），終界 Ch5 之後，Ad Astra 看維度鎖（`kubejs/startup_scripts/eg_dimension_gates.js`）。

## 1. 盤點

先照 `/kubejs` 第 4 步裝好本機 server（要的是 `<WORK_DIR>/mods`），再跑：

```bash
python3 -I .claude/skills/loot-gate/audit_loot.py <WORK_DIR>/mods --mod <jar 名稱片段>
```

- `S` 行：結構和它的 `biomes`。`[OFF]` 代表 repo 已經關掉。
- `L` 行：箱子、考古戰利品表裡的高風險物品。`->表名` 是引用別的表（例如 Iron's 的墨水池），要再往下查那個表。`[OVERRIDDEN]` 代表 repo 已經覆寫。
- `M` 行：loot modifier 掛在哪些表上、塞進哪個表。**最容易漏的就是這種**：它不改原版的表，而是在箱子打開時附加，只看結構清單完全看不出來。`--items <regex>` 可以換成要找的物品。

腳本只抓直接寫在表裡的東西。漏抓的情況要自己讀檔：

- 用條件擋的：例如 `artifacts:artifact_rarity_adjusted_chance` 會讀 config。
- 寫在程式碼裡的：例如結構生成時放的實體、怪物戴的裝備。
- **pool 層的條件**：腳本只看 entry 權重，不看 pool 的 `conditions`。Artifacts 營地箱的寶物 pool 有 `random_chance` 0.3，只看權重會把附魔金蘋果算成 7.7%，實際是 2.3%（2026-12-09）。算機率前先看 pool 有沒有條件，再用探針抽樣對數字。
- **TaCZ 槍包的注入**：不是 Forge 的 loot modifier，而是槍包裡的 `data/<ns>/tacz_loot_injectors/*.json`（由 `tacz:loot_table_injector` 讀）。加新槍包時，要到 server 的 `tacz/` 底下另外找。

讀 jar 用 `python3 scripts/find_in_jars.py --show <路徑> --mod <mod>`。

對每個來源問四件事：

1. **在哪裡、第幾章到得了？** 結構的 biome tag 一路展開到原版的 tag（`#minecraft:is_overworld` 就是 Ch0）。
2. **給什麼？** 拿來跟這一章的關卡比：
   - 高級墨水、高品質捲軸
   - 獄髓、附魔金蘋果
   - 強力飾品
   - Boss 頭像（遺物鑑定所的抽獎券）
   - Boss 本身（例如地下墓穴裡的死者之王）
3. **前面還有幾道關？** 不只看維度鎖，也看 mod 自己的進度鎖和「打贏 Boss 才出現的箱子」。暮色森林就是不用擋的例子（2026-12-09）：`tfEnforcedProgression` 讓越強的箱子藏在越後面的 Boss 之後，`boss_drop_chests = true` 讓 Boss 的頭像裝在原地的箱子裡，看起來像箱子戰利品，其實是 Boss 掉落。
4. **跟公會的設計衝突嗎？** 例如鑑定所刻意不放永恆牛排，那殺牛也不該掉。設計來源看 `docs/PROGRESSION_OVERVIEW.md` 和 `05` §5。

整理成「來源／在哪／第幾章／問題」的表給 Project Maintainer，每個 mod 由 Yoi 決定要不要保留。不要自己決定把結構關掉。

## 2. 選做法

| 做法 | 什麼時候用 | 例子 |
| --- | --- | --- |
| A. mod 自己的 config | mod 有開關，而且開關涵蓋所有來源 | Artifacts：`config/artifacts/common.json5` |
| B. 關結構 | 結構本身就是問題：裡面有 Boss，或整個結構只為了一箱好東西 | Cataclysm 全關；Iron's 的地下墓穴、城塞 |
| C. 覆寫戰利品表 | 結構值得留給玩家探索，只是箱子太強 | Iron's 其他結構的箱子，以及它塞進遠古都市的東西 |

優先順序是 A → C → B。config 不用跟著 mod 升級重做；關結構會少掉探索內容，留到最後。

### A. Config

- 鍵名和預設值從 mod 第一次啟動產生的檔案讀（`<WORK_DIR>/config/`），或用 `find_in_jars.py --javap <config class>` 查，不要用 wiki。
- 整份複製進 repo 的 `config/`，只改要改的值，註解照原檔。
- **讀每個戰利品表的條件，確認開關真的涵蓋全部。** Artifacts 的 `artifactRarity` 管得到所有箱子注入，卻管不到寶箱怪（`artifacts:artifact` 表沒有那個條件），所以還要另外關 `mimicChance`。

### B. 關結構

看結構檔的 `biomes`：

- **指向 mod 自己的 tag**（`#<mod>:has_structure/...`）：在 `kubejs/data/<mod>/tags/worldgen/biome/...` 放 `{"replace": true, "values": []}`。
- **清空 tag 前，先確認程式碼有沒有拿同一個 tag 做別的事。** 反編譯 mod 的 tag 類別（例如 `IafBiomeTags`），找出誰引用它。Ice and Fire 的 `structure_gen/fire` 同時決定龍穴和火百合、龍骸骨的位置，清空會連百合和骸骨一起關掉（2026-12-09）。有別的用途時，改用下一條的覆寫結構檔。
- **直接寫生物群系，或借用原版的 tag**：清空原版 tag 會連原版結構一起關掉。例如 Iron's 的城塞用 `#minecraft:has_structure/bastion_remnant`，清空它堡壘遺跡也會消失。這種情況要覆寫結構檔本身，從 jar 複製原檔，只把 `biomes` 改成 `[]`。
- **不要用 structure set 的 `frequency: 0`**：`/locate` 會掃到超過 60 秒，被 watchdog 判定卡死，server 直接 crash（2026-12-09）。mod 自己的「生成機率」config 也一樣要先看實作：Ice and Fire 是在 `findGenerationPoint` 裡判斷機率，設 0 時 `/locate` 讓 server 卡約 40 秒。
- 也要看 mod 有沒有用 `forge/biome_modifier` 讓怪自然生成。要關的話，在同一個路徑放 `{"type": "forge:none"}`。
- 只對新生成的區塊有效。舊存檔裡已經生成的結構還在。

### C. 覆寫戰利品表

- **不要直接改被很多地方共用的表**，先 grep 誰引用它。Iron's 的 `reward_ink` 墨水池同時給地下墓穴的金庫和死者之王（Ch4 討伐令的獎勵），所以 repo 改的是引用它的箱子表，並另外做了只有普通、罕見墨水的 `egsf:iss/*` 池。
- 表多的話寫產生器，從 jar 讀原檔再改，放在 `scripts/build_<mod>_*.py`，附 `--check`。範本是 `scripts/build_iss_chest_loot.py`。升級 mod 時重跑就好，不要手改產生出來的檔案。
- 要擋 loot modifier 塞進原版箱子的東西時，覆寫它塞進去的那個表（`M` 行的 `inject=`），不要動原版的表。

每種做法都要在資料夾放一份 `README.md`：寫明關了什麼、為什麼、原本在哪、什麼時候決定的，以及要重新開放時刪哪個檔案。範例見 `kubejs/data/cataclysm/README.md`、`kubejs/data/irons_spellbooks/README.md`。

## 3. 驗證

1. 把 [`probe_loot.js`](probe_loot.js) 複製到 `kubejs/server_scripts/zz_probe_loot.js`。
2. 改檔案開頭的結構清單、戰利品表清單和要數的物品，`packwiz refresh` 後跑 smoke test。
3. 讀 `logs/kubejs/server.log` 的 `[probe]` 行：
   - 結構：關掉的結構 `biomes=0`，對照組（同 tag 的原版結構，或同一個 mod 沒關的結構）要大於 0。
   - 戰利品：用 `LootTable#getRandomItems` 抽樣，會跑 Forge 的 loot modifier，所以注入的東西也算得到。**一定要有一個保證會出目標物品的對照表**，全部是 0 不代表擋住了，可能只是探針數錯。
   - 有些 mod 的 loot entry 和 loot modifier 要找到玩家才會給東西。Apotheosis 的詞綴與寶石（`GemLootPoolEntry.findPlayer`）依序找 `THIS_ENTITY`、`KILLER_ENTITY` 等參數，沒有玩家就什麼都不給，連對照表也開出 0。這種情況用 `FakePlayerFactory.getMinecraft(level)` 塞進 `THIS_ENTITY`（2026-12-11 驗 Apotheosis Adventure 時踩到）。
4. 主世界的結構也可以用 RCON 的 `locate structure <id>` 確認，應該回「Could not find」。下界、終界要 `execute in`，不在白名單裡，改用探針。
5. 驗完刪掉探針，再 `packwiz refresh` 一次。

探針測不到的要在 PR 寫清楚：生成時才決定的機率（寶箱怪、怪物裝備）、需要玩家擊殺條件的實體掉落表，以及實際開出的捲軸法術稀有度。Iron's 的 `randomize_spell` 在探針裡不照 `quality` 和 `spell_filter` 運作：抽出來的捲軸全是 1 級、學派也是隨機的，連 jar 的原始表都一樣（2026-12-09 用 `ISpellContainer` 讀 NBT 確認）。捲軸只能驗「檔案裡的上限」，實際稀有度留給遊戲內測試。

## 4. 文件與 PR

- `COMPATIBILITY.md` 那個 mod 的條目：改了哪些值、原本的預設值、理由、決定日期。
- `CHANGELOG.md` 的 `Unreleased`：從玩家角度寫一句，例如「Artifacts 飾品現在只能從遺物鑑定所抽」。
- `PROGRESS.md` 的「結構與戰利品盤點」：勾掉這一項，把發現的新來源補進清單。
- PR 寫：每個來源原本在哪、第幾章到得了、怎麼擋、探針結果（含對照組），以及 client 測試步驟（`/locate`、開箱子）。
- 一個 mod 一個 PR。
