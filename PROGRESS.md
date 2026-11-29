# Progress

最後更新：2026-11-29

## 目前版本

- `v0.8.2-vertical-slice`（GitHub pre-release，commit `da696eb`，2026-11-29 發佈，runtime 測試 `PARTIAL`）。
- 技術基線：Minecraft `1.20.1`、Forge `47.4.10`、Java `17`、Create `1.20.1-6.0.8`、Ad Astra `1.20.1-1.15.20`。
- Pack CI 在 `main` 上通過。CI 通過只代表 dedicated server 能啟動。

## 目前目標

- 發佈 `v0.8.2`：Ch0–3 垂直切片已在 `main`（兩職業、Naga、任務文案、試驗假人），Yoi 單人測試過職業加成、Gunner 箭矢加成與 Naga 討伐。發佈後請朋友實際玩一個晚上，收集節奏、職業手感與 Naga 難度的回饋。目前還沒有任何朋友回饋紀錄。
- 接著開始 `v0.9.0` Class Identity Expansion：TaCZ 給 Gunner、Iron's Spells 給 Arcanist、Vanguard 武器特色，各一個 PR。三職業都能玩才發佈 v0.9.0。
- 原 v0.8.x 的 Lightweight Guild Systems 延後，見 [`ROADMAP.md`](docs/ROADMAP.md)。

## 尚未實作

以下系統只存在於設計文件，遊戲中還沒有：

- Arcanist：暫時移出，等加入法術 mod 再回來。Vanguard／Gunner 目前只有起始裝備與被動加成，還沒有技能。
- Ch4–11：只有任務層骨架，章節標題標示【預告】。
- 真正的 Boss 戰、Guild Threat、Dragon Disaster、wave／raid 系統。
- 職業技能、裝備鎖、職業融合。
- 設計提案 `08`（Astral Infusion）與 `09`（Seven Curses Backlash）。

## 已知問題

- `EGSF-v0.8.1-Render-Native-Crash`：已以 `CLOSED_UNRESOLVED` 關閉，根因未知。朋友推測 Twilight Forest 的 Naga Boss 可能讓部分 Windows 內顯筆電閃退，沒有 log 佐證。若再次發生，保存 crash report、`latest.log` 與重現步驟後另開 incident。
