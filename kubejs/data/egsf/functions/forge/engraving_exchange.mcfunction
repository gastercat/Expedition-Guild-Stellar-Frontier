# 鍛造部第 6 章「拼星紋」：25 枚星紋碎片換一枚自己職業的隨機星紋（Project Maintainer 2026-12-12，`04` §13.11）。
# 由 Ch6「鍛造部：拼星紋」的 command reward 呼叫（elevate_perms）。
# 照 ch6_ice_staff 的寫法：「clear ... 0」只數不扣，有職業而且數量夠了才扣。任務設 can_repeat，交失敗不會用掉任務。
# 星紋從 loot_tables/engravings/<職業>.json 抽，背包滿了會掉在腳邊。
# 那幾張表的 type 是 minecraft:command，不能用 minecraft:chest：車萬女僕會把 P 點加進每一張 chest 類型的表（loot_modifiers/chest_power_point，本機探針 2026-12-13）。
# 先記下職業（eg_qm2：1 前鋒、2 銃士、3 奧術師），同一個人只會發一枚。
scoreboard players set @s eg_qm_ok 0
scoreboard players set @s eg_qm2 0
execute if entity @s[tag=eg.class.vanguard] run scoreboard players set @s eg_qm2 1
execute if entity @s[tag=eg.class.gunner] run scoreboard players set @s eg_qm2 2
execute if entity @s[tag=eg.class.arcanist] run scoreboard players set @s eg_qm2 3
execute store result score @s eg_qm run clear @s egsf:engraving_shard 0
execute if score @s eg_qm matches 25.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm2 matches 0 run tellraw @s {"text":"[鍛造部] 名冊上查不到你的職業，不知道要拼哪一種，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches ..24 run tellraw @s {"text":"[鍛造部] 碎片要 25 枚，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run clear @s egsf:engraving_shard 25
execute if score @s eg_qm_ok matches 1 if score @s eg_qm2 matches 1 run loot give @s loot egsf:engravings/vanguard
execute if score @s eg_qm_ok matches 1 if score @s eg_qm2 matches 2 run loot give @s loot egsf:engravings/gunner
execute if score @s eg_qm_ok matches 1 if score @s eg_qm2 matches 3 run loot give @s loot egsf:engravings/arcanist
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 拼好了。多出來的那一小塊不用問，我們也不知道是哪來的。","color":"aqua"}
