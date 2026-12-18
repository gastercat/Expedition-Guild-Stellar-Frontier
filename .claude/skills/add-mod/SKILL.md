---
name: add-mod
description: 新增、移除或升級 EG:SF 的 mod（`mods/*.pw.toml`）時使用：先確認 mod 在公會主線的角色與重疊，查 1.20.1 Forge 版本、前置與授權，用 packwiz 加入，更新 COMPATIBILITY 與 CHANGELOG，最後在本機啟動 server 並整理 client 測試步驟。
---

# /add-mod

新增、移除或升級 mod 的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，相容性政策與目前狀態以 [`COMPATIBILITY.md`](../../../docs/operations/COMPATIBILITY.md) 為準，評估標準以 [`05_EGSF_Mod_Integration_Scope_Review.md`](../../../docs/design/05_EGSF_Mod_Integration_Scope_Review.md) 為準。

目前安裝了哪些 mod、版本是什麼，一律看 `pack.toml`、`index.toml` 與 `mods/*.pw.toml`，不要從文件摘要推斷。

## 1. 先問角色，再找 mod

在 PR 說明（或對話）先回答 `05` §2 的問題：

- 它服務哪一章，或公會主線的哪一段？
- 改善哪一種玩家體驗？支撐哪個職業、公會功能或關卡？
- 跟已安裝的系統重疊嗎？用 `ls mods/` 和 `COMPATIBILITY.md` 的「已知核心系統」確認。
- 需要另外做任務、config、KubeJS、掉落表、配方或平衡嗎？
- 會不會踩到 `05` §4 列出的風險，例如讓一個職業壓過其他職業、跳過 Boss Gate、讓 Create 或 Ad Astra 變得沒用？

答不出明確角色的 mod 先不裝，向 Yoi 回報並建議放進 backlog。`05` §7 已經拒絕或延後的 mod，除非 Yoi 明說要重新評估，否則不加。§7 也列了 Yoi 提出的候選 mod 和版本資訊，提案前先查。

## 2. 選版本

- 必須是 Minecraft `1.20.1`、Forge 版本，而且要相容 `pack.toml` 的 Forge 版本。
- 優先選 Modrinth；只在 CurseForge 上的 mod，確認作者有開放第三方下載。沒開放的話，`.mrpack` 會缺檔案。
- 同一個 mod 有多個 fork 或分支（例如原版和 Community Edition）時，比較最後更新日期、issue 狀態，以及 1.20.1 版是不是 beta，在 PR 寫下為什麼選這個。
- 確認授權：packwiz 只記錄下載連結，不會重新散布 jar。但 mod 的資源（藍圖、結構、材質）如果要複製進 repo，必須有允許散布的授權。

## 3. 查前置與版本需求

下載 jar 到 scratchpad，讀 `META-INF/mods.toml`：

```bash
unzip -p <jar> META-INF/mods.toml
```

- 每個 `mandatory=true` 的依賴都要在 pack 裡，而且版本落在 `versionRange` 內。例如 Uranus 需要 Architectury `>=9.2.14`。
- 看 `side`：只在 client 用的 mod（畫面、音效、小地圖）設 `side = "client"`，只在 server 用的設 `"server"`，其他設 `"both"`。
- 有 mixin 或改動渲染的 mod，在 PR 標記為 client 端高風險，這類 mod 最容易造成 Windows 內顯的閃退。

## 4. 用 packwiz 加入

```bash
packwiz modrinth add --project-id <slug 或 project id> --version-id <version id>
```

- 用 `--version-id` 鎖定版本，不要讓它自動挑最新版。指定 `--version-id` 時，slug 要放在 `--project-id`，不能當位置參數，否則 packwiz 會失敗。
- 符合 1.20.1 Forge 的 version id 可以從 Modrinth API 查：

```bash
curl -s -G "https://api.modrinth.com/v2/project/<slug>/version" --data-urlencode 'game_versions=["1.20.1"]' --data-urlencode 'loaders=["forge"]'
```
- 不要加 `-y`：它會自動接受搜尋結果和前置的預設選項，可能挑到錯的 mod。packwiz 問要不要一起加前置時，逐一確認前置的版本也符合第 3 步的需求。
- 加完檢查新的 `.pw.toml`：`filename`、`side`、`[update]` 都要正確。
- 移除用 `packwiz remove <name>`，並且搜尋 repo 裡還有沒有用到這個 mod 的地方：

```bash
grep -rn "<namespace>:" config kubejs
```

- 升級時，在 PR 寫出舊版本和新版本，並讀過這段期間的 changelog，找有沒有改到設定鍵、物品 ID 或配方。

### TaCZ 槍包

槍包有兩種，加法不一樣：

