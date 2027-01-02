# 軍需處第 5 章補發：銃士：防禦服與 天衡
# 由各章「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# 武器的 NBT 照抄該章任務獎勵的數值（2026-12-08），改任務的武器數值時這裡要一起改。
# 天衡的水晶鏡要直接裝在槍上發，不然倍率切不動（tacz/egsf_armory 的 equipoise_data.json）。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.gunner] run tellraw @s {"text":"[軍需處] 這份是銃士的配給，你現在不是銃士。","color":"red"}
execute if entity @s[tag=eg.class.gunner] run function egsf:quartermaster/pay/ch5
execute if score @s eg_qm_ok matches 1 run give @s lrarmor:defender_helmet
execute if score @s eg_qm_ok matches 1 run give @s lrarmor:defender_chestplate
execute if score @s eg_qm_ok matches 1 run give @s lrarmor:defender_leggings
execute if score @s eg_qm_ok matches 1 run give @s lrarmor:defender_boots
execute if score @s eg_qm_ok matches 1 run give @s tacz:modern_kinetic_gun{GunCurrentAmmoCount:0,GunFireMode:"SEMI",GunId:"egsf:equipoise",AttachmentSCOPE:{id:"tacz:attachment",Count:1b,tag:{AttachmentId:"egsf:equipoise_scope"}}}
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：銃士：防禦服與公會制式狙擊槍。","color":"gold"}
