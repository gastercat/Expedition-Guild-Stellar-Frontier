# 網格模型：斜面、弧面與大型結構

`/guild-model` 的附檔。用 OBJ 網格做模型，材質、陰影和刪面都由程式算。外觀好不好看照 [`ART_STYLE.md`](../../../docs/design/ART_STYLE.md)，會動的零件照 [`motion.md`](motion.md)，魔法陣照 [`/guild-fx`](../guild-fx/SKILL.md)。

第一個實例是軌道砲「墜星」（2026-12-24 遊戲內確認），決定與量測都在 [`falling_star_brief.md`](../../art-briefs/falling_star/falling_star_brief.md)。拿在手上的例子是「緘默之翼」（[`build_broken_staff.py`](../../../scripts/art/build_broken_staff.py)、[`eg_broken_staff_model.js`](../../../kubejs/client_scripts/eg_broken_staff_model.js)）。奧術師的法杖共用 [`arcanist_staff.py`](../../../scripts/art/arcanist_staff.py)：形狀工具、上材質、玻璃、刀刃、圖示與輸出都在裡面，一把新法杖只要寫零件。

不需要 Blender，改了形狀重跑一次就好。要手雕破損或有機曲面時才考慮，並先問 Project Maintainer。

## 1. 工具

需要 `numpy` 和 `Pillow`，沒有就在 scratchpad 建 venv。

| 檔案 | 內容 |
| --- | --- |
| [`scripts/art/obj_model.py`](../../../scripts/art/obj_model.py) | 共用工具：`Mesh` 畫形狀、`painted` 上材質、`write_obj` 輸出、`views` 離線預覽、`model` 與 `test_pack` 做測試包 |
| [`scripts/art/mesh_paint.py`](../../../scripts/art/mesh_paint.py) | 烘焙：陰影、磨損、刷痕、刪掉看不到的面 |
| [`example_beacon.py`](example_beacon.py) | 小範例，複製成 `scripts/art/build_<名稱>.py` 再改 |
| [`scripts/art/build_falling_star.py`](../../../scripts/art/build_falling_star.py) | 完整的例子：拆件、特效、動作、音效 |

```bash
python3 .claude/skills/guild-model/example_beacon.py <scratchpad>/beacon
```

產生的 OBJ、MTL、PNG 不要手改，改程式再重跑。同一份程式每次的輸出都要一樣，不要用沒有固定種子的亂數。

## 2. 畫形狀

- 先看設計圖，定下大小（幾格）、主色和輪廓。造型由 Project Maintainer 決定。
- `Mesh` 的圓形零件（`ring`、`lathe`）沿 z 軸。直立的東西先躺著畫，最後 `.turned(rx(-90))` 立起來。
- **會動的零件各自一個 `Mesh`**，轉軸放在原點或記下鉸鏈位置。
- 重複的零件只上一次材質：`painted(..., same={'wing_2': 'wing_1'})`，貼圖才不會變大。
- 面數花在輪廓和倒角。金線、刮痕、小接縫交給材質。圓環最吃面數，墜星大半的面都在推進器和電容。
- 兩個面不要剛好在同一平面，會閃爍。

## 3. 上材質

`painted(parts, groups, colours, lit, density, warm, scale, same, spill, width)`：

- `groups`：彼此不會相對移動的零件放同一組，陰影只在組內算。把會轉的翼跟機身放同一組，轉動時陰影會留在錯的地方。
- `density`：每格幾個 texel。墜星 2.75（貼圖集放得下的上限），小模型用 12 左右。
- `width`：貼圖寬度。小模型用 128 或 256，預設 1024 只適合巨大的東西。
- `spill`：發光零件和燈染在旁邊的顏色。**預設是洋紅，換了能量顏色就要一起改**，例如藍水晶用 `((20, 70, 120), (92, 52, 14))`。
- `gloss`：0 是磨損的霧面（預設），1 是亮面金屬，見下面。
- 顏色名稱 `gold` 會當成黃銅，凹處變舊銅色；`white` 會當成搪瓷，邊緣掉漆，大面板自動加金色刻紋。不要這些效果就換名字。

看起來像塑膠，通常是純色和沒有陰影，不是形狀不夠細。

### 亮面金屬

**第 7 章以後的機器與方塊**照 `ART_STYLE.md` §5「登月之後」，用現成的設定：`build_outpost_things.py` 的 `CLEAN`（`gloss=1, bake=.3, spark=0, shine=polished, dull=…`）。

- 金屬的顏色與反光來自 `guild_metal.py` 的九種合金，`CLEAN` 已經用 `alloys=GUILD` 接好：`shell`、`navy`、`gold`、`dark`、`steel`、`trim` 這幾個顏色名會自動換成對應的合金。要用別的合金，在 `alloys` 加一列。列在 `dull` 裡的不會有反光。
- `shine=polished`（在 `build_star_printer.py`）：寬的斜光帶，跨零件連續。只用在不是合金的顏色。
- `bake`：烘焙陰影畫上去多少，1 是全部，乾淨金屬用 .3。
- `dull`：不反光的顏色名稱，例如洞口、螢幕、作物。沒列的話，反光會畫進洞裡。


大片的曲面（例如 Ch7 火箭的機身）用內建的 `mirror` 會變灰、變成一塊一塊。改傳 `painted(..., gloss=1, shine=<函式>)`，自己決定反光帶在哪裡，再用 `write_obj(..., crease=40)` 讓轉角的明暗平滑。例子是 [`build_lifting_body.py`](../../../scripts/art/build_lifting_body.py) 的 `shine`。

