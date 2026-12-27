// Expedition Guild: hooks for the arrows of 雷弦; what they do is in
// kubejs/client_scripts/eg_thunder_arrow.js. RenderLevelStageEvent as in
// eg_prowler_turret_item.js. PlaySoundEvent (forge 47.4.10, javap) is only on the client.

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_THUNDER_LIGHT) global.EG_THUNDER_LIGHT(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.sound.PlaySoundEvent', event => { if (global.EG_THUNDER_SOUND) global.EG_THUNDER_SOUND(event) })
}
