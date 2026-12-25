// Expedition Guild: hooks of the 斷杖 (docs/design/11 §13). PROTOTYPE, test branch only.
//
// Rules and numbers are in server_scripts/eg_broken_staff.js, so /reload is enough
// to change them. ForgeEvents exist in startup scripts only, so this file hands
// three events over, as eg_soul_lantern.js does:
// - LivingHurtEvent, before armor: the gate's beams take the caster's spell power
//   and the penalty for the wrong class.
// - LivingDamageEvent, after armor: the caster takes less while the gate is up.
//   This file loads before eg_soul_lantern.js, so a soul takes what is left.
// - LivingKnockBackEvent: the caster is not pushed. First use in this repo
//   (forge 1.20.1-47.4.10, javap: cancelable, getEntity).

let bstLogged = false

function bstPass(name, event) {
  if (!global[name]) return false
  try {
    return global[name](event) === true
  } catch (e) {
    if (!bstLogged) console.error('[eg_broken_staff] ' + name + ': ' + e)
    bstLogged = true
  }
  return false
}

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingHurtEvent', event => { bstPass('EG_BROKEN_STAFF_BEAM', event) })
ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingDamageEvent', event => { bstPass('EG_BROKEN_STAFF_GUARD', event) })
ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingKnockBackEvent', event => {
  if (bstPass('EG_BROKEN_STAFF_STAND', event)) event.setCanceled(true)
})

// Drawn by client_scripts/eg_broken_staff.js.
if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { bstPass('EG_BROKEN_STAFF_DRAW', event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Post', event => { bstPass('EG_BROKEN_STAFF_FLASH', event) })
}
