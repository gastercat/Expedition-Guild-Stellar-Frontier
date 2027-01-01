# Epic Fight 的資料覆寫

公會只借 Epic Fight 的動作（`docs/design/11` §2），它和 Nightfall 自己的裝備、技能書都不開放。

- `loot_modifiers/skillbook_modifier.json`：怪物不掉技能書。
- `../minecraft/loot_tables/entities/warden.json`：還原成原版，Nightfall 會多掉自己的材料。
- `../egsf/loot_modifiers/no_uchigatana.json`：沙漠神殿與叢林神殿的箱子不給打刀。
- `../minecraft/epicfight_mobpatch/`：原版怪物不用 Epic Fight 的動作。
- `../efn/skill_parameters/murasama_parry.json`：完美格擋的時間改成 15 tick。

配方在 `kubejs/server_scripts/eg_epic_fight_gates.js` 移除。要重新開放時，刪掉對應的檔案。
