# docs/design 設計來源索引

`docs/design/` 放的是設計來源：設計意圖、未來計畫、拒絕過的想法與 backlog。這些文件**不代表已經實作**。

要確認目前做了什麼，看這些：

- [`docs/PROGRESSION_OVERVIEW.md`](../PROGRESSION_OVERVIEW.md)、[`CHANGELOG.md`](../../CHANGELOG.md)
- `config/ftbquests/quests/` 的任務檔、`kubejs/` 的 script
- packwiz metadata（`pack.toml`、`index.toml`、`mods/*.pw.toml`）與 [`COMPATIBILITY.md`](../operations/COMPATIBILITY.md)

設計文件和上面這些不一致時，以上面為準。

## 應該使用哪個檔案

| 要做的事 | 讀這份 |
| --- | --- |
| 職業定位、Guild Tier、Class Setup 簡報、Boss Gate、轉職、副職、融合職業 | [`03`](03_EGSF_Class_Progression_Calamity_Layer.md)。前鋒的武器路線移到 `11` §2；職業限制、轉職、兵裝庫、預留技能、融合職業與連攜技的細節在 §11 |
| Create 後勤、倉儲、公會核心、威脅與聲望、合約板、星界後勤（行星、據點、太空電梯）、終局材料 | [`04`](04_EGSF_System_Integration.md) |
| 兵裝進化、前鋒武器路線、大數字與稀有度外框、星紋、失竊軍械、頭目武器、口徑樣品、特製彈匣、軌道砲、鍛造外觀變異、奧術師的斷杖（蒼穹聖扉 · 緘默之翼）、法杖升級與三龍元素融合 | [`11`](11_EGSF_Guild_Arsenal.md)。2026-12-18 從 `04` 拆出；§12 鍛造外觀變異只是提案，先做探針；§13 奧術師的終局法杖「蒼穹聖扉 · 緘默之翼」；§14 奧術師 Ch1–6 的法杖三線升階與星痕、引星、元素刃（2026-12-28 已實作），終局三龍融合（只有設計） |
| 各章節的任務內容與敘事：Ch0–6 補給線、龍災與龍鋼、第 7 章（登月） | [`12`](12_EGSF_Chapter_Content.md)。2026-12-18 從 `04` 拆出 |
| 跨章節的故事：第一遠征隊、櫃台、隊長與鐵片，暗線、失竊軍械、各部門與隱藏故事（有全部劇情） | [`13`](13_EGSF_Story.md)。2026-12-21 新增 |
| 加、移除或升級 mod；任務獎勵會不會跳關 | [`05`](05_EGSF_Mod_Integration_Scope_Review.md)。審核問題 §2、體驗篩選 §4、獎勵節奏 §5；已拒絕、延後與候選的 mod 記在 §7，提案新 mod 前先查 |
| 星界灌注、Astral-Witnessed 稱號（Ad Astra 進度上的武器紀念） | [`08`](08_EGSF_Astral_Infusion_Design.md)。提案；依賴的武器記憶系統與 Celestisynth 都還沒有 |
| Forbidden Debt 的世界反噬、七詛咒之戒 | [`09`](09_EGSF_Seven_Curses_Backlash_Design.md)。提案；Enigmatic Legacy 已安裝，但只當秘藏池獎勵 |
| 公會研究圖鑑、後勤設施、戰利品殿堂這類輕量生活系統，以及公會聚落藍圖的提案 | [`backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md`](backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md) |
| 公會自製武器、槍、方塊、介面與特效的外觀：底色、能量色、標誌、隆重程度、會動的部分 | [`ART_STYLE.md`](ART_STYLE.md)。2026-12-27 新增 |
| 公會建築的外觀與藍圖做法 | [`BUILD_STYLE.md`](BUILD_STYLE.md)。2026-12-22 換成聚落風格；舊的灰色城堡版封存在 [`archive/BUILD_STYLE_castle.md`](archive/BUILD_STYLE_castle.md) |
| 任務文案與 mod 物品的中文用語 | [`TRANSLATION_GLOSSARY.zh-TW.md`](TRANSLATION_GLOSSARY.zh-TW.md) |

## 已移除的設計文件

2026-12-06 移除，內容在 git 歷史裡還找得到（`git log --diff-filter=D -- docs/design/`）。

| 文件 | 移除原因 |
| --- | --- |
| `01` Genesis Design | 專案身分已經寫進 `AGENTS.md`；技術基線還寫 Create `0.5.1.j`，已過時 |
| `02` Direction Reframe | Ch0 公會入職已完成；獎勵節奏併進 `05` §5，現況盤點與體驗篩選本來就在 `05` §3–4 |
| `06` RPG Server Archaeology | 原則已經併入 `03`、`04` 的設計，內容重疊；也還寫著 Create `0.5.1j` |
| `07` | 2026-12-04 精簡文件時移除（#101） |
| `10` | 沒有進過 repo：守城、難度分級與 Ch4 巫妖的設計只在已關閉的 draft PR #116 裡，大多已實作 |
