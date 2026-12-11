# 鍛造部第 6 章「火龍鋼星鑄」：用日冕誓約 · 燎原和 2 錠火龍鋼，重鑄成前鋒的 餘燼終誓 · 星焰（同一把 Celestisynth 的 Solaris，材質不改）。
# 名稱：Project Maintainer 2026-12-09 定名，「火龍鋼星鑄」是這道工序的名字。
# 由 Ch6「鍛造部：火龍鋼星鑄」的 command reward 呼叫（elevate_perms）。
# 照 ch5_solaris 的寫法用指令收：「clear ... 0」只數不扣，數夠了才扣。任務設 can_repeat，交失敗不會用掉任務。
# 只收 Ch5 那一把：用 AttributeModifiers 裡 Amount 23 的那一條比對，餘燼終誓自己（Amount 28）不會被收走。
# 數值（Project Maintainer，2026-12-09）：比日冕誓約多 20%。攻速維持 1.5（-2.50），攻擊 1 + 28 = 29，29 × 1.5 = 43.5（日冕誓約 36）。
# 外觀不改 Celestisynth 的素材（ARR）：名稱換成龍血紅到星光白的漸層，外框在 frame_definitions.json。
# 光澤：Solaris 本身就會發光，耐久 III 的光澤看不出差別（遊戲內確認，2026-12-09），改用 Glint & Glamour 的 customglint NBT：
# 四層（Project Maintainer 2026-12-09 從四個試色版本挑最亮的 C）：ember 亮紅 #FF3B2F 到亮橘 #FF9A3C、stars 純白、sheen 熾焰橘 #FF7A33 到星光白 #FFF1D6、glow #FFB070；
# glowing 加外發光。光澤是疊加混色，顏色越亮、層數越多就越亮。顏色是帶 alpha FF 的 ARGB 有號整數。
# EgGear 是公會裝備的身分標記：eg_weapon_penalty.js 用它判斷章節（同一個物品 id，Ch5 和 Ch6 要分開），eg_starforged_strike.js 用它判斷要不要觸發熾焰斬擊。
# 寶石（Project Maintainer 2026-12-11）：每次 clear 裝備前先 egsf_refund_gems 同一個條件，舊裝備上鑲的寶石退回背包（eg_guild_gear_gem_refund.js）。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s iceandfire:dragonsteel_fire_ingot 0
execute store result score @s eg_qm2 run clear @s celestisynth:solaris{AttributeModifiers:[{Name:"eg_evolution_damage",Amount:23.00d}]} 0
execute if score @s eg_qm matches 2.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm matches ..1 run tellraw @s {"text":"[鍛造部] 火龍鋼要 2 錠，你身上不夠，什麼都沒收。","color":"red"}
execute if score @s eg_qm matches 2.. if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 你身上沒有日冕誓約 · 燎原，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems celestisynth:solaris{AttributeModifiers:[{Name:"eg_evolution_damage",Amount:23.00d}]}
execute if score @s eg_qm_ok matches 1 run clear @s celestisynth:solaris{AttributeModifiers:[{Name:"eg_evolution_damage",Amount:23.00d}]} 1
execute if score @s eg_qm_ok matches 1 run clear @s iceandfire:dragonsteel_fire_ingot 2
execute if score @s eg_qm_ok matches 1 run give @s celestisynth:solaris{EgGear:"fire_dragonsteel_starforged",Enchantments:[{id:"minecraft:unbreaking",lvl:3s}],customglint:{glowing:1b,layers:[{design:"customglint:textures/glint/ember.png",colors:[I;-50385,-26052],speed:0.5f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"customglint:textures/glint/stars.png",colors:[I;-1],speed:0.3f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"customglint:textures/glint/sheen.png",colors:[I;-34253,-3626],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"customglint:textures/glint/glow.png",colors:[I;-20368],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b}]},AttributeModifiers:[{Amount:28.00d,AttributeName:"minecraft:generic.attack_damage",Name:"eg_starforged_damage",Operation:0,Slot:"mainhand",UUID:[I;-113946862,1619936923,-1497726827,-842615122]},{Amount:-2.50d,AttributeName:"minecraft:generic.attack_speed",Name:"eg_starforged_speed",Operation:0,Slot:"mainhand",UUID:[I;948097093,-1730065822,-2056943035,-129050772]}],display:{Name:'{"text":"","italic":false,"extra":[{"text":"餘","color":"#D11F2E"},{"text":"燼","color":"#DC362F"},{"text":"終","color":"#E84C30"},{"text":"誓","color":"#F46332"},{"text":" ","color":"#FF7A33"},{"text":"·","color":"#FF985C"},{"text":" ","color":"#FFB684"},{"text":"星","color":"#FFD3AD"},{"text":"焰","color":"#FFF1D6"}]}',Lore:['{"text":"火龍的心當爐芯，龍血淬進刃口。","color":"gold","italic":true}','{"text":"日冕誓約在龍爐裡重鑄了一次，","color":"gray","italic":true}','{"text":"這一次，刃上多了一點星光。","color":"gray","italic":true}']}}
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 餘燼終誓 · 星焰 打好了。龍爐的火還沒退，劍身上那點星光是自己冒出來的，我們也不知道為什麼。","color":"gold"}
