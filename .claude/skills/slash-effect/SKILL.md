---
name: slash-effect
description: 幫 EG:SF 的武器技能加「刀光」（沿著刀刃掃過、碎成絲消失的斬擊弧面）時使用：確認動作定案、從動作檔算出弧面、產生逐格貼圖、用離線預覽給 Project Maintainer 挑顏色、用 KubeJS 在世界裡畫出來，最後檢查並整理遊戲內測試步驟。也適用於調整晨昏絕響現有刀光的顏色、亮度、長短。
argument-hint: [技能，例如 碎星橫掃；或要調整的地方]
---

# /slash-effect

幫武器技能加刀光的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準；在世界裡畫東西的寫法以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 的「在世界裡畫貼圖面（KubeJS）」為準；動作、技能與冷卻照 [`/transforming-weapon`](../transforming-weapon/SKILL.md)，script 陷阱照 [`/kubejs`](../kubejs/SKILL.md)。

第一個實例是晨昏絕響（設計在 [`11`](../../../docs/design/11_EGSF_Guild_Arsenal.md) 的「晨昏絕響」，2026-12-23 單人遊戲內確認）。

## 1. 刀光怎麼運作

刀光是一片弧形的面，刀刃經過哪裡，面就在哪裡。面不會動，是貼圖在換：刀頭掃過、尾巴變細、碎成絲消失。傷害完全不管刀光，server 只說「誰放了什麼技能」，每個 client 自己畫。

| 檔案 | 內容 |
| --- | --- |
| `kubejs/startup_scripts/eg_vanguard_forms_star.js` | `EG_STAR`：命中的 tick。傷害、動作、刀光共用；也掛了 `RenderLevelStageEvent` |
| `scripts/art/build_star_slash.py` | 從動作檔算弧面，並產生逐格貼圖。**顏色、長短、碎掉的速度都在這裡** |
| `kubejs/client_scripts/eg_vanguard_forms_slash_arcs.js` | 上一支的輸出，不要手改 |
| `kubejs/assets/egsf/textures/effect/star_slash_*.png` | 上一支的輸出，一種顏色一張 |
| `kubejs/client_scripts/eg_vanguard_forms_slash.js` | 什麼時候畫、怎麼畫、火星、命中閃光、第一人稱亮度 |
| `kubejs/server_scripts/eg_vanguard_forms_skills.js` | `skTell` 通知施放，`skStarShow` 通知打中了誰 |

## 2. 先讓動作定案

刀光從動作檔算出來，動作一改就要重做，所以**先請 Yoi 在遊戲裡確認動作，再做刀光**。刀光會放大動作的缺點：每刀都在同一個平面，加了刀光會更單調。先用預覽看：

```bash
python3 .claude/skills/slash-effect/preview_slash.py <scratchpad>/a.png --move sweep --sheet 9 10 11 12
```

`--side` 改看側面，檢查腳步和劍尖有沒有插進地面。

## 3. 只是要調整

| 想改 | 改哪裡 |
| --- | --- |
| 顏色 | `build_star_slash.py` 的 `COLOURS`（刀鋒、中段、內側） |
| 刀光離身體多遠、超出劍尖多少 | `INNER`、`OUTER`、`PAST_TIP` |
| 停留多久、多快碎掉 | `frame()` 的 `die`；超過 5 tick 要一起改 `FRAMES`、`SL_FRAMES` 與 `SL_LIFE` |
| 第一人稱太擋 | `eg_vanguard_forms_slash.js` 的 `SL_OWN_LIGHT` |
| 命中閃光 | 同一支的 `SL_LINE`、`SL_LINE_LIFE` |
| 節奏 | `EG_STAR.hits`，再依序重跑下面兩支 |

```bash
python3 scripts/art/build_triform_poses.py
python3 scripts/art/build_star_slash.py
```

兩支 script 共用的數字（`WIDE`、`VARIANTS`、`FRAMES`、`PER_TICK`、`SAMPLES`）在 client script 裡有一份 `SL_*`，要一起改。

## 4. 幫另一個技能加刀光

目前的程式只認得晨昏絕響。第二個技能要先把它變通用，不要複製一份：

