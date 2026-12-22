---
name: release
description: 準備 EG:SF 的版本發佈。`/release <tag>` 做前置檢查並開 release prep PR（pack.toml 版本、CHANGELOG）；`/release <tag> publish <full-sha>` 在 Project Maintainer 授權後代為建立 tag 與 GitHub Release；`/release <tag> closeout` 在發佈後補齊 CHANGELOG 的發佈資訊與 PROGRESS。只在 Project Maintainer 手動呼叫時使用。
argument-hint: <tag> [publish <full-sha> | closeout]
disable-model-invocation: true
---

# /release

協助 Project Maintainer 發佈 EG:SF 的新版本。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，測試紀錄與判定以 [`TESTING_GUIDE.md`](../../../docs/testing/TESTING_GUIDE.md) 的「開服的人要記錄的事」為準；本 skill 只寫操作步驟。版本紀錄只有 `CHANGELOG.md` 一份，GitHub Release 的說明直接使用該版本的段落，不另外寫 release notes 檔案。

## 權限邊界

Project Maintainer 手動呼叫本 skill，即授權本次發佈的下列寫入，且只限這些：

- `pack.toml` 的 `version` 欄位（不得改動其他欄位）。
- `CHANGELOG.md`、`PROGRESS.md`。

建立 tag 與 GitHub Release 需要另外的授權：依 `AGENTS.md` 的「Tag 與 GitHub Release」，Project Maintainer 必須指定版本與完整 commit，也就是 `/release <tag> publish <full-sha>`。單純呼叫 `/release <tag>` 不包含這項授權。

本 skill **不授權**：未經 Project Maintainer 在對話中同意就 merge PR、修改 `mods/**`、`config/**`、`kubejs/**`、`index.toml`，或替 Project Maintainer 填寫 runtime 測試結果。

## 發佈流程總覽

| 步驟 | 誰做 | 內容 |
| --- | --- | --- |
| 1. Prep PR | Agent（`/release <tag>`） | 前置檢查、更新 `pack.toml` 版本與 CHANGELOG，開 PR |
| 2. Merge | Project Maintainer | Review 並 merge prep PR，等 `main` 的 Pack CI 通過 |
| 3. 整包測試 | Project Maintainer | 下載該 merge commit 的 `.mrpack` artifact，依 `TESTING_GUIDE.md` 測試 |
| 4. Tag 與 Release | Project Maintainer，或經授權的 Agent（`/release <tag> publish <full-sha>`） | 對**同一個 commit** 打 tag，建立 GitHub Release 並上傳 asset |
| 5. Closeout PR | Agent（`/release <tag> closeout`） | 在 CHANGELOG 補上 commit、asset 與測試結果，更新 PROGRESS，開 PR |

被測試的 commit、被 tag 的 commit 與 `.mrpack` 的來源必須是同一個 commit。步驟 2 之後如果 `main` 又有新的 merge，回到步驟 1 重新確認。

## 步驟 1：`/release <tag>`

### 1-1 確認輸入

- 沒有提供 `<tag>` 時，先問 Project Maintainer。正式 release 的 tag 是 `vX.Y.Z`，例如 `v1.2.0`；pre-release 才加 slug，例如 `v0.8.1-friends-feedback-test`。
- 確認 release 類型：GitHub pre-release 或正式 release。
- 確認 GitHub 上沒有同名的 tag 或 release，`CHANGELOG.md` 也還沒有這個版本的段落。

### 1-2 前置檢查

逐項檢查，任何一項不符合就停止並回報，不要繼續寫入：

1. `main` 最新 commit 的 Pack CI 兩個 job 都是 success。
2. 列出所有指向 `main` 的 open PR，請 Project Maintainer 決定要等它們 merge，還是不納入本版。
3. 讀 `PROGRESS.md`：有沒有未處理的已知問題。有的話先向 Project Maintainer 確認是否仍要發佈。
4. 找出上一個 release：以 `CHANGELOG.md` 最上面的版本段落與 GitHub 最新 release 互相確認。兩者不一致時停止並回報。

### 1-3 整理變更內容

以上一個 release 的 tag（本機沒有時用 `git fetch origin tag <prev-tag>`，或使用 CHANGELOG 該版段落記載的 commit）到 `origin/main` 為範圍：

```bash
git log --oneline <prev>..origin/main
git diff --stat <prev>..origin/main -- mods/ index.toml pack.toml
git diff --stat <prev>..origin/main -- config/ kubejs/
```

- 從 merge commit 找出這段期間 merge 的 PR，讀 PR 標題與描述。
- 從 `mods/*.pw.toml` 的 diff 整理新增、移除與升級的 mod，以及版本號。
- 從 `config/ftbquests/quests/chapters/` 的 diff 整理有變動的章節。
- 分成三類：玩家看得到的變更、技術／打包變更、只有文件的變更。

### 1-4 開 prep PR

在新 branch（例如 `claude/release-<tag>`）上：

1. `pack.toml` 的 `version` 改為 tag 中的版本號（例如 `0.9.0`），執行 `packwiz refresh`，確認 `index.toml` 沒有變動、`pack.toml` 只變動 `version`（與隨之改變的 `[index].hash`，若有）。
2. `CHANGELOG.md`：把 `## Unreleased` 中屬於本版的項目整理成新的版本段落，放在 Unreleased 之下，並補上 1-3 的重點。保留未納入本版的 Unreleased 項目。
   版本段落的開頭加兩行：`發佈：TBD（closeout 時填入 commit 與 asset）`、`Runtime 測試：UNVERIFIED（等待 Project Maintainer 依 TESTING_GUIDE.md 測試）`，不得預先寫 `PASS`。段落最後列出「這版沒有的東西」，參考 `PROGRESS.md` 的「尚未實作」。
