# EG:SF Mod Integration Scope Review｜模組審核與需求方清單收束

Status: design source / expanded
Project: Expedition Guild: Stellar Frontier / 遠征公會：星界邊境
Last Updated: 2026-12-02
Use: Guide future mod candidate decisions through Chapter, Guild Tier, class role, player experience, and implementation risk.
Do Not Use For: Current installed mod inventory, compatibility truth, or final modpack release notes.

> Note:
> This is a design source document. It may describe intent, future plans, backlog ideas, or historical context.
> For current implementation state, check docs/PROGRESSION_OVERVIEW.md, CHANGELOG.md, active FTB Quests files, KubeJS, and packwiz metadata.

## 0. Summary

- EG:SF should not accept mods only because they are interesting, popular, or requested.
- Each mod must serve Chapter progression, Guild Tier, class identity, Boss Gate, Create logistics, Ad Astra progression, friend-facing value, or backlog purpose.
- Inventory-first means scanning current installed mods and existing project files before adding anything.
- Experience-filter means judging the player experience and design risks, not only technical installability.
- This document is a design evaluation layer and does not replace compatibility notes, mod lists, release notes, or packwiz metadata.

## 1. Design Scope

- This file guides future mod candidate review.
- It should help decide whether a mod is mainline, side content, preview content, backlog, deferred, rejected, or post-endgame only.
- It should not be used as the installed mod list.
- It should not be used as compatibility truth.
- Current installed state must be checked through packwiz metadata, release notes, and current repo files.

## 2. Review Rules

- A mod should not be added without a clear design role.
- Every accepted mod should answer:
  - Which Chapter or Guild Tier does it serve?
  - Which player experience does it improve?
  - Which class, guild function, or progression gate does it support?
  - Does it overlap with an installed system?
  - Does it require quest, config, KubeJS, loot, recipe, or balance work?
  - Can it be tested in a small batch?
- If a mod has no clear role, put it in candidate/backlog instead of installing immediately.

## 3. Inventory-first Workflow

1. Scan repo state.
2. Scan packwiz mod list and metadata.
3. Scan current FTB Quests structure.
4. Scan KubeJS / GameStages / config support.
5. Classify existing systems.
6. Identify actual gaps.
7. Only add mods that fill a gap or improve a defined experience.
8. Install in small batches with launch, log, and manual tests.
9. Commit each safe batch separately after verification.

This prevents installing duplicate or conflicting systems before understanding the current pack.

## 4. Experience-filter

Judge what player experience a mod creates.

Good candidates can strengthen:

- Guild cooperation.
- Class identity.
- Boss Gate progression.
- Defense / invasion pressure.
- Create logistics.
- Ad Astra progression.
- Weapon evolution.
- Artifacts / curios / loot excitement.
- Life/base content.
- Friend-facing fun.
- Postgame goals.

Risky candidates may:

- Let one player push progression alone.
- Make Gunner dominate Vanguard and Arcanist.
- Make Arcanist become all-purpose too early.
- Let automation, pets, turrets, or summons replace players.
- Skip Boss Gates.
- Make Create or Ad Astra irrelevant.
- Turn the pack into a generic mixed pack.
- Overload quests with checklist hell.

## 5. Accepted / Candidate Directions

These are design directions, not installed-mod truth.

Examples of accepted or candidate directions:

- Lootr for multiplayer-friendly independent loot.
- Simply Swords for Vanguard weapon variety preview.
- Artifacts / Curios for exploration rewards and build variety.
- Macaw series for guild base-life and building feel.
- Twilight Forest as side expedition, not main progression replacement.
- Terramity base mod as side abnormal/calamity-style content, no addon in first version.
- Touhou Little Maid as friend-facing life/support side content, not a fourth class.
- Farmer's Delight with limited addons for guild food/supply.
- Refined Storage as later-friendly digital storage direction if needed.
- Ad Astra structure addons as space exploration enhancement if compatible.
- SlashBlade as optional test branch if it does not dominate Vanguard.

Actual implementation must be verified through current packwiz state and release notes.

## 6. Deferred / Rejected Directions

Deferred or rejected directions can change only after explicit review.

Examples:

