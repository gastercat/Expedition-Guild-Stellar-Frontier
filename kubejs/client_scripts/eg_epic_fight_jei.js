// Expedition Guild: hide the gear of Epic Fight and Nightfall, which nobody can get (server_scripts/eg_epic_fight_gates.js),
// and the sheaths, which are only drawn at the hip. Same event as eg_vanguard_forms_jei.js.
JEIEvents.hideItems(event => {
  event.hide(/^(epicfight|invincible|efn):/)
  event.hide(/^egsf:(wangshu|wangshu_forerunner|yinghuo|xinghan)_sheath$/)
})
