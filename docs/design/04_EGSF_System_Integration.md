# EG:SF System Integration｜大型系統整合設計

Status: design source / expanded
Project: Expedition Guild: Stellar Frontier / 遠征公會：星界邊境
Last Updated: 2026-12-02
Use: Guide future integration of guild engineering, weapon evolution, dragon disaster, guild core, threat systems, storage, endgame materials, and post-endgame systems.
Do Not Use For: Immediate mod installation, current implementation truth, or one-step full-system execution.

> Note:
> This is a design source document. It may describe intent, future plans, backlog ideas, or historical context.
> For current implementation state, check docs/PROGRESSION_OVERVIEW.md, docs/releases/, active FTB Quests files, KubeJS, and packwiz metadata.

## 0. Summary

- EG:SF includes several large system ideas, but they must serve the guild campaign rather than become separate competing main systems.
- Create should act as guild engineering infrastructure, not a fourth class.
- Guild armament evolution should connect bosses, class identity, materials, quests, lore, and rarity presentation.
- Dragon Disaster should be an event/guild-core defense concept, not random base-destroying dragons.
- Endgame materials and godforging-style systems must be late or post-endgame only.
- These systems are future staged design directions, not immediate v0.8.x implementation.

## 1. Design Scope

- This file organizes future large-system integration concepts.
- It should guide later planning for v0.9.x, v1.0+, endgame, and postgame.
- It should not be used as an immediate mod installation list.
- It should not override compatibility notes, release notes, active quests, KubeJS, or packwiz metadata.
- Every large system must map to Chapter, Guild Tier, class role, player experience, and test scope before implementation.

## 2. Guild Engineering / Create Logistics

- Create should be treated as Guild Engineering Division / 公會工程部.
- Create is infrastructure for the guild campaign, not a fourth combat class.
- Possible responsibilities:
  - Ammo production.
  - Food and supply processing.
  - Defense traps and gates.
  - Outpost deployment support.
  - Rocket and Ad Astra material processing.
  - Dragonsteel or endgame material preprocessing.
  - Logistics for space outposts.
- Mainline quests should require "can build and use", while deep side challenges can ask for automation and throughput.
- Avoid turning the pack into a hardcore industrial pack.

## 3. Storage and Logistics Progression

- Storage should remain understandable for friends.
- Early / mid progression can rely on physical storage and simple terminal-like systems.
- Create should handle production and logistics, not necessarily user-friendly mass storage alone.
- Late storage systems, if used, should serve astral logistics or guild-scale storage.
- Avoid adding multiple overlapping digital storage systems unless there is a clear reason.
- Storage progression should not skip exploration, Boss Gates, or Ad Astra progression.

## 4. Guild Armament Evolution

- Guild Armament Evolution / 公會兵裝進化 is a future core identity system.
- Standard design loop:
  1. Defeat boss, defense event, or expedition target.
  2. Unlock evolution task.
  3. Submit old weapon and materials.
  4. Submit class certification or guild approval material.
  5. Receive evolved weapon through quests or controlled reward logic.
  6. Attach lore, rarity, affixes, sockets, or special effects where appropriate.
- It should support weapon-line identity, not force every player into one single weapon forever.
- It can later extend to Vanguard weapons, Gunner weapons, Arcanist foci/books, and fusion armaments.
- First versions should be small and quest-oriented before deep NBT/KubeJS systems.

## 5. Dragon Disaster and Guild Core Defense

- Dragon Disaster should be a staged event or campaign milestone.
- Dragons should not be allowed to randomly destroy normal player bases.
- If Ice and Fire or similar dragon systems are used later, natural dragon generation, lairs, and griefing should be heavily controlled or disabled where possible.
- The defense objective should be Guild Core / 公會核心, not the entire player home.
- Event structure can include:
  - Warning / guild bulletin.
  - Preparation phase.
  - Enemy waves or cultist/dragonkin pressure.
  - Dragon air phase.
  - Grounded armor-break phase.
  - Elemental shield phase.
  - Team coordination / core phase.
- Vanguard, Gunner, Arcanist, and Create should each have meaningful roles.

## 6. Large-number and Rarity Presentation