`painted(..., gloss=1)`。遊戲的物品沒有鏡面反射，反光是 `mesh_paint.py` 的 `mirror` 畫進貼圖的：把每塊面板當成微微鼓起，反射「地平線亮、地面暗」的假天空。墜星用 1（Project Maintainer 2026-12-24 確認好看）。

- 看起來霧，多半是**雜點和陰影太多**，不是不夠亮。`gloss` 會拿掉雜點、磨損和掉漆，並減輕陰影。
- 反光要**寬、要柔**。細的斜光帶在每格 2.75 texel 時會碎成方塊，遠看漂亮，貼近全是碎斑。
- 太亮的顏色要往白色淡出，不要直接乘上去，否則金色會變黃綠。
- 反光畫死在貼圖上，轉視角時不會移動。會流動的反射要靠光影包。
- 一定要在遊戲裡**貼近看**，扛在身上的東西離鏡頭很近，離線預覽看不出碎斑。

**科技類的能量不要做成大塊外露的水晶**，用一小段一小段的發光細線（Project Maintainer 2026-12-24，墜星）。魔法類的武器可以有一顆半透明水晶當核心，規則在 `ART_STYLE.md` 第 6 節。

### 半透明水晶

樣子照 `ART_STYLE.md` §6「半透明水晶」，範例是 [`build_lost_power.py`](../../../scripts/art/build_lost_power.py) 的 `beacon()` 和 [`eg_mana_beacon.js`](../../../kubejs/client_scripts/eg_mana_beacon.js)：

1. 不要自己做水晶。在 `painted()` 之後呼叫 `guild_crystal.py` 的 `grown()`，指定顏色、大小與中心，它會加上 `crystal`（外殼）與 `heart`（亮核）兩個零件，都繞自己的中心。
2. `grown()` 把水晶貼圖接在機器貼圖下面，另外回傳一張帶透明度的，存成 `<檔名>_glass.png`。外殼用這張，`render_type` 用 `minecraft:translucent`；亮核用原本的貼圖和 `solid`。
3. 兩個零件加進 `eg_star_printer.js` 的 `MP_MODELS`，**一律加在最後面**，插在中間會讓別的機器換錯零件。
4. 玩家端用 `spPart` 畫，順序是亮核 → `endBatch()` → 外殼 → `endBatch()` → `cgGlow()`（[`eg_crystal_glow.js`](../../../kubejs/client_scripts/eg_crystal_glow.js)）。順序錯了，外殼後面會缺一塊。
5. 亮度用 `15728880`（全亮），停機時改成當地的光。
6. 進遊戲從正面、側面、背後有東西的角度各看一次，再看停機的樣子。

## 4. 發光

- `.mtl` 的 `Ka` 是自己的亮度，由 `NIGHT` 決定：機身 0.2（夜裡不會全黑）、燈旁邊 0.55、發光處 1。
- 遊戲仍會把背光的面壓暗，所以發光面要指定法線。`write_obj` 的 `still` 填**不會動，或只繞直立軸轉**的零件，它們永遠全亮。繞水平軸（z）轉的零件不要填，亮度固定在約 74%，轉動時才不會忽明忽暗。
- 原版沒有 bloom，光不會暈開。

## 5. 給 Project Maintainer 看預覽

`views` 畫白天和夜晚，打光方式跟遊戲一樣。先自己看：輪廓、能量線、接縫，還有面有沒有被誤刪。用 `SendUserFile` 傳，並說明是離線畫的。

外形認可之後再進遊戲，不要先調幀數或貼圖大小。

## 6. 遊戲內探針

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

## 7. 放進 pack 之前

- **貼圖集**：從 `latest.log` 找 `Created: ...blocks.png-atlas`，比較加入前後的大小。墜星的 1024×1024 會把它從 4096×4096 撐成 8192×4096，512×1024 不會。直接調低 `density` 重新烘，比把大圖縮小清楚。
- **面數與幀數**：同一個位置比較「有」和「沒有」，量的時候不要同時跑別的工作。
- 還沒測的照實說，通常是光影和多人。
- 決定、量測和還沒解決的事寫進 `.claude/art-briefs/<名稱>/` 的 brief。測試 zip 不要 commit。

## 8. 拿在手上、會動的弓

例子是雷弦（`build_thunder_bow.py`，2026-12-27）。不用寫繪製程式：原版的 `pull` 數值可以切換任意多個模型，幾乎每 tick 一個，物品欄、展示框與別的玩家看到的都會跟著變。

- 零件只烘焙一次，每一段用矩陣把零件擺好再輸出，全部共用一張材質。弦、鋼索、液壓桿畫成長度 1，再拉到兩個端點之間。
- 每一段有自己的 `display`，從人物動作反推：手臂抬起來的每一刻，弓都保持直立。人物動作也由同一支 script 產生，兩邊才不會對不上。
- 拉滿的模型用另一張材質（同樣的排版、比較亮的顏色），再加幾圈電弧。
- 閃電是逐格貼圖（`.png.mcmeta`），模型用 `render_type: minecraft:cutout`。
- `preview_bow.py` 不開遊戲就能看弓本身、第一人稱與第三人稱，跟遊戲裡對得上。