1. **時間**：每個技能一筆 `{ hits, 揮刀從哪一 tick 到哪一 tick }`。晨昏絕響固定是命中前後各 1 tick；碎星橫掃的揮刀比較長（第 9 到 13 tick），`frame()` 裡刀頭走完的時間（`age / 2`）與 `arcs()` 的取樣範圍要跟著它變。
2. **弧面**：`arcs()` 改成吃技能名稱，輸出成以技能為鍵的表。單手武器只有一把，`poses.held()` 只回傳一組點。
3. **貼圖**：一種顏色一張。顏色跟那把武器自己的光一致（階級色在 `SK_COLOURS`，殘月是魂火 `SK_SOUL`），同一種顏色的技能共用貼圖。
4. **client**：`egsf_triform_skill` 收到的技能名稱查表，查不到就不畫。
5. **server**：原本撒粒子的弧（`skTrail`、`skWhirlTrail`）拿掉，不然兩種疊在一起。命中粒子可以留一點。

不要加的：

- **普通攻擊先不做。** Better Combat 的揮刀事件只通知自己，隊友看不到，要另外同步。
- 不加 shader、不加 mod。也不用影片、其他遊戲或 Celestisynth 的素材，貼圖一律自己產生。

設計上要想的一件事：技能如果讓玩家站在原地連續攻擊，前面幾刀不要擊退，否則怪被推走，後面的刀光全部砍在空氣上（照 `skStarHit`，先記住怪的速度，打完再還給牠）。

## 5. 給 Yoi 看預覽

不用開遊戲就能挑顏色和手感，先做這步再碰 client：

```bash
python3 .claude/skills/slash-effect/preview_slash.py <scratchpad>/real.gif --gif 1 66
python3 .claude/skills/slash-effect/preview_slash.py <scratchpad>/slow.gif --gif 30 60 --slow 3
```

- 先用 `--sheet` 挑幾個 tick 自己看過，再畫 GIF。整招的 GIF 大約要一分鐘。
- 自己要看的：刀光有沒有貼著刀、弧的起點有沒有留下一塊沒碎掉的白色、第一人稱會不會蓋住怪。
- 用 `SendUserFile` 傳原速和慢放各一張，並說明這是離線畫的，不是遊戲畫面。預覽沒有火星。
- Yoi 認可的顏色記進 `11` 的那一節。

## 6. 畫的時候不能忘的事

- `RenderType.eyes` 是疊加發光：黑色等於透明，貼圖不用 alpha。原版沒有 bloom，只會變亮，光不會暈開。
- 它只畫單面。每一格四個角要正反各畫一次，不然從背後看刀光會消失。
- 弧面在出刀那一刻就固定在世界座標，玩家走開也留在原地。方向用身體的 `yBodyRot`，不是視線，因為刀是畫在身體上的。
- 一個頂點只呼叫一次 Java（14 個參數的 `vertex`），座標在 JS 裡先算好。Rhino 呼叫 Java 很慢。
- `RenderLevelStageEvent` 每幀會發很多次，沒有東西要畫就立刻離開。
- 整段包 `try/catch`，出錯就關掉刀光，招式照常。只印一次錯誤，不要每幀印。
- 換武器、死亡時清掉還沒出現的刀光。

## 7. 驗證

```bash
node .claude/skills/transforming-weapon/check_slash.js
node .claude/skills/transforming-weapon/check_client.js kubejs/client_scripts/eg_vanguard_forms_pose.js
python3 .claude/skills/transforming-weapon/check_form.py
python3 scripts/check_kubejs_rhino.py
```

- `check_slash.js` 用替身檢查：每一刀都有刀光、四個方向都在玩家前面、放完會清乾淨、換武器會中斷。新技能要加進去。
- 它跑在 Node，不是 Rhino。改了 client script 的寫法，就把那支 script 放進本機測試 server 的 `server_scripts/`，用替身的 `Java`、`global`、`ClientEvents`、`NetworkEvents` 包起來跑一次。計時用 `Date.now()`，`java.lang.System` 會被擋。
- 第一次用到的 Java 方法，先用 `javap` 對 client jar 查。
- 改了命中 tick 或擊退，照 `/kubejs` 第 4 步在本機 server 用假玩家確認：命中的 tick、怪有沒有被推走。怪要有 AI 但速度 0，`NoAI` 的怪本來就不會動，測不出擊退。

**本機測不到真正的畫面。** 回報時照實說。

## 8. 交給 Yoi 測試

一般版和離線版一起給（[`/offline`](../offline/SKILL.md)）。請 Yoi 看：

1. 刀光有沒有出現、有沒有跟著刀。面向東南西北各放一次。
2. 第一人稱會不會擋住敵人，第三人稱從背後看有沒有消失。
3. 揮空有刀光、沒有閃光；打中兩個都有。
4. 隔著玻璃、水面、牆壁正不正常；連續放時的 FPS。
5. 多人：隊友看得到（64 格內）。

測完先看那個 Prism instance 的 `logs/kubejs/client.log`。有 `slashes off:` 就是刀光自己關掉了，後面接的是原因。