- EG:SF can use large-number feel as a presentation layer, especially in late/endgame.
- Avoid making the underlying balance depend on uncontrolled billion/trillion raw stats.
- Prefer staged scaling, multipliers, shields, displayed damage tiers, or boss phases over pure huge HP pools.
- Legendary Tooltips / Item Borders-style rarity presentation can help mark guild gear, boss gear, dragonsteel, calamity gear, and godforged gear.
- Rarity presentation should be reserved for meaningful equipment, relics, boss drops, evolution materials, and endgame items.
- Do not make every item visually legendary.

## 7. Endgame Materials and Godforging

- Allthemodium / Avaritia-style systems, if used, should be late endgame or post-endgame only.
- They should not become normal mining-to-overpowered-tools progression.
- They can serve:
  - Celestisynth or high-tier weapon awakening bases.
  - Space elevator / astral logistics infrastructure.
  - Godforged armament materials.
  - Chapter 10 / Chapter 11 goals.
- Avaritia-style infinity systems should be redesigned as boss/guild/fusion rewards, not simply JEI-checkable massive compression.
- Infinity armor or similar invulnerability rewards should be postgame collection/challenge rewards, not normal progression.

## 8. Guild Threat / Forbidden Debt / Reputation

### Guild Threat

- Future hidden or visible world-response pressure.
- Increases after bosses, defense wins, rockets, dragonsteel, forbidden artifacts, or godforging.
- Can later affect defense events, monster pools, boss phases, or calamity pressure.

### Forbidden Debt

- Future cost system for forbidden artifacts, Enigmatic-style relics, Avaritia-style power, or taboo research.
- Power should create consequences instead of being free.

### Guild Reputation

- Future department reputation system for guild engineering, armory, arcane academy, astral bureau, relic office, kitchen/logistics, or farming.
- Should unlock side tasks, discounts, titles, blueprints, or cosmetics.

All three are future design directions and should start with quests/text/checkmarks before heavy mechanical systems.

## 9. Space Elevator and Astral Logistics

- Ad Astra rockets should be the first true space progression.
- Space elevator and astral logistics should be late/endgame infrastructure, not early transport.
- Possible progression:
  1. First rocket.
  2. Moon landing.
  3. Mars outpost.
  4. Advanced planetary outposts.
  5. Orbital logistics.
  6. Space elevator.
  7. Astral supply network.
- Space elevator can later unlock:
  - Large-scale astral material transport.
  - Endgame alloy production.
  - Orbital defense support.
  - Fusion armament materials.
  - Calamity or postgame access.
- It must not replace the first exploration and outpost-building experience.

## 10. MVP Boundaries

- Do not implement all large systems at once.
- v0.8.x should not implement guild threat, forbidden debt, full weapon evolution, dragon disaster, space elevator, or godforging.
- A safe early MVP can be text/checkmark quest framing only.
- Later MVPs may add:
  - A small armament evolution prototype.
  - A small guild core concept task.
  - A limited rarity/lore reward.
  - A limited Create logistics task.
  - A staged Ad Astra outpost requirement.
- Avoid KubeJS-heavy systems until the quest and player-feel layer is stable.
- Each system should be introduced in a small tested batch.

## 11. Risks

- Create integration can become too complex and turn EG:SF into a hardcore factory pack.
- Weapon evolution can become a maintenance burden if every weapon line needs custom logic.
- Dragon Disaster can frustrate players if it damages homes or interrupts exploration without consent.
- Big-number systems can break balance, UI readability, and mod compatibility.
- Godforging can trivialize all earlier content if unlocked too early.
- Guild Threat or Forbidden Debt can feel punitive if consequences are not clearly communicated.
- Space elevator can make rockets or outposts feel obsolete if introduced too early.

Mitigation:

- Keep systems opt-in or milestone-triggered where possible.
- Protect player homes and use Guild Core as event target.
- Use quests and lore before hard mechanics.
- Gate endgame materials behind Boss Gates and team progression.
- Test every system in isolation before integration.

## 12. Future Use

- Use this file when planning future Create logistics, armament evolution, dragon disaster, guild core, rarity, endgame material, threat, reputation, or astral logistics systems.
- Use it to prevent big systems from being added without Chapter / Guild Tier / player-feel justification.
- Use it to split future implementation into safe batches.
- Do not use it as proof that these systems are already implemented.
- For implementation truth, check active FTB Quests, KubeJS, packwiz metadata, release notes, and `docs/PROGRESSION_OVERVIEW.md`.

## 13. 設計對話細節補錄（2026-12-02）

