---
name: irons-spell
description: 處理 EG:SF 和 Iron's Spells 有關的內容時使用：用任務發法術捲軸、調整奧術師的法術進度、用 KubeJS Iron's Spells 註冊自訂法術（例如元素湧現），或在 script 裡直接施放 Iron's 的法術效果。內容包括查施法類型與目標、先用探針在遊戲裡試放、比對傷害數字，最後在本機 server 和遊戲內驗證。
---

# /irons-spell

和 Iron's Spells 有關的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，已驗證的語法與陷阱以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 為準。一般的 KubeJS 寫法照 [`/kubejs`](../kubejs/SKILL.md)，本 skill 只補充 Iron's 特有的部分。

版本基線：`irons_spellbooks-1.20.1-3.16.4`、`irons_spells_js-1.20.1-6.5-3.16-r3`（KubeJS Iron's Spells）。升級任一個之後，下面用到的類別與方法都要用 javap 重新確認。

## 1. 先查現況

- 法術進度：奧術師每章用任務發捲軸，不靠法術書的階級擋。用 `grep -rn 'createScroll' config/ftbquests/quests/chapters/*.snbt` 列出每章發了哪些法術。設計依據在 `03` §11.6。
- 墨水：稀有以上墨水的釀造配方被 `kubejs/server_scripts/eg_iss_gates.js` 移除了，改由 `eg_create_supply.js` 的 Create 攪拌和軍需處墨水櫃依章節供應。捲軸等級的上限在 `eg_scroll_training.js`（奧術鐵砧、捲軸撰寫台）。新內容不要繞過這兩條。
- 自訂法術：元素湧現（`eg_elemental_surge.js`）和 Ch6 Boss 法術焚城、震獄（`eg_boss_spells.js`）。兩者都是 `kubejs/startup_scripts/` 那支負責註冊，`kubejs/server_scripts/` 同名那支負責效果。新的法術照這個結構寫。
- 自己用 script 造成的傷害不會經過 Iron's 的傷害事件，章節懲罰要自己乘 `global.egSpellChapter(player, spellId)`，並把法術加進 `eg_weapon_penalty.js` 的 `WP_SPELL_CHAPTER`。
- 圖示放 `kubejs/assets/egsf/textures/gui/spell_icons/<id>.png`（16×16），用 `scripts/art/` 的 script 產生。

## 2. 決定做法

| 要做的事 | 做法 |
| --- | --- |
| 給玩家一個現成的法術 | 任務的 command reward 用 `createScroll <spell> <level>`，格式見 `VERIFIED_FORMATS.md`。不要手寫捲軸的 NBT |
| 新的職業技能或法術 | KubeJS Iron's Spells 在 startup script 註冊（`StartupEvents.registry('irons_spellbooks:spells')`）。**效果寫在 server script，用 `global.<函式>` 交給 startup 呼叫**，這樣改效果只要 `/reload`，不用重開遊戲 |
| 技能裡想要 Iron's 法術的特效或控場 | 在 server script 直接呼叫 `AbstractSpell.onCast`，見第 3 步 |

## 3. 在 script 裡施放 Iron's 的法術

先用 javap 查要用的法術（`python3 scripts/find_in_jars.py --javap io.redspace.ironsspellbooks.spells.<學派>.<名稱>Spell --mod irons_spellbooks --code`）：

- **`getCastType`**：`INSTANT`、`LONG`、`CONTINUOUS`。直接呼叫 `onCast` 會跳過讀條，所以 `LONG` 法術也會立刻生效，施法者不會被定住。`CONTINUOUS` 法術（例如火焰吐息）要一直引導，不適合拿來這樣用。
- **`onCast` 有沒有讀 `getAdditionalCastData()`**：有讀 `TargetEntityCastData` 的法術（例如連鎖閃電、烈陽射線）平常是在 `checkPreCastConditions` 裡，用施法者看著的方向決定目標。直接呼叫時要自己 `magic.setAdditionalCastData(new TargetEntityCastData(target))`，用完再 `resetAdditionalCastData()`。沒有目標的話，連鎖閃電什麼都不會做。
- **`getDamage`**：大多是 `0.5 × getSpellPower`，前期打不痛。要有感的傷害，用 `mob.attack(player.damageSources().magic(), 數值)` 自己補。

呼叫的寫法與理由都在 `eg_elemental_surge.js` 的 `surgeIronCast`，直接照抄：

- `SpellRegistry` 的 `getSpell` 是多載方法，要用簽名 `['getSpell(java.lang.String)']` 呼叫（`VERIFIED_FORMATS.md`）。
- `CastSource.COMMAND`。不要呼叫 `onServerCastComplete`，它會重設外層法術的施法狀態。
- 已經在遊戲內確認可以這樣用的法術（2026-12-08）：熱浪 `heat_surge`、冰霜波 `frostwave`、連鎖閃電 `chain_lightning`（要給目標）、烈陽射線 `sunbeam`（沒給目標就打在看著的位置）。

強度的算法跟 Iron's 一樣：`P = spell_power × <學派>_spell_power`（`surgePower`）。這樣對應學派的法袍就會強化對應的效果。

## 4. 先用探針試放，再寫正式版

Iron's 的 API 有沒有用，只能在遊戲裡看。新的法術或新的呼叫方式，**先用探針確認，再寫正式版**。

1. 把 [`probe_spell.js`](probe_spell.js) 複製到測試 server 的 `kubejs/server_scripts/`（`/smoke` 的 `WORK_DIR`），**不要放進 repo**。用 RCON 跑 `kubejs reload server_scripts`，確認 log 出現 `Loaded Java class`。
2. 請 Yoi 在聊天框打 `probe <法術> <等級>`。要給目標的法術用 `probe pre <法術> <等級>`，並請 Yoi 用準心對著靶子。
3. 用 RCON 在 Yoi 面前召喚不會動的靶子，打完再讀血量：

   ```
   summon minecraft:zombie <x> <y> <z> {NoAI:1b,PersistenceRequired:1b,Tags:["probe_target"],ArmorItems:[{},{},{},{id:"minecraft:leather_helmet",Count:1b}]}
   data get entity @e[tag=probe_target,limit=1,sort=nearest,x=<x>,y=<y>,z=<z>] Health
   ```

   - 殭屍要戴頭盔，白天才不會被燒死，傷害數字才乾淨。
   - 有對不死族的加成時，另外放幾隻 `minecraft:pillager` 當對照組。
   - 難度分級會拉高怪的血量，要先記下滿血是多少再算。
4. 每放一次，問 Yoi 三件事：看到什麼特效、有沒有被定住、動作列或聊天出現了什麼。結果整理成表格，貼在 PR。

## 5. 正式版與驗證

- 照 `/kubejs` 第 4 步在本機 server 載入，確認 `Loaded Java class` 和 `0 errors`。
- 遊戲內測試：
  - 用 `gamestage add <玩家> eg.class.arcanist` 設定職業，再請 Yoi 自己打 `/createScroll <法術> <等級>` 拿捲軸。捲軸放一次就會用掉，所以多拿幾張。
  - 隨機的效果（像元素湧現的元素）要一直放，直到每一種都出現過。冷卻期間就趁機讀靶子的血量。
- 法術的名稱和說明放在 `kubejs/assets/egsf/lang/`，這是 client 資源。Yoi 的 client 要匯入新的 `.mrpack` 才看得到新的文字。
- 改了 startup script（註冊、施法類型、冷卻、魔力）就要重開遊戲；只改 server script 的話 `/reload` 就好。
- 新確認的法術和寫法，補進本 skill 第 3 步的清單和 `VERIFIED_FORMATS.md`，並附上日期。
