# 升級儀式台：用星律和 4 個裂隙通量，換雷律（egsf:thunder_law_staff）。
# 由儀式台的窗口呼叫（eg_forge_orders.js 的 foRun）。材料也寫在那裡的 ways，改了兩邊要一起改。
# 「clear ... 0」只數不扣，數夠了才扣（寫法同 ch5_corona_decree）。寶石退回背包：同 ch5_corona_ice。
scoreboard players set @s eg_qm_ok 0
execute store result score @s eg_qm run clear @s invmod:rift_flux 0
execute store result score @s eg_qm2 run clear @s egsf:star_law_staff 0
# 法袍的胸甲只看不收，穿著也算（clear 會數到裝備欄）。
execute store result score @s eg_qm3 run clear @s irons_spellbooks:electromancer_chestplate 0
execute if score @s eg_qm matches 4.. if score @s eg_qm2 matches 1.. if score @s eg_qm3 matches 1.. run scoreboard players set @s eg_qm_ok 1
execute if score @s eg_qm_ok matches 0 run tellraw @s {"text":"[鍛造部] 要星律 D、4 個裂隙通量，還要帶著雷系法袍的胸甲。東西不齊，什麼都沒收。","color":"red"}
execute if score @s eg_qm_ok matches 1 run egsf_refund_gems egsf:star_law_staff
execute if score @s eg_qm_ok matches 1 run clear @s egsf:star_law_staff 1
execute if score @s eg_qm_ok matches 1 run clear @s invmod:rift_flux 4
execute if score @s eg_qm_ok matches 1 run give @s egsf:thunder_law_staff
execute if score @s eg_qm_ok matches 1 run tellraw @s {"text":"[鍛造部] 星律 · 雷 D★ 升級好了。打龍之前先練準頭。","color":"aqua"}
