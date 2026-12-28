# 公會建築風格

Project Maintainer 2026-12-22 決定：新建築都以下面兩張預覽圖為範例。圖由 GPT 產生，用來定外觀與配置，尺寸以每棟自己的需求單為準。舊的灰色城堡風格封存在 [`archive/BUILD_STYLE_castle.md`](archive/BUILD_STYLE_castle.md)。

![公會聚落全景](references/guild_settlement.webp)

![公會聚落分區與名稱](references/guild_settlement_labeled.webp)

武器、方塊、介面與特效的外觀照 [`ART_STYLE.md`](ART_STYLE.md)。這些規則只約束 pack 提供的藍圖，玩家自己蓋的建築不受限制。

## 1. 共同語言

下面是從圖上整理的，圖和文字不一致時以圖為準。

- 整體像一座有人住的山腳小鎮：溫暖、熱鬧，每棟一眼就認得出用途。
- 木骨架加淺色填牆：剝皮雲杉的柱與橫樑露在外面，中間填米白色牆面，底部用石磚或圓石墊高。
- 斜屋頂，屋簷往外挑，山牆邊緣用淺一階的木料收邊，看得出階梯狀輪廓。軍械庫與抄寫室是平頂加城垛的例外。
- 深藍屋頂用 Macaw's Roofs 的藍色混凝土屋頂（`mcwroofs:blue_concrete_roof`，切石機切藍色混凝土），金邊用竹材階梯與竹材木板（2026-12-22，`eg_guild_hall`）。它的方塊狀態和原版樓梯一樣。
- 淺色牆面用方解石（`minecraft:calcite`），深灰屋頂用深板岩瓦（`minecraft:deepslate_tiles` 系列）（Project Maintainer 2026-12-22 看過工坊的渲染圖後決定）。
- 雲杉原木一律用剝皮的。牆面加突出一格的立體橫樑，末端放橡木按鈕（Project Maintainer 2026-12-22）。
- 屋頂顏色分用途：深灰是工作場所，紅橘是生活場所，深藍金邊是總部，紫色是遺物鑑定所（紫色混凝土屋頂 `mcwroofs:purple_concrete_roof`，跟總部的藍屋頂同系列，不用等終界）。
- 每棟有一個招牌物件，例如工坊的水車、抄寫室的望遠鏡、倉庫的青蛙港。細節集中在它和入口。
- 公會旗是深藍底、白色太陽帶金色尖角（Project Maintainer 2026-12-23 指定的圖），用原版旗幟的六層圖案做，寫在 `schematic_lib.py` 的 `GUILD_FLAG`。不要用 3 格寬的羊毛拼星星，看起來像十字架；夠大的才用羊毛（總部的塔頂、大門上方與大廳後牆，7 格寬）。燈籠掛在屋簷、門邊與路燈柱上。
- 總部在中軸最高處，一條大道從石橋、水井通到總部階梯。其他建築不必對稱。

## 2. 建築清單

| 建築 | 屋頂 | 招牌物件 | 對應內容 |
| --- | --- | --- | --- |
| 公會總部 | 深藍、金邊 | 中央山牆的大旗、左右兩座塔 | 「建築兌換」（Ch1 送一張券） |
| 工程部工坊 | 深灰 | 水車 | 後勤設施「工坊」 |
| 鍛造部與維修間 | 深灰 | 半開放棚子裡的鍛爐 | 後勤設施「維修間」 |
| 公會倉庫 | 深灰 | 青蛙港 | Ch4 公會倉管 |
| 炊事部廚房與食堂 | 紅橘 | 大石煙囪與大鍋 | 後勤設施「廚房」 |
| 奧術院抄寫室 | 平頂、城垛 | 屋頂望遠鏡 | 後勤設施「抄寫室」 |
| 軍械庫 | 平頂、城垛 | 旁邊的靶場 | 後勤設施「軍械庫」 |
| 戰利品殿堂 | 紅橘 | 屋簷上的三顆龍頭 | 戰利品殿堂 |
| 遺物鑑定所 | 紫 | 屋頂紫水晶 | 遺物鑑定所 |
| 酒館 | 紅橘 | 啤酒杯招牌、門口公告板 | 合約板 |
| 封印鬥場 | 深色橡木、城垛 | 四座塔之間的鐵鍊、鐵閘門 | 公會討伐令（Gateways 的門） |
| 火箭發射場、火車站 | 深藍（車站） | 火箭與發射塔、火車 | Ch7（[`12`](12_EGSF_Chapter_Content.md) §3） |
| 小屋、兩層住宅 | 紅橘 | 窗台花 | 聚落 |
| 農莊、風車 | 紅橘、木 | 麥田、風車葉片 | 聚落 |
| 碼頭、石橋、水井與路燈 | — | — | 聚落零件 |

