# 天穹裁決 · 墜星：外形定稿與交接

2026-12-23，外形由 Project Maintainer 看過多輪離線預覽後定案，最後幾輪參考 Rena 的概念圖。這裡只有模型，還沒放進 pack，也還沒在 Minecraft 裡載入過。

| 檔案 | 內容 |
| --- | --- |
| `falling_star.obj`、`falling_star.mtl` | 模型。單位是格，照實際大小；純色，沒有 UV |
| `preview.png` | 離線預覽：側面、斜後方、機身、砲口、星盤 |
| [`build_falling_star.py`](../../../scripts/art/build_falling_star.py) | 產生程式。不要手改 OBJ，改這支再跑一次 |

```bash
python3 -I scripts/art/build_falling_star.py --preview .claude/art-briefs/falling_star/preview.png
```

## 已決定（Project Maintainer）

- **玩法**：終局之前，玩家只有一個呼叫軌道打擊的遙控器，有冷卻。終局之後，直接拿衛星本體當武器。這跟 [`11`](../../../docs/design/11_EGSF_Guild_Arsenal.md) §9 現在寫的「槍是瞄準器」不同，§9 還沒改。
- **拿法**：平常手上是核心，發射時巨砲才在身旁展開，不是一直握著整座砲。
- **大小**：要很大。全長約 120 格，星形約 43 格高。
- **顏色**：暗鋼、金、白面板、洋紅能量。
- **外形**：
  - 導軌是上下剖開的六角柱，包白色面板，不要縮短。砲口是整片金色面，斜切。
  - 星盤與六片翼立在砲尾，跟砲管垂直。翼往後斜 18 度，外緣是真正的斜線。
  - 金色星徽只留機背與機腹，不要多。
- **做法**：用 OBJ 網格，不用方塊堆。

## Claude 的提議，還沒定案

- 終局戰衛星過載墜落，公會撿回來改造，所以叫「墜星」。遙控器叫「天穹裁決」，之後退役。
- 蓄力順序：翼張開 → 星盤、斜撐臂與推進器繞砲管軸轉 → 電容亮起 → 光沿導軌跑到砲口。機身不動，黃銅轉盤是分界。
- 機腹的四格能量當冷卻顯示。
- 背後的金色星環與導軌間的能量流做成特效，不做成模型。

## 下一步：遊戲內探針

只用測試指令叫出來，不做傷害、配方和任務。

1. OBJ 能不能載入：Forge 1.20.1 內建載入器（原始碼 `net.minecraftforge.client.model.obj.ObjLoader`，註冊名稱 `obj`，參數 `model`、`flip_v`、`automatic_culling`、`shade_quads`、`emissive_ambient`、`mtl_override`）。本 pack 第一次用，還要配上貼圖。
2. 打算用 `item_display` 顯示（維修台與前鋒戰旗用過）。看砲口在約 100 格外會不會消失、跟著視線轉順不順，以及跟 Embeddium 與光影合不合。
3. 翼的展開與星盤旋轉。OBJ 裡已分成 `rails`、`hull`、`joint`、`wheel`、`wing_1`～`wing_6`、`thrusters`，原點在砲管軸上。
4. 幀數。現在約 17,000 個面，偏多；被蓋住的內側面還沒刪，導軌、翼與推進器都是重複零件。
5. UV 與材質：Rena 畫。細節（金線、刮痕、小接縫）交給材質，不要再加面。

## 參考圖的界線

大小與結構參考過別人影片裡的一座衛星砲，兩者骨架相近（雙導軌、六片翼、砲尾推進器）。細節是自己設計的，材質往 Create 的黃銅工業風走，不要靠近它的黑白科幻風。那些截圖不放進 Repo。
