# Ch0「公會切磋規則」的選擇獎勵：禁止玩家互打。
# PvP 是整個伺服器共用的設定（kubejs/server_scripts/eg_pvp_toggle.js），所以全伺服器公告是誰改的。
kubejs custom_command egsf_pvp_off
tellraw @a [{"text":"[公會] ","color":"gold"},{"selector":"@s"},{"text":" 關掉了切磋：從現在起，砍到、射到隊友都不會痛。","color":"green"}]
