# 鍛造部第 5 章：用一把第 5 章的槍和 8 根龍骨，換銃士的公會神裝 日冕軍令 · 貫日。
# 由 Ch5「鍛造部：日冕軍令」的 command reward 呼叫（elevate_perms）。
# 槍是同一個 item（tacz:modern_kinetic_gun）靠 NBT 的 GunId 區分，任務的 item task 比不了 NBT 的一部分，
# 所以照 quartermaster/pay 的寫法用指令收：「clear ... 0」只數不扣，數夠了才扣。
# 收槍的順序：SVD、SKS Tactical、SCAR Mk 20，身上有好幾把時只收第一把找到的。
# eg_qm_ok：0 = 不收；1/2/3 = 收 SVD/SKS/SCAR。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonbone 0
execute if score @s eg_qm matches 8.. if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:svd"}}]}] run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:sks_tactical"}}]}] run scoreboard players set @s eg_qm_ok 2
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:scar_mk20"}}]}] run scoreboard players set @s eg_qm_ok 3
execute if score @s eg_qm matches ..7 run tellraw @s {"text":"[鍛造部] 龍骨要 8 根，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有 SVD、SKS Tactical 或 SCAR Mk 20，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:svd"} 1
execute if score @s eg_qm_ok matches 2 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:sks_tactical"} 1
execute if score @s eg_qm_ok matches 3 run clear @s tacz:modern_kinetic_gun{GunId:"tacz:scar_mk20"} 1
execute if score @s eg_qm_ok matches 1.. run clear @s iceandfire:dragonbone 8
execute if score @s eg_qm_ok matches 1.. run give @s tacz:modern_kinetic_gun{GunCurrentAmmoCount:0,GunFireMode:"AUTO",GunId:"egsf:corona_decree",display:{Name:'{"text":"","italic":false,"extra":[{"text":"日","color":"#FFD54A"},{"text":"冕","color":"#FCC244"},{"text":"軍","color":"#F9AE3F"},{"text":"令","color":"#F69B3A"},{"text":" ","color":"#F48834"},{"text":"·","color":"#F1742E"},{"text":" ","color":"#EE6129"},{"text":"貫","color":"#EB4D24"},{"text":"日","color":"#E83A1E"}]}',Lore:['{"text":"日冕升起之時，軍令便隨烈焰貫穿。","color":"gold","italic":true}','{"text":"以火龍之骨為托、熔岩為紋、金冕為飾，","color":"gray","italic":true}','{"text":"公會只把它交給親眼看著火龍墜落的銃士。","color":"gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1.. run tellraw @s {"text":"[鍛造部] 日冕軍令 · 貫日 打好了。槍管還在發燙，別拿來烤棉花糖。","color":"gold"}
