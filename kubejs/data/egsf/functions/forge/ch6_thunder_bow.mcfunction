# 鍛造部第 6 章，銃士的弓線：紫電神諭 · 雷弦。
# 由 Ch6「鍛造部：紫電神諭 · 雷弦」的 command reward 呼叫（elevate_perms）。寫法照 ch5_corona_decree：「clear ... 0」只數不扣，數夠了才扣。
# 兩條路（Project Maintainer, 2026-12-10）：
# - 升級：弓或十字弓＋2 錠雷龍鋼。
# - 換線：另外兩條線的 Ch6 武器（紫電神諭 · 霆鳴、紫電神諭 · 天罰）任一把＋1 錠雷龍鋼。
# 先找升級用的舊武器，找不到才看換線；身上有好幾樣時只收第一個找到的。
# 重弓（Project Maintainer, 2026-12-10）：拿在手上移動速度 -15%（AttributeModifiers，Operation 1 = 乘基礎值）；箭的傷害 ×6 在 eg_thunder_guns.js。
# 2026-12-13 起副手也會減速（原本只有主手）。兩隻手的 UUID 不同：同一個 UUID 的話，收起其中一把會把另一把的減速一起拿掉。
# Unbreakable（Project Maintainer, 2026-12-13）：另外兩條線是槍，沒有耐久，弓也不該會壞。
# CustomModelData:1 換成雷弦自己的模型（scripts/art/build_thunder_bow.py，2026-12-10）；之前打的弓沒有，外觀還是龍骨弓。
# eg_qm_ok：0 = 不收；1..2 = 收第幾種舊武器；11、12 = 收哪一條線的 Ch6 武器。
# 寶石（Project Maintainer 2026-12-11）：每次 clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_lightning_ingot 0
execute if score @s eg_qm matches 2.. if entity @s[nbt={Inventory:[{id:"minecraft:bow"}]}] run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"minecraft:crossbow"}]}] run scoreboard players set @s eg_qm_ok 2
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"egsf:thunder_assault"}}]}] run scoreboard players set @s eg_qm_ok 11
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"egsf:thunder_marksman"}}]}] run scoreboard players set @s eg_qm_ok 12
execute if score @s eg_qm matches 0 run tellraw @s {"text":"[鍛造部] 雷龍鋼一錠都沒有，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 1.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 要升級得帶弓或十字弓和 2 錠雷龍鋼；要換線得帶紫電神諭 · 霆鳴或紫電神諭 · 天罰和 1 錠雷龍鋼。條件不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems minecraft:bow
execute if score @s eg_qm_ok matches 1 run clear @s minecraft:bow 1
execute if score @s eg_qm_ok matches 2 run egsf_refund_gems minecraft:crossbow
execute if score @s eg_qm_ok matches 2 run clear @s minecraft:crossbow 1
execute if score @s eg_qm_ok matches 1..2 run clear @s iceandfire:dragonsteel_lightning_ingot 2
execute if score @s eg_qm_ok matches 11 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"egsf:thunder_assault"}
execute if score @s eg_qm_ok matches 11 run clear @s tacz:modern_kinetic_gun{GunId:"egsf:thunder_assault"} 1
execute if score @s eg_qm_ok matches 12 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"egsf:thunder_marksman"}
execute if score @s eg_qm_ok matches 12 run clear @s tacz:modern_kinetic_gun{GunId:"egsf:thunder_marksman"} 1
execute if score @s eg_qm_ok matches 11..12 run clear @s iceandfire:dragonsteel_lightning_ingot 1
execute if score @s eg_qm_ok matches 1.. run give @s iceandfire:dragonbone_bow{EgGear:"thunder_bow",CustomModelData:1,AttributeModifiers:[{AttributeName:"minecraft:generic.movement_speed",Name:"egsf_thunder_bow_weight",Amount:-0.15d,Operation:1,Slot:"mainhand",UUID:[I;1164205616,-1532478137,-1709117212,1029460217]},{AttributeName:"minecraft:generic.movement_speed",Name:"egsf_thunder_bow_weight_offhand",Amount:-0.15d,Operation:1,Slot:"offhand",UUID:[I;1164205616,-1532478137,-1709117212,1029460218]}],Unbreakable:1b,Enchantments:[{id:"minecraft:power",lvl:4s},{id:"minecraft:infinity",lvl:1s},{id:"minecraft:unbreaking",lvl:3s}],customglint:{glowing:1b,layers:[{design:"customglint:textures/glint/lightning.png",colors:[I;-8768016,-3568641],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"customglint:textures/glint/sparkle.png",colors:[I;-852993],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]},display:{Name:'{"text":"","italic":false,"extra":[{"text":"紫","color":"#7A35F0"},{"text":"電","color":"#8E49F6"},{"text":"神","color":"#A25EFB"},{"text":"諭","color":"#B674FF"},{"text":" ","color":"#C690FF"},{"text":"·","color":"#D7ABFF"},{"text":" ","color":"#E4C3FF"},{"text":"雷","color":"#EFDAFF"},{"text":"弦","color":"#FAF0FF"}]}',Lore:['{"text":"重弓。弓弦是雷龍的筋，拉滿才放得出它的力氣。","color":"light_purple","italic":true}','{"text":"不吃子彈，只要背包裡有一支箭。","color":"gray","italic":true}','{"text":"聽說星界有一把會下雨的弓，這把是第一步。","color":"gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1.. run tellraw @s {"text":"[鍛造部] 紫電神諭 · 雷弦 打好了。拉弦的時候頭髮會豎起來，不是錯覺。","color":"aqua"}
