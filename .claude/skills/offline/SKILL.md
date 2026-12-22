---
name: offline
description: 把 packwiz 匯出的 .mrpack 做成離線版：要下載的 mod 都從本機找出來（packwiz 快取、Prism instance），用 sha512 驗證後直接包進 overrides/mods/，讓 Yoi 匯入 Prism 時不用連網下載 mod。Yoi 要離線版，或要匯出測試包給 Yoi 時使用（Yoi 網路慢，一般版和離線版一起給）。只供本機測試，不散布。
argument-hint: [來源 .mrpack，或要匯出的 branch]
---

# /offline

Yoi 的網路慢，Prism 匯入一般版 `.mrpack` 時要下載將近一百個檔案，常常卡住。離線版把這些 jar 直接包進檔案（2026-12-21 約 550 MB，會隨 mod 增加），匯入時不用下載。

**離線版只給 Yoi 本機測試。** 裡面重新打包了第三方 mod 的 jar，不能上傳、附在 PR 或 Release，也不能分享給別人。要給別人的永遠是一般版 `.mrpack`。

## 1. 先有一般版

離線版是從一般版改出來的。還沒有的話，從要測的 branch 或 worktree 匯出（疊加的 PR 從最上層的 branch 匯出）：

```bash
packwiz mr export -y -o <repo 根目錄>/EGSF-<描述>-<short-sha>.mrpack < /dev/null
```

`*.mrpack` 已被 `.gitignore` 和 `.packwizignore` 排除。

## 2. 做離線版

```bash
python3 -I .claude/skills/offline/build_offline_mrpack.py <repo 根目錄>/EGSF-<描述>-<short-sha>.mrpack
```

輸出在同一個資料夾，檔名加上 `-offline`。Script 會：

1. 讀 `modrinth.index.json` 的 `files`，也就是匯入時要下載的 mod。CurseForge 的 mod 本來就由 packwiz 包在 `overrides/mods/` 裡，不用處理。
2. 依序在這些地方找 jar：`--search` 指定的資料夾、packwiz 快取（`~/Library/Caches/packwiz/cache`）、每個 Prism instance 的 `minecraft/mods/`。
3. 只採用 sha512 和 index 一致的檔案，同名但不同版本的 jar 不會被拿去用。
4. 把 jar 放進 `overrides/mods/`，再把 `files` 清空。`dependencies`（Minecraft、Forge 版本）保持不變。

找不到的 jar 會連同下載網址列出來，script 以 exit 1 結束，不會產生檔案。這時候：

- 剛跑過 `/smoke` 或 `/kubejs` 的本機 server 的話，加上 `--search <WORK_DIR>/mods`。
- 還是缺的話，加 `--download` 從 index 的網址下載，下載後一樣用 sha512 驗證。新加的 mod 第一次做離線版時通常需要這一步。

## 3. 檢查

Script 最後會印出結果，確認：

- `files to download: 0`
- `dependencies` 的 Forge 版本和 `pack.toml` 相同
- `jars in overrides/mods` 和一般版相同：等於一般版要下載的 mod 加上原本就包在 `overrides/mods/` 的 jar。不會等於 `mods/*.pw.toml` 的數量，因為 client 限定的 jar 可能在 `client-overrides/`，槍包 zip 另外算在 `gun pack zips`

再確認 Prism 已經有這個 Forge 版本，否則匯入時 Prism 還是要下載 Forge：

```bash
ls ~/Library/Application\ Support/PrismLauncher/libraries/net/minecraftforge/forge/ | grep <mc>-<forge>
```

沒有的話告訴 Yoi：匯入時只會下載 Forge 本身，不會下載 mod。

## 4. 交給 Yoi

- 告訴 Yoi 兩個檔案的位置、大小和包含的 commit，網路慢的話用離線版。
- 提醒 Yoi：匯入完可以刪掉離線版，不要分享出去。
- 在 PR 或 `/smoke` 測試紀錄寫用的是離線版，並註明「jar 以 sha512 驗證過，與一般版相同」。
- 舊的離線版很占空間（每個約 550 MB），Yoi 確認不用之後再刪，刪之前先問。
