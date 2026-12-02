# EG:SF Class Progression｜三職業與災厄式進度層

Status: design source / expanded
Project: Expedition Guild: Stellar Frontier / 遠征公會：星界邊境
Last Updated: 2026-12-02
Use: Guide future v0.9.x class identity, Guild Tier, class setup, transfer/subclass, and Calamity-like progression planning.
Do Not Use For: Immediate v0.8.x implementation, current installed mod list, active balance values, or complete KubeJS enforcement logic.

> Note:
> This is a design source document. It may describe intent, future plans, backlog ideas, or historical context.
> For current implementation state, check docs/PROGRESSION_OVERVIEW.md, docs/releases/, active FTB Quests files, KubeJS, and packwiz metadata.

## 0. Summary

- EG:SF should eventually support three core combat identities: Vanguard, Gunner, and Arcanist.
- These identities should support a guild-campaign progression structure, not isolated solo class builds.
- The design borrows Calamity-like progression logic: stages, boss gates, class setup, material unlocks, escalating world pressure, and postgame goals.
- It does not try to copy Terraria combat feel, bullet-hell pacing, or Infernum-style boss AI.
- Guild Tier should become the shared team progression skeleton.
- Class Setup should help players understand recommended weapons, armor, relics, supplies, and goals per phase.
- Full class restrictions, transfer systems, subclass systems, fusion classes, and deep KubeJS enforcement are future work, not v0.8.x scope.

## 1. Design Scope

- This file guides future v0.9.x Class Identity Expansion planning.
- It should help connect FTB Quests, GameStages, KubeJS, class onboarding, Boss Gates, Guild Tier progression, and Class Setup documentation.
- It should not be treated as current implementation truth.
- It should not be used to justify adding every combat mod at once.
- Current implementation truth remains active FTB Quests, KubeJS files, packwiz metadata, release notes, and `docs/PROGRESSION_OVERVIEW.md`.

## 2. Three Core Combat Lines

### Vanguard / 前鋒

- Role: high-risk close-range combat, boss pressure, armor breaking, elite handling, and melee burst.
- Strengths:
  - Shield break.
  - Execution windows.
  - Sustain.
  - Mobility.
  - Close-range burst.
  - Boss-specific mechanics.
- Risks:
  - If overtuned, Vanguard trivializes bosses.
  - If undertuned, players avoid melee entirely.
- Future mod directions may include Better Combat, Simply Swords, Celestisynth, Apotheosis, Lukas' Weapon Leveling, and Cataclysm drops.

#### Vanguard 成長路線（2026-12-01 Project Maintainer 決定）

| 階段 | 章節 | 武器來源 | 狀態 |
| --- | --- | --- | --- |
| 前期 | Ch1–5 | Simply Swords 的獨特武器，搭配 Better Combat 的連擊動作。2026-12-03 Project Maintainer 與朋友討論後定案（Ch3 → Ch4 → Ch5）：長劍 → 正義遺劍 → 日炎 → 覺醒巫妖劍；巨錘 → 聚魂 → 蜂巢之心 → 爐火巨錘；戟 → 魂焰（Soul Pyre）→ 冰語 → 雷霆烙印。（2026-12-02 原本是巨錘 → 爐火巨錘 → 聚魂、戟 → 冰語 → 穿芯。）擊敗該章 Boss 後交出舊武器與材料進化，三條線同一階面板 DPS 相同 | 已實作進化任務（Ch3、Ch4、Ch5） |
| 中期 | Ch6 | L_Ender's Cataclysm 的重盾與戰鎚 | 未安裝 |
| 後期 | Ch9–10 | Celestisynth；配方要放入中期武器 | 未安裝 |
| 大後期 | Ch11 | Re:Avaritia；要集齊多把天神劍的技能核心才能合成 | 未安裝 |

- `v1.0.0`（Ch0–5）只用到前期。
- 職業技能：戰吼（吹響山羊角，拉住附近怪物的仇恨並獲得抗性），見 `kubejs/server_scripts/eg_vanguard_war_cry.js`。2026-12-03 起被拉住的 Ice and Fire 龍會在嘲諷期間被強制降落，龍的拉怪範圍是 24 格（一般怪物 8 格）。之後可以隨階段強化戰吼的範圍或冷卻。
- 每人 DPS 目標：Ch1 10、Ch3 15、Ch4 22、Ch5 30。Ch5 的龍目標血量 10000，3 人大約打 13 分鐘。
- 不採用：Tetra（跟 Simply Swords 重疊）、Marium's Soulslike Weaponry、Epic Fight（跟 Better Combat 互斥）。見 `05` §12。

