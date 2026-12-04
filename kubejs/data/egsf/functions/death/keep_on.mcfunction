# Ch0「死亡保險」的選擇獎勵：開啟死亡不掉落。
# keepInventory 是整個世界共用的 gamerule，所以全伺服器公告是誰改的。
# 開啟時 Gravestone 不會放墓碑（DeathEvents 先檢查 keepInventory）。
gamerule keepInventory true
tellraw @a [{"text":"[公會] ","color":"gold"},{"selector":"@s"},{"text":" 替全公會保了死亡險：從現在起，死掉不會掉東西。","color":"green"}]
