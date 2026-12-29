---
name: quest
description: 新增或修改 EG:SF 的 FTB Quests 任務（`config/ftbquests/quests/chapters/*.snbt`）時使用：對照設計文件、沿用已驗證的 SNBT 格式、配 ID 與 GameStage、用公會職員口吻寫文案、檢查獎勵會不會跳過關卡，最後做靜態檢查並整理遊戲內測試步驟。
---

# /quest

撰寫 FTB Quests 任務的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，已驗證的 SNBT 格式以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 為準；本 skill 不重複列出格式，只說明什麼時候去查。

版本基線：`ftb-quests-forge-2001.4.22`。

## 1. 先對照設計

新章節、新的 Boss 或事件任務，先讀 [`docs/design/INDEX.md`](../../../docs/design/INDEX.md) 的「應該使用哪個檔案」。和任務最相關的幾節：

- `05` §5 獎勵節奏：哪些獎勵安全、哪些會跳過關卡。
- `03` §3–4：Guild Tier 與 Class Setup 簡報，每個大階段都要告訴三職業各自該準備什麼。
- `03` §7：Boss Gate 要串起職業準備、公會補給、Create 後勤與防守。
- `04`：公會核心、Create 後勤、合約板、星界後勤等跨章節系統。
- `11`：公會兵裝（進化、星紋、失竊軍械、頭目武器、彈匣）。
- `12`：章節內容（Ch0–6 補給線、龍災、Ch7）。

實作和設計不同時，在 PR 說明理由。

## 2. 讀現況

- **先確認這一章是不是 script 產生的。** 是的話只改 script 再重跑，直接改 `.snbt` 會被 CI 的 `--check` 擋下，下次重跑也會被蓋掉（2026-12-21 #336 踩過）：

| 章節檔 | 產生它的 script |
| --- | --- |
| `codex` | `scripts/build_codex.py` |
| `contracts`、`quartermaster` | `scripts/build_contracts.py` |
| `exchange` | `scripts/build_exchange.py` |
| `facilities` | `scripts/build_facilities.py` |
| `hall` | `scripts/build_hall.py` |
| `stolen_arms` | `scripts/build_stolen_arms.py` |

這張表可能過期，不確定就用 `grep -ln 'quests/chapters' scripts/build_*.py` 查。第 3 節的格式與 ID 規則一樣適用，只是寫在 script 裡。
- 其他章節打開檔案，看現有的任務、依賴與座標（`x`、`y`），不要整份重寫。
- 跨章節的解鎖：看前一章最後一個任務的 ID。Ch1–5 的第一個任務都依賴前一章發 `eg.chapter.<n>` stage 的那個任務（Ch1–3 是 2026-12-06 加的）。
- 任務發放的 GameStage 名稱以 `kubejs/server_scripts/eg_stages.js` 為準（`eg.chapter.<n>.<name>`、`eg.class.<name>`、`eg.gate.<name>`），不要自己發明新的命名規則。

## 3. 寫 SNBT

- 格式從 `VERIFIED_FORMATS.md` 的 FTB Quests 各節複製：command reward、kill task、任一完成依賴、帶 NBT 的物品獎勵、選擇獎勵、用指令發 mod 物品。沒有列在那裡的格式，先找同章或其他章節有沒有用過。都沒有的話，從 jar 內的 class 確認讀取的鍵名（例如 `python3 scripts/find_in_jars.py --javap dev.ftb.mods.ftbquests.quest.reward.RandomReward --mod ftb-quests --code` 看 `readData`），並在 PR 註明來源。
- 沿用檔案原本的排版：tab 縮排、`[ ]`、座標寫成 `0.0d`、kill 數量寫成 `3L`。FTB Quests 在遊戲內存檔時會用同一種格式重寫，排版不同會讓 diff 變得很雜。
- ID 是 16 位大寫十六進位，在整個 `config/ftbquests/quests/` 內必須唯一。第一個字元只能是 `0`–`7`：開頭 `8`–`F` 超出 signed long，FTB Quests 啟動時會換成隨機 ID，玩家進度跟著不見（見 `VERIFIED_FORMATS.md`「ID 開頭不能是 `8`–`F`」，`check_quests.py` 會擋）。同一章沿用既有的編號習慣（例如 Ch5 的 quest 用 `5A…`、reward 用 `5C…`、task 用 `6E…05xx`），接續最大號往下編。
- 一個 GameStage 只能有一個任務發放。
- 要讓 script 完成任務時，`gamestage` 任務讀的是玩家的 **tag**，所以 script 用 `player.addTag(...)`，不是 `player.stages.add(...)`（見 `VERIFIED_FORMATS.md`，2026-12-29 Ch7「組裝日」又踩一次）。
- 結構複雜的物品（例如捲軸、附魔書）用 mod 自己的指令發放，不要手寫 NBT。

