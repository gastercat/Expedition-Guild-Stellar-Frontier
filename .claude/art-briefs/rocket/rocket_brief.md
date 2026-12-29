# 公會的第一架火箭

Project Maintainer 2026-12-29 定的方向：在發射台上看著零件真的組成火箭；火箭用公會自己設計的模型，比 Ad Astra 的大一點。組裝規則在 [`12`](../../../docs/design/12_EGSF_Chapter_Content.md) §3「火箭組裝台」。第一版圓筒火箭沒有採用，需要時從 git 紀錄找 `build_rocket.py`。

## 定案的樣子（2026-12-29）

外形參考 Project Maintainer 提供的 X-33／VentureStar：楔形機身、四片翼面、立著發射，高約 11 格、含翼寬約 11 格。只借外形，不用它們的名稱、標誌與公司字樣。設計圖由 rena 畫，都在 `art/`。

| 部分 | 決定 | 設計圖 |
| --- | --- | --- |
| 塗裝 | B：白色機身、藍肩帶、金星底板、菱形隔熱瓦、機翼斜紋。A 沒有採用 | `rocket_paint_b.png` |
| 推進器 | A：三個鐘形噴嘴。原本的線性氣塞引擎整面是銅色冷卻管，Project Maintainer 覺得不像推進器。B 沒有採用 | `rocket_engine_a.png` |
| 凹凸 | 窗框、檢修口、百葉、星星底板、隔熱瓦與噴嘴做成真的立體，其餘用顏色 | `rocket_relief.png`、`rocket_relief_map.png` |
| 發射控制台 | 斜操作面、內嵌螢幕、雙儀表。點火開關有蓋子，零件裝齊才掀開 | `console_design.png` |

Project Maintainer 看過遊戲截圖後再改的（跟設計圖不同的地方，以這裡為準）：

- 觀察窗連成一整片，不分左右兩扇。玻璃是偏暗的茶藍色，上深下淺；亮青色太藍，看起來奇怪。
- 腳架跟著火箭離地，升空後往上縮進機身，不留在發射台上。
- 表面是亮面金屬：不要雜點與過重的陰影，反光是沿著機身長度的亮帶。
- 隔熱瓦大片、幾乎齊平，縫只比瓦片深一點。瓦片又小又多、縫又深，看了會有密集恐懼。

裝上符文電路板之前，窗戶是全黑的。

零件與模型名稱的對照在 `kubejs/startup_scripts/eg_rocket_stand.js`。改模型後執行 `python3 scripts/art/build_lifting_body.py <暫存資料夾> --ship`，會直接寫進 `kubejs/assets/`，控制台也在同一支 script。給 rena 的需求在 [`art_request.md`](art_request.md)。

## 提案，未決定

- 一階飛月球用這台小的，二階飛火星做放大版。
- 支線放一座參考 SpinLaunch 的離心拋射機（Project Maintainer 2026-12-29 選，取代原本的 Roton）：真空室裡的長臂把貨物甩上天，動力用 Create。過載太大，只送貨不載人。
- 開放水星後的戴森雲，太陽帆用水星上的拋射機一批批射上去。Ad Astra 1.15.20 的 `solar_power`：地球 16、月球 24、火星 12、水星 64、水星軌道 72。