這一節是 Project Maintainer 先前在 ChatGPT 設計對話中討論出的細節，2026-12-02 補進來。前面各節是原則，這一節是具體的例子與數字。它們仍然是設計來源，不是已實作的內容；跟現況不同的地方，用「現況」標出來。

### 13.1 公會兵裝進化的三條線

流程：擊敗 Boss、精英怪或守城事件 → 解鎖進化任務 → 提交舊武器、材料與職業認證材料 → FTB Quests 發放進化武器 → KubeJS 加上 NBT、Lore、附魔、屬性或特殊效果 → 稀有度外框顯示更高階 → JEI 不顯示完整配方。

| 線 | 名稱 | 設計對話的進化鏈 |
| --- | --- | --- |
| 前鋒 | 遺兵覺醒（Vanguard Relic Awakening） | 沉眠遺劍 → 正義遺劍 → 日炎 → Celestisynth → 龍鋼星鑄 → Allthemodium 覺醒 → Avaritia 神格化 |
| 銃士 | 軍械改裝（Gunner Armory Retrofit） | 基礎手槍 → 公會制式手槍 Mk.I → Mk.II → 雷龍鋼彈道核心槍 → 星界軌道槍 → 無限彈道核心 |
| 奧術師 | 法器調律（Arcanist Focus Attunement） | 學徒法術書 → 公會認證法術書 → 元素法典 → 冰龍鋼法器 → 星界法典 → 無限法典 |
| 融合 | 星界兵裝鍛造 | 見 `03` §11.7 |

現況：

- 前鋒以 2026-12-01 決定的成長路線為準（`03` §2）：Simply Swords → Cataclysm → Celestisynth → Re:Avaritia。上表的「沉眠遺劍 → 正義遺劍 → 日炎」是 Simply Swords 本身的升級合成，可以當前期那一段的參考。
- 奧術師的進化改成每章發新的法術捲軸，見 `03` §11.6。
- v0.9.x MVP 的建議範圍：每職業 1–2 種兵裝、每把 2 階、先做升階任務，不做完整的隨機詞條、寶石與精髓。

### 13.2 終局材料公式

**Allthemodium + Celestisynth**：不直接用 Allthemodium 錠，中間加一層。

- Allthemodium 錠 + Celestisynth 材料 + Cataclysm Boss 核心 + Ad Astra 星界材料 + Create 高階加工 → 星界天金核心（Celestial Alloy Core）
- 星界天金核心 + Celestisynth 武器 + 職業認證 + Boss 掉落 → Allthemodium 覺醒 Celestisynth
- 做「覺醒版」：自訂名稱、Lore、附魔、屬性、Apotheosis 寶石槽、KubeJS 額外效果，需要外觀再用資源包或 CustomModelData。第一版不寫全新的 Celestisynth 技能武器。

**Avaritia 神格化**（Chapter 10–11 才開放，不保留原版「大量壓縮 → 無限裝備」的邏輯）：

- 公式：職業終局武器 + Allthemodium／Vibranium／Unobtainium 核心 + Cataclysm Boss Soul + Avaritia Infinity Catalyst + 公會 Tier 6 認證 → 神格化兵裝。
- 前鋒：Celestisynth 覺醒武器 → 宇宙之劍（Sword of the Cosmos）。
- 銃士：高階 TaCZ 槍械 + 無限彈道核心。不要完全無限子彈，改成彈藥消耗降低、弱點增傷、守城增傷。
- 奧術師：高階法術書 + 禁忌核心 + Infinity Catalyst → 無限法典，強化冷卻、消耗、召喚、治療、控場，不只是大傷害。
- Infinity Armor 太無敵的話，放 Chapter 11 當收藏或後終局獎勵。

### 13.3 龍鋼與龍災

三種龍鋼對應三職業：

| 龍鋼 | 職業 | 方向 |
| --- | --- | --- |
| 火龍鋼 | 前鋒 | 爆發、破甲、Boss 增傷 |
| 雷龍鋼 | 銃士 | 彈道核心、對空、電磁彈、守城連鎖 |
| 冰龍鋼 | 奧術師 | 控場、緩速、護盾、冰霜法術 |

製作流程：擊敗指定階段的龍災 Boss → 解鎖龍鋼研究 → Create 前處理（龍骨粉碎、龍鱗切割、星界合金攪拌、高溫壓製、Sequenced Assembly）→ Dragonforge 元素灌注 → FTB Quests 提交材料 → 獎勵龍鋼進化裝備。

