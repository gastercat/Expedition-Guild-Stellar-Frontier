# 升級儀式台：用啟明和 2 個金錠，換星律（egsf:star_law_staff）。
# 由儀式台的窗口呼叫（eg_forge_orders.js 的 foRun）。材料也寫在那裡的 ways，改了兩邊要一起改。
# 「clear ... 0」只數不扣，數夠了才扣（寫法同 ch5_corona_decree）。寶石退回背包：同 ch5_corona_ice。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s minecraft:gold_ingot 0
execute store result score @s eg_qm2 run clear @s egsf:daystar_staff 0
execute if score @s eg_qm matches 2.. if score @s eg_qm2 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 要星律 E★、2 個金錠。東西不齊，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems egsf:daystar_staff
execute if score @s eg_qm_ok matches 1 run clear @s egsf:daystar_staff 1
execute if score @s eg_qm_ok matches 1 run clear @s minecraft:gold_ingot 2
execute if score @s eg_qm_ok matches 1 run give @s egsf:star_law_staff
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 星律 D 升級好了。杖頭那兩圈金環不是免費的，剛剛付過了。","color":"aqua"}
