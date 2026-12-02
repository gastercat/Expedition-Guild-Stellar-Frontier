# Progress

最後更新：2026-12-02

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

## TODO

- **按鍵衝突**（2026-12-02 生存試玩回饋）：Project Maintainer 在遊戲內把按鍵設定好後，提供該 instance 的 `options.txt`，再由 Agent 整理成整合包的預設按鍵。直接把 `options.txt` 放進包裡會在每次更新時洗掉玩家自己的畫面與音量設定，所以要用只在第一次啟動套用的方式（例如 Default Options 這類 mod），加入前照 `/add-mod` 評估。FTB Ultimine 的連鎖鍵預設是 `` ` ``，也要一起檢查。

## 尚未實作

2026-12-02 對照 `docs/design/02`–`04` 與目前的任務、KubeJS 重新盤點。

### v1.0.0 前建議補上（Ch0–5 範圍內）

- **戰吼強制降落**：2026-12-02 已決定 Ch5 的 Vanguard 用戰吼讓龍降落（被嘲諷的龍每個 tick `setFlying(false)`、`setHovering(false)`），還沒寫進 `eg_vanguard_war_cry.js`。對應 `04` §5 龍災的「落地破甲」階段。
- **Ch5 的職業成長斷層**：`03` §2 的每人 DPS 目標是 Ch5 30，但 Vanguard 的武器進化只到 Ch4（22），Gunner 的軍械改裝也只到 Ch4；只有 Arcanist 在 Ch5 有「奧術院：雷暴」。
- **Class Setup 簡報**（`03` §4）：Ch3、Ch4 有三職業分開的準備任務，Ch2、Ch5 沒有。
- **Ch4 的 Boss**：`ROADMAP.md` 的 v1.0.0 段落寫「Ch4 守城 Boss 待定」，目前 Ch4 只有 Nexus 的入侵波次，沒有指定 Boss。
- **職業登記可以無限改領**（`03` §11.2）：改領就換職業，沒有次數或冷卻。1.0 要不要至少限制次數，需要 Project Maintainer 決定。
- **公會總部藍圖**：`schematics/eg_guild_hq.nbt` 已經有了，還沒接進任何任務。

### 可以先做輕量版

- **Guild Tier**（`03` §3、§11.3）：目前只有 Ch1「本部驗收：E 級」這個名字。可以先只在各章的驗收任務用階級名稱（E → D → C）當里程碑文案，不做系統。
- **職業技能**（`03` §11.5）：只有 Vanguard 有主動技能（戰吼）。Gunner 的弱點標記、Arcanist 的元素標記可以照戰吼的做法（原版物品 + `ItemEvents.rightClicked` + stage）各做一個。

### 依設計屬於 v1.0.0 之後

- 職業裝備限制三層、轉職規則、融合職業、連攜技與戰術指令（`03` §5–6、§11.1、§11.7–11.8）。
- 龍災的完整分段（元素盾、核心階段）、冰龍與雷龍、龍鋼研究（`04` §5、§13.3）。
- 公會核心等級與守城失敗後果、合約板與部門聲望、Guild Threat、Forbidden Debt（`04` §8、§13.6–13.7）。
- 大數字顯示、背包格子的稀有度外框（Item Borders）（`04` §13.4–13.5）。
- Ch6–11（目前是【預告】）。延後到 Ch6 之後的 mod：Celestial Artifacts（Ch6）、Fallout Gunpack（Ch7–8）、Create Big Cannons（rc1 之後）。
- 設計提案 `08`（Astral Infusion）與 `09`（Seven Curses Backlash）。

## 已知問題

- `EGSF-v0.8.1-Render-Native-Crash`：已以 `CLOSED_UNRESOLVED` 關閉，根因未知。朋友推測 Twilight Forest 的 Naga Boss 可能讓部分 Windows 內顯筆電閃退，沒有 log 佐證。若再次發生，保存 crash report、`latest.log` 與重現步驟後另開 incident。