## 4. 寫文案

- 口吻是公會職員在對玩家說話：口語、帶一點幽默。標題 12 字以內，描述 1–3 句。
- 不寫開發狀態，例如「占位」「尚未實作」「TODO」。
- 任務條件、獎勵、操作方法（例如傳送門的做法、要下的指令）一個都不能漏。玩家只看得到任務書。
- 大階段的開頭任務，用一兩句話點出三職業各自要準備什麼（`03` §4），不要寫成清單式的作業。
- 用語對照 [`TRANSLATION_GLOSSARY.zh-TW.md`](../../../docs/design/TRANSLATION_GLOSSARY.zh-TW.md)，mod 物品名稱跟遊戲內的繁中翻譯一致。

## 5. 檢查獎勵

每個獎勵都問一次：拿到它，玩家會不會跳過某個關卡？

- **只給某個職業的東西不要寫在任務的獎勵裡**，全隊都領得到。放進 `class_issue.snbt`，由 Rei 發（見 `VERIFIED_FORMATS.md`「獎勵只發給某個職業的人」）。
- 安全：食物、火把、床、儲物、少量鐵或煤、建材、少量 XP、輔助探索的工具。
- 要避免：高階武器或防具、太強的飾品、Ad Astra 進度關鍵物品、火箭材料、過量鑽石、獄髓。
- 例外要有理由，寫在 PR 說明裡。例如 Ch3 公會發給開傳送門用的鑽石，因為傳送門就是那一章的目標。

## 6. 靜態檢查

在 repo 根目錄跑（CI 也會跑同一支）：

```bash
python3 scripts/check_quests.py
```

它檢查 ID 重複、GameStage 重複發放、依賴不存在、command reward 缺 `elevate_perms: true`，以及版面（節點重疊、連線穿過其他節點）。後兩項跳過還沒開放的章節，清單是 script 的 `HIDDEN_CHAPTERS`；開放一章之前，先把它從清單拿掉。

新增任務時先排座標再跑，版面問題照它印出的節點名稱與座標調整。接著跑其他檢查（清單以 `.github/workflows/pack-ci.yml` 為準，包含各個 `build_*.py --check`），再跑 `packwiz refresh`，並一起 commit `index.toml`。

有新的 KubeJS 一起改的話，照 `/kubejs` skill 第 4 步在本機啟動 server。FTB Quests 的 SNBT 語法錯誤不一定會讓 server 起不來，所以要 grep `logs/latest.log` 裡 `ftbquests` 的錯誤行。

## 7. 交給 Project Maintainer 遊戲內測試

在 PR 說明寫一份短的測試步驟：

- 從哪個任務開始，怎麼快速到達。例如 `/gamestage add @s <stage>`，或用 `/ftbquests change_progress` 直接完成前置任務。
- 每個任務的預期結果：解鎖了什麼、拿到什麼獎勵、發放了哪個 stage（可以用 `/gamestage check @s <stage>` 確認）。
- 選擇獎勵要確認有出現選擇畫面，而且只拿到選的那一項。
- 改完 SNBT 後用 `/ftbquests reload` 重新載入；如果沒反應，就重開 server。

## 8. PR 與之後

- PR 說明寫出：玩家體驗有什麼改變、它怎麼支撐公會主線、第一次使用的格式與來源，以及和設計文件不同的地方。
- 回報時照實區分：哪些通過靜態檢查和本機啟動、哪些還沒在遊戲內確認。
- Yoi 在遊戲內確認後，把新格式補進 `VERIFIED_FORMATS.md`，附日期與確認方法。章節內容有變時，同步更新 `docs/PROGRESSION_OVERVIEW.md`。
