# Progress

最後更新：2026-11-29

## 目前版本

- `v0.8.2-vertical-slice`（GitHub pre-release，commit `da696eb`，2026-11-29 發佈，runtime 測試 `PARTIAL`）。
- 技術基線：Minecraft `1.20.1`、Forge `47.4.10`、Java `17`、Create `1.20.1-6.0.8`、Ad Astra `1.20.1-1.15.20`。
- Pack CI 在 `main` 上通過。CI 通過只代表 dedicated server 能啟動。

## 目前目標

- 2026-11-29 決定：`v0.8.2` 之後不再發佈朋友測試版，直接開發到正式版 `v1.0.0`。中間的版本號（例如 `v0.9.0`）只當開發里程碑，不另外發佈。
- `v0.9.0` Class Identity Expansion 已於 2026-11-29 達成：三職業都能玩（Vanguard 三選一近戰武器與荊棘吊墜、Gunner 格洛克 17、Arcanist 初學者日誌與起始法術）。
- 目前目標是 `v1.0.0`：Ch0–5 小而完整，以 Ice and Fire CE 的龍作為結局；Ch6–11 留到 1.0 之後。範圍、Boss 來源與 PR 順序見 [`ROADMAP.md`](docs/ROADMAP.md) 的 v1.0.0 段落。
- 沒有朋友測試，多人連線、Windows 內顯筆電與完整遊玩路線的驗證改到 `v1.0.0-rc1`。
- 原 v0.8.x 的 Lightweight Guild Systems 延後，見 [`ROADMAP.md`](docs/ROADMAP.md)。

## 尚未實作

以下系統只存在於設計文件，遊戲中還沒有：

- 三職業目前只有起始裝備與被動加成，還沒有職業技能。Arcanist 的法術來自 Iron's Spells，屬於 mod 本身的內容，不是公會的職業技能。
- Ch4–11：只有任務層骨架，章節標題標示【預告】。Ch4 守城演習已改為可遊玩內容（Invasion-Mod Nexus 入侵），v1.0.0 還要完成 Ch5。
- 真正的 Boss 戰、Guild Threat、Dragon Disaster、wave／raid 系統。
- 職業技能、裝備鎖、職業融合。
- 設計提案 `08`（Astral Infusion）與 `09`（Seven Curses Backlash）。

## 已知問題

- `EGSF-v0.8.1-Render-Native-Crash`：已以 `CLOSED_UNRESOLVED` 關閉，根因未知。朋友推測 Twilight Forest 的 Naga Boss 可能讓部分 Windows 內顯筆電閃退，沒有 log 佐證。若再次發生，保存 crash report、`latest.log` 與重現步驟後另開 incident。
