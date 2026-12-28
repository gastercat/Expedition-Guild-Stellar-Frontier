# Runs on every datapack load (#minecraft:load). "objectives add" on an
# objective that already exists only prints an error and changes nothing.
# eg_switch: scratch score for counting the switch fee (class/switch/pay).
# eg_switch_ok: 1 when the fee was paid and the switch may go ahead.
scoreboard objectives add eg_switch dummy
scoreboard objectives add eg_switch_ok dummy
# eg_qm / eg_qm_ok: the same pair for the quartermaster fee (quartermaster/pay).
scoreboard objectives add eg_qm dummy
scoreboard objectives add eg_qm_ok dummy
# eg_qm2: a second scratch count, for a forge trade that checks two items (forge/ch5_corona_judgment).
scoreboard objectives add eg_qm2 dummy
# eg_qm3: a third, for the robe a staff of Chapter 4 asks for (forge/ch4_fire_law).
scoreboard objectives add eg_qm3 dummy
