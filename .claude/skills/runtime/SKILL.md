---
name: runtime
description: Agent（Claude 或 rena）自己進遊戲檢查 EG:SF 時使用：起本機 server 與測試 client、用 RCON 遙控截圖和操作、判斷「真的好了」還是只是看起來在動，以及遇到指令沒反應、機器停住、流體外漏、任務領不到獎勵這類 Runtime 問題時，照症狀找原因。Yoi 自己玩 client 的測試用 /smoke。
argument-hint: [要檢查的功能或遇到的症狀]
---

# /runtime

Agent 自己進遊戲看結果、排除問題的操作步驟。先自己檢查一輪，再請 Yoi 測手感。

和 [`/smoke`](../smoke/SKILL.md) 的差別：`/smoke` 是 Yoi 玩 client、Agent 管 server，這裡則是兩邊都由 Agent 操作。server 的設定、RCON 密碼與本機綁定，一律照 `/smoke` 第 3 步。

## 1. 開始前

- 先跟 Yoi 說一聲。測試 client 會用到 Yoi 的螢幕，也會吃記憶體。
- 先寫下這次要確認什麼，還有看到什麼才算通過。
- 確認沒有別人在用：`pgrep -fl 'unix_args|EGSF-rena'`。有的話先問，不要關掉不是自己開的程序。
- 只用測試用的 instance 和 server，不動 Yoi 平常玩的 instance 與存檔。

## 2. 起 server 與測試 client

遙控工具只留在本機，沒有進 repo，放在主目錄（不是 worktree）的 `.claude/handoffs/vanguard-probe-tools/`，以下簡稱 `<tools>`。從 worktree 找主目錄：`dirname "$(git rev-parse --path-format=absolute --git-common-dir)"`。

1. 改過 `kubejs/`、`config/` 或任務後先 `packwiz refresh`，不然新檔不會裝進去。
2. 準備 server，scratchpad 裡沒有的話：
   - 只裝 Forge：用 Java 17 在空資料夾執行 `java -jar <forge installer> --installServer .`。Installer 在 Prism 的 `libraries/net/minecraftforge/forge/<版本>/` 通常已經有。不要為了這一步跑整支 `server_smoke_test.sh`，它會重新下載全部 mod。
   - `<tools>/fill_server.py <server> <instance>/minecraft/mods` 從 Prism instance 複製 mod 並核對雜湊。instance 要選 mod 和這個 checkout 一致的，缺檔會直接出錯。
   - `<tools>` 的 Python 工具要 3.11 以上（`tomllib`），系統內建的 `python3` 可能太舊。
   - 只測機器或介面時，`server.properties` 用 `level-type=minecraft\:flat`，產生世界比較快。port 用 `25599`，跟平常的 server 分開。
3. 同步 client：`<tools>/sync_instance.py <instance>/minecraft` 會把這個 checkout 的設定與 script 放進測試 instance `EGSF-rena-test`。它不處理 mod，啟動前先比對 instance 的 `mods/` 和 `mods/*.pw.toml` 的 `filename`，缺的從別的 instance 複製。
4. 放遙控 script，只放在測試環境，**絕對不能進 `kubejs/`**：
   - server 的 `kubejs/server_scripts/`：`zz_puppet_server.js`
   - instance 的 `kubejs/client_scripts/`：`zz_puppet.js` 和 `zz_puppet_gui.js`（舊的 `zz_puppet_client.js` 不要同時放，會重複宣告）
5. 啟動、連線與關閉的寫法參考 `<tools>/play.sh`，裡面的 worktree 與 scratchpad 路徑要換成自己的。玩家名稱要是 `Rena`，遙控只認這個名字。

啟動後確認三件事再開始：server log 有 `Done (`、KubeJS log 有 `Loaded script server_scripts:<這次的檔案>`、RCON 的 `list` 看得到 `Rena`。

## 3. 遙控

