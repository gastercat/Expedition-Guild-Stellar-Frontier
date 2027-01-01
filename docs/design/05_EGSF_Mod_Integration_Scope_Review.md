# EG:SF Mod 審核｜加 mod 前要回答的問題與決策紀錄

最後更新：2026-12-06
用途：決定一個 mod 要不要加、放在哪一章、扮演什麼角色。
不能用來確認：目前裝了哪些 mod 與版本。這些以 packwiz metadata（`mods/*.pw.toml`）與 [`COMPATIBILITY.md`](../operations/COMPATIBILITY.md) 為準。

## 0. 摘要

- mod 不會因為有趣、熱門或有人想要就加入。每個 mod 都要說得出它服務哪一章、哪個職業、哪個 Boss Gate、Create 後勤或 Ad Astra 進度，或是對朋友來說看得到的價值。
- 加之前先盤點現有的 mod 與檔案（§3），再用玩家體驗判斷（§4），不是只看技術上裝不裝得起來。
- 已經拒絕、延後或還在候選的 mod 都記在 §7。提案新 mod 前先查那一節，避免重複評估。
- 實際步驟見 `/add-mod` skill。

## 1. 分類

審核的結果是下面其中一種：主線、支線、預告、backlog、延後、拒絕、只放後終局。分類與理由記在 §7。

## 2. 審核問題

沒有明確角色的 mod 不裝，放進候選或 backlog。每個要加的 mod 都要回答：

- 服務哪一章或哪一個 Guild Tier？
- 改善哪一種玩家體驗？
- 支援哪個職業、公會功能或進度門檻？
- 跟已安裝的系統重疊嗎？
- 需要任務、config、KubeJS、掉落表、配方或平衡的配套嗎？
- 能不能拆成一小批來測？

決定章節核心玩法的 mod（守城、Boss、地城）再多回答三題。這三題來自 Invasion-Mod 的教訓，見 §7.1 的「反面教材」：

- 敵人從哪裡來？玩家能不能事先知道方向，選地形、設防線？
- 敵人的傷害類型會不會讓某個職業失去定位？例如大量魔法或無視護甲的傷害，前鋒就扛不住。
- 在上面蓋內容（Boss、任務、script）之前，有沒有先用三職業多人實際玩過一次？

## 3. 現況盤點優先

1. 看 repo 目前的狀態。
2. 看 packwiz 的 mod 清單與 metadata。
3. 看目前的 FTB Quests 結構。
4. 看 KubeJS、GameStages 與 config 有哪些支援。
5. 把現有系統分類。
6. 找出真正缺的地方。
7. 只加能補上缺口、或能改善某個明確體驗的 mod。
8. 小批安裝，每批都要啟動、看 log、手動測試。
9. 驗證過的一批各自 commit。

這樣可以避免在搞懂整包之前，就裝進重複或互相衝突的系統。

## 4. 體驗篩選

判斷一個 mod 會帶來什麼樣的玩家體驗。

好的候選會強化：

- 公會合作。
- 職業定位。
- Boss Gate 的進度感。
- 守城與入侵的壓力。
- Create 後勤。
- Ad Astra 的進度。
- 武器進化。
- 飾品、遺物與戰利品的興奮感。
- 生活與據點內容。
- 朋友之間看得到、玩得到的樂趣。
- 後終局目標。

有風險的候選可能會：

- 讓一個人就能把進度推完。
- 讓銃士壓過前鋒和奧術師。
- 讓奧術師太早變成全能。
- 讓自動化、寵物、砲台或召喚物取代玩家。
- 跳過 Boss Gate。
- 讓 Create 或 Ad Astra 變得沒用。
- 讓整包變成什麼都有的大雜燴。
- 讓任務書變成一長串作業清單。

## 5. 獎勵節奏

（2026-12-06 從已移除的 `02` 併入。）任務獎勵要幫玩家啟動公會的循環，減少原版的無聊步驟，但不能跳過關卡。

- 安全：食物、火把、床、箱子或木桶等小型儲物、少量鐵或煤、基本建材、少量經驗、輔助探索或協調的工具。
- 要避免：高階武器、高階防具、太強的飾品、Ad Astra 進度關鍵物品、火箭材料、過量鑽石、獄髓。
- 獎勵可以帶動節奏，但不能繞過 Create 後勤、Boss Gate 的準備、Ad Astra 進度或職業定位。

## 6. 分批與分類原則