- Create 版本：v0.8.x 已整包遷移到 Create 6.x（2026-07-08，與 Ad Astra `1.15.20` 一起升級），不要降回 `0.5.1j`。目前版本以 packwiz metadata 為準，遷移原因見 `docs/operations/COMPATIBILITY.md` 的「Create／Ad Astra 歷史相容性紀錄」。
- Fabric / NeoForge / Minecraft 1.21.x versions: do not use for this pack baseline.
- Mekanism / MekaSuit: rejected for current direction because it risks turning EG:SF into a large tech pack.
- AE2 and large AE2 addon stacks: rejected/deferred; avoid overlapping digital storage complexity.
- Alex's Mobs: deferred/rejected for first version unless a future review reopens it.
- Large Delight addon stacks: rejected; use limited selection only.
- Terramity addons: do not add in first version.
- Botania: deferred to later v1.0+ review.
- Forbidden & Arcanus deep integration: deferred to later magic/forbidden material planning.
- TaCZ full Gunner system: not all at once in v0.8.x; stage as technical test and later class work.
- Iron's Spells full Arcanist system: stage as technical test and later class work.

Do not convert deferred items into implementation tasks without a new review.

## 7. Boss / Monster / Dimension Candidates

- Boss and monster mods should serve staged campaign beats, not random difficulty spikes.
- Cataclysm-style content is better suited to endgame/calamity roles.
- Mowzie's Mobs / Meet Your Fight / Bosses of Mass Destruction-style content can serve high-quality boss or certification encounters if compatible.
- Born in Chaos / Mutant Monsters / The Graveyard-style content can serve monster pool, invasion, or side dungeon roles if controlled.
- Twilight Forest should remain side expedition / sample recovery / training ground, not full mainline takeover.
- Ice and Fire-style dragon content, if used later, should be Dragon Disaster event content with controlled generation and griefing.
- Boss/dimension additions require worldgen, spawn, loot, quest, and manual test planning.

## 8. Logistics / Farming / Storage / Transport Candidates

- Logistics systems should support guild progression without replacing player roles.
- Farmer's Delight should serve guild food, expedition meals, and defense/Boss prep supplies.
- Mystical Agriculture, if used, must be gated and should not farm Boss, dragonsteel, Allthemodium, Avaritia, or other gate-breaking materials freely.
- Storage should stay understandable and avoid overlapping full digital systems.
- Create trains, Waystones, aircraft, ships, rockets, and later Tempad / space elevator-style transport should be staged.
- Avoid early unrestricted flight or teleportation that trivializes exploration and Ad Astra progression.

## 9. Life / Friend-facing Content Candidates

- Life/base content can improve retention and friend engagement.
- Touhou Little Maid should be framed as life/support side content, not a fourth class or auto-combat army.
- Macaw/building content can support guild base identity, dorms, outposts, and building motivation.
- Artifacts, curios, trophies, and loot hall concepts can support collection and identity.
- Friend-facing content should not replace core progression or automate the main combat loop.

## 10. Risk Controls

- Use small batches.
- Separate high-risk mods from each other.
- After each batch:
  - Check packwiz list.
  - Inspect changed metadata.
  - Launch test.
  - Check JEI/creative where relevant.
  - Check latest.log for errors.
  - Manually test major interactions.
  - Commit only after verification.
- Avoid mixing:
  - Worldgen + combat + KubeJS + quest rewrite in one batch.
  - TaCZ + Iron's + full class system in one batch.
  - Storage overhaul + logistics overhaul + Ad Astra gates in one batch.
  - Boss mods + invasion mods + loot rewrite in one batch.
- Design docs may propose directions, but implementation must stay batch-based and testable.

## 11. Future Use

- Use this file before deciding whether to add a mod.
- Use it to classify candidates as mainline, side content, preview, backlog, deferred, rejected, or post-endgame only.
- Use it with `docs/PROGRESSION_OVERVIEW.md`, `docs/operations/COMPATIBILITY.md`, `CHANGELOG.md`, and packwiz metadata.
- Do not use it as installed-mod truth.
- Do not use it as a substitute for compatibility checks or release notes.

## 12. 候選與決定紀錄（2026-12-02）

這一節記錄 Project Maintainer（Yoi）提出的候選 mod，以及已經做出的決定，避免之後重複提案或重複評估。這裡的「候選」不代表已核准安裝：加入前仍要走 `/add-mod` 第 1 步的角色審核，並以 packwiz metadata 為安裝真相。版本資訊是 2026-12-02 查詢的結果，安裝前要重新確認。

### 12.1 已決定