都用 `/smoke` 的 `rcon.py` 送 `kubejs custom_command <動作>.<參數>`：

| 動作 | 用途 |
| --- | --- |
| `shot.<名稱>` | 關掉所有介面後截圖，存在 instance 的 `screenshots/<名稱>.png` |
| `gshot.<名稱>` | 不關介面直接截圖，用來看視窗、任務書、tooltip |
| `walk.<tick>`、`back`、`left`、`right`、`jump` | 按住方向鍵幾個 tick，結束時在 client log 印出座標 |
| `gplace.<x>_<y>_<z>_<面>` | 對方塊某一面的**正中央**按右鍵，用來放方塊或開介面 |
| `guse`、`guseitem`、`gattack` | 對準心看著的東西互動、使用手上的物品、攻擊實體 |
| `gslot.<0-8>`、`gshift.1`／`gshift.0` | 換快捷欄、蹲下與站起來 |
| `gslots`、`gtap.<格子>_<按鍵>`、`gquick.<格子>` | 列出介面每一格、點某一格、把背包那一格 shift 點過去 |
| `gclick.<x>_<y>`、`gclose` | 點介面上的座標、關介面 |
| `gbook.<任務 id>`、`gtip.<mod>-<物品>` | 打開任務書到某個任務（任務本身的 id，不是裡面子任務或獎勵的）、印出物品說明 |
| `gdrop` | 丟掉手上整疊，讓手空出來 |

- 轉視角用 `tp Rena <x> <y> <z> <yaw> <pitch>`，工具裡的 `glook` 是壞的。截圖前先站好，等區塊載入再拍。傳送到空中會馬上掉下來，要拍高處就站在地上往上看。站的位置不要讓頭卡在方塊裡，會一直窒息扣血。
- 確認是第一人稱，還要親自打開截圖來看。檔案存在不代表拍到了要看的東西。
- 點不到正中央以外的位置時（例如工作盆的過濾格），先用 `tp` 讓準心對準，再送 `guse`。反過來，正中央剛好是數值格的機器（例如創造馬達），用扳手 `gplace` 點那一面不會轉動。
- 新玩家的快捷欄前幾格是各 mod 送的說明書，`give` 的東西會排在後面。先用 `data get entity Rena Inventory` 查格子，再換手。
- 方塊狀態用 `data get block <x> <y> <z>` 讀，例如 Create 機器的 `Speed`、工作盆的 `InputItems` 和 `Filter`。
- 結果在 instance 的 `logs/kubejs/client.log`，搜 `[PUPPET]`。log 會晚幾秒才寫入，`ERROR` 代表動作本身壞了，`PASS` 代表點到了但沒有作用。

## 4. 操作時的習慣

1. **每一步做完就讀回狀態。** 指令回報成功，只代表送出去了。`gplace` 回報 `SUCCESS` 時，機器一樣可能放反。放方塊後看方塊狀態，拿東西後數背包。
2. **第一次失敗就停下來看畫面。** 不要換位置一直重試，常見原因是手上根本沒有那個東西。
3. **換手、開介面、領獎勵之後等一下再做下一步。** server 還沒同步時，會丟出上一個拿的東西，或點到還沒開好的介面。
4. **右鍵前先想手上拿著什麼。** 拿著方塊或漏斗點容器，會變成放置。要把東西裝在有介面的方塊上時，先蹲下再按右鍵。
5. **不要用創造模式或 OP 指令跳過要驗證的那一段。** 可以用指令跳到測試點，但要測的那一步照玩家的方式做，報告裡寫明哪些是用指令跳的。

## 5. 照症狀找原因

先找出第一個不正常的地方，再往上游找。一次只改一個變因，改完重測。修好一個原因後還是不動，就當作還有第二個原因，重新從頭看，不要假設是前一個沒修好。

### 通用

