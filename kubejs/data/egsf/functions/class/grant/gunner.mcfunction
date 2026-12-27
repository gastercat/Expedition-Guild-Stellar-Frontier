# Gunner starter kit (was the item rewards of 登記：Gunner).
give @s minecraft:crossbow
give @s minecraft:arrow 32
give @s dummmmmmy:target_dummy
give @s minecraft:spyglass
give @s tacz:modern_kinetic_gun{GunId:"egsf:setting_out",GunFireMode:"SEMI",GunCurrentAmmoCount:0}
give @s tacz:ammo{AmmoId:"tacz:9mm"} 60
gamestage add @s eg.class.gunner
tag @s add eg.class.registered
tag @s add eg.class.first.gunner
tellraw @s {"text":"[公會] 登記完成：Gunner。","color":"gold"}
