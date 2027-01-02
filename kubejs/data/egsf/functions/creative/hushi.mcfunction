# 弧矢與謐靜星落（docs/design/12 §3）。平常從星界秘儀拿，這個給試玩用。要完整威力：銃士，並完成前一章。
# 瞄具要直接裝在槍上，不然倍率切不動（tacz/egsf_armory 的 hushi_data.json）。
give @s tacz:modern_kinetic_gun{GunCurrentAmmoCount:40,GunFireMode:"AUTO",GunId:"egsf:hushi",AttachmentSCOPE:{id:"tacz:attachment",Count:1b,tag:{AttachmentId:"egsf:hushi_scope",ZoomNumber:0}}} 1
give @s tacz:ammo_box{AmmoId:"egsf:arc_round",AmmoCount:600,Level:0} 1
give @s celestisynth:rainfall_serenity{EgRite:"moon",display:{Name:'{"text":"","italic":false,"extra":[{"text":"弧","color":"#ECF0FF"},{"text":"矢","color":"#D9DEFF"},{"text":" ","color":"#C6CCFF"},{"text":"·","color":"#B2BAFF"},{"text":" ","color":"#9FA8FF"},{"text":"弓","color":"#8C96FF"},{"text":" B","color":"#FF4D6D"}]}'},Unbreakable:1b,Enchantments:[{id:"minecraft:power",lvl:4s},{id:"minecraft:infinity",lvl:1s},{id:"minecraft:unbreaking",lvl:3s}],customglint:{glowing:1b,layers:[{design:"customglint:textures/glint/tide.png",colors:[I;-10690074,-4673793],speed:0.3f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"customglint:textures/glint/sparkle.png",colors:[I;-1,-8704],speed:0.3f,interpolate:1b,scale:1.0f,simultaneous:0b}]}} 1
give @s minecraft:arrow 16
