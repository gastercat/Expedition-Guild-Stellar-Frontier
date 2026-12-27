# 自己建模的 TaCZ 槍

`/guild-model` 的附檔。照設計圖從零做一把槍，只借別人的骨骼與動作。數值、任務與掛鉤照 [`/guild-gear`](../guild-gear/SKILL.md)，沿用別人模型時的配件槽照 [`attachments.md`](attachments.md)。

範例是公會的五把配發槍（啟程、疾風、震鳴、守望、天衡），2026-12-27 做完：

| 檔案 | 做什麼 |
| --- | --- |
| `scripts/art/build_era_guns.py` | 五把槍，每把一個函式，座標是設計圖的像素 |
| `scripts/art/gun_parts.py` | 零件：`slab`（有厚度與斜角的外框）、`band`（沿中線走的帶子）、`tube`（圓管）、`pin`、`laurel`、`star` |
| `scripts/art/gun_mesh.py` | 底層：把任何方向的平面寫成 TaCZ 讀得到的方塊，材質色階 `METALS` |
| `scripts/art/era_gun.py` | 骨骼、動畫、狀態機、光效迴圈、瞄具配件、圖示 |
| `scripts/art/gun_sounds.py` | 開火與滅音的聲音 |
| `scripts/art/gun_flash.py` | 槍口火光 |
| `scripts/art/preview_gun.py` | 不開遊戲就能看 |

```bash
python3 scripts/art/build_era_guns.py <daffas_arsenal jar> <helldivers zip> gale
```

## 1. 設計圖只當圖紙

不要把設計圖貼在平面上。圖上的陰影不會跟著槍轉動，看起來就是貼紙（2026-12-27 五把都因為這樣重做）。拆過五把槍包的槍，斜面面積是平面的 0.8 到 1 倍，零件有十種左右的寬度，而且幾乎一個面只有一種顏色。

1. 在設計圖上畫座標格，把每個零件的外框描下來。
2. 每個零件給自己的寬度、斜角與材質。機匣用大斜角，槍管用 `tube`，金邊要比旁邊高出至少 0.08。
3. 顏色由材質和面的方向決定，高的零件會自動在低的零件上投影。`Parts.build()` 要知道所有鄰居，所以同一個狀態下看得到的零件放在同一個 `Parts`。
4. 檢查時把顏色拿掉只看灰模。看不出零件，就是還太平。

貫日與它的彩蛋版淬火（`build_corona_gun.py`）多用了三樣東西：

- **一個模型兩種外觀**：`gun_mesh.Twins`。兩種都建一次，再一起排版，兩張材質的位置就會相同。
- **沿著零件變色**：`fade=(起點, 終點)`，讓翼尖、刃尖從金變成紫再變藍。
- **往外張開的翅膀**：`fold=(角度, x, y)`，左右兩邊各自往外倒，視線從中間過。大槍的 `idle_view` 要往後拉，不然翅膀會擋住半個畫面。

## 2. 內部要記得的事

- 一把槍約 3,000 到 6,000 個面。曲線（`band`）最吃面數，先看疾風，它最多。
- 小零件加 `small=True`，遠處的 LOD 模型就不會有。第三人稱、掉落物與展示用的都是 LOD，配件骨骼也要做。
- 半透明的東西照骨骼順序畫，順序在 `era_gun.py` 的 `LAST`，玻璃與光放最後。
- 名稱以 `_illuminated` 結尾的骨骼全亮。
- `sight` 在裝上瞄具後會整組藏起來，`sight_folded` 反過來。

## 3. 擴容彈匣

`mag_standard` 與 `mag_extended_1`～`3` 各做一個，每一級各用一個 `Parts`，因為它們不會同時出現，陰影不能互相影響。用 `let_down` 把整個彈匣拉長，不要複製好幾份往下疊，花紋會變成鋸齒。每級都要一眼看得出差別。沒有彈匣的槍（霰彈槍）掛在槍身上，設 `k.mags`。

真的彈鼓圓面朝前後，做之前先看槍包裡同類的槍。

## 4. 自帶的瞄具

天衡的鏡是獨立的配件（`equipoise_scope`）。需要的骨骼：`scope_body`、`ocular_ring`、`ocular`（鏡內畫面的範圍）、`division`（刻度，放在眼睛前方很遠的地方）、`scope_view`（眼睛的位置）。槍的 data 用 `builtin_attachments` 登記，配件標籤也要加。**發槍時要直接裝在 NBT 的 `AttachmentSCOPE`**，只靠內建的話倍率切不動，因為 TaCZ 把倍率記在裝上去的配件裡。

瞄準時鏡面一片黑，先檢查兩件事：

- **貼圖最左上角的那一點要不透明。** TaCZ 用一個沒有貼圖座標的圓打開鏡面，取到的就是那一點，透明就打不開。`era_gun.attachment` 會自動補。
- 鏡筒裡不能有零件穿過中間，`slab` 要加 `low`，大於鏡筒半徑。

## 5. 聲音與火光

- 純合成的槍聲像玩具。用授權允許改作的真實槍聲當底，再疊自己的聲音。TaCZ 預設槍包是 CC BY-NC-ND，**不能改**。
- 開頭 0.25 秒的均方根要量過，跟同類的槍一樣大聲。Agent 聽不到，一定要給 Yoi 試聽檔。
- `shoot`、`silence` 用立體聲，`_3p` 用單聲道。遊戲只會讓單聲道隨距離變小。
- 火光貼圖沒亮的地方 RGB 要是黑的，TaCZ 會用相加的方式再畫一次，那次不看透明度。
- 火光大小要開鏡看過，太大會蓋住整個鏡面。

## 6. 進遊戲要看的

除了 `SKILL.md` 第 3 節，再加上：三級擴容彈匣、裝滿配件、裝上別支瞄具時原本的準星有沒有藏起來、換彈時彈匣跟著手走、側面（用 `item_display` 放在面前）。

## 7. 光澤（Glint & Glamour）

TaCZ 自己畫槍，不看物品的光澤，NBT 寫 `customglint` 沒有用。霆鳴與天罰用 [`eg_thunder_glint.js`](../../../kubejs/client_scripts/eg_thunder_glint.js) 把模型用光澤的畫法再畫一次。要幫別的槍加：

1. 產生器在槍身底下加一個空的骨骼 `egsf_glint`（`build_thunder_guns.py` 的 `finish`）。
2. 把槍的 id 加進 `TG_GUNS`，骨骼名稱加進 `TG_BONES`。

花紋照位置貼上去，不照槍的貼圖座標，不然每個小面各自一塊，花紋會碎掉。舊的槍也會有，不用重發。
