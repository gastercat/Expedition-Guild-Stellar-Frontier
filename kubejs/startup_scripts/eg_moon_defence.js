// Expedition Guild: the hooks for the fight at the outpost and for 星音 on the radio
//
// Client only. What is drawn: client_scripts/eg_moon_defence.js, eg_moon_alarm.js and eg_astral_comms.js,
// called
// through global, as in eg_vanguard_forms_wheel.js.

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { 
    if (global.EG_DEFENCE_DRAW) global.EG_DEFENCE_DRAW(event)
    if (global.EG_ALARM_DRAW) global.EG_ALARM_DRAW(event)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Post', event => { if (global.EG_COMMS_DRAW) global.EG_COMMS_DRAW(event.getGuiGraphics()) })
}
