---
name: guild-model
description: 幫 EG:SF 做或修改公會自製東西的 3D 模型與外觀時使用：法杖、劍、弓、槍、大型結構（軌道砲、衛星、機械、Boss 場景裝置），以及會動的零件和槍的配件槽。先照美感標準決定樣子，再選方塊、網格或 TaCZ 槍包的做法，從設計圖需求單、離線預覽，到遊戲內確認。NPC 用 /guild-npc，變形神兵用 /transforming-weapon，光效用 /guild-fx。
argument-hint: [東西的名稱，例如 Ch8 的衛星；或要調整的地方]
---

# /guild-model

公會自製東西的模型與外觀。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，好不好看以 [`ART_STYLE.md`](../../../docs/design/ART_STYLE.md) 為準。這裡只寫怎麼做，數值、任務與掛鉤照 [`/guild-gear`](../guild-gear/SKILL.md)。

## 1. 先選做法

| 要做的 | 做法 | 讀這份 |
| --- | --- | --- |
| 法杖、劍、弓，造型以直線和小階梯為主 | 方塊模型，凜冬的標準 | [`boxes.md`](boxes.md) |
| 真正的斜面或弧面、很多會動的零件，或超過 48 單位 | OBJ 網格，手持的也可以 | [`mesh.md`](mesh.md) |
| TaCZ 的槍，照設計圖自己建模 | 零件組成的槍 | [`guns.md`](guns.md) |
| TaCZ 的槍，沿用別人的模型 | 槍包換材質 | `/guild-gear` 第 2、3 節 |
| TaCZ 的槍，要多開配件槽 | 改骨骼與掛點 | [`attachments.md`](attachments.md) |
| 會動的部分 | 看它跟著什麼動 | [`motion.md`](motion.md) |
| 魔法陣、刀光、物品光澤 | 不是模型 | [`/guild-fx`](../guild-fx/SKILL.md) |
| NPC、變形神兵、建築 | 各有自己的做法 | [`/guild-npc`](../guild-npc/SKILL.md)、[`/transforming-weapon`](../transforming-weapon/SKILL.md)、[`BUILD_STYLE.md`](../../../docs/design/BUILD_STYLE.md) |

能用簡單的做法就不要用複雜的。只讀這次用得到的附檔。

## 2. 每一種都要走的步驟

1. 定位：照 `ART_STYLE.md` 第 9 節的檢查表回答一遍，包括是哪一級、什麼顏色、核心是什麼、哪裡會動。有答不出來的先問 Yoi。
2. 設計圖：Claude 寫需求單，Yoi 提供圖。拿到圖後先看再動手，確認有沒有缺一塊、細節會不會太小、有沒有用到更高一級的手法，有問題先說。script 會讀的圖 commit 進 `.claude/art-briefs/`，不會進 pack，之後才重跑得出來。
3. 產生 script：放在 `scripts/art/build_<id>.py`。產生出來的檔案不要手改，要改就改 script 再跑一次。同一張圖跑兩次要得到一樣的檔案，不要用沒有固定種子的亂數。
4. 離線預覽：先自己看，修到滿意，再用 `SendUserFile` 把設計圖和預覽並排給 Yoi，並說明這是離線畫的。**Yoi 說可以，才接下一步。**
5. 接進遊戲：照附檔與 `/guild-gear` 的掛鉤清單。
6. 進遊戲看：dedicated server 看不到模型和材質，所以照 [`/runtime`](../runtime/SKILL.md) 用測試 client 檢查一輪，再請 Yoi 看。

## 3. 進遊戲要看的

- 第一人稱的平常、使用中與瞄準，會不會擋住畫面中央或準星。
- 第三人稱的左右手、物品欄的圖示、丟在地上、物品展示框。
- 白天與晚上。晚上看發光的地方，白天看細線會不會不見。
- 半透明的東西後面有沒有缺一塊。
- 貼近看有沒有破洞、閃爍或碎斑，離線預覽常常看不出來。
- 拿著和沒拿時的幀數，在同一個位置比較。
- 沒測的照實說，通常是光影和多人。

## 4. 授權

改作別人的模型、材質或動作前先查授權，規則在 `/guild-gear` 第 2 節。加入別人的素材時，要一起更新 `credits.txt` 與 `NOTICE.md`。