3. 執行 `.github/workflows/pack-ci.yml` 列出的所有 `scripts/` 檢查，commit、push，開 draft PR。PR 描述附上「步驟 2–4 的操作清單」（見下方），方便 Project Maintainer 照做。

### 給 Project Maintainer 的步驟 2–4 操作清單

把以下內容填入實際值後放進 PR 描述：

1. Merge 本 PR，等 `main` 的 Pack CI 通過，記下 merge commit 的完整 40 字元 SHA。
2. 在該次 Actions run 的頁面下載 artifact `EGSF-<sha7>`，解壓縮得到 `EGSF-<sha7>.mrpack`，改名為 `EGSF-<tag>.mrpack`。
3. 用這個 `.mrpack`（多人測試時再加上 `/server-pack` 做的 server）依 `docs/testing/TESTING_GUIDE.md` 測試，照「開服的人要記錄的事」保存紀錄（full commit、完成的項目、`PASS`／`PARTIAL`／`UNVERIFIED`、log）。
4. 測試結果可以發佈時，對同一個 commit 打 annotated tag 並 push：

   ```bash
   git fetch origin main
   git tag -a <tag> <full-sha> -m "<版本名稱>"
   git push origin <tag>
   ```

5. 在 GitHub 的 Releases 頁面建立 release：選擇 `<tag>`，依類型勾選 pre-release，上傳 `EGSF-<tag>.mrpack`，說明欄貼上 `CHANGELOG.md` 該版本的段落。本機有 `gh` 的話也可以：

   ```bash
   awk '/^## <tag>$/{f=1;next} /^## /{f=0} f' CHANGELOG.md > notes.md
   gh release create <tag> EGSF-<tag>.mrpack --title "<版本名稱>" --notes-file notes.md
   ```

   是 pre-release 的話，加上 `--prerelease`。

6. 完成後呼叫 `/release <tag> closeout`，並附上測試結果。

步驟 4–5 也可以交給 Agent：測試結果可以發佈時，呼叫 `/release <tag> publish <full-sha>`，並附上測試結果。

## 步驟 4（選擇性）：`/release <tag> publish <full-sha>`

Project Maintainer 用這個指令授權 Agent 對指定 commit 建立 tag 與 GitHub Release。

### 4-1 確認授權與狀態

逐項檢查，任何一項不符合就停止並回報：

1. 指令中有 `<tag>` 與 40 字元的 `<full-sha>`。缺少任何一項就停止，不得自行推斷。
2. `<full-sha>` 是 prep PR 的 merge commit，位於 `origin/main`，而且該 commit 的 Pack CI 兩個 job 都是 success。
3. GitHub 上沒有同名的 tag 或 release。
4. Project Maintainer 提供了測試結果，並明確表示可以發佈。結果是 `PARTIAL` 或 `UNVERIFIED` 時，要再次確認 Project Maintainer 仍要發佈，並在 release 說明中如實標註。
5. 本 session 有建立 tag 與 GitHub Release 的工具與權限。沒有的話（例如雲端 session 不能 push tag，或沒有建立 Release 的工具），改為回報步驟 2–4 的操作清單，請 Project Maintainer 手動完成。

### 4-2 建立 tag 與 Release

1. 對 `<full-sha>` 建立 annotated tag 並 push，不得 push 其他 ref。
2. 下載該 commit 的 CI artifact `EGSF-<sha7>`，取出 `.mrpack` 並改名為 `EGSF-<tag>.mrpack`。
3. 建立 GitHub Release：依類型設定 pre-release，上傳 asset，說明使用 `CHANGELOG.md` 該版本的段落。
4. 回報 tag、release 連結、asset 名稱與大小，以及授權內容（指令原文與日期），接著進行步驟 5。

## 步驟 5：`/release <tag> closeout`

### 5-1 確認發佈結果

- 用 GitHub 工具讀取 `<tag>` 的 release：確認存在、類型（pre-release 與否）、asset 名稱與大小。
- 確認 tag 指向的 commit 與 prep PR 的 merge commit 相同。不同時停止並回報。
- 若 tag 與 Release 由 Agent 建立，closeout PR 的說明要記錄授權內容（指令原文與日期）。
- 向 Project Maintainer 取得測試結果。沒有提供時不得自行填寫，標記為 `UNVERIFIED` 並在回報中列出。

### 5-2 開 closeout PR

在新 branch（例如 `claude/release-<tag>-closeout`）上：

1. `CHANGELOG.md` 該版本段落：把「發佈」改成 commit（short SHA）、asset 名稱與大小、release 類型，「Runtime 測試」換成 Project Maintainer 提供的結果與範圍，用 `PASS`／`PARTIAL`／`UNVERIFIED` 如實標記。
2. `PROGRESS.md`：更新「目前版本」（目前 release、release 狀態、commit）。「目前目標」只依 Project Maintainer 的指示修改；沒有指示時維持原樣，並在 PR 中列出建議。
3. 執行 `.github/workflows/pack-ci.yml` 列出的所有 `scripts/` 檢查，commit、push，開 draft PR。

## 回報

每個步驟結束時回報：做了什麼、檢查結果、PR 連結、下一步由誰做什麼。任何跳過或未執行的檢查都要明列。
