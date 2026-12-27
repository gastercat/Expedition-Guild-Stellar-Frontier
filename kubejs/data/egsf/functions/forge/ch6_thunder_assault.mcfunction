# 鍛造部第 6 章，銃士的突擊線：紫電神諭 · 霆鳴。
# 由 Ch6「鍛造部：紫電神諭 · 霆鳴」的 command reward 呼叫（elevate_perms）。寫法照 ch5_corona_decree：「clear ... 0」只數不扣，數夠了才扣。
# 兩條路（Project Maintainer, 2026-12-10）：
# - 升級：守望（或以前發的 M16A4）＋2 錠雷龍鋼。
# - 換線：另外兩條線的 Ch6 武器（紫電神諭 · 天罰、紫電神諭 · 雷弦）任一把＋1 錠雷龍鋼。
# 先找升級用的舊武器，找不到才看換線；身上有好幾樣時只收第一個找到的。
# eg_qm_ok：0 = 不收；1..2 = 收第幾種舊武器；11、12 = 收哪一條線的 Ch6 武器。
# 寶石（Project Maintainer 2026-12-11）：每次 clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_lightning_ingot 0
execute if score @s eg_qm matches 2.. if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:m16a4"}}]}] run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"egsf:vigil"}}]}] run scoreboard players set @s eg_qm_ok 2
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"egsf:thunder_marksman"}}]}] run scoreboard players set @s eg_qm_ok 11
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"iceandfire:dragonbone_bow",tag:{EgGear:"thunder_bow"}}]}] run scoreboard players set @s eg_qm_ok 12
execute if score @s eg_qm matches 0 run tellraw @s {"text":"[鍛造部] 雷龍鋼一錠都沒有，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 要升級得帶守望（舊的 M16A4 也可以）和 2 錠雷龍鋼；要換線得帶紫電神諭 · 天罰或紫電神諭 · 雷弦和 1 錠雷龍鋼。條件不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"tacz:m16a4"}
execute if score @s eg_qm_ok matches 1 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:m16a4"} 1
execute if score @s eg_qm_ok matches 2 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"egsf:vigil"}
execute if score @s eg_qm_ok matches 2 run clear @s tacz:modern_kinetic_gun{GunId:"egsf:vigil"} 1
execute if score @s eg_qm_ok matches 1..2 run clear @s iceandfire:dragonsteel_lightning_ingot 2
execute if score @s eg_qm_ok matches 11 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"egsf:thunder_marksman"}
execute if score @s eg_qm_ok matches 11 run clear @s tacz:modern_kinetic_gun{GunId:"egsf:thunder_marksman"} 1
execute if score @s eg_qm_ok matches 12 run clear @s iceandfire:dragonbone_bow{EgGear:"thunder_bow"} 1
execute if score @s eg_qm_ok matches 11..12 run clear @s iceandfire:dragonsteel_lightning_ingot 1
execute if score @s eg_qm_ok matches 1.. run give @s tacz:modern_kinetic_gun{GunCurrentAmmoCount:0,GunFireMode:"AUTO",GunId:"egsf:thunder_assault",display:{Name:'{"text":"","italic":false,"extra":[{"text":"紫","color":"#7A35F0"},{"text":"電","color":"#8E49F6"},{"text":"神","color":"#A25EFB"},{"text":"諭","color":"#B674FF"},{"text":" ","color":"#C690FF"},{"text":"·","color":"#D7ABFF"},{"text":" ","color":"#E4C3FF"},{"text":"霆","color":"#EFDAFF"},{"text":"鳴","color":"#FAF0FF"}]}',Lore:['{"text":"槍身一直在放電，停不下來。","color":"light_purple","italic":true}','{"text":"雷龍的心當電池，龍鱗包住握把，","color":"gray","italic":true}','{"text":"打中的東西會把電傳給旁邊的倒楣鬼。","color":"gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1.. run tellraw @s {"text":"[鍛造部] 紫電神諭 · 霆鳴 打好了。握把有點麻是正常的，習慣就好。","color":"aqua"}