- 一次一小批，高風險的 mod 彼此分開。每批之後：看 packwiz 清單與改到的 metadata、啟動測試、需要時看 JEI 或創造模式、看 `latest.log` 的錯誤、手動測主要互動，驗證後才 commit。
- 不要在同一批混在一起：
  - 世界生成 + 戰鬥 + KubeJS + 任務改寫。
  - TaCZ + Iron's Spells + 整套職業系統。
  - 倉儲大改 + 後勤大改 + Ad Astra 門檻。
  - Boss mod + 入侵 mod + 掉落表改寫。
- Boss 與怪物 mod 要服務特定的章節節點，不是隨機的難度暴增。加入前要規劃世界生成、生成規則、掉落、任務與手動測試。
- 資源農場（例如 Mystical Agriculture）一定要設門檻，不能種出 Boss 材料、龍鋼、Allthemodium、Avaritia 等關卡材料。
- 交通要分級（例如滑翔 → 船 → 火車 → 飛機 → 傳送），每一級綁一個章節。不要太早開放無限制飛行或任意傳送，否則探索和 Ad Astra 會失去意義。
- 倉儲要讓朋友看得懂，避免兩套完整的數位倉儲重疊。
- 生活與據點內容（例如 Touhou Little Maid、Macaw 系列建築）只當支線，不是第四職業，也不能自動化主要的戰鬥循環。

## 7. 候選與決定紀錄（2026-12-02 起）

這一節記錄 Project Maintainer（Yoi）提出的候選 mod，以及已經做出的決定，避免之後重複提案或重複評估。這裡的「候選」不代表已核准安裝：加入前仍要走 `/add-mod` 第 1 步的角色審核（§2），並以 packwiz metadata 為安裝真相。版本資訊是 2026-12-02 查詢的結果，安裝前要重新確認。

### 7.1 已決定

