# 鍛造部第 6 章「曜星龍魂鎧」：火龍鋼 1 錠、冰龍鋼 1 錠、雷龍鋼 1 錠、動力熔岩電池 4 個，換 egsf:dragon_soul_chestplate（曜星龍魂鎧甲，全職業）。
# 由 Ch6「鍛造部：曜星龍魂鎧」的 command reward 呼叫（elevate_perms）。
# 門檻（Project Maintainer 2026-12-13）：不收第 5 章的防具，一件對應一隻第 6 章 Boss，這件是獄髓巨獸。
# 「clear ... 0」只數不扣，每一樣都夠了才一起扣。任務設 can_repeat，交失敗不會用掉任務，弄丟了可以再打。
# 數值在 data/egsf/armor_data/dragon_soul.json，套裝效果在 eg_dragon_soul_armor.js（startup 與 server）。
scoreboard players set @s eg_qm_ok 1
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_fire_ingot 0
execute if score @s eg_qm matches ..0 run scoreboard players set @s eg_qm_ok 0
execute if score @s eg_qm matches ..0 run tellraw @s {"text":"[鍛造部] 火龍鋼要 1 錠，你身上不夠，什麼都沒收。","color":"red"}
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_ice_ingot 0
execute if score @s eg_qm matches ..0 run scoreboard players set @s eg_qm_ok 0
execute if score @s eg_qm matches ..0 run tellraw @s {"text":"[鍛造部] 冰龍鋼要 1 錠，你身上不夠，什麼都沒收。","color":"red"}
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_lightning_ingot 0
execute if score @s eg_qm matches ..0 run scoreboard players set @s eg_qm_ok 0
execute if score @s eg_qm matches ..0 run tellraw @s {"text":"[鍛造部] 雷龍鋼要 1 錠，你身上不夠，什麼都沒收。","color":"red"}
execute store result score @s eg_qm run clear @s cataclysm:lava_power_cell 0
execute if score @s eg_qm matches ..3 run scoreboard players set @s eg_qm_ok 0
execute if score @s eg_qm matches ..3 run tellraw @s {"text":"[鍛造部] 動力熔岩電池要 4 個，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonsteel_fire_ingot 1
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonsteel_ice_ingot 1
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonsteel_lightning_ingot 1
execute if score @s eg_qm_ok matches 1 run clear @s cataclysm:lava_power_cell 4
execute if score @s eg_qm_ok matches 1 run give @s egsf:dragon_soul_chestplate
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 胸甲打好了，胸口的星是亮的。師傅說這是他打過最吵也最漂亮的一件。","color":"light_purple"}
