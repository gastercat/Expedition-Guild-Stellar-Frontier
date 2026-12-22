---
name: smoke
description: 和 Project Maintainer 一起做遊戲內 smoke test：匯出 .mrpack 給 client，在本機起一個開著 RCON 的 dedicated server，Yoi 用 client 連進來玩，Agent 用 RCON 下測試指令、即時讀 server log 抓錯誤，最後依 TESTING_GUIDE「開服的人要記錄的事」整理結果。只在 Project Maintainer 手動呼叫時使用。
argument-hint: [要測的 branch、PR 或功能]
disable-model-invocation: true
---

# /smoke

和 Yoi 一起做遊戲內 smoke test 的操作步驟。判定規則與必填紀錄以 [`TESTING_GUIDE.md`](../../../docs/testing/TESTING_GUIDE.md) 的「開服的人要記錄的事」為準。

分工：**Yoi 玩 client，Agent 管 server。** Agent 看得到 server log、能用 RCON 下指令，但看不到 client 畫面。client 端的畫面、渲染、操作手感，都只能由 Yoi 回報；如果 Yoi 有授權 computer use，也可以截圖 Minecraft 視窗來確認。

## 1. 打包給 client

從要測的 branch 或 worktree 匯出（疊加的 PR 要從最上層的 branch 匯出）：

```bash
packwiz mr export -y -o <repo 根目錄>/EGSF-<描述>-<short-sha>.mrpack < /dev/null
```

- 用 `unzip -l` 確認這次改過的檔案（`kubejs/`、任務章節、config）都在 `overrides/` 裡。
- 告訴 Yoi 檔案位置和包含的 commit，請 Yoi 匯入 Prism Launcher。
- Yoi 網路慢，照 [`/offline`](../offline/SKILL.md) 同時做一份離線版。
- `*.mrpack` 已被 `.gitignore` 和 `.packwizignore` 排除。

## 2. 安裝 server

用 CI 同一支 script 在 scratchpad 安裝並先確認能啟動（指令與注意事項見 `/kubejs` skill 第 4 步）：

```bash
JAVA="<Java 17 路徑>" WORK_DIR="<scratchpad>/egsf-server" PACKWIZ_PORT=8765 scripts/ci/server_smoke_test.sh
```

這一步失敗就停下來，先修問題，不要讓 Yoi 進遊戲。

## 3. 設定互動用的 server

Smoke test 跑完會把 server 關掉。在同一個 `WORK_DIR` 準備互動用的設定：

- 刪掉 `world/`，讓這次測試用全新的世界（測試一律用新世界）。
- 在 `server.properties` 設定 RCON，每次測試都產生新的密碼。Server 跑過一次後會把檔案改寫成完整版本，裡面已經有 `enable-rcon=false`、`server-ip=`，所以要替換原本的鍵，不能直接附加：

```bash
cd "<WORK_DIR>" && rm -rf world && python3 -I - server.properties <<'EOF'
import secrets, sys
path = sys.argv[1]
want = {"server-ip": "127.0.0.1", "enable-rcon": "true", "rcon.port": "25575",
        "rcon.password": secrets.token_urlsafe(24)}
lines = [l for l in open(path).read().splitlines() if l.split("=", 1)[0] not in want]
lines += [f"{k}={v}" for k, v in want.items()]
open(path, "w").write("\n".join(lines) + "\n")
EOF
```

- 密碼只存在 scratchpad 的 `server.properties`，不要貼到對話、PR 或 repo。
- 這台 server 只給本機用。`server-ip=127.0.0.1` 讓遊戲 port 只接受本機連線；smoke test 設了 `online-mode=false`，不綁定的話，同一個網路上的任何人都能用任意名字登入。RCON 沒有加密，所以不要開防火牆或轉發 port。
- Yoi 進來後，用 RCON 給 Yoi OP（`op <玩家名稱>`），Yoi 才能在遊戲裡自己下指令。

## 4. 啟動 server

在背景啟動，用 Monitor 等 `logs/latest.log` 出現 `Done (`：

```bash
cd "<WORK_DIR>" && "$JAVA" @user_jvm_args.txt @libraries/net/minecraftforge/forge/<mc>-<forge>/unix_args.txt nogui
```

到 `Done` 之後，請 Yoi 用剛匯入的 instance 連 `localhost`。Yoi 進來後，用 RCON 確認連線狀況：

```bash
python3 -I .claude/skills/smoke/rcon.py "<WORK_DIR>" list
```

## 5. 一起測

- 照 PR 說明裡的測試步驟走，一次只做一步。每一步做完：
  - 問 Yoi 看到了什麼。
  - 讀 `logs/latest.log` 和 `logs/kubejs/server.log` 新增的部分，找 `ERROR`、`Exception`、script 的 `console.info`。
- 用 RCON 幫 Yoi 跳到測試點，例如發 stage、設定時間、跳 invasion 波次、給測試物品。`rcon.py` 只會送出白名單裡的指令，被擋下的指令要先問 Yoi。
- 有些指令只能由玩家執行，從 RCON 送出一定失敗，要請 Yoi 在遊戲裡打（需要 OP）：變形神兵的 `/egsf_vanguard`、`/egsf_form`。
- 每個指令都在對話中寫出來，讓 Yoi 知道 server 上發生了什麼。
- 讀 RCON 回傳的文字判斷成功與否。指令語法錯誤時（例如 `Incorrect argument for command`），`rcon.py` 一樣會以 exit 0 結束。
- 有錯誤時，先把 log 原文貼給 Yoi，再判斷是 script、config 還是 mod 本身的問題。測試中不要修改 repo；記下來，測完再開 branch 修。

## 6. 結束

- 用 RCON 送 `stop`，等 server 程序結束。如果 `stop` 不在白名單裡，就請 Yoi 在遊戲裡下，或由 Agent 結束 java 程序。
- 確認沒有殘留：`lsof -nP -iTCP:25565 -sTCP:LISTEN`、`lsof -nP -iTCP:25575 -sTCP:LISTEN`。
- Log 留在 `WORK_DIR`，有需要再整理。

## 7. 整理結果

依 `TESTING_GUIDE.md` 的「開服的人要記錄的事」整理，寫在 PR 留言或回覆 Yoi：

- Release identity 用 40 字元的 full commit。
- 每一步的結果，分成三類：Yoi 在 client 確認的、Agent 從 server log 確認的、沒測到的。
- 判定只能是 `PASS`、`PARTIAL`、`UNVERIFIED` 或失敗。只有一個人在本機測，沒有多人和 Windows 內顯的情況下，通常是 `PARTIAL`。
- 確認可用的新語法，照 `/kubejs`、`/quest` 第 6、8 步補進 `VERIFIED_FORMATS.md`。