道路不做藍圖，用工程部測路樁順著地形鋪（`kubejs/server_scripts/eg_road_stake.js`）。快捷欄緊接在樁右邊的方塊會混進路面，再放柵欄和燈籠會沿路立路燈，放樹葉或原木會佈置路邊（2026-12-27）。

第一棟是工程部工坊：機具間全空，留給玩家放 Create 機器；保留少量切製銅點綴；藍圖不附水車，只留水車的位置與軸心開口，由玩家自己裝（Project Maintainer 2026-12-22）。

月球前哨站不在圖裡，照 `12` §3 自己的參考圖。

## 3. 做成藍圖時要遵守的

- **只用玩家在那一章拿得到的方塊。** 下界要到 Ch3 打完 Naga，終界要到 Ch5 終章，黃銅要到 Ch4。
- 概念圖常有蓋不出來的東西。動工前先列出和圖不同的地方，跟 Project Maintainer 確認。
- 寬度用奇數，門、窗、屋脊才有正中央。
- 建築內部的空格要寫成空氣，否則原地的水與地形會留在室內；但不要整個範圍都寫，Create 的藍圖上限是 256 KB（gzip 後）。
- 可以用倒放的樓梯（`half=top`）做屋簷、托架與窗台（Project Maintainer 2026-12-22 解禁，舊版規定完全不用）。
- 有部門的建築留一格櫃台位置：`b.counter_spot(x, z)` 鋪藍色混凝土（放櫃台）和竹材木板（後面給人站），客人從南邊來。存檔時會檢查前面兩格與後面一格是空的。**櫃台本身不放進藍圖**：任務會送，放了就會出現兩個同樣的人（2026-12-24）。
- 種好花的盆栽不要放進藍圖，藍圖加農炮會略過它，只放空花盆。帶圖案的旗幟與點著的營火可以放（2026-12-22 在本機 dedicated server 蓋過）；旗幟的材料要給素色的。
- 樓梯要接得到上層地板，屋頂不能有開口，門口與塔樓出入口不能被欄杆擋住。
- 燈籠、按鈕、梯子、告示牌後面要有整塊的方塊，不然一放就掉。`schematic_lib.py` 存檔時會檢查，掛空就不產生檔案。
- 鐵閘門用 Macaw's 的 `mcwdoors:iron_portcullis`，只放最上面一排、`part=top,open=true`。關門時它會自己往下長，開門時收掉；把整片都放進藍圖，一開門就會掉出物品（2026-12-28 雲端 client 確認）。
- 產生後看圖：`node scripts/render_schematic/render.mjs <藍圖.nbt> <輸出資料夾>` 會用遊戲材質畫出正面、斜角、俯視、玩家視角與剖面（安裝方式寫在 script 開頭）。圖裡沒有光影，走起來的感覺還是要在遊戲內確認。

## 4. 還沒做

- **火箭發射場與火車站**：格局要等 Ch7 的子系統定案（[`12`](12_EGSF_Chapter_Content.md) §3）。

## 5. 新藍圖

