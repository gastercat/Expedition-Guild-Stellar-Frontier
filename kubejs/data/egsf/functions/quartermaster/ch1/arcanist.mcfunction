# 軍需處第 1 章補發：奧術師：初光、法術書與起始捲軸
# 由各章「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# 武器的 NBT 照抄該章任務獎勵的數值（2026-12-08），改任務的武器數值時這裡要一起改。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.arcanist] run tellraw @s {"text":"[軍需處] 這份是奧術師的配給，你現在不是奧術師。","color":"red"}
execute if entity @s[tag=eg.class.arcanist] run function egsf:quartermaster/pay/ch1
execute if score @s eg_qm_ok matches 1 run give @s egsf:first_light_staff
execute if score @s eg_qm_ok matches 1 run give @s irons_spellbooks:copper_spell_book
execute if score @s eg_qm_ok matches 1 run createScroll irons_spellbooks:heal 1
execute if score @s eg_qm_ok matches 1 run createScroll irons_spellbooks:slow 1
execute if score @s eg_qm_ok matches 1 run createScroll irons_spellbooks:magic_missile 1
execute if score @s eg_qm_ok matches 1 run createScroll egsf:elemental_surge 1
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：奧術師：星律 E、法術書與起始捲軸。","color":"gold"}
