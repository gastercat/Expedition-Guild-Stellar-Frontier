# 鍛造部第 6 章「冰龍鋼法器」：用日冕聖裁 · 焚天和 2 錠冰龍鋼，換奧術師的 霜淵聖諭 · 凜冬（egsf:ice_dragonsteel_staff）。
# 由 Ch6「鍛造部：冰龍鋼法器」的 command reward 呼叫（elevate_perms）。
# 照 ch6_fire_dragonsteel_starforged 的寫法用指令收：「clear ... 0」只數不扣，數夠了才扣。任務設 can_repeat，交失敗不會用掉任務。
# 數值與施法觸發的冰霜波在 eg_frost_staff.js（startup 與 server）。物品是 KubeJS 註冊的，屬性在物品本身，不用寫 NBT。
# 寶石（Project Maintainer 2026-12-11）：每次 clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_ice_ingot 0
execute store result score @s eg_qm2 run clear @s egsf:corona_judgment 0
execute if score @s eg_qm matches 2.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches ..1 run tellraw @s {"text":"[鍛造部] 冰龍鋼要 2 錠，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有日冕聖裁 · 焚天，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems egsf:corona_judgment
execute if score @s eg_qm_ok matches 1 run clear @s egsf:corona_judgment 1
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonsteel_ice_ingot 2
execute if score @s eg_qm_ok matches 1 run give @s egsf:ice_dragonsteel_staff
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 霜淵聖諭 · 凜冬 打好了。杖頭摸起來會黏手，那是霜，不是我們沒洗乾淨。","color":"aqua"}
