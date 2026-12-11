---
name: server-pack
description: 打包 EG:SF 的 dedicated server：從乾淨的 commit 安裝 Forge 與 server 端 mod、先啟動一次確認沒問題，再清掉測試存檔、寫好多人用的 server.properties，壓成可以直接開服的 zip。Yoi 要跟朋友開 server（RC 測試、多人遊玩）時使用。
argument-hint: [要打包的 branch 或 commit，預設 main]
---

# /server-pack

把 pack 做成一個解壓就能開的 dedicated server 資料夾。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，多人測試的判定與紀錄以 [`TESTING_GUIDE.md`](../../../docs/testing/TESTING_GUIDE.md) 的「開服的人要記錄的事」為準。

**Server pack 只給 Yoi 自己開的測試 server 用。** 裡面有 Forge libraries 和第三方 mod 的 jar，不能上傳到 GitHub、PR 或 Release，也不能公開分享。給玩家的一律是 `.mrpack`。

## 1. 選 commit，client 跟 server 要一致

- 預設打包最新的 `main`。在 repo 根目錄 `git pull --ff-only`，或從 `origin/main` 開一個乾淨的 worktree。Script 會拒絕有未 commit 改動的工作目錄。
- 同一個 commit 也要給玩家一般版 `.mrpack`。`/offline` 離線版只給 Yoi 本機測試，不能分享給玩家。Client 和 server 的 mod 或 config 不一致時，玩家會連不上，或連上後出現奇怪的同步問題。

## 2. 打包

```bash
bash .claude/skills/server-pack/build_server_pack.sh [輸出資料夾，預設 repo 根目錄]
```

約 3–5 分鐘。Script 會：

1. 用 `scripts/ci/server_smoke_test.sh` 安裝 Forge 和 server 端的 mod（packwiz-installer `-s server`，client 限定的 mod 不會裝），啟動一次，檢查 crash report 和 KubeJS 錯誤。沒通過就不會產生 zip。
2. 刪掉這次啟動留下的 `world`、`logs`、`local`、玩家名單（`ops.json`、`whitelist.json` 等）和安裝工具的檔案。
3. 寫入 `server.properties`：`online-mode=true`（正版驗證）、`allow-flight=true`（不然騎龍、噴射背包會被當成飛行踢掉）、`spawn-protection=0`、`difficulty=normal`、`max-players=8`。`user_jvm_args.txt` 設成 `-Xmx6G`（`SERVER_MEMORY` 可改）。
4. `eula.txt` 保持 `eula=false`：同意 Minecraft EULA 是開服的人自己的事，Agent 不替 Yoi 同意。
5. 寫入 `EGSF-COMMIT.txt`（完整 commit），複製開服說明 `SERVER_README.txt` 成 `README-EGSF-SERVER.txt`（改了經濟、開服相關的預設值時，記得同步更新這份說明），壓成 `EGSF-server-<short-sha>.zip`。檔名已被 `.gitignore` 和 `.packwizignore` 排除。

本機網路下載原版 server jar 一直失敗時（Forge installer 報 `invalid checksum`）：先用 `curl` 下載 Forge installer log 裡的 `server.jar` 網址，用 `shasum` 確認 sha1 跟網址裡的一致，再加上 `VANILLA_SERVER_JAR=<路徑>` 重跑。

其他可調的環境變數（`JAVA`、`PACKWIZ_PORT`、`MOTD`、`STAGE_DIR`）寫在 script 開頭。

## 3. 交給 Yoi

告訴 Yoi zip 的位置、大小和 commit，以及開服步驟：

1. 解壓到開服的電腦。需要 Java 17：Prism 內建的可以用，沒有的話裝 Temurin 17。
2. 讀過 EULA 後，把 `eula.txt` 改成 `eula=true`。
3. macOS／Linux 執行 `./run.sh`，Windows 執行 `run.bat`。第一次啟動會產生世界，約 1–2 分鐘。
4. 開服的人在 server console 打 `op <自己的名字>`。**其他朋友不要給 OP**：command reward 靠 `elevate_perms` 執行，用非 OP 帳號才測得到真實情況。
5. 朋友連線前，先在 server console 預先生成出生點附近的地圖（Chunky）：`chunky spawn`、`chunky radius 1000`、`chunky start`，用 `chunky progress` 看進度，跑完再開放朋友進來。多人同時跑圖時，server 就不用一邊生成地形一邊處理戰鬥。
6. 朋友從外網連線時，要在路由器開放 TCP `25565`（遊戲）和 UDP `24454`（Simple Voice Chat 語音，`config/voicechat/voicechat-server.properties` 的 `port`），或用 Tailscale、ZeroTier 這類虛擬區網，再把 IP 給朋友。只開 25565 的話，進得了遊戲但聽不到語音。
7. 朋友用同一個 commit 的 `.mrpack` 匯入 Prism。

## 4. 測試時要注意

- `defaultconfigs/`（例如藍圖加農炮 5 倍速）只會套用到新建的世界。舊世界要改 `world/serverconfig/`。
- `keepInventory`（Ch0「公會死亡保險」）是整個 server 共用的。
- 卡頓時先用 spark 判斷是 server 還是 client：`/spark tps` 看 server TPS（20 是滿的）。TPS 正常但畫面卡，是玩家端的 FPS 問題。要找原因時用 `/spark profiler start`，卡頓重現後 `/spark profiler stop`。stop 會把報告**上傳到 spark 的公開網站**並給一個連結，只分享給要看的人。
- 測完把 server 的 `logs/latest.log`、`crash-reports/` 和 client 的 log 留著，照 `TESTING_GUIDE.md` 的「開服的人要記錄的事」記錄結果。回報時照實區分：哪些只是 server 能啟動，哪些在遊戲內確認過。