| Mod | 決定 | 理由 |
| --- | --- | --- |
| Simply Swords、Better Combat | 已安裝 | Vanguard 前期武器與連擊動作 |
| Tetra | 拒絕 | 跟 Simply Swords 重疊，都是前期武器系統 |
| Marium's Soulslike Weaponry | 拒絕 | 不符合 Project Maintainer 的偏好 |
| Epic Fight 與它的附加 mod（例如 Epic Fight Skill - Iron's Spells） | 已安裝（2027-01-02） | 原本以為跟 Better Combat 只能二選一。2027-01-01 改變決定：實測可以只在拿著前鋒的太刀時啟用，平常照舊用 Better Combat。另外需要 Nightfall、Invincible Lib 與 Avalon，只借動作，不開放它們的武器。見 `11` §2 |
| Aggro mod（Aggro Doll 等） | 拒絕 | 改用 KubeJS 戰吼（`kubejs/server_scripts/eg_vanguard_war_cry.js`），跟職業 stage 綁在一起 |
| Create: Connected | 已安裝（2026-12-08） | Project Maintainer 要求：Create 的生活品質方塊（齒輪箱、離合器、儲能電池等），讓公會總部與後勤機構更好蓋；沒有世界生成，也不會跳過章節 |
| Create Big Cannons | 延後 | 等 `v1.0.0-rc1` 測完再加，先強化三職業；2026-12-11 重新評估，見 §7.2 |
| Apotheosis | 已安裝（附魔 2026-12-11、Adventure 2026-12-11） | 附魔台上限由書架決定，高階書架要公會書架印記。Adventure 的詞綴與寶石只從公會管道拿，世界來源全關；公會神裝依章節給寶石孔，重鑄上限也照章節（2026-12-13）。Spawner、Potion、Village、Garden 模組關閉。本體的詞綴不會套用到 TaCZ 的槍，Apotheosis Modern Ragnarok: Zero `8.0.1`（只在 CurseForge，GPL-3.0）2026-12-11 加入，讓槍吃寶石與詞綴屬性；設計對話的決定是「Apotheosis 附屬只加 1 個」，就是它。細節見 `COMPATIBILITY.md` |
| Cataclysm、Celestisynth、Re:Avaritia | 方向已定 | Vanguard 中期、後期、大後期的武器來源，見 `03` 的 Vanguard 成長路線 |
| Yes Steve Model | 拒絕 | 官方說明不支援 macOS，會變成玩家進伺服器的門檻。玩家外觀改用 Customizable Player Models（可選）或職業裝備、飾品處理 |
| Mahou Tsukai、Malum、Eidolon、Hexerei | 暫不加入 | 魔法 mod 太多會讓 Arcanist 變成全能職業，也會讓任務與玩家理解負擔爆炸。Mahou Tsukai 最多放後終局 |
| Mystical Agradditions | 暫不加入 | 會讓 Mystical Agriculture 種出關卡材料 |
| Valkyrien Skies、Eureka | 第一版不加 | 飛艇可能搬走整座基地，也太早提供飛行 |
| Arcane Vortex | 拒絕（2026-12-05，看的是 `0.7.10` Alpha） | 以特效為主的武器、飾品 mod，但附帶會破壞進度的系統：Genesis Core 可以把物品複製 16 份、自帶全域商店與錢包、有可自訂攻擊力與強制飛行的神器，翅膀用原版材料就能合成（最便宜的只要泥土加史萊姆球）。不服務任何職業，自己做了一套飾品欄，跟 Curios 重疊。jar 有 33 MB、209 個 shader，對 Windows 內顯風險高，正式版還留著開發用物品。用 KubeJS 一個一個關掉的維護成本太高。判斷來自 jar 的語言檔與配方，沒有實際進遊戲。只有在 Ch10–11 做神裝時，才用當時的版本重新評估 |
| Cataclysm: Spellbooks | 拒絕（2026-12-13） | 作者已經不維護 1.20.1 版。它少了 5 個我們這版 Cataclysm（`3.31`）已經移除的 class：本機 server 啟動得了，施放 Gravitational Pull 會丟 `NoClassDefFoundError`。要用就得把 Cataclysm 降到 `3.16`。改成自己註冊兩個 Boss 法術（`03` §11.6） |
| MineColonies | 延後 | 第一版先不做公會城市化；Modrinth 上也沒有 1.20.1 Forge 版 |
| Farmer's Delight 附加 mod | 只選 3 個 | 避免大量 Delight 附加 mod；候選見 §7.3 |
| Mekanism、MekaSuit | 拒絕 | 會把 EG:SF 變成大型科技包 |
| AE2 與它的大型附加 mod | 拒絕 | 跟其他數位倉儲重疊，複雜度太高 |
| Alex's Mobs | 延後 | 第一版不加，除非之後重新審核 |
| Terramity 的附加 mod | 第一版不加 | 本體只當異常、災厄風格的支線內容 |
| Forbidden & Arcanus 深度整合 | 延後 | 等之後規劃魔法與禁忌材料時再說 |
| Invasion-Mod (Fork) | 降為支線，保留安裝（2026-12-07） | 不能當主線：RC 多人守城玩不起來，見下面的「反面教材」。主線守城改用 Gateways to Eternity（PR #146）。RC 只聽了前鋒一個人的意見，有些玩家可能喜歡四面八方的混戰，所以保留成可選的支線。2026-12-07 做成 Ch4 之後的「支線：裂隙防衛戰」：任務發 Nexus 核心與一般催化劑（移除核心與所有催化劑的配方，補充催化劑交 5 枚星輝幣），入侵怪一生成就發光，撐完第 8 波結束，不召喚死者之王與火龍 |
| Tom's Simple Storage | 已安裝（2026-12-22，2026-12-18 決定） | 朋友主要抱怨找不到東西；Ch2 給搜尋終端，不給無線終端（`04` §3） |
| Refined Storage | 延後到上太空之後再評估（2026-12-18） | 對想玩深度 Create 的玩家比較方便；要加的話用 StockBridge 接回 Create（`04` §3） |
| Create: Central Kitchen | 已安裝（2026-12-25） | 食物產線主力。Slice & Dice 不裝（`04` §9） |
| 讓 TaCZ 槍有耐久的 mod | 決定加入一個（2026-12-18，未安裝） | 候選 TACZ: Durability、TaCZ Fixes；槍也送公會維修台（`11` §10） |
| Create: Immersive TaCZ Integration、Create: Arms Race（含 Reborn）、TaCZ Weapon Research & Blueprints、TACZ_MORE_LEVEL、TaCZ Magazines、TaCZ Addon、TaCZ Accessory Table | 拒絕（2026-12-18） | 槍只從任務拿、槍匠台已拔掉、會跟擴容與特製彈匣衝突，見 `11` §11「不採用」 |

#### 反面教材：Invasion-Mod (Fork)

**時間線**

