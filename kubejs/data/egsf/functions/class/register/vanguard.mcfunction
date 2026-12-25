# Run by Rei at the reception (eg_class_desk.js). Only a player's first
# registration grants the starter kit: the entity tag eg.class.registered
# marks it. Later class changes go through Rei (class/switch, eg_class_desk.js).
# The tellraw line runs first, before grant adds the tag.
execute if entity @s[tag=eg.class.registered] run tellraw @s {"text":"[公會] 你已經登記過職業了，這份起始裝備不會再發。想換職業，請找總部櫃台的 Rei。","color":"red"}
execute unless entity @s[tag=eg.class.registered] run function egsf:class/grant/vanguard