- **zip 槍包**（例如 edsMCJE）不是 mod。TaCZ 會掃描 `<遊戲目錄>/tacz/` 底下有 `gunpack.meta.json` 的資料夾和 zip，所以 metadata 要放在 `tacz/`：

```bash
packwiz modrinth add --project-id <slug> --version-id <version id> --meta-folder tacz
```

  packwiz-installer 和 `.mrpack` 都會把 zip 裝到 `tacz/<檔名>.zip`。
- **jar 槍包**（例如 Daffa's Arsenal）照一般 mod 加。它啟動時會把槍包匯出到 `tacz/`。

另外注意：

- 授權分兩層。用 packwiz 的下載連結安裝不算重新散布；把槍包的材質、模型複製或改作後放進 repo 才算。TaCZ 預設槍的資源是 CC BY-NC-ND，不能改作；CC BY-NC 的槍包可以改作，要附出處。之後要做公會自己的槍，照 [`/guild-gear`](../guild-gear/SKILL.md)。
- 槍匠工作台的配方已被 `eg_tacz_gates.js` 移除，新槍包的槍一樣只能從任務拿；彈藥組裝台和所有槍包的彈藥配方也被 `eg_tacz_ammo.js` 移除，新槍包的口徑要確認 Create: TaCZ Automation 有彈殼，沒有的話照 `eg_tacz_ammo.js` 加改裝彈配方；配件工作台與所有槍包的配件配方也被 `eg_tacz_attachments.js` 移除，新槍包的配件要放進軍需處的「軍械部：配件課」（`scripts/build_contracts.py`）才拿得到。
- 驗證時用探針數槍：`TimelessAPI.getAllCommonGunIndex()` 依 namespace 分組計數，數量要跟槍包說的一樣（寫法見 `VERIFIED_FORMATS.md` 的「TaCZ 自訂槍包」）。`latest.log` 的 `[tacz/GunPackFinder]` 會列出讀到的槍包。

## 5. Config

- 只覆寫需要改的設定鍵。Jupiter 之類的 config 只要寫要改的項目即可，見 `VERIFIED_FORMATS.md`。
- 鍵名、型別與預設值從 jar 內的 config class 確認（`python3 scripts/find_in_jars.py --javap <config class> --mod <mod> --code`；packwiz 加入後才查得到，找不到 jar 時照 script 印出的提示處理），不要用其他版本的 wiki。
- 改完 `mods/` 或 `config/` 後跑 `packwiz refresh`，並一起 commit `index.toml`。`pack.toml` 只會跟著變 index hash，不要動 `version`。

## 6. 文件

- `COMPATIBILITY.md`：在對應分類加一條，寫明 jar 檔名、授權、前置、狀態標籤（新加的 mod 是 `CURRENTLY_INSTALLED`，還不是 `TESTED`），以及每個覆寫的設定、原本的預設值和理由。設定跟設計文件不同時，也要寫出來。
- `CHANGELOG.md` 的 `Unreleased`：一兩句話，從玩家的角度說明它帶來什麼。
- 移除 mod 時，把 `COMPATIBILITY.md` 那一條改掉，並寫出移除理由。

## 7. 驗證

- 跑 `scripts/` 的檢查，特別是 `check_duplicate_mods.py`。
- 照 `/kubejs` skill 第 4 步在本機啟動 dedicated server。要指定 Java 17 和 `PACKWIZ_PORT`。
- 在 server log 搜尋新 mod 的 namespace，找 `ERROR`、缺少的 tag 或 loot table。
- 新 mod 有結構、箱子戰利品或 loot modifier 時，照 [`/loot-gate`](../loot-gate/SKILL.md) 盤點它在第幾章就拿得到什麼，跟 Yoi 確認要不要擋。舊版格式的 data 可以用 `kubejs/data/` 修補，Invasion-Mod (Fork) 就是這樣處理的。
- Dedicated server 只會載入 `side = "both"` 和 `"server"` 的 mod，**client mod 和渲染問題在這一步完全看不到**。

## 8. 交給 Project Maintainer 測試

- 測試前，用 `packwiz modrinth export` 從要測的 commit 匯出 `.mrpack` 到 repo 根目錄給 Yoi（`.gitignore` 已排除 `*.mrpack`）。
- 在 PR 說明寫 client 測試步驟：進入新世界、打開 mod 的主要內容（指令、物品、結構），以及要特別注意的地方，例如渲染、Windows 內顯、多人連線。
- 回報時照實區分：哪些通過本機 server 啟動、哪些只能在 client 確認。

## 9. 一次一批

一個 PR 只加一個 mod 和它的前置。多個 mod 一起加時，出問題很難知道是哪一個造成的，也不容易回滾。
