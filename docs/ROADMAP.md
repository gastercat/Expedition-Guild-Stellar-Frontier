# Expedition Guild: Stellar Frontier Roadmap

## Purpose

This roadmap records planned direction for Expedition Guild: Stellar Frontier.
It is not a guarantee that every listed feature will be implemented.

Every feature must still pass Inventory-first and Experience-filter review before
implementation. The project should continue to ask what files, mods, formats, and
tested workflows already exist, and what player experience the change creates for
the expedition guild campaign.

## Current baseline

- 目前 release 為 `v0.8.2-vertical-slice`（GitHub pre-release，runtime 測試 `PARTIAL`）；目前狀態與允許的任務以 [`PROGRESS.md`](../PROGRESS.md) 為準。
- v0.7.x 建立了 Chapter 0-11 gate skeleton、FTB Quests MVP gates、GameStages reward checks 與繁中玩家文件；v0.8.x 加入朋友預覽內容並 polish Chapter 0／1。
- 2026-11-29 決定：方向改為「先讓 Ch0–3 一個晚上玩得完」，再擴充職業。下一個 release 是 `v0.8.2`（Ch0–3 垂直切片給朋友玩），之後直接進 `v0.9.0`；原本 v0.8.x 的 Lightweight Guild Systems 延後。
- 2026-11-29 決定：`v0.8.2` 是最後一個朋友測試版，之後直接開發到正式版 `v1.0.0`。`v0.9.0` 只當開發里程碑，不另外發佈。正式版前保留一次 RC 外部測試，見 v1.0.0 段落。
- Release notes are stored in `docs/releases/`.

## v0.8.0 Friends Content Preview

Candidate content layers:

- Twilight Forest
- Terramity
- Touhou Little Maid
- Macaw series / furniture and building content
- Lootr
- Dungeon Crawl
- Simply Swords
- Artifacts

Design intent:

- More exploration, combat, base life, collectible gear, multiplayer loot feel,
  and friend-visible content.
- Do not treat this as a blind install-all pass.
- Start with low-risk mod install verification, JEI scan, FTB Quest
  introductions, and player-facing documentation.

## v0.8.2 Ch0–3 Vertical Slice

- 目標：一群朋友在一個晚上從出生點玩到擊敗 Naga。
- 內容：Vanguard／Gunner 兩職業（起始裝備、被動加成、Gunner 箭矢傷害 ×1.25）、Naga 作為第一個 Boss、Ch0–3 任務文案改寫、試驗假人（MmmMmmMmmMmm）、Ch4–11 標為【預告】。
- 已於 2026-11-29 發佈，之後不再收集朋友回饋；本版未涵蓋的多人、Windows 與完整路線測試改到 v1.0.0 RC。

## Deferred: Lightweight Guild Systems（原 v0.8.x）

2026-11-29 延後：垂直切片取代了這一批的目標，等 v0.9.0 之後再評估要不要做。


- Guild Research Codex
- Guild Logistics Facilities
- Maid / Relic Companion / Class Assistant
- Guild Loot Hall

MVP rule:

- Start with FTB Quests text/checkmark/item tasks.
- No real skill XP, pets, minions, auction/economy, complex KubeJS, recipes,
  loot, or new systems without explicit approval.
- 之後接在 Chapter 1 公會據點／早期進度附近，不另開新章節；第一版 MVP 不使用 KubeJS、GameStages、配方或 loot 變更，也不加新 mod，不動 Chapter 3／4／5／9／10／11（移自舊版 `SKILL.md` 的 v0.8.x Backlog）。

## v0.9.0 Class Identity Expansion

2026-11-29 達成（#41 TaCZ、#43 Iron's Spells、#44 Vanguard 武器選擇與荊棘吊墜），不另外發佈。

預計分成三個 PR：

1. TaCZ 給 Gunner：決定子彈來源；Gunner 目前的傷害加成作用在箭上（`kubejs/server_scripts/eg_gunner_arrows.js`），子彈不會套用，要另外處理。重新評估 Naga 難度。
2. Iron's Spells & Spellbooks 給 Arcanist：Arcanist 回到 Ch1 職業登記與 Ch3 演習。
3. Vanguard 武器特色：先用任務與獎勵表現。

Planned direction:

- TaCZ as Gunner foundation.
- Iron's Spells & Spellbooks as Arcanist foundation.
- Vanguard weapon identity through melee weapons, artifacts, and later boss
  materials.
- Do not rush full balancing.
- Start with install verification, JEI/item ID scan, basic starter quests, role
  identity, and safe availability.

### 開發節奏（移自舊版 `SKILL.md` 的 Roadmap Memory）

Gunner／TaCZ：

- 不要一次完成完整平衡、彈藥經濟、武器進度或大型 KubeJS logic。
- 早期階段聚焦安裝驗證、JEI／item id 掃描、基本武器取得、簡單的 FTB Quests 介紹，先不做完整 Boss 平衡。
- Gunner 的強項是守城、遠程支援、清怪與遠征安全，不是單體秒殺 Boss。

Arcanist／Iron's Spells & Spellbooks：