- 2026-11-30：PR #47 加入，作為 Ch4 守城的核心。同一天 PR #49 在它上面做了 Ch5 火龍。
- 2026-12-04～06：陸續加上死者之王（Ch4 第 5 波）、守城控制 script（PR #117），以及 RC 回饋的修正。
- 2026-12-06：第一次三人、三職業實際守城，玩不起來。

**RC 發生了什麼**

- 入侵怪從四面八方來，還會從 Nexus 外 80～90 格的地底一路挖上來。
- 前鋒沒辦法預判進攻方向，又一直遇到魔法傷害和無視護甲的敵人，根本扛不住。
- 最後三個人不是合作守城，而是在不同方位各自混戰。三職業分工（前鋒承壓、銃士守城、奧術師控場）完全沒有發揮。
- Ch5 的火龍也沒有飛過來，原因到降為支線時都沒查清楚。

**警訊其實一開始就在**

加入當天，`COMPATIBILITY.md` 就寫了這些風險，但當時都接受了：

- Modrinth 下載量約 2,100，作者說明移植時用了 AI 工具，版本更新頻繁。
- 多人與 dedicated server 的穩定性要另外測。
- 入侵怪會破壞方塊。
- jar 裡有 1.21 格式的資料，1.20.1 讀不到，要靠 KubeJS 補 tag、覆寫掉落表才能正常運作。

**補丁一直疊上去**

為了讓它能用，前後加了：`eg_invasion_compat.js`（補 tag）、`kubejs/data/invmod/` 的掉落表覆寫、280 行的 `eg_siege_control.js`（無人暫停、判斷章節、限制最後一波、撤退），還有火龍的多次修正（從 NBT 讀波次、改召喚高度、改從遠方飛入）。這些補丁都在處理 mod 的行為不符合需求，但沒有一個能解決「戰場不可控」這個根本問題。

**學到的事**

1. **多人守城的關鍵是戰場可不可控**，不是怪物多不多、波次多華麗。Minecraft 是沙盒，地形和路線不受限制時，多人防守一定會散開。
2. **先多人實測，再往上蓋內容。** 死者之王、火龍和守城控制都蓋在一個沒有三人實際玩過的系統上，換掉時要一起重做。
3. **補丁越疊越多時，要停下來問是不是選錯 mod。** 補丁通常只能修症狀，修不了設計方向。
4. **加入當天寫下的風險不是寫完就好。** 如果風險會影響這一章的核心玩法，就要在上面蓋內容之前先驗證。

這些教訓已經寫進 §2 的審核問題。

#### 已取代的決定

下面是設計對話裡做過、但後來被實作推翻的決定。保留在這裡，避免有人讀到舊對話後又照做。

| 舊決定 | 現況 | 原因 |
| --- | --- | --- |
| Create 鎖在 `1.20.1-0.5.1.j` 並 pin，不使用 Create 6 | 已整包遷移到 Create 6.x | 2026-07-08 跟 Ad Astra `1.15.20` 一起升級；不要降回去，見 `COMPATIBILITY.md` |
| 守城用 Defend Your Base、The Hordes、Wave Defense、Base Raid + Illager Invasion | 先改用 Invasion-Mod (Fork)，2026-12-07 起主線改用 Gateways to Eternity，Invasion 降為支線 | Invasion 在 RC 多人守城時玩不起來（見上面的「反面教材」）。The Hordes 圍著玩家四面生成、Wave Defense 版本還在 0.2.x，所以這次沒有選它們 |
| TaCZ 在 v0.8.2、Iron's Spells 在 v0.8.1 做技術測試 | 兩者都已在 `v0.9.0` 成為 Gunner、Arcanist 的基礎 | 時程已完成 |

工具類（不是 mod，記錄評估結果）：`dcd887/mc-modpack-mcp`、`dcd887/minecraft-mcp-server`、`justinscott12/modrinth-mcp`、`chouzz/minecraft-mod-dev`、`OGMatrix/mcmodding-mcp`、`Riloox/minecraft-mod-builder`、`cuspymd/mcp-server-mod` 都不採用。它們大多針對 Fabric/NeoForge 的 mod 開發或較新的 Minecraft 版本；產生 SNBT/KubeJS 的工具沒有語法來源，違反 `AGENTS.md` 規則 3；repo 已有 `/quest`、`/kubejs`、`/smoke` 處理同樣的事。

### 7.2 候選清單

