# hardware_test 的選單：點一下就執行，不用打指令。
tellraw @s [{"text":"\n==== 效能測試 ====","color":"gold","bold":true}]
tellraw @s [{"text":"按 F3 看左上角的 fps。點下面的字就會執行：","color":"gray"}]
tellraw @s [{"text":"[1 生靶子] ","color":"aqua","clickEvent":{"action":"run_command","value":"/function egsf:creative/hardware_target"},"hoverEvent":{"action":"show_text","contents":"前方 14 格出現兩隻不會動的殭屍"}},{"text":"[2 長詠唱] ","color":"aqua","clickEvent":{"action":"run_command","value":"/cast @s irons_spellbooks:lightning_lance 5"},"hoverEvent":{"action":"show_text","contents":"先把斷杖拿在手上"}},{"text":"[3 瞬發法術] ","color":"aqua","clickEvent":{"action":"run_command","value":"/cast @s irons_spellbooks:magic_missile 5"},"hoverEvent":{"action":"show_text","contents":"先把斷杖拿在手上"}}]
tellraw @s [{"text":"[白天] ","color":"yellow","clickEvent":{"action":"run_command","value":"/time set noon"},"hoverEvent":{"action":"show_text","contents":"白天"}},{"text":"[半夜] ","color":"blue","clickEvent":{"action":"run_command","value":"/time set midnight"},"hoverEvent":{"action":"show_text","contents":"半夜"}},{"text":"[再顯示一次] ","color":"gray","clickEvent":{"action":"run_command","value":"/function egsf:creative/hardware_menu"},"hoverEvent":{"action":"show_text","contents":"重新顯示這個選單"}}]
tellraw @s [{"text":"大招：拿著斷杖對準殭屍，蹲下＋右鍵，全程約 33 秒。","color":"white"}]
tellraw @s [{"text":"墜星：拿在手上等它展開（約 7 秒），再按住左鍵。","color":"white"}]
