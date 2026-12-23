# 軍需處第 6 章補發：銃士：日冕軍令 · 貫日
# 由 Ch6「軍需處：補發配給」的選擇獎勵呼叫（command reward，elevate_perms）。
# Ch6 補發的是 Ch5 的公會神裝，讓弄丟的人能再去鍛造部用龍鋼重鑄（Project Maintainer 2026-12-12）。
# 只發給目前是這個職業的人；付不起或職業不對，什麼都不扣、不發。
# NBT 照抄 forge/ch5_corona_decree.mcfunction，改那邊的數值時這裡要一起改。
# 只發貫日。淬火是鍛造部的彩蛋，軍需處不發。
scoreboard players set @s eg_qm_ok 0
execute unless entity @s[tag=eg.class.gunner] run tellraw @s {"text":"[軍需處] 這份是銃士的配給，你現在不是銃士。","color":"red"}
execute if entity @s[tag=eg.class.gunner] run function egsf:quartermaster/pay/ch6
execute if score @s eg_qm_ok matches 1 run give @s tacz:modern_kinetic_gun{GunCurrentAmmoCount:0,GunFireMode:"AUTO",GunId:"egsf:corona_decree",display:{Name:'{"text":"","italic":false,"extra":[{"text":"日","color":"#FFD54A"},{"text":"冕","color":"#FCC244"},{"text":"軍","color":"#F9AE3F"},{"text":"令","color":"#F69B3A"},{"text":" ","color":"#F48834"},{"text":"·","color":"#F1742E"},{"text":" ","color":"#EE6129"},{"text":"貫","color":"#EB4D24"},{"text":"日","color":"#E83A1E"}]}',Lore:['{"text":"日冕升起之時，軍令便隨烈焰貫穿。","color":"gold","italic":true}','{"text":"以火龍之骨為托、熔岩為紋、金冕為飾，","color":"gray","italic":true}','{"text":"公會只把它交給親眼看著火龍墜落的銃士。","color":"gray","italic":true}','{"text":"照七年前的圖打的。老師傅說不用看，他記得。","color":"dark_gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[軍需處] 補發完成：銃士：日冕軍令 · 貫日。","color":"gold"}
