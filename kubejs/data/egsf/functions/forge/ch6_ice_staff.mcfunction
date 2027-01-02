# 鍛造部第 6 章冰線：用凝天和 2 錠冰龍鋼，換 霜淵聖諭 · 凜冬（egsf:ice_dragonsteel_staff）。數值與施法觸發的冰霜波在 eg_frost_staff.js（startup 與 server）。
# 由老師傅的「打造」呼叫（eg_forge_orders.js 的 foRun）。材料也寫在那裡的 ways，改了兩邊要一起改。
# 「clear ... 0」只數不扣，數夠了才扣（寫法同 ch5_corona_decree）。
# 寶石：clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_ice_ingot 0
execute store result score @s eg_qm2 run clear @s egsf:corona_ice_staff 0
execute if score @s eg_qm matches 2.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches ..1 run tellraw @s {"text":"[鍛造部] 冰龍鋼要 2 錠，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有星律 · 霜 C，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems egsf:corona_ice_staff
execute if score @s eg_qm_ok matches 1 run clear @s egsf:corona_ice_staff 1
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonsteel_ice_ingot 2
execute if score @s eg_qm_ok matches 1 run give @s egsf:ice_dragonsteel_staff
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 星律 · 霜 C★ 打好了。杖頭摸起來會黏手，那是霜，不是我們沒洗乾淨。","color":"aqua"}