| 症狀 | 先檢查 |
| --- | --- |
| script 沒效果，也沒有錯誤 | `packwiz refresh` 有沒有跑、KubeJS log 有沒有 `Loaded script`，再看 `/kubejs` |
| server 正常，client 一開就崩 | client mixin 或 client script。CI 只跑 dedicated server，測不到，要實際開 client |
| 任務完成了卻領不到獎勵 | 前置任務有沒有全部完成、stage 有沒有給、是不是要每個人各自領 |
| OP 正常，一般玩家不行 | 指令型獎勵的權限，用非 OP 帳號重測 |
| 截圖裡少了東西 | 可能只是被擋住或角度不對，換上方或另一側再拍，再下結論 |
| 偶發、重現不了 | 記下 log、時間與次數，不要寫成已修 |

### Create 產線

EG:SF 用 Create `6.0.8`。標「實測」的在 6.0.8 的測試世界試過（2026-12-26），標「思索」的在 6.0.8 的思索文字裡查得到，其他是從 Create 0.5.1 的實際遊玩學到的，第一次遇到時先在測試世界確認。

| 症狀 | 先檢查 |
| --- | --- |
| 整條都不轉 | 應力過載（戴工程師護目鏡或看應力表），再看動力來源與中間有沒有少一個零件 |
| 一段有轉、下一段沒轉 | 齒輪或軸的方向。Create 會參考玩家面向與旁邊的軸，蹲著放就不會自動對準旁邊的軸（實測）。放完讀 `Speed`，不對就用扳手轉，或拆掉重放 |
| 輸送帶往反方向跑 | 把其中一根軸換成反向變速箱（`create_connected:inverted_gearshift`），不用整條重蓋 |
| 機器有轉，工作盆有料卻不加工 | 出料端塞住。看工作盆旁邊低一格的容器或置物台放著什麼，清掉就會繼續（實測） |
| 做出不對的東西 | 工作盆有兩種配方可以做，在過濾格放想要的成品，其他配方就不會做（思索、實測） |
| 流體不動 | 幫浦箭頭的方向、有沒有轉。反轉動力不會改變流向，要用扳手轉幫浦（思索） |
| 流體流得到處都是 | 管線有開口（思索：開口對著空的地方會倒出流體） |
| 軟管滑輪抽不出來 | 軟管有沒有放下去，完全收起時不能用（思索）。要當成無限來源，流體至少要 511 格（`defaultconfigs/create-server.toml`） |
| 剛開始正常，幾分鐘後停住 | 前面是靠儲罐或箱子的存量在跑，真正的供應早就斷了 |

**接岩漿或任何會傷人的流體時：** 先把每個端點都接好，逐段確認沒有開口，最後才接上動力，並先想好從哪裡切斷。漏出來時先切動力，再堵開口。

## 6. 怎樣才算通過

- 產線、刷怪、冷卻這類會持續進行的東西，要跑到**緩衝用完之後**還正常才算。先算存量能撐多久，測試時間要比它長。
- 用太陽能的要跨過一個晚上。
- 有數字就記數字：幾秒、從多少到多少。報速率時算淨值，不要拿中途的高峰當結果。
- 會塞住的東西，至少測一次「出口滿了」和「原料斷了又恢復」。
- 只看一兩分鐘就說穩定，等於沒測。

## 7. 收尾與回報

- 用 RCON 送 `stop`，關掉自己開的 client，確認沒有殘留的程序。只關自己開的。
- 確認 `git status` 裡沒有 `zz_` 開頭的檔案。
- 結果分成三類：親眼在畫面上看到的、從 log 或指令確認的、沒測到的。用指令跳過的步驟要寫出來。
- 手感、難度、好不好看由 Yoi 判斷。單人本機測試最多是 `PARTIAL`，規則見 [`TESTING_GUIDE.md`](../../../docs/testing/TESTING_GUIDE.md)。
- 每個問題寫四件事：症狀、原因、怎麼處理，以及是已修、繞過還是待驗證。同一個陷阱第二次遇到，就補進第 5 節，或提議做成 CI 檢查。
