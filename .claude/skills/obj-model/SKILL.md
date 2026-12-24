---
name: obj-model
description: 幫 EG:SF 做方塊模型做不到的大型或斜面模型（軌道砲、衛星、大型機械、Boss 場景裝置）時使用：用 Python 畫網格、烘焙陰影與磨損材質、輸出 Forge 讀得到的 OBJ，用離線預覽給 Project Maintainer 看，再用測試資源包和 item_display 在遊戲裡確認，包含發光、亮面金屬、拆件、展開與動態結構。也適用於調整墜星的外觀。手持的法杖、劍、弓照 /weapon-model。
argument-hint: [模型，例如 Ch8 的衛星；或要調整的地方]
---

# /obj-model

用 OBJ 網格做大型模型的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準。魔法陣照 [`/magic-circle`](../magic-circle/SKILL.md)。

第一個實例是軌道砲「墜星」（2026-12-24 遊戲內確認），決定與量測都在 [`falling_star_brief.md`](../../art-briefs/falling_star/falling_star_brief.md)。

## 1. 先確認該不該用 OBJ

| 情況 | 做法 |
| --- | --- |
| 手持武器、法杖 | [`/weapon-model`](../weapon-model/SKILL.md)，統一凜冬的方塊標準 |
| NPC | [`/guild-npc`](../guild-npc/SKILL.md) |
| 要真正的斜面、弧面，或大到 48 單位的方塊模型放不下 | OBJ，用這個 skill |

不需要 Blender。這裡的陰影、磨損和刪面都由程式算，改了形狀重跑一次就好。要手雕破損或有機曲面時才考慮，並先問 Project Maintainer。

## 2. 工具

需要 `numpy` 和 `Pillow`，沒有就在 scratchpad 建 venv。

| 檔案 | 內容 |
| --- | --- |
| [`scripts/art/obj_model.py`](../../../scripts/art/obj_model.py) | 共用工具：`Mesh` 畫形狀、`painted` 上材質、`write_obj` 輸出、`views` 離線預覽、`model` 與 `test_pack` 做測試包 |
| [`scripts/art/mesh_paint.py`](../../../scripts/art/mesh_paint.py) | 烘焙：陰影、磨損、刷痕、刪掉看不到的面 |
| [`example_beacon.py`](example_beacon.py) | 小範例，複製成 `scripts/art/build_<名稱>.py` 再改 |
| [`scripts/art/build_falling_star.py`](../../../scripts/art/build_falling_star.py) | 完整的例子：拆件、特效、動作、音效 |

```bash
python3 .claude/skills/obj-model/example_beacon.py <scratchpad>/beacon
```

產生的 OBJ、MTL、PNG 不要手改，改程式再重跑。同一份程式每次的輸出都要一樣，不要用沒有固定種子的亂數。

## 3. 畫形狀

- 先看設計圖，定下大小（幾格）、主色和輪廓。造型由 Project Maintainer 決定。
- `Mesh` 的圓形零件（`ring`、`lathe`）沿 z 軸。直立的東西先躺著畫，最後 `.turned(rx(-90))` 立起來。
- **會動的零件各自一個 `Mesh`**，轉軸放在原點或記下鉸鏈位置。
- 重複的零件只上一次材質：`painted(..., same={'wing_2': 'wing_1'})`，貼圖才不會變大。
- 面數花在輪廓和倒角。金線、刮痕、小接縫交給材質。圓環最吃面數，墜星大半的面都在推進器和電容。
- 兩個面不要剛好在同一平面，會閃爍。

## 4. 上材質

`painted(parts, groups, colours, lit, density, warm, scale, same, spill, width)`：

- `groups`：彼此不會相對移動的零件放同一組，陰影只在組內算。把會轉的翼跟機身放同一組，轉動時陰影會留在錯的地方。
- `density`：每格幾個 texel。墜星 2.75（貼圖集放得下的上限），小模型用 12 左右。
- `width`：貼圖寬度。小模型用 128 或 256，預設 1024 只適合巨大的東西。
- `spill`：發光零件和燈染在旁邊的顏色。**預設是洋紅，換了能量顏色就要一起改**，例如藍水晶用 `((20, 70, 120), (92, 52, 14))`。
- `gloss`：0 是磨損的霧面（預設），1 是亮面金屬，見下面。
- 顏色名稱 `gold` 會當成黃銅，凹處變舊銅色；`white` 會當成搪瓷，邊緣掉漆，大面板自動加金色刻紋。不要這些效果就換名字。

看起來像塑膠，通常是純色和沒有陰影，不是形狀不夠細。

### 亮面金屬

`painted(..., gloss=1)`。遊戲的物品沒有鏡面反射，反光是 `mesh_paint.py` 的 `mirror` 畫進貼圖的：把每塊面板當成微微鼓起，反射「地平線亮、地面暗」的假天空。墜星用 1（Project Maintainer 2026-12-24 確認好看）。

- 看起來霧，多半是**雜點和陰影太多**，不是不夠亮。`gloss` 會拿掉雜點、磨損和掉漆，並減輕陰影。
- 反光要**寬、要柔**。細的斜光帶在每格 2.75 texel 時會碎成方塊，遠看漂亮，貼近全是碎斑。
- 太亮的顏色要往白色淡出，不要直接乘上去，否則金色會變黃綠。
- 反光畫死在貼圖上，轉視角時不會移動。會流動的反射要靠光影包。
- 一定要在遊戲裡**貼近看**，扛在身上的東西離鏡頭很近，離線預覽看不出碎斑。

