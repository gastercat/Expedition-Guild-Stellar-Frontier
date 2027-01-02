# 第 2 章「公會配給」：免費、依目前的職業發一份 Ch2 職業裝備。
# 由 config/ftbquests/quests/chapters/2.snbt 的配給任務呼叫（command reward，elevate_perms）。
# 任務不能重複，所以每人只領一次；轉職以後要再拿，走軍需處的付費補發（quartermaster/ch2/<class>）。
# 職業看 eg.class.<name> 實體標籤，由 kubejs/server_scripts/eg_classes.js 跟 GameStage 同步。
execute if entity @s[tag=eg.class.vanguard] run function egsf:quartermaster/kit/ch2/vanguard
# 變形神兵多學「裂空」；沒帶在身上就補一把（eg_vanguard_forms_quests.js）
execute if entity @s[tag=eg.class.vanguard] run egsf_form ch2
execute if entity @s[tag=eg.class.gunner] run function egsf:quartermaster/kit/ch2/gunner
execute if entity @s[tag=eg.class.gunner] run give @s tacz:ammo{AmmoId:"tacz:9mm"} 60
execute if entity @s[tag=eg.class.arcanist] run function egsf:quartermaster/kit/ch2/arcanist
execute if entity @s[tag=eg.class.vanguard] run tellraw @s {"text":"[軍需處] 配給到手：前鋒的戰士甲，變形神兵也多了一種變法。站前面挨打的人，盔甲要先穿好。","color":"gold"}
execute if entity @s[tag=eg.class.gunner] run tellraw @s {"text":"[軍需處] 配給到手：公會制式衝鋒槍「疾風」、60 發 9mm 和偵察服。子彈打得很快，記得多做。","color":"gold"}
execute if entity @s[tag=eg.class.arcanist] run tellraw @s {"text":"[軍需處] 配給到手：流浪法師袍和長者手杖。手杖要拿在主手才有效。","color":"gold"}
# 2026-12-18（Project Maintainer 定，`11` §10）：修補包要工坊的機械手才做得出來，
# 所以配給先附兩個鐵製修補包，維修間一蓋好就能修。三個職業都發：Ch2 的職業裝是公會裝備。
execute if entity @s[tag=eg.class.registered] run give @s egsf:repair_kit_iron 2
execute if entity @s[tag=eg.class.registered] run tellraw @s {"text":"[軍需處] 另附兩個鐵製修補包。公會裝備壞了，等工程部的維修間開張，拿著裝備點公會維修台就能修。","color":"gold"}
# 還沒登記職業的隊友（任務進度整隊共用，所以也點得到領取）：只提示，不補償。
execute unless entity @s[tag=eg.class.registered] run tellraw @s {"text":"[軍需處] 你還沒登記職業，這份配給沒辦法發。先到第 1 章登記，再到軍需處的「補發配給」領這一章的裝備（要 5 枚星輝幣）。","color":"red"}
