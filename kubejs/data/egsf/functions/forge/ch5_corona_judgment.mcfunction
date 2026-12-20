# 鍛造部第 5 章「奧術院：日冕聖裁」：用一根第 4 章的元素法杖（tag egsf:ch4_staves）和 8 根龍骨，換奧術師的公會神裝 日冕聖裁 · 焚天（egsf:corona_judgment）。
# 由 Ch5「奧術院：日冕聖裁」的 command reward 呼叫（elevate_perms）。
# 原本用 Item Filters 的標籤過濾器當交件任務，但 FTB Quests 2001.4.22 不再認得它，法杖永遠交不出去（2026-12-13，見 VERIFIED_FORMATS）。
# 照 ch5_corona_decree 的寫法用指令收：「clear ... 0」只數不扣，數夠了才扣。任務設 can_repeat，交失敗不會用掉任務。
# 寶石：第 4 章的裝備沒有寶石孔，但 egsf_refund_gems 照樣先跑一次，之後開放打孔也不會吃掉寶石。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonbone 0
execute store result score @s eg_qm2 run clear @s #egsf:ch4_staves 0
execute if score @s eg_qm matches 8.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches ..7 run tellraw @s {"text":"[鍛造部] 龍骨要 8 根，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有熾金魔杖、冰霜魔杖或雷霆之杖，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems #egsf:ch4_staves
execute if score @s eg_qm_ok matches 1 run clear @s #egsf:ch4_staves 1
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonbone 8
execute if score @s eg_qm_ok matches 1 run give @s egsf:corona_judgment
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 日冕聖裁 · 焚天 打好了。杖頭那團火是裝飾，燙到不算公傷。","color":"gold"}