- 早期法術可能偏弱，需要用任務、入門引導與之後的 addon／平衡 review 支撐成長感。
- 不要太早解鎖高階法術、墨水或後期魔法材料。
- 早期階段聚焦入門法術的職業識別、Arcanist 定位說明與支援／控場／功能 fantasy，先不做完整魔法平衡。
- Arcanist 的強項是 AOE、控場、治療／支援、召喚與功能解法。

魔法後端決策：

- Botania 延後到 v1.0.x 以後；v0.8.x／v0.9.x 規劃不加入 Botania，除非另有明確指示。
- Forbidden & Arcanus 是之後禁忌材料／儀式風格的候選。若之後整合，優先以 Create 半加工作為前置條件，同時保留 F&A 的儀式特色。

## v1.0.0 Campaign Coherence

2026-11-29 決定的範圍：v1.0.0 是「Ch0–5 小而完整」的戰役，以 Ice and Fire 的龍作為結局。Ch6–11（中階裝備、Ad Astra 星界遠征、職業融合、終局與後終局）留到 1.0 之後。2026-12-04 決定 v1.0.0 先隱藏這六章的【預告】任務（`always_invisible: true`），等內容做出來再重新開放。

戰役節奏：

| 章節 | v1.0.0 內容 | Boss |
| --- | --- | --- |
| Ch0–3 | 已完成的垂直切片：入會、三職業登記、Create 基礎後勤、討伐 Naga | Twilight Forest 的 Naga |
| Ch4 守城 | 由骨架做成可遊玩內容，讓 Gunner 的守城定位有舞台 | Iron's Spells 的死者之王（2026-12-04 決定，入侵第五波由 KubeJS 召喚），帶 3 隻 Yoi 自製 Creeper Artillery 的 Creeper Gunner 當砲兵 |
| Ch5 災變與龍 | 由「災變前兆」改為 v1.0.0 的結局章節，最後討伐一條龍 | Ice and Fire 的龍 |

Boss 來源：Ch3 之後各章混用不同 mod 的 Boss，每個 Boss 加入前先確認生成方式、難度與是否有 `forge:bosses` 標籤。

龍的來源：使用 IceAndFire Community Edition（`iceandfire-ce`，Modrinth 最新 1.20.1 Forge 版 `1.2.7`，2026-07-18，release，LGPL-3.0，必要相依 Jupiter 與 Uranus）。原版 Ice and Fire 在 1.20.1 只有 2024-08 的 `2.1.13-beta-5`，已停止更新，不使用。

加入 Ice and Fire CE 時要先處理：

- 龍穴與龍會自然生成，成年火龍會燒毀方塊。要用設定降低生成率或避開玩家據點，讓玩家在 Ch5 才有準備地遇到龍。
- 龍的實體與 AI 很重，可能加重 `EGSF-v0.8.1-Render-Native-Crash` 的風險，RC 的 Windows 測試要特別注意。
- 它也會加入海妖、蛇髮女妖、獨眼巨人等生物與結構，可以作為 Ch4 的 Boss 候選，但也會讓前期世界更危險。

預計的 PR 順序：

1. 規劃文件（本段）。
2. 加入 Ice and Fire CE 與相依，調整龍的生成設定，測新世界效能與出生點附近的威脅。
3. Ch4 守城：可遊玩內容與 Boss。
4. Ch5 災變與龍：結局章節。
5. `v1.0.0-rc1`：外部測試，通過後發正式版。

發佈前先出一個 RC（例如 `v1.0.0-rc1`），完成以下外部測試後才發正式版：

- 至少 2 人連線遊玩，驗證多人同步、FTB Teams／FTB Chunks 與 Simple Voice Chat（`SERVER_TEST_PROTOCOL.md` Stage 3）。
- 至少一台 Windows 電腦，最好是內顯筆電，確認 `EGSF-v0.8.1-Render-Native-Crash` 是否重現（Stage 4）。
- 從出生點照任務路線打完 Naga，不使用指令召喚。

Planned direction:

- Polish Chapter 0-11 flow.
- Connect Create logistics, Ad Astra, RPG exploration, boss gates, and class
  identity.
- Improve player guides, compatibility docs, testing docs, and release
  documentation.
- Prepare a stable multiplayer campaign baseline.

## Create Logistics Full Integration

This is long-term / high-risk.

Potential areas:

- Ammo supply
- Expedition food and medicine
- Base defense supply
- Rocket preparation
- Astral outpost logistics
- Space elevator / stellar supply network

Rules:

- Do not implement in one pass.
- Each subsystem needs its own research, MVP, test, and balancing phase.

## Endgame / Postgame Direction

Long-term ideas:

- Dragon calamity
- Fusion classes
- Endgame calamity
- Divine / mythic gear identity
- Loot Hall expansion
- Archived postgame records
- Optional boss rush only after explicit approval

Rules:

- Keep postgame as placeholder/archive until approved.
- Do not implement real boss rush, title collection, postgame scaling, or
  complex reward loops without explicit approval.

## Documentation cadence

- When crossing a small or major milestone, especially v0.7.x -> v0.8.0, run a
  docs-only review.
- Review README, CHANGELOG, COMPATIBILITY, docs/releases, player guide,
  progression overview, testing guide, and this roadmap.
