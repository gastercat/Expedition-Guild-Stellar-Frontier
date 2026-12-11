# EG:SF 輕量生活 RPG 系統（Hypixel 風格）｜backlog

最後更新：2026-12-12
狀態：backlog，尚未實作。2026-12-12 Project Maintainer 決定四個系統都要做，方向見 §2，細節還沒設計。
用途：停放四個參考 Hypixel SkyBlock 的輕量公會系統，避免它們在其他工作時悄悄混進範圍。
不能用來：當成已核准的工作清單，或做真正的技能經驗、寵物、僕從系統。

## 0. 摘要

- 四個系統：公會研究圖鑑、公會後勤設施、女僕／遺物夥伴／職業輔助、公會戰利品殿堂。
- 2026-11-29 決定延到 v1.0 之後。
- 2026-12-10 Project Maintainer 決定先補「公會本身」：合約板 → 公會核心 → 研究圖鑑與戰利品殿堂。後勤設施與女僕／遺物夥伴沒有跟著提前。
- 經濟這塊已經另外做了（星輝幣、合約板、軍需處、Lightman's Currency 的玩家商店與拍賣所），這四個系統不要再做一套。
- 2026-12-12 Project Maintainer 決定四個系統都做，各自的方向見 §2。原本「第一版接在 Ch1、不新開章節、只用 FTB Quests」的限制作廢：合約板、軍需處與遺物鑑定所都已經是獨立章節。

## 1. 四個系統

| 系統 | 內容 | 想給玩家的感覺 |
| --- | --- | --- |
| 公會研究圖鑑（Guild Research Codex） | 用打勾清單記錄發現過的東西、材料、Boss、遺物或路線 | 進度有被公會記下來，但不是真的研究系統 |
| 公會後勤設施（Guild Logistics Facilities） | 用簡單的任務表現公會廚房、倉庫、工坊、軍械庫或補給區 | 據點像一個正在運作的公會設施 |
| 女僕／遺物夥伴／職業輔助 | 給 Touhou Little Maid、遺物或職業輔助一個輕量的支援定位 | 保留生活與支援的味道，但不是第四職業，也不是寵物系統 |
| 公會戰利品殿堂（Guild Loot Hall） | 展示或清點 Boss 頭像、稀有掉落、遺物與遠征紀念 | 戰利品與勝利讓全隊看得到 |

## 2. 實作方向（2026-12-12，Project Maintainer 決定）

| 系統 | 方向 | 還沒決定 |
| --- | --- | --- |
| 公會研究圖鑑 | 獨立的「公會圖鑑」章節，每章一排登錄任務（材料、怪物、結構），用 repo 已驗證的 `item`、`kill`、`structure`、`dimension` task | 登錄要不要收走物品、獎勵給多少星輝幣 |
| 公會後勤設施 | 獨立的設施章節（廚房、倉庫、工坊、軍械庫、補給區） | 怎麼和合約板的炊事部、工程部、軍械部、奧術院分工，避免同一個部門有兩套任務 |
| 女僕／遺物夥伴／職業輔助 | 現在就加 Touhou Little Maid（先走 `/add-mod`），再設計支線 | 女僕能做到哪裡：不能是第四職業，也不能自動化主要的戰鬥循環（`05` §6） |
| 公會戰利品殿堂 | 實體展示廳：在公會據點擺出 Boss 頭像、稀有掉落與遠征紀念，任務引導玩家擺放 | 展示廳由玩家自己蓋還是放預製結構、任務怎麼確認「擺上去了」、Boss 頭像和遺物鑑定所（會收走頭像）怎麼分 |

### 2.1 公會圖鑑（2026-12-12，Project Maintainer 定案）

- 定位：主線記「做了什麼」，圖鑑記「見過什麼」。只收主線沒要求、但世界裡找得到的結構、怪物與材料，不重複登錄主線已經有的任務（例如 Naga 庭院、擊敗巫妖）。
- 版面：一章一列，每列四格（地點 `structure`／`dimension`、生物 `kill` 1 隻、材料 `item`、遺跡紀念 `item`），每格 1–2 條，最後一格「整頁完成」依賴前面全部。
- 登錄不收走：`item` task 不寫 `consume_items`，照 `data.snbt` 的 `default_consume_items: false`，持有就算完成。同一顆 Boss 頭像可以先登錄、再拿去遺物鑑定所交掉。
- 解鎖：跟著章節開放，第 N 章那一列依賴前一章的完成任務（照 `scripts/build_contracts.py` 的 `CH1`–`CH5` 寫法），不劇透後面的地點。
- 獎勵：每條 1 枚星輝幣，整頁完成 5 枚，加一行職員評語，不發物品（不會跳章）。Ch0–5 約 40 條，全部做完約 70 枚。
- 第一個 PR 做 Ch0–Ch5。Ch6 等章節解除隱藏再補。
- 第一版條目（2026-12-12 Project Maintainer 定案，30 條，ID 都從 jar 查過）：

