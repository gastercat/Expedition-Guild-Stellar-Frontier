# 測試包專用：一鍵準備斷杖與墜星的效能測試（docs/design/11 §9、§13）。只在測試 branch。
gamemode creative @s
gamerule doMobSpawning false
gamerule doDaylightCycle false
time set midnight
weather clear
gamestage add @s eg.class.arcanist
gamestage add @s eg.chapter.10.endgame_calamity
function egsf:creative/broken_staff
function egsf:creative/falling_star
function egsf:creative/hardware_menu