龍災的三種事件：火龍襲城（近戰破甲、城牆壓力）、冰龍封境（魔法控場、凍結補給）、雷龍空襲（槍械對空、遠距威脅）。

現況：Ch5 結局在 Invasion 第 8 波時用 KubeJS 召喚一條第 4 階段的火龍（`kubejs/server_scripts/eg_dragon_finale.js`）；龍不破壞方塊、不自然生成（`config/iceandfire/iaf-common.json`）。冰龍、雷龍與龍鋼研究還沒做。2026-12-02 決定、2026-12-03 實作：Ch5 由前鋒的戰吼負責「落地破甲」階段，被嘲諷的龍在 6 秒內每個 tick 被設成不在飛行，自己的物理會打開重力落地，全隊趁這段時間集火；其他龍災階段（元素盾、核心）仍未實作。

### 13.4 大數字顯示

表面顯示億、兆，底層用倍率、護盾層、階段血條、百分比傷害模擬。例如實際傷害 12,500，顯示 12.5 億。原因是屬性上限、UI 爆版、浮點精度與平衡。

| 章節 | 顯示的數值量級 |
| --- | --- |
| Ch0–4 | 幾十到幾千 |
| Ch5–6 | 幾千到幾萬 |
| Ch7 | 十萬級 |
| Ch8 | 百萬到億級 |
| Ch9 | 億到百億級 |
| Ch10 | 兆級 |
| Ch11 | 後終局誇張數字 |

Boss 不只有大血量，而是多層防禦：物理裝甲（前鋒破）、飛行層（銃士破）、元素護盾（奧術師破）、核心（三線合擊）。三職業的破防手段：前鋒是破甲、處刑、近身爆發、百分比傷害；銃士是弱點、連射、穿甲、對空、守城倍率；奧術師是元素削弱、解除護盾、DOT、召喚、團隊 Buff。

現況：Ch5 的龍目標血量 10000，依每人 DPS 目標設計（`03` §2），沒有用大數字顯示。

### 13.5 稀有度外框

| 外框 | 用途 |
| --- | --- |
| 無框 | 普通掉落 |
| 銀框 | 公會制式裝備 |
| 藍框 | 職業認證裝備 |
| 紫框 | Boss 進化裝備 |
| 金框 | 神器、Celestisynth、龍鋼 |
| 紅框 | 終局災厄武器 |
| 宇宙框 | Avaritia、三線融合兵裝 |

只給主武器、Boss 掉落、進化武器、神器、終局材料、特殊遺物。現況：已安裝 Legendary Tooltips（滑鼠移上去的 tooltip 邊框）；背包格子外框的 Item Borders 還沒加（`05` §12.4）。

### 13.6 公會核心

| 等級 | 功能 |
| --- | --- |
| Lv.1 | 任務核心 |
| Lv.2 | 守城警報 |
| Lv.3 | 自動補給 |
| Lv.4 | 星界通訊 |
| Lv.5 | 龍災拘束裝置 |
| Lv.6 | 終局災厄信標 |

守城失敗不是死亡噴裝，而是後果：公會核心耐久下降、部分 Buff 停用、Waystone 網路受限、補給任務變貴、需要修復材料、威脅值暫時下降、下次 Boss 出現新機制、某部門聲望下降。

守城應該由玩家或隊長主動啟動（公會警報 → 補給準備 → 大家自願回據點 → 隊長確認 → 開始），不要在玩家探索到一半強制傳送回家。

現況：Ch4、Ch5 的守城以 Invasion-Mod 的 Nexus 為守護目標，由玩家放入催化劑主動開始，已經符合「主動啟動」。公會核心等級與失敗後果還沒做。

### 13.7 公會合約板與部門聲望

**合約板**解決主線做完後不知道做什麼的問題：

- 合約類型：討伐、守城、探索、工業、農業、魔法、龍災、星界、禁忌。
- 獎勵：公會聲望、職業經驗、Artifact 碎片、武器記憶素材、守城貨幣、公會商店代幣、藍圖碎片、稱號材料。

**部門聲望**：