| 章 | 主題 | 地點 | 生物 | 材料／紀念 |
| --- | --- | --- | --- | --- |
| Ch0 | 主世界地表 | `#minecraft:village`、`minecraft:pillager_outpost` | `minecraft:witch` | `minecraft:amethyst_shard` |
| Ch1 | 法師與奇幻結構 | `irons_spellbooks:pyromancer_tower`、`irons_spellbooks:mountain_tower` | `irons_spellbooks:pyromancer` | `iceandfire:pixie_dust` |
| Ch2 | 地底與 Create 的礦 | `minecraft:mineshaft`、`terramity:court_of_gnomes` | `terramity:cave_gnome` | `create:raw_zinc` |
| Ch3 | 暮色森林外圍與下界 | `twilightforest:hedge_maze`、`minecraft:fortress` | `twilightforest:kobold`、`minecraft:wither_skeleton` | `twilightforest:raven_feather` |
| Ch4 | Terramity 異常樣本 | `terramity:chthonic_cathedral`、`terramity:infested_laboratory` | `terramity:hellrok`、`terramity:megabite` | `terramity:ruby`、`terramity:sapphire` |
| Ch5 | 海、奇獸 | `iceandfire:cyclops_cave`、`iceandfire:siren_island` | `iceandfire:sea_serpent`、`iceandfire:cockatrice` | `iceandfire:siren_tear`、`iceandfire:cyclops_eye` |

  - 排除：loot-gate 關掉的結構（Cataclysm、Iron's 地下墓穴等、蛇髮女妖神殿、九頭蛇洞穴、龍穴龍巢、試煉尖塔、Apotheosis 高塔）、主線已有的（Naga 庭院、地城、暮色森林維度、主線 Boss、龍骨）、合約板與鑑定所會收的（奧術精華、`terramity:chthonic_crystal` 與靈魂）、Boss 頭像（留給戰利品殿堂）。
  - Ch4 原本是暮色森林深處，跟 Ch3 重複，改成 Terramity；Ch2 的地精保留，當 Terramity 的入門。
- 做法：比照合約板，用 script 產生章節檔並加 `--check` 給 CI 跑，放在「公會設施」分組。結構 ID 動工時用 `scripts/find_in_jars.py` 從 jar 查，不憑記憶寫。

共同原則：

- 每個系統都保持很小，不要讓玩家多學一套大型系統。
- 它們是公會據點的風味層，不是新的進度骨架，不擋主線。
- 要用錢就接星輝幣，不另開貨幣。
- 一個系統一個 PR。動工前先寫小的設計提案，再改任務檔。

## 4. 明確不做

- 真正的技能經驗、寵物系統、僕從系統。
- 另一套貨幣、商店或拍賣：要用錢就接現有的星輝幣、軍需處與 Lightman's Currency。
- 不改 Ch3–5 與 Ch9–11 的主線任務。

## 5. 之後可以接的內容

已經做好、可以直接接上的公會內容（2026-12-12）：

- 合約板（`contracts.snbt`）：炊事部、工程部、軍械部、奧術院的可重複訂單，發星輝幣。後勤設施可以從這些部門長出來。
- 遺物鑑定所（`relic_appraisal.snbt`）：交 Boss 頭像換飾品。戰利品殿堂可以從這裡延伸。
- 軍需處（`quartermaster.snbt`）：用星輝幣買補給、附魔書與印記。

mod：

- 暮色森林：支線遠征的發現紀錄。
- Terramity：異常樣本、災厄風格的支線。
- Touhou Little Maid：支援與生活內容。現況：**還沒安裝**。`05` 原本把它排在 1.0 之後，2026-12-12 改成現在就加，先走 `/add-mod`。
- Artifacts 與 Curios：遺物收藏與 Build 多樣性。現況：遺物鑑定所已經用 Boss 頭像與 Terramity 素材換飾品，戰利品殿堂可以從這裡延伸。
- Simply Swords：武器展示或軍械庫進度。
- Lootr 與地城內容：戰利品殿堂或遠征紀念。

動工前重新掃一次 Ch1、目前的任務、已安裝的 mod 與 CHANGELOG，先寫小的任務設計提案，再改 FTB Quests 檔。