| Mod | 決定 | 理由 |
| --- | --- | --- |
| Simply Swords、Better Combat | 已安裝 | Vanguard 前期武器與連擊動作 |
| Tetra | 拒絕 | 跟 Simply Swords 重疊，都是前期武器系統 |
| Marium's Soulslike Weaponry | 拒絕 | 不符合 Project Maintainer 的偏好 |
| Epic Fight 與它的附加 mod（例如 Epic Fight Skill - Iron's Spells） | 拒絕 | 跟 Better Combat 都會接管近戰動畫與戰鬥系統，只能二選一；已選 Better Combat |
| Aggro mod（Aggro Doll 等） | 拒絕 | 改用 KubeJS 戰吼（`kubejs/server_scripts/eg_vanguard_war_cry.js`），跟職業 stage 綁在一起 |
| Create Big Cannons | 延後 | 等 `v1.0.0-rc1` 測完再加，先強化三職業 |
| Apotheosis | 評估中，建議 1.0 之後 | 本體的詞綴不會套用到 TaCZ 的槍。Apotheosis Modern Ragnarok: Zero 可以補上，而且 `8.0.0`（2026-11-07）已支援 TaCZ `1.2.0`、搭配 Apotheosis `7.4.8`，但它可能只在 CurseForge，要確認第三方下載。Apotheosis 會改整包的掉落、附魔與生怪籠，影響很大。還要確認 Apothic Attributes 能不能跟 AttributeFix 並存。設計對話的決定是「Apotheosis 附屬只加 1 個」，這一個就是 Modern Ragnarok |
| Cataclysm、Celestisynth、Re:Avaritia | 方向已定 | Vanguard 中期、後期、大後期的武器來源，見 `03` 的 Vanguard 成長路線 |
| Yes Steve Model | 拒絕 | 官方說明不支援 macOS，會變成玩家進伺服器的門檻。玩家外觀改用 Customizable Player Models（可選）或職業裝備、飾品處理 |
| Mahou Tsukai、Malum、Eidolon、Hexerei | 暫不加入 | 魔法 mod 太多會讓 Arcanist 變成全能職業，也會讓任務與玩家理解負擔爆炸。Mahou Tsukai 最多放後終局 |
| Mystical Agradditions | 暫不加入 | 會讓 Mystical Agriculture 種出關卡材料 |
| Valkyrien Skies、Eureka | 第一版不加 | 飛艇可能搬走整座基地，也太早提供飛行 |
| Arcane Vortex | 拒絕（2026-12-05，看的是 `0.7.10` Alpha） | 以特效為主的武器、飾品 mod，但附帶會破壞進度的系統：Genesis Core 可以把物品複製 16 份、自帶全域商店與錢包、有可自訂攻擊力與強制飛行的神器，翅膀用原版材料就能合成（最便宜的只要泥土加史萊姆球）。不服務任何職業，自己做了一套飾品欄，跟 Curios 重疊。jar 有 33 MB、209 個 shader，對 Windows 內顯風險高，正式版還留著開發用物品。用 KubeJS 一個一個關掉的維護成本太高。判斷來自 jar 的語言檔與配方，沒有實際進遊戲。只有在 Ch10–11 做神裝時，才用當時的版本重新評估 |
| MineColonies | 延後 | 第一版先不做公會城市化；Modrinth 上也沒有 1.20.1 Forge 版 |
| Farmer's Delight 附加 mod | 只選 3 個 | 避免大量 Delight 附加 mod；候選見 §12.4 |

#### 已取代的決定

下面是設計對話裡做過、但後來被實作推翻的決定。保留在這裡，避免有人讀到舊對話後又照做。

| 舊決定 | 現況 | 原因 |
| --- | --- | --- |
| Create 鎖在 `1.20.1-0.5.1.j` 並 pin，不使用 Create 6 | 已整包遷移到 Create 6.x | 2026-07-08 跟 Ad Astra `1.15.20` 一起升級；不要降回去，見 §6 與 `COMPATIBILITY.md` |
| 守城用 Defend Your Base、The Hordes、Wave Defense、Base Raid + Illager Invasion | 改用 Invasion-Mod (Fork) | Ch4 守城以 Nexus 波次為核心，已實作 |
| TaCZ 在 v0.8.2、Iron's Spells 在 v0.8.1 做技術測試 | 兩者都已在 `v0.9.0` 成為 Gunner、Arcanist 的基礎 | 時程已完成 |