### Gunner / 銃士

- Role: ranged safety, siege firepower, wave clearing, anti-air, ammo management, and attachment management.
- Strengths:
  - Defense events.
  - Ranged support.
  - Weak-point targeting.
  - Suppression.
  - Anti-air windows.
- Risks:
  - If unrestricted, Gunner can dominate melee and magic.
  - Ammo, access gates, and progression timing are required.
- Future mod directions may include TaCZ, TACZ Weapon Leveling Updated, Apotheosis Modern Ragnarok-style compatibility, and Create ammo logistics.

### Arcanist / 奧術師

- Role: control, AoE, support, shielding, healing, summoning, elemental answers, and utility solutions.
- Strengths:
  - Crowd control.
  - Shield removal.
  - Elemental marks.
  - Team support.
  - Ritual or material progression.
- Risks:
  - If treated only as ranged DPS, Arcanist overlaps Gunner.
  - If too broad too early, it becomes all-purpose.
- Future mod directions may include Iron's Spells, limited spell expansions, and later Ars Nouveau / Occultism / Forbidden & Arcanus candidates if approved.

## 3. Guild Tier Progression

- Guild Tier should be the shared team progression skeleton.
- Individual players may have classes, but the guild has campaign stages.
- Guild Tier should record whether the team has completed required class certifications, boss gates, defense milestones, Create logistics, and Ad Astra milestones.
- Team progress should not regress just because one player changes class later.

Example tier concept:

- Tier 0: guild onboarding / handbook / basic server systems.
- Tier 1: basic class training and first outpost readiness.
- Tier 2: first boss preparation and first formal expedition.
- Tier 3: first defense and mid-tier class equipment.
- Tier 4: Ad Astra preparation and first space license.
- Tier 5: astral outpost, cross-class material flow, and advanced gates.
- Tier 6: endgame calamity / postgame archive / godforging direction.

These tier names and numbers are design scaffolding, not final active implementation truth.

## 4. Class Setup Format

- Class Setup should be used to help players understand what to prepare for each stage.
- Each major stage can include:
  - Guild briefing.
  - Recommended Vanguard weapons, armor, and relics.
  - Recommended Gunner weapons, ammo, and attachments.
  - Recommended Arcanist spells, robes, and foci.
  - Shared supplies.
  - Create / logistics preparation.
  - Boss, defense, or dungeon objective.
  - Unlocks after completion.
  - Next-stage preview.
- The purpose is guidance, not a strict wiki-dump.
- Avoid turning quests into a giant checklist that feels like homework.

## 5. Transfer / Subclass Direction

- Early stages may allow testing or limited class switching.
- Midgame transfer should require tasks, materials, or cooldowns.
- A transferred class may start from lower-tier access while preserving some previous role history.
- Subclasses should be limited and should not let one player become all three roles at full strength.
- High-tier weapons should remain bound to main class identity or late-game dual-specialization rules.
- This system is future work and should not be implemented before the base class identity is stable.

## 6. Fusion Class Direction

- Fusion class concepts should be mid/late-game or endgame, not early-game.
- Possible future directions:
  - Spellblade: Vanguard + Arcanist.
  - Arcane Ballistics: Gunner + Arcanist.
  - Assault Vanguard / Breachguard: Vanguard + Gunner.
  - Three-line godforged armaments: post-endgame or Chapter 11 direction.
- First versions should prefer quest/lore/setup framing over deep mechanical enforcement.
- Full fusion mechanics require careful balance and should be deferred.

## 7. Boss Gate and Calamity-like Progression

Calamity-like progression means:

- Bosses unlock next-stage materials.
- Class setup changes after major bosses.
- World pressure escalates after milestones.
- Defense events and expedition milestones become campaign beats.
- Postgame keeps goals alive through trophies, archives, godforging, and challenge loops.

It does not mean:

- Copying Terraria combat.
- Bullet-hell boss expectations.
- Endless grind without meaningful progression.
- Boss rush as the only gameplay.

Boss Gates should connect:

- Three class readiness.
- Shared guild supplies.
- Create logistics.
- Defense or dungeon milestones.
- Ad Astra stage unlocks.

Later bosses can use layered defense concepts:

- Armor layer for Vanguard.
- Flying / weak-point layer for Gunner.
- Elemental / shield layer for Arcanist.
- Core phase for team coordination.

These mechanics are future design direction and may require KubeJS, GameStages, In Control, custom quests, or mod configuration later.

## 8. MVP Boundaries

