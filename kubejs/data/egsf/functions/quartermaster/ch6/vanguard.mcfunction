# 軍需處第 6 章補發：前鋒：日冕誓約 · 燎原
# 由 Ch6「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# Ch6 補發的是 Ch5 的公會神裝，讓弄丟的人能再去鍛造部用龍鋼重鑄（Project Maintainer 2026-12-12）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# NBT 照抄 forge/ch5_solaris.mcfunction，改那邊的數值時這裡要一起改。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.vanguard] run tellraw @s {"text":"[軍需處] 這份是前鋒的配給，你現在不是前鋒。","color":"red"}
execute if entity @s[tag=eg.class.vanguard] run function egsf:quartermaster/pay/ch6
execute if score @s eg_qm_ok matches 1 run give @s celestisynth:solaris{AttributeModifiers:[{Amount:23.00d,AttributeName:"minecraft:generic.attack_damage",Name:"eg_evolution_damage",Operation:0,Slot:"mainhand",UUID:[I;-885041709,1683771192,-1533567981,-1556236849]},{Amount:-2.50d,AttributeName:"minecraft:generic.attack_speed",Name:"eg_evolution_speed",Operation:0,Slot:"mainhand",UUID:[I;-98353636,1098926181,-1340359474,-1752847197]}],display:{Name:'{"text":"","italic":false,"extra":[{"text":"日","color":"#FFD54A"},{"text":"冕","color":"#FCC244"},{"text":"誓","color":"#F9AE3F"},{"text":"約","color":"#F69B3A"},{"text":" ","color":"#F48834"},{"text":"·","color":"#F1742E"},{"text":" ","color":"#EE6129"},{"text":"燎","color":"#EB4D24"},{"text":"原","color":"#E83A1E"}]}',Lore:['{"text":"日冕之下，前鋒的誓約從不後退一步。","color":"gold","italic":true}','{"text":"以火龍之骨為柄、熾陽為刃，","color":"gray","italic":true}','{"text":"公會只把它交給擋在火龍面前的前鋒。","color":"gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：前鋒：日冕誓約 · 燎原。","color":"gold"}
