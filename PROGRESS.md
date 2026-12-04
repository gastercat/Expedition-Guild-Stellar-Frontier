# Progress

最後更新：2026-12-04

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

## 已合併、尚未在遊戲內測試

下面這些 PR 只確認過 dedicated server 能啟動。發 `v1.0.0-rc1` 前要在遊戲內測一輪，測試步驟在各 PR 的說明裡。

- 測試前先從最新的 `main` 匯出 `.mrpack`，網路慢時用 `/offline` skill 同時做一份離線版。
- 至少有一輪要用**非 OP 帳號**測：#89 之後所有 command reward 都靠 `elevate_perms` 執行，單人開作弊或 OP 帳號測不出問題。

- #74 Ch0–3 獎勵重整與通往 Naga 的引導任務。
- #75 FTB Ultimine。
- #77 GameStage 實際用途：暮色森林與 Ad Astra 的維度鎖、職業限定任務。
- #78 Ch5 三職業第四階任務（戰吼讓龍降落已在 2026-12-03 遊戲內確認）。
- #79 Gunner 子彈教學與 Ch1–5 槍械階梯。
- #80、#81、#82 三職業防具線（LesRaisins Armor、Immersive Armors、各章防具任務）。Ch4 奧術師的元素法袍是第一個用 command reward 的選擇獎勵。
- #83 Gunner 低仇恨（需要 Gunner 與 Vanguard 兩人測試）。
- #84 Ch1 公會總部藍圖、建材訂單與藍圖加農炮 5 倍速（要用新世界測）。
- #85 隱藏 Ch6–11 預告章節。
- #87 Ch4 入侵第五波由死者之王領軍；#92 死者之王再帶 3 隻 Creeper Artillery 砲兵。
- #88 結局「終章：遠征公會」的標題與全伺服器公告。
- #89 所有 command reward 加上 `elevate_perms`（非 OP 玩家才拿得到 stage、法術捲軸）。
- #90 起始裝備每人一份、Ch1 付費轉職（試用期免費一次，之後 8 個裂隙通量）。
- #91 GraveStone 墓碑（含 Curios 飾品欄）與 Ch0「公會死亡保險」`keepInventory` 切換。

## TODO

- **按鍵衝突**（2026-12-02 生存試玩回饋）：Project Maintainer 在遊戲內把按鍵設定好後，提供該 instance 的 `options.txt`，再由 Agent 整理成整合包的預設按鍵。直接把 `options.txt` 放進包裡會在每次更新時洗掉玩家自己的畫面與音量設定，所以要用只在第一次啟動套用的方式（例如 Default Options 這類 mod），加入前照 `/add-mod` 評估。FTB Ultimine 的連鎖鍵預設是 `` ` ``，也要一起檢查。

## 測完再決定

這些在 PR 裡刻意沒處理，等 rc1 前的遊戲內測試結果再決定：

- **防具數值**：LesRaisins Defender（24 護甲／10 韌性）是 pack 裡最強的防具，可能要調。用 `kubejs/data/lrarmor/armor_data/` 或 Immersive Armors 的 `overwriteValues`。
- **LesRaisins 的裝飾套裝**（FBI／ATF／IRS／DEA／Joker）用了真實機構名稱，目前可以合成。要不要從 JEI 隱藏？
- **Steampunk 套裝**（二段跳、無摔落傷害）已鎖成任務限定，但還沒有任務發。可以放進遺物鑑定所的獎勵池。
- **死者之王的掉落**：原版掉落表有死靈之書法術書和鮮血法杖，對 Ch4 的奧術師可能太早。
- **Ch4 會不會遇到龍**：Ch5 的龍在第八波出現，沒有章節限制。Ch4 為了湊裂隙通量打到第八波時也會出現。
- **死者之王與砲兵的難度**：太難可以調 `eg_ch4_dead_king.js` 的 `DK_GUNNERS`。

## 尚未實作

2026-12-02 對照 `docs/design/02`–`04` 與目前的任務、KubeJS 重新盤點。

### v1.0.0 前建議補上（Ch0–5 範圍內）

- **玩家文件過期**：`docs/player/PLAYER_GUIDE.md` 與 `docs/testing/TESTING_GUIDE.md` 還是 v0.8 朋友測試時期的內容，rc1 前要對照 Ch0–5 改寫。


### 可以先做輕量版

- **Guild Tier**（`03` §3、§11.3）：目前只有 Ch1「本部驗收：E 級」這個名字。可以先只在各章的驗收任務用階級名稱（E → D → C）當里程碑文案，不做系統。
- **職業技能**（`03` §11.5）：只有 Vanguard 有主動技能（戰吼）。Gunner 的弱點標記、Arcanist 的元素標記可以照戰吼的做法（原版物品 + `ItemEvents.rightClicked` + stage）各做一個。

### 依設計屬於 v1.0.0 之後

- 職業裝備限制三層、轉職規則、融合職業、連攜技與戰術指令（`03` §5–6、§11.1、§11.7–11.8）。
- 龍災的完整分段（元素盾、核心階段）、冰龍與雷龍、龍鋼研究（`04` §5、§13.3）。
- 公會核心等級與守城失敗後果、合約板與部門聲望、Guild Threat、Forbidden Debt（`04` §8、§13.6–13.7）。
- 大數字顯示、背包格子的稀有度外框（Item Borders）（`04` §13.4–13.5）。
- Ch6–11（目前是【預告】，v1.0.0 在任務書中隱藏）。延後到 Ch6 之後的 mod：Celestial Artifacts（Ch6）、Fallout Gunpack（Ch7–8）、Create Big Cannons（rc1 之後）。
- 設計提案 `08`（Astral Infusion）與 `09`（Seven Curses Backlash）。

## 已知問題

- `EGSF-v0.8.1-Render-Native-Crash`：已以 `CLOSED_UNRESOLVED` 關閉，根因未知。朋友推測 Twilight Forest 的 Naga Boss 可能讓部分 Windows 內顯筆電閃退，沒有 log 佐證。若再次發生，保存 crash report、`latest.log` 與重現步驟後另開 incident。
