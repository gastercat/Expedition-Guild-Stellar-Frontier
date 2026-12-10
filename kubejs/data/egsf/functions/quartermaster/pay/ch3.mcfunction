# 軍需處第 3 章補發的費用：6 枚星輝幣，從執行的玩家自己的背包扣。
# 由 quartermaster/ch3/<kit>.mcfunction 呼叫；執行前 eg_qm_ok 是 0，付成功就設成 1。
# 寫法跟 class/switch/pay.mcfunction 一樣：「clear ... 0」只數不扣。
execute store result score @s eg_qm run clear @s egsf:star_coin 0
execute if score @s eg_qm matches 6.. run clear @s egsf:star_coin 6
execute if score @s eg_qm matches 6.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[軍需處] 這次補發要 6 枚星輝幣，你身上不夠，什麼都沒扣。","color":"red"}
