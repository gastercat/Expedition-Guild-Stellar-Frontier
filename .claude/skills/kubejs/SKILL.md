---
name: kubejs
description: 撰寫或修改 EG:SF 的 KubeJS script（`kubejs/server_scripts/`、`kubejs/startup_scripts/`、`kubejs/data/`）時使用：查語法來源、避開已知的 Rhino／KubeJS 陷阱、在本機 dedicated server 驗證 script 能載入，最後整理給 Project Maintainer 的遊戲內測試步驟。
---

# /kubejs

撰寫 KubeJS script 的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，已驗證的語法與陷阱以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 為準；本 skill 不重複列出那些內容，只說明什麼時候去查。

版本基線：`kubejs-forge-2001.6.5`、`rhino-forge-2001.2.3`。升級 KubeJS 後，下面提到的陷阱都要重新確認。

## 1. 先決定放在哪裡

- 優先用 **server script**（`kubejs/server_scripts/`）：Mojang 方法名稱可以用，改完可以 `/reload`。
- 只有註冊物品、方塊或監聽 server script 沒有的 Forge 事件時，才用 **startup script** 的 `ForgeEvents`。改完要重開遊戲，handler 一律包 `try/catch`，沒攔下的例外會讓 server crash。
- 只是修 mod 的 data（loot table、tag、配方 JSON），放 `kubejs/data/<namespace>/...`，不用寫 script。
- 檔名用 `eg_<主題>.js`。同一個主題的規則集中在同一個檔案。

## 2. 找語法來源（寫之前）

依序查，找到就停：

1. `VERIFIED_FORMATS.md` 的「KubeJS」各節，特別是「KubeJS 呼叫原版方法的陷阱」。
2. `kubejs/server_scripts/` 裡已經在用的寫法。
3. mod jar 本身。用 `python3 scripts/find_in_jars.py` 查：`<regex> --mod <mod>` 找 class 與 data 路徑，`--text` 搜 json/lang 內容，`--show <路徑>` 印出檔案，`--javap <class> [--code]` 看方法名稱、NBT key、設定鍵與預設值。它只用 hash 和 `mods/*.pw.toml` 一致的 jar，查到的一定是 pack 現在的版本。不要憑印象或其他版本的 wiki 猜名稱。
4. KubeJS 原始碼（`2001.6.5` 對應的 tag）。看到 `@RemapForJS` 就表示原版名稱在 JS 裡會改掉。

在檔案開頭的註解寫下來源：用到的事件、方法、NBT key 分別來自哪個 class，以及哪些已在遊戲內確認（附日期）。查過但行不通的做法也寫一句和原因（例如「Immersive Armors 的屬性在建構時就固定，`ItemEvents.modification` 加不進去」），下次改同一支 script 時就不用再查一次。可以參考 `eg_dragon_finale.js` 和 `eg_gunner_arrows.js` 的開頭。

## 3. 寫的時候逐項對照

- handler 只呼叫一般函式，邏輯放在函式裡。`try/catch` 只包住呼叫。`if`／`try`／`for` 區塊裡的 `const` 不要被箭頭函式（`forEach` 等）引用，第二次執行會丟 `redeclaration of var`；要被 closure 引用的變數，移到一般函式的最外層（見 `VERIFIED_FORMATS.md`）。最常踩到的寫法是在 handler 的 `try` 裡寫 `const entity = event.entity`，再交給 `scheduleInTicks` 或 `forEach` 的箭頭函式；錯誤會被 `try/catch` 接住，server 照樣啟動，只有 `logs/kubejs/server.log` 看得到。就算 closure 沒引用也一樣：事件 callback（`event => { ... }` 或 `function (event) { ... }`）的 `try`／`catch`／`if`／迴圈區塊裡，不要宣告 `const`／`let`，例如 `ForgeEvents.onEvent(..., event => { try { const stack = ... } })`，第一次觸發正常，之後每次都丟 `redeclaration of var stack`（2026-12-11 `eg_guild_gear_sockets.js`，Ch5 裝備變成 0 孔）。把邏輯抽到具名的一般 function，callback 只負責呼叫。寫完跑 `python3 scripts/check_kubejs_rhino.py`，它會列出有問題的檔名、行號與變數名（CI 也會跑）。
- **同一類 script 共用一個 scope，最上層的名稱跨檔不能重複。** `server_scripts/` 裡任何兩個檔案都不能有同名的最上層 `const`、`let` 或 `function`，`startup_scripts/`、`client_scripts/` 各自也一樣。每個檔案用自己的前綴（例如 `sk`／`SK_`、`vg`／`VG_`），不要取 `LAPIS` 這種通用名稱（2026-12-21 `const LAPIS` 和 `function skRally` 都撞過）。`check_kubejs_rhino.py` 會檢查。
- `for`／`while` 迴圈裡不要用 `const`：每一圈都停在第一圈的值，不會報錯。用 `let` 或抽成函式，`check_kubejs_rhino.py` 會檢查。
- 跑指令用 `server.runCommand`，不要用 `runCommandSilent`。後者會把失敗藏起來。
- 不要用 `Math.PI`，它在這個 Rhino 是 `undefined`，算出來的座標會變成 NaN，組成的指令也不會報錯。要用 π 就寫常數（`check_kubejs_rhino.py` 會檢查，CI 也會跑）。算出來的數字放進指令前，先用 `console.info` 印一次確認。
- 對 mod 的實體，不要假設原版的死亡事件、`isAlive()` 或 `/kill` 跟原版生物一樣。Ice and Fire 的龍三個都不一樣（見 `VERIFIED_FORMATS.md`）。
- 加屬性用 `modifyAttribute`，不要用 `attribute` 指令。
- 實體方法名稱與 persistent data 的陷阱，對照 `VERIFIED_FORMATS.md`（例如 `getStringUuid`、`entity.nbt.getCompound('ForgeData')`）。
- 會重複觸發的事件（例如 `EntityEvents.spawned` 在 chunk 重新載入時會再觸發），用 `getPersistentData()` 或 tag 做「已處理」標記。生物不要寫 `.type`、`.persistentData`，要寫成 `getType()`、`getPersistentData()`（見 `VERIFIED_FORMATS.md`）。
- 數值放在檔案頂端的常數（例如 `DRAGON_HEALTH`），方便之後平衡。
- 第一次觸發時寫一行 `console.info`，測試時可以在 log 裡確認 script 真的有跑。只寫一次，不要每 tick 寫。

