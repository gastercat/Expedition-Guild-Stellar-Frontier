# Ice and Fire：結構與箱子

2026-12-09 Project Maintainer 決定。

## 不生成的結構

| 結構 | 為什麼關 | 怎麼關 |
| --- | --- | --- |
| 蛇髮女妖神殿 | 蛇髮女妖掉「蛇髮女妖之首」，舉起來就能一擊石化非 Boss 的怪，Ch0 就拿得到 | 清空 `tags/worldgen/biome/structure_gen/gorgon_temple.json` |
| 九頭蛇洞穴 | 野外的小 Boss；箱子有附魔金蘋果，九頭蛇之心放背包會持續回血 | 清空 `tags/worldgen/biome/structure_gen/hydra_cave.json` |
| 火、冰、雷龍穴與龍巢（6 個） | 世界不自然出現龍，龍只在 Ch5 終局由 KubeJS 召喚（2026-11-30 決定） | `worldgen/structure/<type>_dragon_{cave,roost}.json` 的 `biomes` 改成空清單 |

不用 config 的 `generateGorgonTempleChance`／`generateHydraCaveChance` 設 0：Ice and Fire 是在 `findGenerationPoint` 裡判斷機率，設 0 等於每個候選點都回「不生成」，`/locate` 會掃完整個範圍，跟 structure set 的 `frequency: 0` 一樣可能讓 server 卡死（見 `kubejs/data/cataclysm/README.md`）。清空 biome tag 時 `/locate` 立刻回「找不到」。

龍穴、龍巢原本只用 config 的生成機率 0 關掉。2026-12-09 本機實測 `/locate structure iceandfire:fire_dragon_cave` 讓 server 卡約 40 秒；改成結構 `biomes: []` 後 6 個都在 0.1 秒內回「找不到」。config 的機率 0 保留，兩層都關。

**龍穴、龍巢不能清空 tag**：`structure_gen/fire`、`ice`、`lightning` 三個 tag 也被 `IafFeatures` 用來放火百合、霜百合、雷百合和龍骸骨（龍骨的來源），清空會連它們一起消失。蛇髮女妖神殿、九頭蛇洞穴的 tag 只有結構在用（反編譯 `IafBiomeTags` 的引用確認），可以清空。

要重新開放時，刪掉對應的 tag 檔或結構檔。

## 陵墓的箱子

`loot_tables/chest/mausoleum_chest.json` 是 jar 原檔拿掉 `iceandfire:ice_dragon_blood`（權重 7）和 `iceandfire:ice_dragon_heart`（權重 5）兩個 entry，其他照原檔。Ch6 的龍鋼研究要從雷龍、冰龍討伐令拿龍血，龍心是龍鋼熔爐的核心，陵墓不能先給。恐懼巫妖、恐懼騎士和其他戰利品照舊。Ice and Fire 升級時，要拿新版的原檔重做一次。

## 龍鋼（Ch6）

龍爐與龍鋼的配方在 `kubejs/server_scripts/eg_dragonsteel.js`，設計見 `docs/design/04_EGSF_System_Integration.md` §13.3。龍血與冰龍、雷龍的心只從討伐令來（`kubejs/data/egsf/gateways/ch5_fire_dragon.json`、`ch6_*_dragon.json`）。2026-12-09 盤點過所有 jar 的戰利品表：除了陵墓（已拿掉），沒有其他地方出龍鋼錠、龍血或龍心，只有陵墓、村莊抄寫員的箱子和野外的龍骸骨出龍骨。