- v0.8.x should not implement the full three-class system.
- v0.8.x may show previews of weapons, artifacts, content variety, and player-facing goals.
- v0.9.x is the more appropriate target for Class Identity Expansion.

First MVP can be:

- FTB Quests class selection or class training tasks.
- Basic GameStages names.
- Class setup text pages.
- Starter weapon or starter role framing.
- Small number of class-specific tasks.

First MVP should not include:

- Full item locks.
- Full damage rewriting.
- Complete transfer system.
- Full subclass system.
- Fusion class mechanics.
- All TaCZ / Iron's / Better Combat systems at once.
- Endgame godforging.

Always keep batch size small and testable.

## 9. Risks

- Gunner can dominate if firearms are too strong, too cheap, or unlocked too early.
- Vanguard can feel bad if melee risk is not rewarded.
- Arcanist can become either too weak early or too universal later.
- Class restrictions can frustrate players if introduced before the content is fun.
- Too many systems at once can turn EG:SF into a confusing mixed pack.
- Calamity-like progression can become grindy if rewards are only numbers.
- Boss Gates can feel artificial if they do not connect to visible player goals.

Mitigation:

- Introduce class identity gradually.
- Use quests and guidance before hard restrictions.
- Gate high-tier tools and weapons carefully.
- Keep each stage readable for friends.
- Validate with manual testing and player feedback.

## 10. Future Use

- Use this file when planning v0.9.x Class Identity Expansion.
- Use it when deciding how TaCZ, Iron's Spells, Better Combat, Simply Swords, Artifacts, Curios, and future combat systems should fit.
- Use it when designing Guild Tier, Class Setup, Boss Gate, transfer, subclass, or fusion class documents.
- Do not use it as proof that class systems are already implemented.
- For implementation truth, check active FTB Quests, KubeJS, packwiz metadata, release notes, and `docs/PROGRESSION_OVERVIEW.md`.

## 11. 設計對話細節補錄（2026-12-02）

這一節是 Project Maintainer 先前在 ChatGPT 設計對話中討論出的細節，2026-12-02 補進來。前面各節是原則，這一節是具體的例子與數字。它們仍然是設計來源，不是已實作的內容；跟現況不同的地方，用「現況」標出來。

### 11.1 職業限制的三層

不只做硬禁止，而是分三層：

| 層級 | 對象 | 效果 |
| --- | --- | --- |
| Tier 1：可拿，但低效 | 所有非本職武器 | 前鋒拿槍：後座力變大、傷害下降、換彈變慢；銃士拿近戰神器：技能不觸發、傷害下降；非奧術師拿法術書：無法理解、施法失敗 |
| Tier 2：要認證 | 中階武器 | TaCZ 步槍、Simply Swords 稀有武器、Iron's Spells 中階法術 |
| Tier 3：只限主職 | 高階武器 | Celestisynth 只給前鋒；高階 TaCZ 槍械只給銃士；高階法術書只給奧術師 |

文案方向：「你能握住它，但無法理解它真正的操作方式」「此武裝需要對應的公會認證」。

工具：FTB Quests 顯示職業任務與解鎖，GameStages 記錄職業與階段，KubeJS 實際限制使用，ItemStages 可選。

現況：`kubejs/server_scripts/eg_classes.js` 只保證每人一個職業並給加成，還沒有任何裝備限制。

### 11.2 轉職

| 階段 | 規則 |
| --- | --- |
| Chapter 0 到 Guild Tier 1 | 免費轉職 1–2 次 |
| Guild Tier 2 之後 | 轉職要完成任務、提交材料，並有冷卻 |
| 轉職後 | 新職業從 Tier 1 權限開始 |
| 舊職業 | 可以保留成副職，但最多 Tier 1–2 權限 |
| 高階神器 | 永遠只認主職 |

轉職任務範例：

- 轉前鋒：用近戰擊殺 30 隻怪、承受或格擋一定傷害、擊敗 1 隻精英怪、提交訓練徽章。
- 轉銃士：提交基礎彈藥、用手槍擊殺 25 隻怪、完成射擊訓練、提交軍械許可證。
- 轉奧術師：製作基礎法術材料、施放 30 次法術、擊殺 15 隻怪、提交奧術墨水或魔力水晶。

現況：Ch1 的職業登記可以無限次改領，改領就換職業，沒有次數或冷卻限制。

### 11.3 三線共同門檻（Guild Tier 範例）

公會階段看「三條線是否都完成過認證」，不會因為有人轉職而倒退。