工具類（不是 mod，記錄評估結果）：`dcd887/mc-modpack-mcp`、`dcd887/minecraft-mcp-server`、`justinscott12/modrinth-mcp`、`chouzz/minecraft-mod-dev`、`OGMatrix/mcmodding-mcp`、`Riloox/minecraft-mod-builder`、`cuspymd/mcp-server-mod` 都不採用。它們大多針對 Fabric/NeoForge 的 mod 開發或較新的 Minecraft 版本；產生 SNBT/KubeJS 的工具沒有語法來源，違反 `AGENTS.md` 規則 3；repo 已有 `/quest`、`/kubejs`、`/smoke` 處理同樣的事。

### 12.2 候選清單

時程建議由 Agent 提出，Project Maintainer 決定。`v1.0.0` 的範圍是 Ch0–5，所以大部分候選建議放到 1.0 之後。

| Mod | 1.20.1 Forge 版本（來源） | 可能的角色 | 時程建議 | 注意事項 |
| --- | --- | --- | --- | --- |
| Aggro Indicator | `1.1.5`（Modrinth） | 怪物鎖定玩家時頭上出現提示，讓 Vanguard 看得到戰吼有沒有拉到 | v1.0 可加 | client-only，風險低 |
| Mowzie's Mobs | `1.8.2`（Modrinth） | 中期 Boss 與菁英怪 | 1.0 後，Ch6 起 | Boss 候選見 §12.3 |
| Meet Your Fight | `1.6.2`（Modrinth） | Boss 認證戰 | 1.0 後 | Boss 候選見 §12.3 |
| Bosses of Mass Destruction | `1.1.2`（CurseForge，非官方 Forge 移植，2024-01） | 後期 Boss | 1.0 後 | 1.20.1 版已停更；需要 CerbonsApi |
| Progressive Bosses | `4.3.12`（Modrinth） | 讓原版 Boss 隨擊殺次數變強 | 待討論 | 主線 Boss 不是原版 Boss，作用有限 |
| Born in Chaos | `1.7.5`（Modrinth） | 怪物池、Invasion 波次、支線地城 | 1.0 後 | 要控制生成，避免前期難度暴增 |
| Mutant Monsters | `8.0.8`（Modrinth，2025-11） | 菁英怪 | 1.0 後 | 同上 |
| The Graveyard | `3.1`（CurseForge／Modrinth，2024-02） | 墓地結構與不死生物 | 1.0 後 | Forge 支援到 1.20.1 為止；需要 GeckoLib |
| Goety | `2.5.61.1`（Modrinth） | 死靈魔法與 Boss | 待討論 | 會成為第二套魔法系統，跟 Iron's Spells 的 Arcanist 重疊 |
| Create: Alloyed | `2.1.0`（Modrinth，beta） | 鋼與青銅，Create 後勤材料 | 1.0 後 | 作者不再更新 1.20.1 |
| Create: Steam 'n' Rails | `1.7.3`（Modrinth） | Create 火車擴充，公會據點之間的後勤 | 1.0 後 | 要確認跟 Create 6.0.8 相容 |
| Ad Astra 附加 mod（例如 Giselle Addon） | `6.20`（Modrinth） | 星界遠征擴充 | 1.0 後，Ch7 起 | 要確認對應的 Ad Astra `1.15.20` |
| Mystical Agriculture | `7.0.24`（Modrinth） | 資源農場 | 1.0 後 | §8：要設門檻，不能種出 Boss、龍鋼、Avaritia 等關卡材料 |
| Paragliders | `20.1.3`（Modrinth，2025-07） | 探索用滑翔 | 1.0 後 | §8：避免太早無限制飛行 |
| Small Ships | `2.0.2`（Modrinth） | 海上遠征 | 1.0 後 | 同上，屬於交通分級的一環 |
| Immersive Aircraft | `1.5.0`（Modrinth） | 飛機 | 1.0 後，晚期 | 同上，太早出現會讓探索與 Ad Astra 失去意義 |
| Tempad | `2.3.4`（Modrinth，2024-07） | 傳送 | 1.0 後，晚期 | 同上；已有 Waystones |
| Botania | `1.20.1-456`（Modrinth） | 自然魔法與自動化 | 1.0 後 | §6 原本就延後到 v1.0+ 再審 |
| Touhou Little Maid | `1.5.3`（Modrinth） | 生活與後勤支援 | 1.0 後 | §9：只當生活支線，不是第四職業或自動戰鬥部隊 |
| SlashBlade: Resharped | `1.9.6x`（CurseForge） | 拔刀劍 | 待討論 | 有自己的一套近戰系統，可能跟 Better Combat 或 Vanguard 四階路線衝突 |
| Refined Storage | `1.12.4`（Modrinth，2023-11） | 數位倉儲 | 1.0 後 | 已有 Sophisticated Storage；§6 為了避免數位倉儲重疊而拒絕 AE2 |

