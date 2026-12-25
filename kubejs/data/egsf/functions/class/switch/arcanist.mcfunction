# Run by Rei at the reception (eg_class_desk.js): switch to arcanist. Changes the class only, no starter kit.
# The class entity tags (eg.class.<name>) are mirrored from GameStages by
# kubejs/server_scripts/eg_classes.js, which also removes the old class stage
# when the new one is added.
scoreboard players set @s eg_switch_ok 0
execute unless entity @s[tag=eg.class.registered] run tellraw @s {"text":"[公會] 你還沒登記過職業。第一次登記免費，先找總部櫃台的 Rei 登記吧。","color":"red"}
execute if entity @s[tag=eg.class.arcanist] run tellraw @s {"text":"[公會] 你已經是奧術師了，不用轉。","color":"yellow"}
execute if entity @s[tag=eg.class.registered] unless entity @s[tag=eg.class.arcanist] run function egsf:class/switch/pay
execute if score @s eg_switch_ok matches 1 run gamestage add @s eg.class.arcanist
execute if score @s eg_switch_ok matches 1 run tellraw @s {"text":"[公會] 轉職完成：你現在是奧術師了。","color":"gold"}
