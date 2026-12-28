# 鍛造部第 6 章火線：用日冕聖裁 · 焚天和 2 錠冰龍鋼，換 霜冠秘典 · 星殞（egsf:starfall_staff）。
# 由老師傅的「打造」呼叫（eg_forge_orders.js 的 foRun）。材料也寫在那裡的 ways，改了兩邊要一起改。
# 「clear ... 0」只數不扣，數夠了才扣（寫法同 ch5_corona_decree）。
# 寶石：clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_ice_ingot 0
execute store result score @s eg_qm2 run clear @s egsf:corona_judgment 0
execute if score @s eg_qm matches 2.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches ..1 run tellraw @s {"text":"[鍛造部] 冰龍鋼要 2 錠，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有日冕聖裁 · 焚天，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems egsf:corona_judgment
execute if score @s eg_qm_ok matches 1 run clear @s egsf:corona_judgment 1
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonsteel_ice_ingot 2
execute if score @s eg_qm_ok matches 1 run give @s egsf:starfall_staff
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 霜冠秘典 · 星殞 打好了。碎片會自己跟著飄，不用彎腰撿。","color":"light_purple"}
