# 鍛造部第 5 章：用一把第 5 章的前鋒武器和 8 根龍骨，換前鋒的公會神裝 日冕誓約 · 燎原（Celestisynth 的 Solaris，材質不改）。
# 由 Ch5「鍛造部：日冕誓約」的 command reward 呼叫（elevate_perms）。
# 照 ch5_corona_decree 的寫法用指令收：「clear ... 0」只數不扣，數夠了才扣。任務設 can_repeat，交失敗不會用掉任務。
# 收武器的順序：覺醒巫妖劍、爐火巨錘、雷霆烙印，身上有好幾把時只收第一把找到的。
# eg_qm_ok：0 = 不收；1/2/3 = 收巫妖劍／爐火巨錘／雷霆烙印。eg_qm2 暫存武器的數量。
# 數值（Project Maintainer，2026-12-08）：面板 DPS 36，比第四階的 30 多 20%。攻速維持 Solaris 原本的 1.5（-2.50），
# 攻擊 1 + 23 = 24，24 × 1.5 = 36。技能傷害也讀攻擊力（旋轉斬每下 × 0.23），會跟著變強。
# 寶石（Project Maintainer 2026-12-11）：每次 clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonbone 0
execute store result score @s eg_qm2 run clear @s simplyswords:awakened_lichblade 0
execute if score @s eg_qm matches 8.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute store result score @s eg_qm2 run clear @s simplyswords:hearthflame 0
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 2
execute store result score @s eg_qm2 run clear @s simplyswords:thunderbrand 0
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 3
execute if score @s eg_qm matches ..7 run tellraw @s {"text":"[鍛造部] 龍骨要 8 根，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 8.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有覺醒巫妖劍、爐火巨錘或雷霆烙印，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems simplyswords:awakened_lichblade
execute if score @s eg_qm_ok matches 1 run clear @s simplyswords:awakened_lichblade 1
execute if score @s eg_qm_ok matches 2 run egsf_refund_gems simplyswords:hearthflame
execute if score @s eg_qm_ok matches 2 run clear @s simplyswords:hearthflame 1
execute if score @s eg_qm_ok matches 3 run egsf_refund_gems simplyswords:thunderbrand
execute if score @s eg_qm_ok matches 3 run clear @s simplyswords:thunderbrand 1
execute if score @s eg_qm_ok matches 1.. run clear @s iceandfire:dragonbone 8
execute if score @s eg_qm_ok matches 1.. run give @s celestisynth:solaris{AttributeModifiers:[{Amount:23.00d,AttributeName:"minecraft:generic.attack_damage",Name:"eg_evolution_damage",Operation:0,Slot:"mainhand",UUID:[I;-885041709,1683771192,-1533567981,-1556236849]},{Amount:-2.50d,AttributeName:"minecraft:generic.attack_speed",Name:"eg_evolution_speed",Operation:0,Slot:"mainhand",UUID:[I;-98353636,1098926181,-1340359474,-1752847197]}],display:{Name:'{"text":"","italic":false,"extra":[{"text":"日","color":"#FFD54A"},{"text":"冕","color":"#FCC244"},{"text":"誓","color":"#F9AE3F"},{"text":"約","color":"#F69B3A"},{"text":" ","color":"#F48834"},{"text":"·","color":"#F1742E"},{"text":" ","color":"#EE6129"},{"text":"燎","color":"#EB4D24"},{"text":"原","color":"#E83A1E"}]}',Lore:['{"text":"日冕之下，前鋒的誓約從不後退一步。","color":"gold","italic":true}','{"text":"以火龍之骨為柄、熾陽為刃，","color":"gray","italic":true}','{"text":"公會只把它交給擋在火龍面前的前鋒。","color":"gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1.. run tellraw @s {"text":"[鍛造部] 日冕誓約 · 燎原 打好了。刃口還在冒火，收鞘前記得先熄火。","color":"gold"}