| Guild Tier | 前鋒 | 銃士 | 奧術師 | 開放 |
| --- | --- | --- | --- | --- |
| 1 成立公會 | 完成基礎訓練 | 完成基礎射擊 | 完成第一個法術訓練 | 第一次遠征 |
| 2 正式遠征隊 | 擊敗精英怪、取得進階武器 | 完成槍械升級、製作彈藥 | 解鎖元素法術、製作法師裝備 | 守城、中階地城、詞綴裝備 |
| 3 前線公會 | 取得中階核心裝備 | 解鎖步槍或配件 | 解鎖中階法術 | Celestisynth、高階 TaCZ、Boss 討伐章 |
| 4 星界遠征 | 取得 Celestisynth | 完成高階槍械升級 | 完成高階儀式或法術核心 | Ad Astra 月球、火星、星界武裝 |

注意：Celestisynth 的位置跟 2026-12-01 決定的 Vanguard 成長路線（§2，Ch9–10）不同，以成長路線為準。

### 11.4 職業兵裝庫

不做「一把武器用到底」，而是「公會兵裝庫 + 武器譜系」：玩家選職業後解鎖該職業的兵裝庫，每個職業有多條武器譜系；職業進度共用，武器熟練度、詞條、外觀各自獨立；寶石與部分精髓可以轉移或萃取。

| 職業 | 譜系 |
| --- | --- |
| 前鋒 | 大劍（Boss、破甲）、戰斧（爆發、處決）、盾劍（坦克、格擋、仇恨）、長槍（控場、機動）、SlashBlade 支線（高技巧連段） |
| 銃士 | 步槍（泛用）、霰彈槍（近距爆發）、狙擊槍（弱點、遠距）、重機槍（守城、壓制）、榴彈或火箭（爆破、群怪） |
| 奧術師 | 法杖（元素輸出）、魔導書（技能組合）、治療法器（治療、護盾）、召喚媒介（召喚）、星界核心（後期功能解法） |

精髓、寶石、詞條的分工：

- 精髓：玩法能力，不只是加傷害。例如格擋反擊、命中緩速、擊殺回魔、守城砲塔增幅。
- 寶石：看得到的屬性成長。例如生命、魔力、冷卻、暴擊、投射物傷害、Boss 傷害。
- 詞條：裝備個性與隨機戰利品，交給 Apotheosis，不要自己寫一整套。
- Apotheosis 負責隨機掉落的驚喜；公會兵裝系統負責主線的職業進度與章節門檻。Apotheosis 的隨機性太強，不能單獨承擔主線兵裝進度。

### 11.5 預留的職業技能

設計對話要求保留「真正的職業技能」，不只是任務認證或裝備限制：

- 前鋒：主動破甲、格擋反擊、Boss Break 爆發
- 銃士：弱點標記、防空校準、守城火力指揮
- 奧術師：元素標記、護盾解除、團隊治療或控場
- 融合：Spellblade 技能、Arcane Ballistics 奧術彈道技能、Assault Vanguard 破陣銃衛技能
- 三職業連攜技、終局神格化技能

現況：已實作前鋒的戰吼（嘲諷，`kubejs/server_scripts/eg_vanguard_war_cry.js`）。它證明了「原版物品 + `ItemEvents.rightClicked` + stage 判斷」可以做主動技能，不一定要 Palladium、Pufferfish's Skills 或 Origins。

### 11.6 奧術師前期配置

朋友回饋 Iron's Spells 前期法術「效果不明顯、傷害不高」。先用任務、見習裝備和指定低階法術補強，不夠再加少量擴充。

- 定位：單體 Boss 傷害低於前鋒，遠距持續輸出低於銃士，但控場、AOE、弱治療、護盾、召喚、功能解法最高。
- 初始應給 5 種：基礎傷害、控場、保命或護盾、弱治療或支援、小範圍 AOE。
- 控制高階內容不要只靠禁墨水，要用六層：墨水、捲軸與法術取得、法術書階級、學派、結構與戰利品、任務與 GameStage。

現況：Ch1 給治療、遲緩、魔法飛彈三張捲軸；稀有以上墨水的釀造配方已移除。2026-12-01 Project Maintainer 同意、2026-12-02 實作：奧術師的進化改成每章發新的法術捲軸（`createScroll`），法術書維持一般配方。Ch3 擊敗 Naga 後用 4 片 Naga 鱗片換火牆術、召喚惱鬼、治愈之環；Ch4 守住 Nexus 後用 4 個裂隙通量換雷鳴長槍、刺骨寒風、神聖守護；Ch5 用 2 瓶卓越墨水換雷暴（終局 AOE，自動打得到飛行中的龍）。

### 11.7 融合職業細節

