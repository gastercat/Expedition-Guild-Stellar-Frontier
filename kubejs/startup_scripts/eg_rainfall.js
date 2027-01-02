// Expedition Guild: what 謐靜星落 deals is judged by server_scripts/eg_rainfall.js
// LivingHurtEvent as in eg_astral_tachi.js.
ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingHurtEvent', event => {
  try {
    if (global.EG_RAINFALL_HURT) global.EG_RAINFALL_HURT(event)
  } catch (e) {
    console.error('[eg_rainfall] hurt: ' + e)
  }
})
