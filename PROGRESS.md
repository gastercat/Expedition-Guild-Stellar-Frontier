# Progress

最後更新：2026-11-29

## 目前版本

- `v0.8.2-vertical-slice`（GitHub pre-release，commit `da696eb`，2026-11-29 發佈，runtime 測試 `PARTIAL`）。
- 技術基線：Minecraft `1.20.1`、Forge `47.4.10`、Java `17`、Create `1.20.1-6.0.8`、Ad Astra `1.20.1-1.15.20`。
- Pack CI 在 `main` 上通過。CI 通過只代表 dedicated server 能啟動。

## 目前目標

- 2026-11-29 決定：`v0.8.2` 之後不再發佈朋友測試版，直接開發到正式版 `v1.0.0`。中間的版本號（例如 `v0.9.0`）只當開發里程碑，不另外發佈。
- 下一個里程碑是 `v0.9.0` Class Identity Expansion：TaCZ 給 Gunner、Iron's Spells 給 Arcanist、Vanguard 武器特色，各一個 PR。
- 沒有朋友測試，多人連線、Windows 內顯筆電與完整遊玩路線的驗證要另外安排，見下方「已知問題」與 `v0.8.2` release notes 的 Runtime Test Result。
- `docs/ROADMAP.md` 仍寫著 v0.8.2 後收集朋友回饋與 v0.9.0 發佈，之後另開 PR 同步。
- 原 v0.8.x 的 Lightweight Guild Systems 延後，見 [`ROADMAP.md`](docs/ROADMAP.md)。

## 尚未實作

以下系統只存在於設計文件，遊戲中還沒有：

- 三職業目前只有起始裝備與被動加成，還沒有職業技能。Arcanist 的法術來自 Iron's Spells，屬於 mod 本身的內容，不是公會的職業技能。
- Ch4–11：只有任務層骨架，章節標題標示【預告】。
- 真正的 Boss 戰、Guild Threat、Dragon Disaster、wave／raid 系統。
- 職業技能、裝備鎖、職業融合。
- 設計提案 `08`（Astral Infusion）與 `09`（Seven Curses Backlash）。

## 已知問題

- `EGSF-v0.8.1-Render-Native-Crash`：已以 `CLOSED_UNRESOLVED` 關閉，根因未知。朋友推測 Twilight Forest 的 Naga Boss 可能讓部分 Windows 內顯筆電閃退，沒有 log 佐證。若再次發生，保存 crash report、`latest.log` 與重現步驟後另開 incident。