時程建議由 Agent 提出，Project Maintainer 決定。`v1.0.0` 的範圍是 Ch0–5，所以大部分候選建議放到 1.0 之後。

| Mod | 1.20.1 Forge 版本（來源） | 可能的角色 | 時程建議 | 注意事項 |
| --- | --- | --- | --- | --- |
| Aggro Indicator | `1.1.5`（Modrinth） | 怪物鎖定玩家時頭上出現提示，讓 Vanguard 看得到戰吼有沒有拉到 | 2026-12-06 已加入 | server 和玩家端都要裝（server 偵測、封包通知）；有渲染 mixin |
| Mowzie's Mobs | `1.8.2`（Modrinth） | 中期 Boss 與菁英怪 | 1.0 後，Ch6 起 | Boss 候選見 §7.4 |
| Meet Your Fight | `1.6.2`（Modrinth） | Boss 認證戰 | 1.0 後 | Boss 候選見 §7.4 |
| Bosses of Mass Destruction | `1.1.2`（CurseForge，非官方 Forge 移植，2024-01） | 後期 Boss | 1.0 後 | 1.20.1 版已停更；需要 CerbonsApi |
| Progressive Bosses | `4.3.12`（Modrinth） | 讓原版 Boss 隨擊殺次數變強 | 待討論 | 主線 Boss 不是原版 Boss，作用有限 |
| Born in Chaos | `1.7.5`（Modrinth） | 怪物池、Invasion 波次、支線地城 | 1.0 後 | 要控制生成，避免前期難度暴增 |
| Mutant Monsters | `8.0.8`（Modrinth，2025-11） | 菁英怪 | 1.0 後 | 同上 |
| The Graveyard | `3.1`（CurseForge／Modrinth，2024-02） | 墓地結構與不死生物 | 1.0 後 | Forge 支援到 1.20.1 為止；需要 GeckoLib |
| Goety | `2.5.61.1`（Modrinth） | 死靈魔法與 Boss | 待討論 | 會成為第二套魔法系統，跟 Iron's Spells 的 Arcanist 重疊 |
| Create: Alloyed | `2.1.0`（Modrinth，beta） | 鋼與青銅，Create 後勤材料 | 1.0 後 | 作者不再更新 1.20.1 |
| Create: Steam 'n' Rails | `1.7.3`（Modrinth） | Create 火車擴充，公會據點之間的後勤 | 1.0 後 | 版本頁沒有寫 Create 的版本範圍，安裝前先讀 jar 確認跟 Create 6.0.8 相容 |
| Create Big Cannons | `5.11.0`（Modrinth，2026-02） | 工程部的前哨站防禦，銃士負責校準火力（`04` §6） | Ch7 前哨站的守備戰定案後再評估 | changelog 寫明支援 Create 6.0.8，需要 Ritchie's Projectile Library。砲彈會炸方塊、打得到隊友，對 Boss 可能太強 |
| Create: Copycats+ | 有 1.20.1 Forge 版（Modrinth，版本未查） | 可以套材質的裝飾方塊，幫玩家蓋自己的據點 | 可選 | 純裝飾，但 Create 6 相容性與內顯效能都要先確認 |
| Ad Astra 附加 mod（例如 Giselle Addon） | `6.20`（Modrinth） | 星界遠征擴充 | 1.0 後，Ch7 起 | 2026-12-11 評估不建議加：主要接 Mekanism 這類已拒絕的科技 mod，也沒有確認到對應 `1.15.20` 的版本。火箭與太空服的進度用 KubeJS 和 Create 半加工做 |
| Mystical Agriculture | `7.0.24`（Modrinth） | 資源農場 | 1.0 後 | §6：要設門檻，不能種出 Boss、龍鋼、Avaritia 等關卡材料 |
| Paragliders | `20.1.3`（Modrinth，2025-07） | 探索用滑翔，交通分級的第一段 | 2026-12-11 評估優先考慮 | 只能往下滑，不算太早的無限制飛行，但要確認耐力與按鍵會不會跟 Better Combat 衝突 |
| Small Ships | `2.0.2`（Modrinth） | 海上遠征 | 1.0 後 | 同上，屬於交通分級的一環（§6） |
| Immersive Aircraft | `1.5.0`（Modrinth） | 飛機 | 1.0 後，晚期 | 同上，太早出現會讓探索與 Ad Astra 失去意義 |
| Tempad | `2.3.4`（Modrinth，2024-07） | 傳送 | 1.0 後，晚期 | 同上；已有 Waystones |
| Botania | `1.20.1-456`（Modrinth） | 自然魔法與自動化 | 1.0 後 | 原本就延後到 v1.0 之後再審 |
| Touhou Little Maid | `1.5.3`（Modrinth） | 生活與後勤支援 | 2026-12-12 已加入（[backlog](backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md) §2） | §6：只當生活支線，不是第四職業或自動戰鬥部隊；戰鬥模式跟著章節開（`eg_maid_combat.js`） |
| SlashBlade: Resharped | `1.9.6x`（CurseForge） | 拔刀劍 | 不採用 | 前鋒的太刀改用 Epic Fight 做，見 `11` §2 |
| Refined Storage | `1.12.4`（Modrinth，2023-11） | 數位倉儲 | 上太空之後再評估（2026-12-18，§7.1） | 已有 Sophisticated Storage；為了避免數位倉儲重疊已拒絕 AE2（§7.1） |

