# 軍需處第 4 章補發：奧術師：雷系法袍與雷霆之杖
# 由各章「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# 武器的 NBT 照抄該章任務獎勵的數值（2026-12-08），改任務的武器數值時這裡要一起改。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.arcanist] run tellraw @s {"text":"[軍需處] 這份是奧術師的配給，你現在不是奧術師。","color":"red"}
execute if entity @s[tag=eg.class.arcanist] run function egsf:quartermaster/pay/ch4
execute if score @s eg_qm_ok matches 1 run give @s irons_spellbooks:electromancer_helmet
execute if score @s eg_qm_ok matches 1 run give @s irons_spellbooks:electromancer_chestplate
execute if score @s eg_qm_ok matches 1 run give @s irons_spellbooks:electromancer_leggings
execute if score @s eg_qm_ok matches 1 run give @s irons_spellbooks:electromancer_boots
execute if score @s eg_qm_ok matches 1 run give @s irons_spellbooks:lightning_rod
execute if score @s eg_qm_ok matches 1 run give @s irons_spellbooks:diamond_spell_book
execute if score @s eg_qm_ok matches 1 run createScroll irons_spellbooks:lightning_lance 1
execute if score @s eg_qm_ok matches 1 run createScroll irons_spellbooks:cone_of_cold 1
execute if score @s eg_qm_ok matches 1 run createScroll irons_spellbooks:fortify 1
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：奧術師：雷系法袍與雷霆之杖。","color":"gold"}
