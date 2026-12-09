# Terramity：結構與箱子

2026-12-09 Project Maintainer 決定。

## 不生成的結構

| 結構 | 為什麼關 | 怎麼關 |
| --- | --- | --- |
| 試煉尖塔（主世界海洋） | 尖塔裡的怪掉尖塔鑰匙，不用任何前置就能召喚試煉守護者（Boss）。箱子有整套鑽石甲、獄髓碎片和「+」飾品；Boss 掉三種高階鍛造模板與死亡法杖 | 清空 `tags/worldgen/biome/has_structure/trial_spire_biomes.json` |

這個 tag 只有結構本身在用：jar 裡沒有任何 class 引用 `has_structure` 或 `trial_spire`。要重新開放時，刪掉這個 tag 檔。

## 主世界的箱子

`loot_tables/chests/*.json` 由 `scripts/build_terramity_chest_loot.py` 從 jar 原檔產生，不要手改。它拿掉這些 entry，其他照原檔：

- 「+」系列飾品（`*_plus`）、淚石戒指、獵頭護符、抗投射物護符、焦慮護符
- 遠古殘骸、獄髓碎片（獄髓等到 Ch3 下界之後）

基本款戒指、墜飾和材料留著，當主世界的探索獎勵。地下神殿的 structure set 間距只有 7 個 chunk，玩家一路走過去一定會開到好幾個，所以強的飾品不能放在這裡。

有改的表：遠古露頭、受感染實驗室、荒廢設施、地下神殿、可疑神殿。泥屋、火警瞭望塔、雪堡、陵墓（`catacombs_loot`）的箱子沒有要拿掉的東西，照原檔。

下界的冥府地牢、冥府裂隙不動：Ch3 之後才到得了。

Terramity 升級後重跑產生器，詳見 script 開頭的說明。
