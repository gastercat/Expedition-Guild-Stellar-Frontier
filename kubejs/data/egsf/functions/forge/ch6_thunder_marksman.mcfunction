# 鍛造部第 6 章，銃士的精準線：蒼雷天威 · 天罰。
# 由 Ch6「鍛造部：蒼雷天威 · 天罰」的 command reward 呼叫（elevate_perms）。寫法照 ch5_corona_decree：「clear ... 0」只數不扣，數夠了才扣。
# 兩條路（Project Maintainer, 2026-12-10）：
# - 升級：天衡（或以前發的 SVD、SKS Tactical、SCAR Mk 20）＋2 錠雷龍鋼。
# - 換線：另外兩條線的 Ch6 武器（蒼雷天威 · 霆鳴、蒼雷天威 · 雷弦）任一把＋1 錠雷龍鋼。
# 先找升級用的舊武器，找不到才看換線；身上有好幾樣時只收第一個找到的。
# eg_qm_ok：0 = 不收；1..4 = 收第幾種舊武器；11、12 = 收哪一條線的 Ch6 武器。
# 寶石（Project Maintainer 2026-12-11）：每次 clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_lightning_ingot 0
execute if score @s eg_qm matches 2.. if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:svd"}}]}] run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:sks_tactical"}}]}] run scoreboard players set @s eg_qm_ok 2
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:scar_mk20"}}]}] run scoreboard players set @s eg_qm_ok 3
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"egsf:equipoise"}}]}] run scoreboard players set @s eg_qm_ok 4
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"egsf:thunder_assault"}}]}] run scoreboard players set @s eg_qm_ok 11
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"iceandfire:dragonbone_bow",tag:{EgGear:"thunder_bow"}}]}] run scoreboard players set @s eg_qm_ok 12
execute if score @s eg_qm matches 0 run tellraw @s {"text":"[鍛造部] 雷龍鋼一錠都沒有，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 要升級得帶天衡（舊的 SVD、SKS、SCAR 也可以）和 2 錠雷龍鋼；要換線得帶蒼雷天威 · 霆鳴或蒼雷天威 · 雷弦和 1 錠雷龍鋼。條件不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"tacz:svd"}
execute if score @s eg_qm_ok matches 1 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:svd"} 1
execute if score @s eg_qm_ok matches 2 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"tacz:sks_tactical"}
execute if score @s eg_qm_ok matches 2 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:sks_tactical"} 1
execute if score @s eg_qm_ok matches 3 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"tacz:scar_mk20"}
execute if score @s eg_qm_ok matches 3 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:scar_mk20"} 1
execute if score @s eg_qm_ok matches 4 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"egsf:equipoise"}
execute if score @s eg_qm_ok matches 4 run clear @s tacz:modern_kinetic_gun{GunId:"egsf:equipoise"} 1
execute if score @s eg_qm_ok matches 1..4 run clear @s iceandfire:dragonsteel_lightning_ingot 2
execute if score @s eg_qm_ok matches 11 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"egsf:thunder_assault"}
execute if score @s eg_qm_ok matches 11 run clear @s tacz:modern_kinetic_gun{GunId:"egsf:thunder_assault"} 1
execute if score @s eg_qm_ok matches 12 run clear @s iceandfire:dragonbone_bow{EgGear:"thunder_bow"} 1
execute if score @s eg_qm_ok matches 11..12 run clear @s iceandfire:dragonsteel_lightning_ingot 1
execute if score @s eg_qm_ok matches 1.. run give @s tacz:modern_kinetic_gun{GunCurrentAmmoCount:0,GunFireMode:"SEMI",GunId:"egsf:thunder_marksman",display:{Name:'{"text":"","italic":false,"extra":[{"text":"蒼","color":"#7A4DFF"},{"text":"雷","color":"#7272FF"},{"text":"天","color":"#6B97FF"},{"text":"威","color":"#64BCFF"},{"text":" ","color":"#5CE1FF"},{"text":"·","color":"#82E8FF"},{"text":" ","color":"#A7EEFF"},{"text":"天","color":"#CCF4FF"},{"text":"罰","color":"#F2FBFF"}]}',Lore:['{"text":"一道雷沿著槍管走，只等一發。","color":"aqua","italic":true}','{"text":"雷龍在雲裡盤旋了幾百年，","color":"gray","italic":true}','{"text":"現在輪到牠的鋼去打天上的東西。","color":"gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1.. run tellraw @s {"text":"[鍛造部] 蒼雷天威 · 天罰 打好了。瞄準鏡會發光，晚上蹲點記得遮一下。","color":"aqua"}