### 12.4 設計對話裡的其他候選

Project Maintainer 在 ChatGPT 的設計對話中討論過下面這些 mod，2026-12-02 整理進來。「定位」是當時討論出的角色，不代表已核准。版本欄寫「CurseForge？」的，是 Modrinth 上找不到 1.20.1 Forge 版，安裝前要確認來源與第三方下載。

**裝備成長與職業**

| Mod | 1.20.1 Forge 版本 | 定位 | 注意事項 |
| --- | --- | --- | --- |
| Lukas' Weapon Leveling | `3.2.0`（Modrinth） | 武器與盔甲的使用熟練度 | 中期成長系統 |
| TACZ Weapon Leveling Updated | CurseForge？ | 讓 TaCZ 的槍也吃 Weapon Leveling | 依賴上一列 |
| Apotheosis Modern Ragnarok: Zero | `8.0.0`（CurseForge？） | 讓 TaCZ 的槍吃 Apotheosis 詞條與寶石 | 見 §12.1 的 Apotheosis |
| Epic Knights | `10.15`（Modrinth） | Vanguard 的盔甲、盾牌與武器 | 可選；跟 Simply Swords 部分重疊 |
| Silent Gear | `3.6.7`（Modrinth） | 公會制式裝備、工程製裝、副武器，零件綁 Create 加工 | 不能取代 Simply Swords 或 Celestisynth 成為最強近戰 |
| Allthemodium | `3.0.1`（Modrinth） | 只當材料：Celestisynth 終局基底、太空電梯框架、神格化兵裝材料 | 不開它的工具與武器線；礦不能隨便挖 |
| L2 Artifacts | `2.4.28`（Modrinth） | 職業 Build 與 Boss 掉落遺物，Ch3 起分章節開放 | 已有 Artifacts；Curios 槽位要分階段開（前期 2–3，終局最多約 8） |
| Enigmatic Legacy | `2.30.1`（Modrinth，2024-08） | 禁忌遺物、終局神秘線 | `09` Seven Curses 提案的前提；不能前期亂掉落 |
| Relics | `0.8.0.13`（Modrinth） | 遺物 | 跟 Artifacts、L2 Artifacts 重疊，三選一或二選一 |
| Item Borders | `1.2.2`（Modrinth，2024-11） | 物品欄格子依稀有度顯示外框，搭配已安裝的 Legendary Tooltips | client-only；只給主武器、Boss 掉落、進化武器、神器 |
| Customizable Player Models | `0.6.27a`（Modrinth） | Yes Steve Model 的替代 | 可選，不放主包 |
| Cosmetic Armor Reworked | `1.20.1-v1a`（CurseForge 237307） | 職業外觀 | 2026-12-05 已加入；裝飾欄只有外觀、沒有數值，死亡時保留 |
| Origins | `1.10.0.9`（Modrinth，2024-05） | 職業被動能力外殼 | 不能當職業系統的真相來源；職業以 GameStages 為準 |
| Palladium | `4.5.10`（Modrinth） | 主動技能、終局技能、連攜技 | 已有 KubeJS 戰吼的做法，先比較兩者 |
| Pufferfish's Skills | CurseForge？ | 技能樹 | 可選 |
| ItemStages | `8.0.3`（Modrinth） | 高階裝備依職業鎖定 | 跟 GameStages 同作者 |
| In Control | `9.5.1`（Modrinth） | 依進度調整怪物生成，可用於 Guild Threat | |

**魔法**

| Mod | 1.20.1 Forge 版本 | 定位 | 注意事項 |
| --- | --- | --- | --- |
| Alshanex's Familiars | CurseForge？ | Arcanist 使魔，補前期弱感 | 對話建議的第一個魔法擴充 |
| T.O Magic 'n Extras、Geomancy+ | CurseForge？ | Iron's Spells 擴充，二選一 | |
| Ars Nouveau | `4.12.7`（Modrinth） | 魔法工程、自訂法術、儀式 | 1.0 之後；太早加會讓 Arcanist 變全能 |
| Ars Elemental | CurseForge？ | Ars 的元素分化 | 依賴 Ars Nouveau |
| Ars 'n Spells | `3.3.5`（Modrinth） | Ars Nouveau 與 Iron's Spells 的橋接 | 依賴兩者 |
| Occultism | `1.158.0`（Modrinth） | 黑魔法、召喚、儀式支線 | 1.0 之後 |
| Forbidden & Arcanus | `2.2.6`（Modrinth，2024-03） | 禁忌材料、高階兵裝核心 | 1.0 之後；Create 只做半加工，保留它自己的儀式與鍛造 |

