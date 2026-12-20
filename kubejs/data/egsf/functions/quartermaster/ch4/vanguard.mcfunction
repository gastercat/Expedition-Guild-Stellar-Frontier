# 軍需處第 4 章補發：前鋒：海晶甲與變形神兵
# 由各章「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# 變形神兵由 egsf_form issue_ch4 發（kubejs/server_scripts/eg_vanguard_forms_quests.js）：
# 強度是這個人自己強化到的那一階，不超過這一章；學過的型態記在玩家身上，不用補。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.vanguard] run tellraw @s {"text":"[軍需處] 這份是前鋒的配給，你現在不是前鋒。","color":"red"}
execute if entity @s[tag=eg.class.vanguard] run function egsf:quartermaster/pay/ch4
execute if score @s eg_qm_ok matches 1 run give @s immersive_armors:prismarine_helmet
execute if score @s eg_qm_ok matches 1 run give @s immersive_armors:prismarine_chestplate
execute if score @s eg_qm_ok matches 1 run give @s immersive_armors:prismarine_leggings
execute if score @s eg_qm_ok matches 1 run give @s immersive_armors:prismarine_boots
execute if score @s eg_qm_ok matches 1 run egsf_form issue_ch4
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：前鋒：海晶甲與變形神兵。","color":"gold"}
