# 鍛造部第 5 章：用一把第 5 章的槍和 8 根龍骨，換銃士的公會神裝 日冕軍令 · 貫日。
# 由 Ch5「鍛造部：日冕軍令」的 command reward 呼叫（elevate_perms）。
# 槍是同一個 item（tacz:modern_kinetic_gun）靠 NBT 的 GunId 區分，任務的 item task 比不了 NBT 的一部分，
# 所以照 quartermaster/pay 的寫法用指令收：「clear ... 0」只數不扣，數夠了才扣。
# 收槍的順序：SVD、SKS Tactical、SCAR Mk 20、天衡，身上有好幾把時只收第一把找到的。
# 2026-12-27 起發的是天衡；前三把是以前發的，舊存檔手上還有，所以先收舊的。
# eg_qm_ok：0 = 不收；1/2/3/4 = 收 SVD/SKS/SCAR/天衡。
# 寶石（Project Maintainer 2026-12-11）：每次 clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonbone 0
execute if score @s eg_qm matches 8.. if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:svd"}}]}] run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:sks_tactical"}}]}] run scoreboard players set @s eg_qm_ok 2
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:scar_mk20"}}]}] run scoreboard players set @s eg_qm_ok 3
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"egsf:equipoise"}}]}] run scoreboard players set @s eg_qm_ok 4
execute if score @s eg_qm matches ..7 run tellraw @s {"text":"[鍛造部] 龍骨要 8 根，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有天衡，什麼都沒收。舊的 SVD、SKS 或 SCAR 也可以。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"tacz:svd"}
execute if score @s eg_qm_ok matches 1 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:svd"} 1
execute if score @s eg_qm_ok matches 2 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"tacz:sks_tactical"}
execute if score @s eg_qm_ok matches 2 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:sks_tactical"} 1
execute if score @s eg_qm_ok matches 3 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"tacz:scar_mk20"}
execute if score @s eg_qm_ok matches 3 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:scar_mk20"} 1
execute if score @s eg_qm_ok matches 4 run egsf_refund_gems tacz:modern_kinetic_gun{GunId:"egsf:equipoise"}
execute if score @s eg_qm_ok matches 4 run clear @s tacz:modern_kinetic_gun{GunId:"egsf:equipoise"} 1
execute if score @s eg_qm_ok matches 1.. run clear @s iceandfire:dragonbone 8
# 彩蛋（Project Maintainer, 2026-12-09）：5% 拿到「日冕軍令 · 淬火」，數值和配件跟貫日一樣（index 共用
# corona_decree_data），只有外觀不同。機率在 predicates/forge/tempered_chance.json；1.20.1 沒有 /random，所以用 predicate。
# eg_qm 在上面數完龍骨就沒用了，這裡拿來記這次是不是彩蛋：0 = 貫日，1 = 淬火。
scoreboard players set @s eg_qm 0
execute if score @s eg_qm_ok matches 1.. if predicate egsf:forge/tempered_chance run scoreboard players set @s eg_qm 1
execute if score @s eg_qm_ok matches 1.. if score @s eg_qm matches 0 run give @s tacz:modern_kinetic_gun{GunCurrentAmmoCount:0,GunFireMode:"AUTO",GunId:"egsf:corona_decree",display:{Name:'{"text":"","italic":false,"extra":[{"text":"日","color":"#FFD54A"},{"text":"冕","color":"#FCC244"},{"text":"軍","color":"#F9AE3F"},{"text":"令","color":"#F69B3A"},{"text":" ","color":"#F48834"},{"text":"·","color":"#F1742E"},{"text":" ","color":"#EE6129"},{"text":"貫","color":"#EB4D24"},{"text":"日","color":"#E83A1E"}]}',Lore:['{"text":"日冕升起之時，軍令便隨烈焰貫穿。","color":"gold","italic":true}','{"text":"以火龍之骨為托、熔岩為紋、金冕為飾，","color":"gray","italic":true}','{"text":"公會只把它交給親眼看著火龍墜落的銃士。","color":"gray","italic":true}','{"text":"照七年前的圖打的。老師傅說不用看，他記得。","color":"dark_gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1.. if score @s eg_qm matches 0 run tellraw @s {"text":"[鍛造部] 日冕軍令 · 貫日 打好了。槍管還在發燙，別拿來烤棉花糖。","color":"gold"}
execute if score @s eg_qm_ok matches 1.. if score @s eg_qm matches 1 run give @s tacz:modern_kinetic_gun{GunCurrentAmmoCount:0,GunFireMode:"AUTO",GunId:"egsf:corona_decree_tempered",display:{Name:'{"text":"","italic":false,"extra":[{"text":"日","color":"#E2CB84"},{"text":"冕","color":"#BE9A60"},{"text":"軍","color":"#9A6A3C"},{"text":"令","color":"#845A6D"},{"text":" ","color":"#6E4A9E"},{"text":"·","color":"#5453B1"},{"text":" ","color":"#3A5CC4"},{"text":"淬","color":"#6390D9"},{"text":"火","color":"#8CC4EE"}]}',Lore:['{"text": "鍛造部說那天爐子只是有點熱。", "color": "aqua", "italic": true}','{"text": "淬火的藍、紫、金一層層爬上槍身，", "color": "gray", "italic": true}','{"text": "一百把裡大概只會出現五把。", "color": "gray", "italic": true}']}}
execute if score @s eg_qm_ok matches 1.. if score @s eg_qm matches 1 run tellraw @s {"text":"[鍛造部] 呃……爐溫好像有點太高，淬出來的顏色跟圖紙不一樣。數值沒問題，你就……當作賺到吧？","color":"aqua"}
execute if score @s eg_qm_ok matches 1.. if score @s eg_qm matches 1 at @s run playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 0.8