**Arcane Ballistics（奧術彈道學，銃士 + 奧術師）**

- 定位：魔法不取代槍械，而是在後期強化槍械的彈藥、配件、材料與儀式來源。魔法線前期不要直接變成魔法槍手。
- 魔法彈藥：火焰彈、冰霜彈、雷霆彈、聖銀彈、虛空彈、星界彈。
- 魔法配件：奧術槍管、元素彈匣、符文槍托、星界瞄準鏡、魔力導流核心。
- 後期魔法槍：奧術步槍、法術卡賓槍、以太左輪、星界軌道槍。
- 解鎖條件：銃士 Tier 3、奧術師 Tier 3、公會 Tier 4、完成守城、完成魔法儀式、取得 Ad Astra 星界材料。

技術可行性（2026-12-02 讀 jar 確認，未實作）：

- TaCZ `1.2.0` 內建 KubeJS 支援：`TimelessGunEvents.entityHurtByGunPre` 可以在子彈命中前用 `setBaseAmount()` 改傷害（`com/tacz/guns/api/event/common/EntityHurtByGunEvent$Pre`）。依 `irons_spellbooks:spell_power` 放大槍傷害很容易做。
- Iron's Spells `3.16.4`：`MagicData.getPlayerMagicData(entity)` 可以讀寫法力，也有 `/mana add|set|get` 與 `/cast` 指令，所以「開槍扣法力」可行；「在命中點施放法術」要另外處理，因為 `/cast` 是從玩家身上施放。
- 弱點標記要讓法術也增傷，可以用 Iron's 的 `SpellDamageEvent.setAmount()`。它是 Forge 事件，要寫 startup script，改了要重開遊戲。

**Assault Vanguard／Breachguard（破陣銃衛，前鋒 + 銃士）**

- 定位：槍械負責接近前的火力壓制，近戰負責破盾、處刑、Boss 近身階段；守城時處理突破防線的高威脅怪。
- 前鋒主職 + 銃士副職：可用高階近戰、中階手槍、短管霰彈槍、有限特殊彈藥；不可用高階狙擊、重機槍、榴彈或爆破武器、終局步槍。
- 銃士主職 + 前鋒副職：可用高階槍械、短刀、戰術斧、中階近戰、刺刀；不可用 Celestisynth 終局能力、Cataclysm 近戰神器、近戰處刑神器。
- 融合武器構想：銃刃、刺刀步槍、戰術霰彈斧、星界槍刃、前線處刑左輪。
- 第一版不做真的 Gunblade，先做套裝連動：近戰擊殺後下一發槍械增傷、槍械擊殺後下一次近戰破甲、霰彈槍近距離命中後給短暫抗性或速度、近戰暴擊後提升換彈速度。

**Spellblade（前鋒 + 奧術師）**：連攜技「符文斬擊」的方向，見 §11.8。

### 11.8 連攜技與戰術指令

讓 Boss 戰變成合作解謎，而不是各自打輸出。

| 連攜 | 效果 |
| --- | --- |
| 破陣標記（前鋒 + 銃士） | 前鋒破甲後，銃士下一發穿甲彈造成高倍率弱點傷害 |
| 奧術彈道（銃士 + 奧術師） | 奧術師給敵人元素標記，銃士用對應元素彈引爆 |
| 符文斬擊（奧術師 + 前鋒） | 奧術師施加脆弱，前鋒近戰命中觸發範圍斬波 |
| 公會處決令（三職業） | Boss 進入 Break 狀態時，三職業在 10 秒內各完成一次指定攻擊，觸發巨大顯示傷害 |

公會戰術指令（Boss 進入 Break 狀態時）：

- 破陣令：前鋒破甲後 10 秒內全隊增傷。
- 彈幕令：銃士標記弱點後，砲台與槍械增傷。
- 秘儀令：奧術師解盾後，元素傷害加成。
- 處決令：同上表的公會處決令。

### 11.9 參考 Terraria Calamity 的程度

設計對話的評估：能做到大約 60%–80% 的 Calamity 式進度體驗。

- 做得到：Boss 階段推進、Class Setup、Boss 掉落材料解鎖下一階段、世界事件與守城壓力升級、三職業共同門檻、星界遠征、終局災變、後終局挑戰。
- 很難做到：Terraria 式彈幕 Boss、Infernum 等級的 Boss AI、完整的 Rage／Adrenaline 系統、不寫自訂 mod 的大型自訂維度與 Boss。
- 原則：搬 Calamity 的「進度設計方法」，不是把 Terraria 的戰鬥形式硬塞進 Minecraft。
