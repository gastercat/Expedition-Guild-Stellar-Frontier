# Vanguard starter kit (was the item rewards of 登記：Vanguard). The weapon is
# a choice, so it stays a quest: 鍛造部：前鋒武器 checks eg.class.first.vanguard.
give @s minecraft:iron_chestplate
give @s dummmmmmy:target_dummy
give @s minecraft:goat_horn{instrument:"minecraft:yell_goat_horn"}
gamestage add @s eg.class.vanguard
tag @s add eg.class.registered
tag @s add eg.class.first.vanguard
tellraw @s {"text":"[公會] 登記完成：Vanguard。到鍛造部挑一把武器吧。","color":"gold"}
