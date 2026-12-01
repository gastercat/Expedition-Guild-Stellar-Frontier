# EG:SF Mod Integration Scope Review｜模組審核與需求方清單收束

Status: design source / expanded
Project: Expedition Guild: Stellar Frontier / 遠征公會：星界邊境
Last Updated: 2026-12-02
Use: Guide future mod candidate decisions through Chapter, Guild Tier, class role, player experience, and implementation risk.
Do Not Use For: Current installed mod inventory, compatibility truth, or final modpack release notes.

> Note:
> This is a design source document. It may describe intent, future plans, backlog ideas, or historical context.
> For current implementation state, check docs/PROGRESSION_OVERVIEW.md, docs/releases/, active FTB Quests files, KubeJS, and packwiz metadata.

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
- Use it with `docs/PROGRESSION_OVERVIEW.md`, `docs/operations/COMPATIBILITY.md`, `docs/archive/planning/MODLIST.md`, `docs/releases/`, and packwiz metadata.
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
| Apotheosis | 評估中 | 詞綴不會套用到 TaCZ 的槍，加入會讓 Gunner 吃虧；另外要確認 Apothic Attributes 能不能跟 AttributeFix 並存 |
| Cataclysm、Celestisynth、Re:Avaritia | 方向已定 | Vanguard 中期、後期、大後期的武器來源，見 `03` 的 Vanguard 成長路線 |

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

### 12.3 範圍提醒

這份清單加上已安裝的 63 個 mod，數量已經接近 kitchen-sink pack，而 EG:SF 的主角是戰役結構（`AGENTS.md`）。建議依下面的原則挑選：

- **Boss 與怪物：** Mowzie's Mobs、Meet Your Fight、Bosses of Mass Destruction、Cataclysm、Born in Chaos、Mutant Monsters、The Graveyard、Goety 的數量比 Ch6–11 的章節還多。每一章先決定需要哪一隻 Boss，再挑 mod，不要整個 mod 一起加。
- **交通：** Paragliders、Small Ships、Immersive Aircraft、Tempad、Steam 'n' Rails 要排成分級（例如滑翔 → 船 → 火車 → 飛機 → 傳送），每一級綁一個章節門檻。
- **近戰：** SlashBlade 要先決定它跟 Vanguard 四階路線的關係，再決定要不要加。
- 一次一批，依 §10 分開高風險的組合。
