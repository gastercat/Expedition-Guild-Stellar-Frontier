# 軍需處第 1 章補發：銃士：格洛克 17 與望遠鏡
# 由各章「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# 武器的 NBT 照抄該章任務獎勵的數值（2026-12-08），改任務的武器數值時這裡要一起改。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.gunner] run tellraw @s {"text":"[軍需處] 這份是銃士的配給，你現在不是銃士。","color":"red"}
execute if entity @s[tag=eg.class.gunner] run function egsf:quartermaster/pay/ch1
execute if score @s eg_qm_ok matches 1 run give @s tacz:modern_kinetic_gun{GunId:"tacz:glock_17",GunFireMode:"SEMI",GunCurrentAmmoCount:0}
execute if score @s eg_qm_ok matches 1 run give @s tacz:ammo{AmmoId:"tacz:9mm"} 60
execute if score @s eg_qm_ok matches 1 run give @s minecraft:spyglass
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：銃士：格洛克 17 與望遠鏡。","color":"gold"}