### 7.3 設計對話裡的其他候選

Project Maintainer 在 ChatGPT 的設計對話中討論過下面這些 mod，2026-12-02 整理進來。「定位」是當時討論出的角色，不代表已核准。版本欄寫「CurseForge？」的，是 Modrinth 上找不到 1.20.1 Forge 版，安裝前要確認來源與第三方下載。

**裝備成長與職業**

| Mod | 1.20.1 Forge 版本 | 定位 | 注意事項 |
| --- | --- | --- | --- |
| Lukas' Weapon Leveling | `3.2.0`（Modrinth） | 武器與盔甲的使用熟練度 | 中期成長系統。2026-12-17 定：三職業各一條熟練度，分批進，動工前先給強度表（`11` §1） |
| TACZ Weapon Leveling Updated | CurseForge？ | 讓 TaCZ 的槍也吃 Weapon Leveling | 依賴上一列。頁面寫 TaCZ 1.1.8，本包是 1.2.0-hotfix；TaCZ Fixes 內建的槍械等級是替代方案（`11` §10） |
| Apotheosis Modern Ragnarok: Zero | `8.0.1`（CurseForge） | 讓 TaCZ 的槍吃 Apotheosis 詞條與寶石 | 已安裝（2026-12-11），見 §7.1 的 Apotheosis |
| Epic Knights | `10.15`（Modrinth） | Vanguard 的盔甲、盾牌與武器 | 可選；跟 Simply Swords 部分重疊 |
| Silent Gear | `3.6.7`（Modrinth） | 公會制式裝備、工程製裝、副武器，零件綁 Create 加工 | 不能取代 Simply Swords 或 Celestisynth 成為最強近戰 |
| Allthemodium | `3.0.1`（Modrinth） | 只當材料：Celestisynth 終局基底、太空電梯框架、神格化兵裝材料 | 不開它的工具與武器線；礦不能隨便挖 |
| L2 Artifacts | `2.4.28`（Modrinth） | 職業 Build 與 Boss 掉落遺物，Ch3 起分章節開放 | 已有 Artifacts；Curios 槽位要分階段開（前期 2–3，終局最多約 8） |
| Enigmatic Legacy | `2.30.1`（Modrinth，2024-08） | 禁忌遺物、終局神秘線 | 已安裝，目前只當遺物鑑定所秘藏池的獎勵；`09` Seven Curses 提案的前提；不能前期亂掉落 |
| Relics | `0.8.0.13`（Modrinth） | 遺物 | 跟 Artifacts、L2 Artifacts 重疊，三選一或二選一 |
| Item Borders | `1.2.2`（Modrinth，2024-11） | 物品欄格子依稀有度顯示外框，搭配已安裝的 Legendary Tooltips | 2026-12-06 已加入，client-only；2026-12-24 移除，外框改由 `eg_tier_slots.js` 畫 |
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
| Five Celestial Pillars | `1.27.2`（CurseForge，2026-12-13，Modrinth 沒搜到） | Ch9 之後奧術師的進階路線，或借它的 Boss 當章節關卡。有時間、花、聲音、夢、線五個學派，加上五座塔、守護者 Boss 與五套防具 | 2026-12-14 評估：先觀望，不跟 Ch7 一起加。All Rights Reserved。作者說還有三個守護者沒完成；塔會生成在平原、櫻花林等前期到得了的地方，頁面沒提到能用設定關掉；一次多 25 個以上法術，另外兩職業沒有對等內容。還沒下載測試，加入前要實際施放每個法術確認跟 Iron's `3.16.4` 相容 |
| Ars Nouveau | `4.12.7`（Modrinth） | 魔法工程、自訂法術、儀式 | 1.0 之後；太早加會讓 Arcanist 變全能 |
| Ars Elemental | CurseForge？ | Ars 的元素分化 | 依賴 Ars Nouveau |
| Ars 'n Spells | `3.3.5`（Modrinth） | Ars Nouveau 與 Iron's Spells 的橋接 | 依賴兩者 |
| Occultism | `1.158.0`（Modrinth） | 黑魔法、召喚、儀式支線 | 1.0 之後 |
| Forbidden & Arcanus | `2.2.6`（Modrinth，2024-03） | 禁忌材料、高階兵裝核心 | 1.0 之後；Create 只做半加工，保留它自己的儀式與鍛造 |

