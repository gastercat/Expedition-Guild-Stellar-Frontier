# Ch0「死亡保險」的選擇獎勵：關掉死亡不掉落，回到墓碑。
# 死掉時背包（含 Curios 飾品欄）會收進 Gravestone 的墓碑，回去敲掉墓碑就能拿回（Gravestone 預設 break_pickup）。
gamerule keepInventory false
tellraw @a [{"text":"[公會] ","color":"gold"},{"selector":"@s"},{"text":" 退掉了全公會的死亡險：死掉時東西會收進墓碑，回原地拿。","color":"yellow"}]
