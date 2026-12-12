# Expedition Guild: Stellar Frontier

中文名：遠征公會：星界邊境

## 這是什麼？

Expedition Guild: Stellar Frontier 是 Minecraft `1.20.1` Forge 的多人戰役模組包。主角是公會戰役：加入公會、登記職業、一起訓練、討伐 Boss、守住據點，最後屠龍。它不是把很多 mod 堆在一起的 kitchen-sink pack。

整個戰役由 FTB Quests 任務書帶著走。每一章都告訴三個職業各自要準備什麼，並用 GameStages 和 KubeJS 鎖住跳關的路線。

## 目前狀態

- 最新版本是正式版 [`v1.0.0`](https://github.com/gastercat/Expedition-Guild-Stellar-Frontier/releases/tag/v1.0.0)（2026-12-09）。
- `v1.0.0` 的範圍是 Ch0–5，以 Ice and Fire CE 的火龍作為結局。Ch6「龍族的回應」已開放；Ch7–11（星界遠征、職業融合、終局）留到之後，目前在任務書裡隱藏。
- 單人測試過一部分，多人連線、非 OP 帳號與 Windows 內顯還沒完整測過（測試狀態 `PARTIAL`）。遇到問題請照下面「回報問題」回報。
- 進度、待辦與已知問題以 [`PROGRESS.md`](PROGRESS.md) 為準。

## 怎麼玩

1. 到 [Releases](https://github.com/gastercat/Expedition-Guild-Stellar-Frontier/releases/latest) 下載 `EGSF-v1.0.0.mrpack`。
2. 用 [Prism Launcher](https://prismlauncher.org/) 或 [Modrinth App](https://modrinth.com/app) 匯入。CurseForge App 不能匯入 `.mrpack`。
3. 建議分配 6 GB 以上的記憶體。多人遊玩時，server 和每個玩家都要用同一個版本。

## 戰役：Ch0–5

| 章 | 標題 | 重點 |
| --- | --- | --- |
| 0 | 遠征啟程 | 報到，認識任務書、地圖、Waystones、隊伍與區塊保護 |
| 1 | 職業訓練場 | 選址建本部、三選一登記職業；支線用 Create 藍圖加農炮蓋公會總部 |
| 2 | 討伐前準備 | 第一條 Create 加工線，鍛造、炊事、探險三個部門備料 |
| 3 | 第一討伐令 | 三職業演習，打開暮色森林，擊敗 Naga |
| 4 | 守城演習 | 用「公會討伐令」開門守住據點，第五波迎戰死者之王與 3 隻砲兵；支線「裂隙防衛戰」守 Nexus |
| 5 | 災變與龍 | 屠龍備戰，焦土先遣隊與火龍兩張討伐令，打倒火龍帶回龍心；三職業換上公會神裝 |

第一次玩先看 [`docs/player/PLAYER_GUIDE.md`](docs/player/PLAYER_GUIDE.md)。每章的完成條件與獎勵見 [`docs/PROGRESSION_OVERVIEW.md`](docs/PROGRESSION_OVERVIEW.md)。

## 三職業

| 職業 | 定位 | 成長路線 |
| --- | --- | --- |
| Vanguard（前鋒） | 近戰前排、Boss 承壓 | Simply Swords 武器進化；戰號角的戰吼會把附近的怪（包括龍）拉過來 |
| Gunner（銃士） | 遠程、守城、清怪 | TaCZ 槍械階梯（Ch1 手槍 → Ch5 半自動步槍）、Create 子彈線、弱點觀測鏡、低仇恨被動 |
| Arcanist（奧術師） | AOE、控場、治療 | Iron's Spells 'n Spellbooks，每章發新的法術捲軸；Ch2–5 法杖階梯；元素湧現 |

三個職業都有自己的防具線，每章換一整套；Ch5 屠龍之後各有一件公會神裝。拿別職業或還沒解到那一章的裝備，威力只剩 25%。

## 主要 mod

- 戰役與進度：FTB Quests、GameStages、KubeJS
- 戰鬥：Simply Swords、Better Combat、Timeless and Classics Zero（TaCZ）、Iron's Spells 'n Spellbooks
- Boss 與事件：The Twilight Forest、Gateways to Eternity、Ice and Fire CE、Invasion-Mod (Fork)
- 後勤：Create、Create: TaCZ Automation、Farmer's Delight、Sophisticated Backpacks／Storage
- 多人：FTB Teams、FTB Chunks、Simple Voice Chat、Waystones、Xaero's Minimap／World Map

完整清單與版本鎖定以 `mods/*.pw.toml` 和 [`docs/operations/COMPATIBILITY.md`](docs/operations/COMPATIBILITY.md) 為準。不要自行升級 Create 或 Ad Astra。

## 回報問題

最有用的回報會包含：

- 發生在哪一章、哪個任務。
- 原本想做什麼，實際發生了什麼。
- 有沒有 crash report、`latest.log` 或截圖。
- 如果是平衡問題，請描述具體情境，例如「太難」「太拖」「不知道下一步要做什麼」。

測試的檢查重點與回報格式見 [`docs/testing/TESTING_GUIDE.md`](docs/testing/TESTING_GUIDE.md)。

## 參與開發

先讀 [`AGENTS.md`](AGENTS.md)（AI Agent 與協作者共用的規則）。歡迎小範圍、可回滾的協作，例如測試回報、文件修正與相容性研究；所有修改都走獨立 branch 與 Pull Request，不直接改 `main`。

| 文件 | 內容 |
| --- | --- |
| [`PROGRESS.md`](PROGRESS.md) | 目前版本、目標、待辦與 1.0 之後的方向 |
| [`CHANGELOG.md`](CHANGELOG.md) | 版本變更紀錄，也是 GitHub Release 說明的來源 |
| [`docs/PROGRESSION_OVERVIEW.md`](docs/PROGRESSION_OVERVIEW.md) | Ch0–5 的任務、獎勵與 stage |
| [`docs/operations/COMPATIBILITY.md`](docs/operations/COMPATIBILITY.md) | 相容性策略與版本鎖定 |
| [`docs/collaboration/VERIFIED_FORMATS.md`](docs/collaboration/VERIFIED_FORMATS.md) | 已驗證的 FTB Quests、KubeJS、GameStages 格式 |
| [`docs/player/PLAYER_GUIDE.md`](docs/player/PLAYER_GUIDE.md)、[`docs/testing/TESTING_GUIDE.md`](docs/testing/TESTING_GUIDE.md) | 玩家指南與測試指南 |
| [`docs/design/INDEX.md`](docs/design/INDEX.md) | 設計來源（不等於已實作） |

### Repo 結構

| 路徑 | 用途 |
| --- | --- |
| `pack.toml`、`index.toml`、`mods/*.pw.toml` | packwiz metadata，是「目前裝了什麼」的唯一依據。`index.toml` 由 `packwiz refresh` 產生；`pack.toml` 的 `version` 只在發佈時修改。 |
| `config/`、`defaultconfigs/`、`kubejs/`、`schematics/` | 會進入 `.mrpack` 的設定、任務、KubeJS 與藍圖。 |
| `.packwizignore` | 排除不進 pack 的檔案，根目錄新增檔案前先確認已排除。 |
| `scripts/` | CI 也會跑的檢查；`scripts/ci/` 是 dedicated server smoke test。 |
| `.claude/skills/` | Claude Code 的 repo 專用操作步驟（`/release`、`/quest`、`/kubejs`、`/add-mod`、`/smoke`、`/offline`、`/server-pack`、`/gateway`、`/irons-spell`、`/guild-gear`）。 |
| `.github/` | PR template 與 Pack CI。 |
