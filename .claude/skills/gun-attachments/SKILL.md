---
name: gun-attachments
description: 幫 EG:SF 槍包 `tacz/egsf_armory` 的槍多開配件槽（握把、槍托、槍口、雷射、擴容彈匣）時使用：檢查引用的模型有沒有配件需要的骨骼和動畫，用 script 從 jar 產生公會自己的模型和狀態機，修正掛點，開 data 的槽和 allow_attachments tag，最後在本機 server 和遊戲內驗證。
---

# /gun-attachments

幫公會的槍開配件槽的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，TaCZ 的格式與已知的坑以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 的「TaCZ 自訂槍包」為準。整把槍的流程照 [`/guild-gear`](../guild-gear/SKILL.md)，本 skill 只補配件的部分。

版本基線：TaCZ `1.2.0-hotfix`、Daffa's Arsenal `3.8.0.2`。

已經做過的：

| 槍 | 開的槽 | script |
| --- | --- | --- |
| 日冕軍令 · 貫日（`aksopmod`） | 全開 | `scripts/art/build_corona_decree_model.py` |
| 蒼雷天威 · 霆鳴（`scarhahaha`） | 全開 | `scripts/art/build_thunder_models.py` |
| 蒼雷天威 · 天罰（`wawan2000`） | 瞄具、槍口、擴容彈匣 | 同上 |
| 熔獄機樞 · 轟鳴（`migraine3`） | 瞄具、槍口、雷射、擴容彈匣 | 同上 |
| 燼魂雙誓 · 叛焰（`makten`，雙持） | 瞄具、雷射、擴容彈匣 | 同上，瞄具和雷射的掛點是新加的（`add`），只掛右手那把 |

新的槍從 `build_thunder_models.py` 開始，在 `GUNS` 加一項。

## 1. 原槍開了哪些槽

原槍的 data 檔（`allow_attachment_types`）就是作者做好的部分。原本就開的槽通常不用動；**多開的槽，模型多半沒做好**，要逐項檢查。

## 2. 檢查模型

從 jar 讀模型（`addon/<pack>/assets/<ns>/geo_models/gun/<id>_geo.json`）、動畫（`animations/<id>.animation.json`）、display 指定的狀態機（`scripts/<名稱>.lua`），每個要開的槽確認一次：

| 槽 | 要有 | 沒有時會怎樣 | 怎麼修 |
| --- | --- | --- | --- |
| 全部 | `<類型>_pos`、`refit_<類型>_view` | 配件不見或改裝畫面鏡頭怪 | 照其他槍補一根 |
| 槍托、槍口 | 原本的零件叫 `<類型>_default` | 新舊零件疊在一起 | 把那根骨骼改名，子骨骼的 `parent` 一起改；先確認動畫沒有動到它 |
| 擴容彈匣 | `mag_extended_1`～`3` | 裝上後彈匣消失 | 複製 `mag_standard` **連同子骨骼**三份，放在同一個父骨骼下，換彈時才會一起動。方塊可能都在子骨骼裡（SCAR-H 的 `mag_standard` 是空的），只複製那一根會變成空彈匣 |
| 擴容彈匣 | 動畫有 `reload_*_xmag_<等級>` | 換不了彈 | 狀態機裡的 `_xmag_<等級>` 改回一般的動畫名稱 |

**掛點的位置也要量。** 作者沒做的槽，`<類型>_pos` 常常放在大概的位置：

- 握把：跟那個 z 位置最低的方塊比，日冕軍令在遊戲裡看起來對的是「往上嵌進去 0.5」。
- 槍口：沒有 `muzzle_default` 的槍，掛點要在槍管最前端（z 最小的方塊）的中心。差 2 px 以上，滅音器就會把槍管吞進去。

用 Python 讀模型、印出這些座標，數字寫進 script 的註解，說明為什麼移到那裡。

## 3. 產生公會自己的模型

- **不要手改產生出來的檔案。** 在 script 的 `GUNS` 寫改名（`rename`）和掛點（`move`），從 jar 產生 `assets/egsf/geo_models/gun/<id>_geo.json` 和 `assets/egsf/scripts/<id>_state_machine.lua`。
- script 用 `assert` 確認要改的骨骼還在、`_xmag` 都換掉了，作者更新 jar 後才不會產生壞掉的模型卻沒人發現。
- display 的 `model`、`lod.model` 改成 `egsf:gun/<id>_geo`，`state_machine` 改成 `egsf:<id>_state_machine`。動畫、音效、HUD 照樣引用原槍包。
- `credits.txt` 寫明哪些檔案是複製改作的、改了什麼。原本「引用、不複製」的說法要一起改。

## 4. 開槽

- data 檔：`allow_attachment_types` 加上要開的類型，開了擴容彈匣的話加 `extended_mag_ammo_amount`（三個等級的發數）。數值由 Yoi 決定，先提一個版本並說明參考了哪把槍，例如 TaCZ 原版 SCAR-H 是每級 +5。
- `data/egsf/tacz_tags/attachments/allow_attachments/<id>.json`：格子裡能放哪些配件。全開就照日冕軍令的清單；狙擊槍的擴容彈匣用 `#tacz:sniper_extended_mag`。特殊彈藥（`#tacz:ammo_mod_*`）也走擴容彈匣那一格。
- 兩個地方都要改，只改一個的話，要嘛看不到格子，要嘛格子裡沒東西。
- data 檔開頭的註解原本如果寫「配件照原槍」，要改掉。

## 5. 驗證

- 照 `/kubejs` 第 4 步在本機 server 載入，探針用 `TimelessAPI.getCommonGunIndex(...).get().getGunData()` 印 `getAmmoAmount()` 和 `getExtendedMagAmmoAmount()`（Java 陣列用 `[].slice.call(...)` 轉，不要用 `java.util`，KubeJS 6 不允許）。改完探針要再跑一次 `packwiz refresh`，不然 index 的 hash 對不上，server 根本裝不起來。
- 本機 server 看不到模型。交給 Yoi 的測試步驟要逐槽列出：
  - 每個開的槽都裝一次，看位置對不對、舊零件有沒有藏起來。
  - 擴容彈匣三個等級都裝，彈匣要顯示，空倉和戰術換彈都要播得出來。
  - 改裝畫面切到每一格時，鏡頭有沒有對準。
- Yoi 在遊戲裡發現位置不對時，改 script 的 `move` 再產生，不要手改模型。
