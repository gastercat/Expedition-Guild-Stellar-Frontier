# EG:SF docs/design 設計來源索引

`docs/design/` 收錄 Expedition Guild: Stellar Frontier 的設計來源文件。這些文件可以包含設計意圖、未來計畫、已拒絕想法、backlog 項目、歷史脈絡與探索筆記。它們不是當前實作真相。

若要確認當前實作與進度真相，請優先檢查以下來源：

- `docs/PROGRESSION_OVERVIEW.md`
- `docs/releases/`
- `config/ftbquests/quests/` 底下的 active FTB Quests files
- `kubejs/` 底下的 KubeJS files
- packwiz metadata，例如 `pack.toml`、`index.toml`、`mods/*.pw.toml`
- compatibility notes，例如 `docs/operations/COMPATIBILITY.md`

設計文件應作為決策用的來源材料閱讀，而不是某個系統已安裝、已實作、已平衡，或已在遊戲內啟用的證據。它們不應覆蓋 release notes、packwiz metadata、active quest files、KubeJS files，或 compatibility documentation。

## 設計來源文件庫

Phase 1 與 Phase 2 建立了初始 corpus 結構。Phase 3A-3F 完成第一輪擴寫。Phase 4B 將各檔案狀態標頭從 skeleton status 更新為 expanded status。

- `01_EGSF_Genesis_Design.md` - 專案 identity、原始 loop、技術 baseline，以及 guild campaign 方向。
- `02_EGSF_Direction_Reframe_Player_Feel.md` - requester 需求、玩家體感修正、Chapter 0 onboarding、reward pacing、Inventory-first（現況盤點優先）與 Experience-filter（體驗篩選）框架。
- `03_EGSF_Class_Progression_Calamity_Layer.md` - Vanguard / 前鋒、Gunner / 銃士、Arcanist / 奧術師、公會階級、職業配置指引、Boss Gate（Boss 關卡門檻）、類 Calamity 進度設計，以及未來 v0.9.x 職業定位擴展參考。
- `04_EGSF_System_Integration.md` - Create guild engineering、storage/logistics、公會兵裝進化、龍災、公會核心、rarity presentation、endgame/godforging，以及星界後勤。
- `05_EGSF_Mod_Integration_Scope_Review.md` - mod 候選評估層、Inventory-first（現況盤點優先）、Experience-filter（體驗篩選），以及已接受方向 / 候選 / 延後 / 拒絕的 direction rules。
- `BUILD_STYLE.md` - 公會建築設計語言：把建築社群的通用做法（調色盤、深度、骨架、屋頂、比例）整理成規則，供 `scripts/build_hq.py` 用程式產生 Create 藍圖。
- `06_EGSF_RPG_Server_Archaeology.md` - 將 RPG server archaeology 轉譯成可重用的 EG:SF 設計原則，而不是複製舊系統。
- `07_EGSF_Friends_Content_Preview.md` - v0.8.x 朋友內容預覽 / content visibility layer，不是完整 class 或 endgame 系統。
- `08_EGSF_Astral_Infusion_Design.md` - 星界灌注（Astral Infusion）機制提案，定義武器記憶系統「Astral-Witnessed」稱號的觸發方式。狀態為 proposed draft，第 9 節決策已拍板，技術可行性與材料尚待驗證。
- `09_EGSF_Seven_Curses_Backlash_Design.md` - 以 Enigmatic Legacy 的 Ring of the Seven Curses 作為 Forbidden Debt「世界反噬」懲罰的提案。狀態為 proposed draft，開放決策尚待 Project Maintainer 決定，Enigmatic Legacy 尚未安裝，可行性只有 static evidence。
- `backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md` - 僅列入 backlog / 尚未實作的 lightweight Hypixel-style life/RPG systems。

## 應該使用哪個檔案

- 專案 identity、原始概念與技術 baseline：`01_EGSF_Genesis_Design.md`
- 玩家體感、onboarding、rewards，以及安全實作框架：`02_EGSF_Direction_Reframe_Player_Feel.md`
- 職業角色、公會階級、職業配置指引、Boss Gate（Boss 關卡門檻）、轉職 / 副職 / 融合職業方向：`03_EGSF_Class_Progression_Calamity_Layer.md`。Vanguard 四階武器路線在 Vanguard 段落；職業限制三層、轉職規則、兵裝庫、預留技能、融合職業與連攜技的具體細節在 §11
- Create 後勤、龍災、公會核心、godforging、大型系統與星界後勤：`04_EGSF_System_Integration.md`。兵裝進化鏈、龍鋼、大數字、稀有度外框、公會核心等級、合約板、部門聲望、行星分階段與前哨站評級的具體細節在 §13
- mod add/remove decisions、候選分類與 scope review：`05_EGSF_Mod_Integration_Scope_Review.md`。Project Maintainer 提出的候選 mod、已拒絕與延後的 mod 記在 §12，提案新 mod 前先查這一節
- 舊 RPG server inspiration，以及可重用的 progression / loot / armory 原則：`06_EGSF_RPG_Server_Archaeology.md`
- v0.8.x 面向朋友體驗的 content preview decisions：`07_EGSF_Friends_Content_Preview.md`
- 星界灌注、Astral-Witnessed 稱號，以及 Ad Astra 進度線上的武器紀念機制：`08_EGSF_Astral_Infusion_Design.md`。這份提案依賴的武器記憶系統、`#egsf:trackable_weapons` tag 與 Bossbane 稱號目前都尚未實作，材料來源 Celestisynth 也還沒加入模組包，安裝狀態以 `docs/operations/COMPATIBILITY.md` 與 packwiz metadata 為準。
- Forbidden Debt 的世界反噬、七詛咒之戒的強制配戴與淨化任務線：`09_EGSF_Seven_Curses_Backlash_Design.md`。這份提案與星界灌注無關，Enigmatic Legacy 目前沒有加入模組包，安裝狀態以 `docs/operations/COMPATIBILITY.md` 與 packwiz metadata 為準。
- 必須暫時停放的 lightweight life/RPG side-system ideas：`backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md`
- 當前實作真相：使用 `docs/PROGRESSION_OVERVIEW.md`、`docs/releases/`、active FTB Quests files、KubeJS files、packwiz metadata，以及 `docs/design/` 以外的 compatibility docs。

## 朋友預覽回饋入口

朋友測試時，請先從 `README.md` 的「專案導覽」、「協作與回饋流程」與「Issue 與 Pull Request 最小規則」開始。若回饋涉及 v0.8.x 朋友內容預覽的設計脈絡，再閱讀 `07_EGSF_Friends_Content_Preview.md`。

設計回饋可以放在 Issue 或 Pull Request 說明裡，但請明確標示它是玩家感受、設計建議，或已在遊戲中重現的問題。這個索引只負責指出設計來源，不負責新增治理規則。

## Legacy Notes

以下檔案是早期 quest design drafts：

- `docs/archive/planning/QUEST_DESIGN.md`
- `docs/design/questline.md`

`docs/design/questline.md` 仍可僅作歷史參考。它可能描述較舊的 Chapter 0-7 planning，且不應覆蓋目前 Chapter 0-11 的 FTB Quests 實作。

檢查當前 quest truth 時，請使用 `config/ftbquests/quests/` 底下的 active FTB Quests files 與 `docs/PROGRESSION_OVERVIEW.md`。
