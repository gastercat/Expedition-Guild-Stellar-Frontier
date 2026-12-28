# Arcanist starter kit (was the item rewards of 登記：Arcanist).
give @s egsf:first_light_staff
give @s irons_spellbooks:copper_spell_book
give @s dummmmmmy:target_dummy
createScroll irons_spellbooks:heal 1
createScroll irons_spellbooks:slow 1
createScroll irons_spellbooks:magic_missile 1
gamestage add @s eg.class.arcanist
tag @s add eg.class.registered
tag @s add eg.class.first.arcanist
tellraw @s {"text":"[公會] 登記完成：Arcanist。","color":"gold"}
