# Ice and Fire：結構與箱子

2026-12-09 Project Maintainer 決定。龍穴、龍巢在更早之前就用 `config/iceandfire/iaf-common.json` 的生成機率關掉了（見 `COMPATIBILITY.md`）。

## 不生成的結構

| 結構 | 為什麼關 | 怎麼關 |
| --- | --- | --- |
| 蛇髮女妖神殿 | 蛇髮女妖掉「蛇髮女妖之首」，舉起來就能一擊石化非 Boss 的怪，Ch0 就拿得到 | 清空 `tags/worldgen/biome/structure_gen/gorgon_temple.json` |
| 九頭蛇洞穴 | 野外的小 Boss；箱子有附魔金蘋果，九頭蛇之心放背包會持續回血 | 清空 `tags/worldgen/biome/structure_gen/hydra_cave.json` |

不用 config 的 `generateGorgonTempleChance`／`generateHydraCaveChance` 設 0：Ice and Fire 是在 `findGenerationPoint` 裡判斷機率，設 0 等於每個候選點都回「不生成」，`/locate` 會掃完整個範圍，跟 structure set 的 `frequency: 0` 一樣可能讓 server 卡死（見 `kubejs/data/cataclysm/README.md`）。清空 biome tag 時 `/locate` 立刻回「找不到」。

要重新開放時，刪掉對應的 tag 檔。

## 陵墓的箱子

`loot_tables/chest/mausoleum_chest.json` 是 jar 原檔拿掉 `iceandfire:ice_dragon_blood`（權重 7）和 `iceandfire:ice_dragon_heart`（權重 5）兩個 entry，其他照原檔。Ch6 的龍鋼研究要從雷龍、冰龍討伐令拿龍血，龍心是龍鋼熔爐的核心，陵墓不能先給。恐懼巫妖、恐懼騎士和其他戰利品照舊。Ice and Fire 升級時，要拿新版的原檔重做一次。
