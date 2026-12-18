# 軍需處第 2 章補發：銃士：MP5A5 與偵察服
# 由各章「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# 發的東西在 kit/ch2/gunner.mcfunction，跟第 2 章的公會配給共用。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.gunner] run tellraw @s {"text":"[軍需處] 這份是銃士的配給，你現在不是銃士。","color":"red"}
execute if entity @s[tag=eg.class.gunner] run function egsf:quartermaster/pay/ch2
execute if score @s eg_qm_ok matches 1 run function egsf:quartermaster/kit/ch2/gunner
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：銃士：MP5A5 與偵察服。","color":"gold"}
