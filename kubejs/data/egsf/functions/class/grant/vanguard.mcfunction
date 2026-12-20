# Vanguard starter kit (was the item rewards of 登記：Vanguard). The weapon
# comes from a quest of its own, 鍛造部：變形神兵, which every Vanguard can claim once.
give @s minecraft:iron_chestplate
give @s dummmmmmy:target_dummy
give @s minecraft:goat_horn{instrument:"minecraft:yell_goat_horn"}
gamestage add @s eg.class.vanguard
tag @s add eg.class.registered
tag @s add eg.class.first.vanguard
tellraw @s {"text":"[公會] 登記完成：Vanguard。到鍛造部領你的變形神兵吧。","color":"gold"}