**據點、倉儲與防禦**

| Mod | 1.20.1 Forge 版本 | 定位 | 注意事項 |
| --- | --- | --- | --- |
| Tom's Simple Storage | `1.7.1`（Modrinth） | 前中期的簡易倉儲終端 | 後期再接 Refined Storage；不要同時加 AE2 |
| Storage Drawers | `12.15.1`（Modrinth） | 實體倉儲 | 跟已安裝的 Sophisticated Storage 重疊 |
| Create: Enhanced Schematicannon | `1.0.3`（Modrinth） | 星界前哨站藍圖部署 | 只部署副據點，不搬主基地、公會核心與大工廠 |
| Prefab、Capsule | `1.10.0.2`、`8.0.251`（Modrinth） | 小型據點與補給部署 | 同上 |
| Structurize | CurseForge？ | 開發者與管理員的藍圖工具 | 不給玩家用 |
| Silence's Turrets、Warlery's HQ、Advanced Tower Defense | Silence's Turrets：CurseForge？；另外兩個未查 | 守城砲台 | 砲台強在守城，不能秒殺單體 Boss；要吃彈藥與維修 |
| Create Crafts & Additions | `1.3.3`（Modrinth） | Create 電力 | |
| Create Slice & Dice | `3.6.0`（Modrinth） | Create 自動料理 | 可接 Farmer's Delight 補給 |

**後勤、探索與生活**

| Mod | 1.20.1 Forge 版本 | 定位 | 注意事項 |
| --- | --- | --- | --- |
| Delightful Creators | `1.1.9`（Modrinth） | Create 料理整合 | Delight 附加 mod 候選（只選 3 個） |
| Soldier's Delight | `1.2`（Modrinth） | 守城軍糧 | 同上 |
| Rationcraft | `1.3.7`（Modrinth） | 遠征口糧 | 同上 |
| Ars Delight（Ars Nouveau's Flavors & Delight） | `1.2.2`（Modrinth） | 魔法料理 | 同上；依賴 Ars Nouveau |
| Aquamirae | `7.1.14`（Modrinth） | 冰海支線，可接冰龍鋼與魔法 | 尚未定案 |
| Blue Skies | `1.3.31`（Modrinth，2024-01） | 維度支線 | 第一版暫緩 |
| Ad Astra 結構附加 mod（例如 Ad Astra: More Structures） | `1.0.2`（Modrinth） | 星球探索內容 | 設計對話決定加入；要確認對應的 Ad Astra 版本 |
| Terralith、Towns and Towers、When Dungeons Arise | 有 1.20.1 Forge 版（Modrinth） | 世界生成與結構 | 世界生成 mod 一定要開新世界測試 |
| Supplementaries、Chipped | 有 1.20.1 Forge 版（Modrinth） | 建築與生活 | |

### 12.3 範圍提醒

這份清單加上已安裝的 63 個 mod，數量已經接近 kitchen-sink pack，而 EG:SF 的主角是戰役結構（`AGENTS.md`）。建議依下面的原則挑選：

- **Boss 與怪物：** Mowzie's Mobs、Meet Your Fight、Bosses of Mass Destruction、Cataclysm、Born in Chaos、Mutant Monsters、The Graveyard、Goety 的數量比 Ch6–11 的章節還多。每一章先決定需要哪一隻 Boss，再挑 mod，不要整個 mod 一起加。
- **交通：** Paragliders、Small Ships、Immersive Aircraft、Tempad、Steam 'n' Rails 要排成分級（例如滑翔 → 船 → 火車 → 飛機 → 傳送），每一級綁一個章節門檻。
- **近戰：** SlashBlade 要先決定它跟 Vanguard 四階路線的關係，再決定要不要加。
- **遺物與倉儲：** Artifacts（已安裝）、L2 Artifacts、Relics、Enigmatic Legacy 都是飾品或遺物；Sophisticated Storage（已安裝）、Tom's Simple Storage、Storage Drawers、Refined Storage 都是倉儲。同類只挑真的有不同定位的。
- **魔法：** 設計對話建議的順序是 Familiars → T.O Magic 或 Geomancy+ 二選一 → 1.0 之後再考慮 Ars Nouveau、Occultism、Forbidden & Arcanus。
- 一次一批，依 §10 分開高風險的組合。