## 4. 本機驗證 script 能載入

用 CI 同一支 script，在 scratchpad 起一個 dedicated server。**每次跑之前都先 `packwiz refresh`**：

```bash
packwiz refresh
```
```bash
JAVA="<Java 17 路徑>" WORK_DIR="<scratchpad>/egsf-server" PACKWIZ_PORT=8765 scripts/ci/server_smoke_test.sh
```

- 沒有 refresh 的話，smoke test 照 index 安裝，會出兩種錯：改過的檔案 hash 對不上，packwiz-installer 直接報 `Hash invalid!`；新增的檔案不在 index 裡，根本不會裝進 server，server 照樣「啟動成功」，看起來像通過了。
- 新增或改過的 script，跑完後要在 log 裡找到 `Loaded script server_scripts:<檔名>`（startup script 是 `startup_scripts:<檔名>`，在 `logs/kubejs/startup.log`）。找不到就代表沒裝進去，不能算驗證通過。

- 預設的 port 8080 在本機常被其他程式占用。這時 packwiz-installer 會連到別的程式，出現 `pack.toml` 404，所以本機一律指定 `PACKWIZ_PORT`。結束後用 `lsof -nP -iTCP:<port> -sTCP:LISTEN` 確認沒有殘留的 `packwiz serve`，有的話關掉。
- Java 必須是 17。本機預設的 `java` 可能是更新的版本，請用 Prism 內建的 `java-runtime-gamma`（`~/Library/Application Support/PrismLauncher/java/java-runtime-gamma/jre.bundle/Contents/Home/bin/java`）。不要用 `/usr/libexec/java_home -v 17`：沒有安裝 Java 17 時，它不會報錯，而是直接回傳最新版的 JDK。執行前先用 `"$JAVA" -version` 確認版本，smoke test 的 log 開頭也會印出實際用到的 Java 版本。
- 第一次要下載 Forge 和所有 mod，需要幾分鐘，請放到背景執行。
- 想跳過重裝、直接把改過的檔案複製進測試 server 時，只複製改過的那幾個檔案，不要用 `rsync`／`cp -r` 複製整個 `kubejs/`。packwiz 會照 `.packwizignore` 排除 `README.md` 這類檔案，整個資料夾複製會把它們帶進去；KubeJS 看到檔名有大寫字母就報錯，startup 直接失敗（2026-12-08）。
- Script 會檢查 crash report，並 grep `logs/kubejs/startup.log`、`logs/kubejs/server.log` 的錯誤。失敗時把錯誤行貼回對話。
- 移除配方時，看 `latest.log` 的 KubeJS 那一行，例如 `removed N recipes`，確認數量跟預期一樣。

**這一步只證明 script 能載入、沒有語法錯誤**，不代表行為正確。像遊戲事件有沒有觸發、數值對不對、玩家看得到什麼，都要靠下一步。

## 5. 交給 Project Maintainer 遊戲內測試

在 PR 說明裡寫一份短的測試步驟，讓 Yoi 照著做：

- 怎麼觸發，例如要下哪些指令。盡量提供可以直接跳到測試點的指令，例如 `/gamestage add`、`/invasion set`、`/summon`。
- 預期看到什麼，以及 log 裡應該出現哪一行 `console.info`。
- 改 server script 後用 `/reload` 重新載入；改 startup script 要重開遊戲。

## 6. PR 與之後

- PR 說明列出第一次使用的語法和來源（`AGENTS.md` 規則 3）。
- 回報時照實區分：哪些通過本機 smoke test、哪些還沒在遊戲內確認。
- Yoi 在遊戲內確認後，把新語法或新踩到的陷阱補進 `VERIFIED_FORMATS.md`，附日期與確認方法。