**能量不要做成大塊外露的水晶**，用一小段一小段的發光細線（Project Maintainer 2026-12-24）。

## 5. 發光

- `.mtl` 的 `Ka` 是自己的亮度，由 `NIGHT` 決定：機身 0.2（夜裡不會全黑）、燈旁邊 0.55、發光處 1。
- 遊戲仍會把背光的面壓暗，所以發光面要指定法線。`write_obj` 的 `still` 填**不會動，或只繞直立軸轉**的零件，它們永遠全亮。繞水平軸（z）轉的零件不要填，亮度固定在約 74%，轉動時才不會忽明忽暗。
- 原版沒有 bloom，光不會暈開。

## 6. 給 Project Maintainer 看預覽

`views` 畫白天和夜晚，打光方式跟遊戲一樣。先自己看：輪廓、能量線、接縫，還有面有沒有被誤刪。用 `SendUserFile` 傳，並說明是離線畫的。

外形認可之後再進遊戲，不要先調幀數或貼圖大小。

## 7. 遊戲內探針

`test_pack` 產生獨立的資源包，模型掛在原版 `structure_void` 的 `CustomModelData` 上，不註冊物品、不動 pack。

```text
/summon item_display ~ ~10 ~ {view_range:8f,item:{id:"structure_void",Count:1b,tag:{CustomModelData:1}}}
```

用本機的測試 instance。Yoi 的遊戲開著時不要動它，也不要關掉它。

踩過的坑：

| 看到什麼 | 原因與做法 |
| --- | --- |
| 紫黑方塊，log 是 `NoSuchElementException: No value present` | 資源包是在遊戲裡啟用的，Forge 的 OBJ 載入器還拿著舊清單。**先啟用，再重開遊戲** |
| 只看到「結構空位」的圖示 | 資源包沒有啟用，或檔名換過。放進資料夾不等於啟用 |
| 方向相反 | `item_display` 會把模型轉 180 度，模型的 -z 朝向實體面對的方向 |
| 轉起來會晃 | 物品會偏半格。`model()` 已經用 `transform` 補回來，不要拿掉 |
| 透明特效後面缺一塊 | 透明的東西會擋住比它晚畫的物體。實心的先 `summon`，大片透明的最後 |
| 透明的東西變成實心，或幀數很低 | 沒寫 `render_type`。`model()` 會寫 `solid`，透明的用 `glass=True` |
| 走遠就整個消失 | 離實體超過 160 格就看不到，調 `view_range` 沒有用 |
| 剛進世界時截圖沒出來、幀數偏低 | 還在載入。等 30 秒再拍，幀數等穩定再量 |

## 8. 動作

例子是 [`charge_motion.py`](../../../scripts/art/charge_motion.py)。

- 一個零件一個 `item_display`，用同一個 OBJ，`model(..., show=(零件,), every=全部零件)` 只顯示自己。
- 用 `data merge` 給下一個姿勢，加上 `start_interpolation:0` 和 `interpolation_duration`，中間由玩家端補。
- 遊戲把位置和旋轉分開補。有鉸鏈的零件每 3 tick 給一次算好的姿勢，不要只給頭尾兩個。
- 循環時每個零件都要剛好轉整數圈，否則接回開頭會倒轉一下。用程式檢查頭尾姿勢相同。
- 測試包也可以同時是資料包，把 `data/...` 的檔案加進 `test_pack` 的 `files`，放進世界的 `datapacks` 再 `/reload`。

## 9. 用 script 畫的動態結構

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

- 平常就要有小動作：轉（齒輪、環）、滑（活塞、瞄具）、呼吸（翼）。每個零件的週期錯開，不要一起動。
- 同一組零件跟著狀態變快或變慢：待機、蓄力、開火、過熱、裝填。角度要累加，不要用「時間 × 速度」，速度一變會跳。
- 狀態之間用平滑值過渡，不要直接切換。
- 動作要說得通。墜星過熱時讓砲管張開，看起來像壞掉，後來拿掉了。

**不開遊戲先看動作**

[`record_poses.js`](record_poses.js) 用 node 直接跑真正的 client script，攔下每個零件每一幀的矩陣，存成 JSON，再用 `obj_model.render` 畫成分格。不要另外寫一份 Python 版的動作，兩份遲早不一樣。

```bash
node .claude/skills/obj-model/record_poses.js <scratchpad>/poses.json
```

它寫死了墜星的函式名稱，換別的模型時改 `go` 那一段和零件表。

**進遊戲看**：用測試存檔的複本，不要動 Project Maintainer 的存檔。旁邊有女僕也拿著同一件裝備時，畫面會有兩座，先清掉再判斷。

## 10. 放進 pack 之前

- **貼圖集**：從 `latest.log` 找 `Created: ...blocks.png-atlas`，比較加入前後的大小。墜星的 1024×1024 會把它從 4096×4096 撐成 8192×4096，512×1024 不會。直接調低 `density` 重新烘，比把大圖縮小清楚。
- **面數與幀數**：同一個位置比較「有」和「沒有」，量的時候不要同時跑別的工作。
- 還沒測的照實說，通常是光影和多人。
- 決定、量測和還沒解決的事寫進 `.claude/art-briefs/<名稱>/` 的 brief。測試 zip 不要 commit。
