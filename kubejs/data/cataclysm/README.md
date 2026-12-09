# L_Ender's Cataclysm：世界生成全關

Project Maintainer 2026-12-09 決定：Cataclysm 的 Boss 比 Ice and Fire 的龍強，但大部分結構從 Ch0（主世界）或 Ch3（下界）就碰得到。所以世界上不生成任何 Cataclysm 的結構，也不自然生成牠的怪；Boss 之後只從 Ch6／Ch7 的公會討伐令召喚。

- `tags/worldgen/biome/has_structure/*_biomes.json`：清空 8 個結構 tag（`replace: true`），涵蓋 jar 裡 13 個用 tag 的結構：衛城、遠古工廠、燃燒競技場、詛咒金字塔（含沙漠村莊、沙漠遺址）、冰霜監獄（含廢棄尖塔、神殿、村莊）、遺跡城塞、靈魂鍛造所、沉沒之城。
- `worldgen/structure/amethyst_nest.json`：紫水晶巢直接寫 `biomes: "minecraft:lush_caves"`，不走 tag，所以覆寫結構本身，`biomes` 改成空清單，其他值照 jar 原檔。不要改用 structure set 的 `frequency: 0`：2026-12-09 本機測試時，`/locate structure cataclysm:amethyst_nest` 會掃完整個範圍，超過 60 秒被 watchdog 判定卡死，server 直接 crash；`biomes` 為空時 `locate` 會立刻回「找不到」。
- `forge/biome_modifier/cataclysm_mob_spawns.json`：改成 `forge:none`，關掉深淵使者（深海）、骸龍衛兵（沙漠）、紫水晶巨蟹（繁茂洞穴）、燃燼劍魂等自然生成。深淵祭司與術士會掉武器「祭儀匕首」。
- `forge/structure_modifier/cataclysm_mob_spawns.json`：一樣改成 `forge:none`（結構已經不生成，只是保險）。

只對新生成的區塊有效；已經生成的結構還在。要重新開放某個結構時，刪掉對應的檔案。
