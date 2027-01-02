# 鍛造部第 5 章冰線：用霜律和 8 根龍骨，換 凝天（egsf:corona_ice_staff）。
# 由老師傅的「打造」呼叫（eg_forge_orders.js 的 foRun）。材料也寫在那裡的 ways，改了兩邊要一起改。
# 「clear ... 0」只數不扣，數夠了才扣（寫法同 ch5_corona_decree）。
# 寶石：clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonbone 0
execute store result score @s eg_qm2 run clear @s egsf:ice_law_staff 0
execute if score @s eg_qm matches 8.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches ..7 run tellraw @s {"text":"[鍛造部] 龍骨要 8 根，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有星律 · 霜 D★，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems egsf:ice_law_staff
execute if score @s eg_qm_ok matches 1 run clear @s egsf:ice_law_staff 1
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonbone 8
execute if score @s eg_qm_ok matches 1 run give @s egsf:corona_ice_staff
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 星律 · 霜 C 打好了。龍骨中間那層冰不會化，但請不要舔。","color":"aqua"}
