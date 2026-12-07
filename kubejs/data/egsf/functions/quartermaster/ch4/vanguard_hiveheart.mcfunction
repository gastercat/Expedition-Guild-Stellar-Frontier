# 軍需處第 4 章補發：前鋒：海晶甲與蜂巢之心
# 由各章「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# 武器的 NBT 照抄該章任務獎勵的數值（2026-12-08），改任務的武器數值時這裡要一起改。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.vanguard] run tellraw @s {"text":"[軍需處] 這份是前鋒的配給，你現在不是前鋒。","color":"red"}
execute if entity @s[tag=eg.class.vanguard] run function egsf:quartermaster/pay/ch4
execute if score @s eg_qm_ok matches 1 run give @s immersive_armors:prismarine_helmet
execute if score @s eg_qm_ok matches 1 run give @s immersive_armors:prismarine_chestplate
execute if score @s eg_qm_ok matches 1 run give @s immersive_armors:prismarine_leggings
execute if score @s eg_qm_ok matches 1 run give @s immersive_armors:prismarine_boots
execute if score @s eg_qm_ok matches 1 run give @s simplyswords:hiveheart{AttributeModifiers:[{Amount:21.00d,AttributeName:"minecraft:generic.attack_damage",Name:"eg_evolution_damage",Operation:0,Slot:"mainhand",UUID:[I;-885041709,1683771192,-1533567981,-1556236849]},{Amount:-3.00d,AttributeName:"minecraft:generic.attack_speed",Name:"eg_evolution_speed",Operation:0,Slot:"mainhand",UUID:[I;-98353636,1098926181,-1340359474,-1752847197]}]}
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：前鋒：海晶甲與蜂巢之心。","color":"gold"}
