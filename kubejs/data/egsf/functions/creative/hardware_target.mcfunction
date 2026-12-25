# 兩隻打不死的靶子，在看的方向前面
kill @e[tag=egsf_target]
execute rotated ~ 0 positioned ^ ^ ^14 run summon minecraft:husk ~ ~ ~ {Tags:["egsf_target"],NoAI:1b,PersistenceRequired:1b,Attributes:[{Name:"generic.max_health",Base:100000}],Health:100000f}
execute rotated ~ 0 positioned ^4 ^ ^16 run summon minecraft:husk ~ ~ ~ {Tags:["egsf_target"],NoAI:1b,PersistenceRequired:1b,Attributes:[{Name:"generic.max_health",Base:100000}],Health:100000f}