| 藍圖 | 建築 | 產生 script |
| --- | --- | --- |
| `schematics/eg_workshop.nbt` | 工程部工坊，由「建築兌換」發放 | `scripts/build_workshop.py`（共用工具在 `scripts/schematic_lib.py`） |
| `schematics/eg_kitchen.nbt` | 炊事部廚房與食堂，由「建築兌換」發放。食堂不放桌椅，由玩家擺傢俱（Project Maintainer 2026-12-22）；灶台留空，因為廚房任務要玩家自己放烹飪鍋。紅橘屋頂用紅磚 | `scripts/build_kitchen.py` |
| `schematics/eg_scriptorium.nbt` | 奧術院抄寫室，由「建築兌換」發放。後牆中央留空，因為抄寫室任務要玩家自己放法術抄寫台；屋頂可以走上去，樓梯口是露天的，下雨會淋進來 | `scripts/build_scriptorium.py` |
| `schematics/eg_armory.nbt` | 軍械庫與露天靶場，由「建築兌換」發放。後牆的木板牆留空，因為軍械庫任務要玩家自己釘穿孔板；靶是原版的標靶方塊 | `scripts/build_armory.py` |
| `schematics/eg_forge.nbt` | 鍛造部與維修間，由「建築兌換」發放。維修間後牆中央留空，因為維修間任務要玩家自己放公會維修台；鍛造棚中央留空給鐵砧與熔爐。爐火是點著的營火 | `scripts/build_forge.py` |
| `schematics/eg_guild_hall.nbt` | 公會總部，由「建築兌換」發放，固定收 1 張券，Ch1 會送那一張（2026-12-23 取代 `eg_guild_hq`）。寬約是舊總部的 3/4（Project Maintainer 2026-12-22）；大廳中央 5×5 的石磚地留給 Waystone，兩翼留空；兩座塔是圓塔（Project Maintainer 2026-12-22）；入口是沒有門的拱門；老虎窗只是裝飾 | `scripts/build_guild_hall.py` |

| `schematics/eg_warehouse.nbt` | 公會倉庫。整間全空，門口右邊的木平台留給青蛙港 | `scripts/build_warehouse.py` |
| `schematics/eg_trophy_hall.nbt` | 戰利品殿堂。後牆整面不開窗、不立柱，留給玩家掛頭；屋頂三顆羊毛龍頭 | `scripts/build_trophy_hall.py` |
| `schematics/eg_arena.nbt` | 封印鬥場，照 rena 的 B 圖（Project Maintainer 2026-12-28 選定），由「建築兌換」發放。場地 41 格寬、全平、上方淨空，配合討伐令的生成範圍 8 與拉回範圍 24；牆是中空的，裡面是準備走廊，牆頂是看台。圖上的金塊改成打蠟的切製銅，不然建材箱等於發錢。建材剛好 5 盒，再加東西會超過加農炮放得下的數量 | `scripts/build_arena.py` |
| `schematics/eg_relic_house.nbt` | 遺物鑑定所。屋脊上的紫水晶塊 | `scripts/build_relic_house.py` |
| `schematics/eg_tavern.nbt` | 酒館，兩層樓高的單一大廳。公告板上的告示牌是空白的 | `scripts/build_tavern.py` |
| `schematics/eg_cottage.nbt`、`eg_townhouse.nbt` | 小屋、兩層住宅，傢俱由玩家擺 | `scripts/build_cottage.py`、`scripts/build_townhouse.py` |
| `schematics/eg_farmhouse.nbt` | 農莊與圍好的田。加農炮不能放水，水溝是空的，玩家自己倒水、鋤地、播種 | `scripts/build_farmhouse.py` |
| `schematics/eg_windmill.nbt` | 風車：圓石塔、X 形大帆布葉片、木走廊與條紋遮陽棚，照 Project Maintainer 2026-12-23 給的圖重做。葉片是固定的方塊；要會轉就拆掉葉片，換上 Create 的風車軸承 | `scripts/build_windmill.py` |
| `schematics/eg_well.nbt`、`eg_lamp_single.nbt`、`eg_lamp_double.nbt`、`eg_bridge.nbt`、`eg_dock.nbt` | 水井、路燈、石橋、碼頭，併成「聚落零件包」一次換齊 | `scripts/build_town_parts.py` |

2026-12-23 這批都由「建築兌換」發放，照 rena 畫的預覽圖做。木骨架、斜屋頂、窗門這些共用的部分在 `scripts/timber_house.py`，新建築先看它。

## 6. 使用中的舊藍圖

| 藍圖 | 還在用它的任務 | 產生 script |
| --- | --- | --- |
| `schematics/eg_defense_post.nbt` | Ch4 守城工事 | `scripts/legacy/build_defense_post.py` |

這張不再當範例，但任務還會發，所以檔案留在原處。`scripts/legacy/build_hq.py` 的舊總部已經沒有任務會發，藍圖檔也刪了；script 留著，因為守城工事會用到它的工具。換成新建築時要連任務的說明與建材數量一起改。
