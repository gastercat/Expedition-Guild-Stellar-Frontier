# 會動的部分

`/guild-model` 的附檔。該動多少、多快、哪些不能動，照 [`ART_STYLE.md`](../../../docs/design/ART_STYLE.md) 第 5、7 節。這裡只寫怎麼做。

## 1. 選做法

先看它跟著什麼動，再選做法：

| 情況 | 做法 | 例子 |
| --- | --- | --- |
| 物品上的寶石、碎片只是淡淡閃爍 | 逐格貼圖（`.png.mcmeta`），見 [`boxes.md`](boxes.md) | 凜冬 |
| 放在世界裡，照固定時間表播放 | 第 2 節，`item_display` | 魔法陣、墜星的探針 |
| 跟著玩家，對蓄力、施法、開火有反應 | 第 3 節，client script 每一幀畫 | 墜星、緘默之翼、NPC |
| TaCZ 槍的零件 | 槍自己的動作檔與狀態機，見 [`attachments.md`](attachments.md) | 日冕軍令、霆鳴 |
| 變形神兵的變形、技能與人物動作 | [`/transforming-weapon`](../transforming-weapon/SKILL.md)，不用這份 | 碎星、晨昏 |

- 能用上面比較簡單的做法就不要往下選。每一幀畫的東西越多，越吃效能。
- 會動的零件從一開始就要拆成獨立的一塊，並記下轉軸。模型做完才拆，材質和陰影都要重烘。

## 2. 跟著時間表播放（item_display）

例子是 [`charge_motion.py`](../../../scripts/art/charge_motion.py)。

- 一個零件一個 `item_display`，用同一個 OBJ，`model(..., show=(零件,), every=全部零件)` 只顯示自己。
- 用 `data merge` 給下一個姿勢，加上 `start_interpolation:0` 和 `interpolation_duration`，中間由玩家端補。
- 遊戲把位置和旋轉分開補。有鉸鏈的零件每 3 tick 給一次算好的姿勢，不要只給頭尾兩個。
- 循環時每個零件都要剛好轉整數圈，否則接回開頭會倒轉一下。用程式檢查頭尾姿勢相同。
- 測試包也可以同時是資料包，把 `data/...` 的檔案加進 `test_pack` 的 `files`，放進世界的 `datapacks` 再 `/reload`。

## 3. 跟著玩家、對操作有反應（client script）

會跟著玩家、要對操作有反應的模型，不用 `item_display`，改由 client script 每一幀畫。例子是 [`eg_falling_star.js`](../../../kubejs/client_scripts/eg_falling_star.js)：一個零件一個 `CustomModelData`，`flPart` 放好位置再畫。

**先拆件**

- 會動的部位各自一個 `Mesh`，各自一組烘焙，記下轉軸。重複的零件用 `same` 共用材質，省下來的貼圖正好給原本被蓋住的面。
- 分開後會露出來的斷面要有封口。
- 動作結束就不再動的零件，另外輸出一個合起來的模型（`barrel_1`），伸完換成它，少畫很多次。

**展開**

- 收起來就把同一張表倒著跑、跑快一點，不用另外做。拿的人已經換了武器，所以狀態要另外留著畫完，人死了或離開就丟掉。
- 時間寫成一張表（`FL_FOLD`：開始、長度），不要散在各個函式。
- 伸縮：每一截還在裡面時縮成八成寬，才不會跟外層重疊閃爍，出來再撐滿並鎖上。音效的上鎖時間要對到同一張表。
- 大零件翻轉前，先確認掃過的範圍不會插進地面或擋住鏡頭。
- **第一人稱另外檢查。** 扛在身上的東西會自己擋住自己的動作。墜星展開時先移到前方側著看（`FL_FEEL.show`），再落到肩上。

**讓它看起來是活的**

- 平常的小動作有三種：轉（齒輪、環）、滑（活塞、瞄具）、呼吸（翼）。
- 同一組零件跟著狀態變快或變慢：待機、蓄力、開火、過熱、裝填。角度要累加，不要用「時間 × 速度」，速度一變會跳。

**不開遊戲先看動作**

[`record_poses.js`](record_poses.js) 用 node 直接跑真正的 client script，攔下每個零件每一幀的矩陣，存成 JSON，再用 `obj_model.render` 畫成分格。不要另外寫一份 Python 版的動作，兩份遲早不一樣。

```bash
node .claude/skills/guild-model/record_poses.js <scratchpad>/poses.json
```

它寫死了墜星的函式名稱，換別的模型時改 `go` 那一段和零件表。

**進遊戲看**：用測試存檔的複本，不要動 Project Maintainer 的存檔。旁邊有女僕也拿著同一件裝備時，畫面會有兩座，先清掉再判斷。
