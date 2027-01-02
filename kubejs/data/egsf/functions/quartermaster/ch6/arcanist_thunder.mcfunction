# 軍需處第 6 章補發：奧術師：裂天
# 由 Ch6「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# Ch6 補發的是 Ch5 的公會神裝，讓弄丟的人能再去鍛造部用龍鋼重鑄（Project Maintainer 2026-12-12）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# NBT 照抄 quartermaster/ch5/arcanist_*.mcfunction，改那邊的數值時這裡要一起改。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.arcanist] run tellraw @s {"text":"[軍需處] 這份是奧術師的配給，你現在不是奧術師。","color":"red"}
execute if entity @s[tag=eg.class.arcanist] run function egsf:quartermaster/pay/ch6
execute if score @s eg_qm_ok matches 1 run give @s egsf:corona_thunder_staff
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：奧術師：星律 · 雷 C。","color":"gold"}