| 部門 | 負責 |
| --- | --- |
| 鍛造師公會 | Silent Gear、龍鋼、裝備進化 |
| 軍械部 | TaCZ、彈藥、守城 |
| 奧術院 | Ars、Iron's Spells、禁忌研究 |
| 星界局 | Ad Astra、太空電梯 |
| 遺物監管局 | L2 Artifacts、Enigmatic Legacy |
| 工程部 | Create、藍圖、防線 |
| 炊事部 | Farmer's Delight、補給 |
| 靈質農業部 | Mystical Agriculture |

聲望解鎖：特殊任務、材料折扣、部門商店、特殊藍圖、職業副線、稱號、外觀裝備。

另外每章開頭用「公會公告」當戰役簡報：三職業提醒、Boss 預告、部門命令、龍災警報、星界異常報告。

### 13.8 Ad Astra 行星分階段與前哨站評級

| 星球 | 定位 |
| --- | --- |
| 月球 | 第一次前哨站部署教學 |
| 火星 | 正式殖民、溫室與加工基地 |
| 金星 | 高危熱能遠征 |
| 水星 | 高能彈道、太陽能遠征 |
| Glacio | 終局星界災厄戰場 |

前哨站評級條件：氧氣、電力、食物、倉儲、醫療站、防禦設施、Waystone 或信標、Create 加工線。

| 評級 | 意義 |
| --- | --- |
| E | 臨時降落點 |
| D | 可短暫生存 |
| C | 可採礦 |
| B | 可加工 |
| A | 可長期殖民 |
| S | 星界兵站 |

解鎖鏈：月球 C 級 → 火星導航；火星 B 級 → 金星、水星研究；金星或水星 A 級 → Glacio 通行；Glacio S 級 → 太空電梯。

鎖法：FTB Quests、GameStages、KubeJS 鎖火箭核心材料與火箭配方、鎖太空服升級、鎖前哨站藍圖。

### 13.9 據點部署、防禦與交通

**據點部署**：不搬整座主基地。主基地是公會本部；副據點可以部署；星球據點用藍圖建造；小型補給可以用 Capsule 類的做法。不允許搬公會核心、整座 Create 工廠、完整倉儲核心、Boss 祭壇或終局裝置。星界前哨站透過任務解鎖藍圖，玩家仍要準備建材。月球、火星用 Create 藍圖加農砲要包裝成「公會星界前哨站部署系統」。

**防禦與砲台**：砲台強在守城，不強在單體 Boss。砲台要吃彈藥、維修與 Create 後勤；銃士是砲台的指揮與火力校準者，不會被砲台取代；前期不要開太多自動砲台；終局砲台只對事件、護盾或大型目標有高倍率。

**交通分級**：

| 階段 | 交通 |
| --- | --- |
| 前期 | 滑翔、船、Waystone 回程 |
| 中期 | 飛機、火車 |
| 後期 | 火箭、星界前哨站 |
| 終局 | Tempad、太空電梯、星界兵站網 |

原則：不要太早開放無限制飛行或任意傳送，交通 mod 不能取代 Ad Astra 第一次探索的感覺。

### 13.10 Create 後勤的優先順序與工作量

| 優先度 | 內容 |
| --- | --- |
| 必做 | TaCZ 彈藥與槍械零件、Iron's Spells 墨水與魔法材料、武器進化升階核心、Ad Astra 星界材料與火箭零件 |
| 值得做 | Apotheosis 寶石加工、Terramity 災變樣本、Twilight Forest 異界樣本、Farmer's Delight 遠征補給 |
| 後期 | Forbidden & Arcanus 禁忌半加工、Artifacts 遺物鑑定與拆解、Touhou Little Maid 後勤自動化、Macaw 據點供應鏈 |
| 暫緩 | Botania 魔法工業線、完整星界兵站網、神格化兵裝全自動材料線 |

設計對話的工作量估算：只做任務包裝層 3–7 天；少量半加工 MVP 2–4 週；完整後勤整合 2–4 個月以上。Create 後勤最後會是整包的骨架，但不能一次接完，先支援三職業核心，再讓支線材料慢慢接回來。

最容易做到崩潰的坑（不要同時做配方、掉落、任務與平衡）：武器進化加精髓、寶石、詞條的完整系統；三職業平衡；Boss Gate 與守城事件；TaCZ 整合；Iron's Spells 整合；Apotheosis；跨 mod 的掉落表 + GameStages + FTB Quests；任務書大規模重寫與回歸測試。