**據點、倉儲與防禦**

| Mod | 1.20.1 Forge 版本 | 定位 | 注意事項 |
| --- | --- | --- | --- |
| Tom's Simple Storage | `1.7.1`（Modrinth） | 前中期的簡易倉儲終端 | 2026-12-18 決定加入，見 §7.1；不要同時加 AE2 |
| Storage Drawers | `12.15.1`（Modrinth） | 實體倉儲 | 跟已安裝的 Sophisticated Storage 重疊 |
| Create: Enhanced Schematicannon | `1.0.3`（Modrinth） | 星界前哨站藍圖部署 | 只部署副據點，不搬主基地、公會核心與大工廠 |
| Prefab、Capsule | `1.10.0.2`、`8.0.251`（Modrinth） | 小型據點與補給部署 | 同上 |
| Structurize | CurseForge？ | 開發者與管理員的藍圖工具 | 不給玩家用 |
| Silence's Turrets、Warlery's HQ、Advanced Tower Defense | Silence's Turrets：CurseForge？；另外兩個未查 | 守城砲台 | 砲台強在守城，不能秒殺單體 Boss；要吃彈藥與維修。2026-12-18 改評估 TACZ Turrets（MIT，用玩家的槍與子彈，黃銅槍台吃 Create 轉速），門邊架槍台的風險見 `11` §11 |
| Create Crafts & Additions | `1.3.3`（Modrinth） | Create 電力 | 2026-12-21 加入：多人測試回饋應力來源不夠，電動馬達把 Ad Astra 燃煤發電機的電轉成應力 |
| Create Slice & Dice | `3.6.0`（Modrinth） | Create 自動料理 | 可接 Farmer's Delight 補給。2026-12-17 定：Central Kitchen 為主，這個只留切片機或不裝（`04` §9） |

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

### 7.4 範圍提醒

這份清單加上已安裝的 mod，數量已經接近 kitchen-sink pack，而 EG:SF 的主角是戰役結構（`AGENTS.md`）。建議依下面的原則挑選：

- **Boss 與怪物：** Mowzie's Mobs、Meet Your Fight、Bosses of Mass Destruction、Cataclysm、Born in Chaos、Mutant Monsters、The Graveyard、Goety 的數量比 Ch6–11 的章節還多。每一章先決定需要哪一隻 Boss，再挑 mod，不要整個 mod 一起加。
- **交通：** Paragliders、Small Ships、Immersive Aircraft、Tempad、Steam 'n' Rails 要排成分級（例如滑翔 → 船 → 火車 → 飛機 → 傳送），每一級綁一個章節門檻。
- **近戰：** 後期前鋒用 Epic Fight，不加 SlashBlade（`11` §2）。
- **遺物與倉儲：** Artifacts（已安裝）、L2 Artifacts、Relics、Enigmatic Legacy 都是飾品或遺物；Sophisticated Storage（已安裝）、Tom's Simple Storage、Storage Drawers、Refined Storage 都是倉儲。同類只挑真的有不同定位的。
- **魔法：** 設計對話建議的順序是 Familiars → T.O Magic 或 Geomancy+ 二選一 → 1.0 之後再考慮 Ars Nouveau、Occultism、Forbidden & Arcanus。
- 一次一批，依 §6 分開高風險的組合。
- **玩家端渲染：** 每加一個改渲染的 mod，都要在 Windows 內顯確認，而這一輪到 `v1.2.0` 都還沒測。
