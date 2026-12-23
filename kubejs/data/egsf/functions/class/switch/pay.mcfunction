# 轉職費：由 class/switch/<class>.mcfunction 呼叫。
# 執行前 eg_switch_ok 已經是 0；可以轉就把它設成 1。
#
# 1. 新人試用期：討伐 Naga 之前，每人可以免費轉一次。
#    eg.class.trial_used：已經用掉免費的那一次。
#    eg.class.trial_over：完成 Ch3「討伐：Naga」（command reward 自動加上，不用領）。
# 2. 過了試用期：每次收 8 個裂隙通量（invmod:rift_flux）。付不起就什麼都不扣。

execute unless entity @s[tag=eg.class.trial_used] unless entity @s[tag=eg.class.trial_over] run tellraw @s {"text":"[公會] 新人試用期，這次轉職免費。下一次就要收手續費了。","color":"green"}
execute unless entity @s[tag=eg.class.trial_used] unless entity @s[tag=eg.class.trial_over] run scoreboard players set @s eg_switch_ok 1
execute if score @s eg_switch_ok matches 1 run tag @s add eg.class.trial_used

# 收費：「clear ... 0」只數不扣，把背包裡的數量存進 eg_switch。
# 扣款和設成功都要同時確認「試用期沒放行（eg_switch_ok 0）」和「至少 8 個」。
# 提示放在最後：這時 eg_switch_ok 還是 0，就代表沒付成。
execute if score @s eg_switch_ok matches 0 store result score @s eg_switch run clear @s invmod:rift_flux 0
execute if score @s eg_switch_ok matches 0 if score @s eg_switch matches 8.. run clear @s invmod:rift_flux 8
execute if score @s eg_switch_ok matches 0 if score @s eg_switch matches 8.. run scoreboard players set @s eg_switch_ok 1
execute if score @s eg_switch_ok matches 0 run tellraw @s {"text":"[公會] 轉職手續費是 8 個裂隙通量，你身上不夠。第 4 章守 Nexus 時會掉。","color":"red"}
