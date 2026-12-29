# Expedition Guild: Stellar Frontier

中文名：遠征公會：星界邊境

## 這是什麼？

Expedition Guild: Stellar Frontier 是 Minecraft `1.20.1` Forge 的多人戰役模組包。主角是公會戰役：加入公會、登記職業、一起訓練、討伐 Boss、守住據點，最後屠龍。它不是把很多 mod 堆在一起的 kitchen-sink pack。

整個戰役由 FTB Quests 任務書帶著走，背後有一條貫穿全部章節的故事：你不是公會派出的第一支遠征隊。每一章都告訴三個職業各自要準備什麼，並用 GameStages 和 KubeJS 鎖住跳關的路線。

## 目前狀態

- 最新版本是 [`v1.3.0`](https://github.com/gastercat/Expedition-Guild-Stellar-Frontier/releases/latest)（2026-12-29）。可以玩到 Ch6「龍族的回應」，以及可重複的支線「失竊軍械」。
- Ch7「月球上有人在回話」正在設計：造火箭、修復月球上的廢棄前哨站、守住它。Ch8–11（火星、職業融合、終局）在任務書裡隱藏。
- 這版的重點：公會櫃台與十一位職員、三個職業的公會自製武器、維修台與升級儀式台、建築兌換，以及倉庫與產線。完整內容見 [`CHANGELOG.md`](CHANGELOG.md)。
- 單人測試過一部分，非 OP 帳號的領獎與買賣也單人測過；多人連線、光影與整包的 Windows 內顯還沒完整測過（測試狀態 `PARTIAL`）。遇到問題請照下面「回報問題」回報。
- 進度、待辦與已知問題以 [`PROGRESS.md`](PROGRESS.md) 為準。

## 怎麼玩

1. 到 [Releases](https://github.com/gastercat/Expedition-Guild-Stellar-Frontier/releases/latest) 下載最新的 `.mrpack`（例如 `EGSF-v1.3.0.mrpack`）。
2. 用 [Prism Launcher](https://prismlauncher.org/) 或 [Modrinth App](https://modrinth.com/app) 匯入。CurseForge App 不能匯入 `.mrpack`。
3. 建議分配 6 GB 以上的記憶體。多人遊玩時，server 和每個玩家都要用同一個版本。開服可以用 `/server-pack` 打包的 server zip。

## 戰役

| 章 | 標題 | 重點 |
| --- | --- | --- |
| 0 | 遠征啟程 | 報到，認識任務書、地圖、Waystones、隊伍與區塊保護 |
| 1 | 職業訓練場 | 選址建本部、三選一登記職業；支線用 Create 藍圖加農炮蓋公會總部 |
| 2 | 討伐前準備 | 第一條 Create 加工線，鍛造、炊事、探險三個部門備料 |
| 3 | 第一討伐令 | 三職業演習，打開暮色森林，擊敗 Naga |
| 4 | 守城演習 | 用「公會討伐令」開門守住據點，第五波迎戰死者之王與 3 隻砲兵；支線「裂隙防衛戰」守 Nexus |
| 5 | 災變與龍 | 屠龍備戰，焦土先遣隊與火龍兩張討伐令，打倒火龍帶回龍心；三職業換上公會神裝 |
| 6 | 龍族的回應 | 用 Create 蓋龍爐、灌注龍鋼，討伐冰龍、雷龍、焰魔與獄髓巨獸；三職業的龍鋼武器與全職業的曜星龍魂鎧甲 |
| 支線 | 失竊軍械 | Ch5 起可重複的討伐令，搶回三職業的戰備箱，頭目材料打造公會改裝武器 |

第一次玩先看 [`docs/player/PLAYER_GUIDE.md`](docs/player/PLAYER_GUIDE.md)。每章的完成條件與獎勵見 [`docs/PROGRESSION_OVERVIEW.md`](docs/PROGRESSION_OVERVIEW.md)。

## 三職業

| 職業 | 定位 | 成長路線 |
| --- | --- | --- |
| Vanguard（前鋒） | 近戰前排、Boss 承壓 | 一把會換形狀的「變形神兵」，從 Ch1 用到最後，只強化、不換新（`main` 上，下一版發佈）；戰號角的戰吼會把附近的怪（包括龍）拉過來 |
| Gunner（銃士） | 遠程、守城、清怪 | TaCZ 槍械階梯（Ch1 手槍 → Ch5 半自動步槍 → Ch6 突擊、精準、弓三條線）、Create 子彈線、弱點觀測鏡、低仇恨被動 |
| Arcanist（奧術師） | AOE、控場、治療 | Iron's Spells 'n Spellbooks，每章發新的法術捲軸；Ch1–6 公會法杖階梯，Ch4 起分火、冰、雷三線；星痕、引星與元素刃；元素湧現 |

三個職業都有自己的防具線，每章換一整套；Ch5 屠龍之後各有一件公會神裝，Ch6 全職業共用曜星龍魂鎧甲。拿別職業或還沒解到那一章的裝備，威力只剩 25%。

## 主要 mod

- 戰役與進度：FTB Quests、GameStages、KubeJS
- 戰鬥：Better Combat、Simply Swords、Timeless and Classics Zero（TaCZ）、Iron's Spells 'n Spellbooks、Apotheosis（詞綴與寶石）
- Boss 與事件：The Twilight Forest、Gateways to Eternity、Ice and Fire CE、L_Ender's Cataclysm、Invasion-Mod (Fork)
- 後勤與經濟：Create、Create: TaCZ Automation、Farmer's Delight、Sophisticated Backpacks／Storage、Lightman's Currency
- 星界：Ad Astra（Ch7 起）
- 多人：FTB Teams、FTB Chunks、Simple Voice Chat、Waystones、Xaero's Minimap／World Map

完整清單與版本鎖定以 `mods/*.pw.toml` 和 [`docs/operations/COMPATIBILITY.md`](docs/operations/COMPATIBILITY.md) 為準。不要自行升級 Create 或 Ad Astra。

## 授權

- **程式碼**（KubeJS script、檢查工具、設定）：[MIT](LICENSE)。
- **公會自製的內容**（模型、材質、音效、建築、任務文字、故事）：[CC BY-NC-SA 4.0](LICENSE-ASSETS)，要標示出處、不能商用，改作要用同樣的授權。
- **別人的作品**：照原作者的條件，不在上面兩項裡。

哪些檔案算哪一類，寫在 [`NOTICE.md`](NOTICE.md)。

## 素材來源

公會櫃台有五位 NPC 改編自他人的角色設計，都**不得用於商業用途**：

- 炊事長深雪：原角色「溟月」作者[上善无形](https://www.bilibili.com/opus/1231977657712771073)，女僕裝設計 [ZipZipPipe](https://t.bilibili.com/1231980045693616162)。兩者都採 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hant)，深雪的模型與材質也以同樣的授權分享。
- 倉庫管理員、奧術院院長、討伐課長、遺物鑑定師：二次創作，參考 [ZipZipPipe](https://space.bilibili.com/4168597) 的角色設計。2026-12-26 詢問過作者：非商業使用不會追究；作者刻意不為這幾個角色掛授權，形象的權利以各原公司為準。請不要另外取用，有異議時會修改或移除。

完整說明在 [`credits.txt`](kubejs/assets/egsf/credits.txt)，槍包的素材來源在 [`tacz/egsf_armory/credits.txt`](tacz/egsf_armory/credits.txt)。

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
| [`docs/PROGRESSION_OVERVIEW.md`](docs/PROGRESSION_OVERVIEW.md) | Ch0–6 的任務、獎勵與 stage |
| [`docs/operations/COMPATIBILITY.md`](docs/operations/COMPATIBILITY.md) | 相容性策略與版本鎖定 |
| [`docs/collaboration/VERIFIED_FORMATS.md`](docs/collaboration/VERIFIED_FORMATS.md) | 已驗證的 FTB Quests、KubeJS、GameStages 格式 |
| [`docs/player/PLAYER_GUIDE.md`](docs/player/PLAYER_GUIDE.md)、[`docs/testing/TESTING_GUIDE.md`](docs/testing/TESTING_GUIDE.md) | 玩家指南與測試指南 |
| [`docs/design/INDEX.md`](docs/design/INDEX.md) | 設計來源（不等於已實作）。故事寫在 `docs/design/13`，有全部劇情 |

### Repo 結構

| 路徑 | 用途 |
| --- | --- |
| `pack.toml`、`index.toml`、`mods/*.pw.toml` | packwiz metadata，是「目前裝了什麼」的唯一依據。`index.toml` 由 `packwiz refresh` 產生；`pack.toml` 的 `version` 只在發佈時修改。 |
| `config/`、`defaultconfigs/`、`kubejs/`、`schematics/` | 會進入 `.mrpack` 的設定、任務、KubeJS 與藍圖。 |
| `.packwizignore` | 排除不進 pack 的檔案，根目錄新增檔案前先確認已排除。 |
| `scripts/` | CI 也會跑的檢查；`scripts/ci/` 是 dedicated server smoke test。 |
| `.claude/skills/` | Claude Code 的 repo 專用操作步驟，清單見 `CLAUDE.md`。 |
| `.github/` | PR template 與 Pack CI。 |
