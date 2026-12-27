// Expedition Guild: a taunted mob cannot turn to somebody else
//
// The war cry itself: server_scripts/eg_vanguard_war_cry.js, which also says why
// setting the target back once a tick is not enough. Forge posts this event from
// Mob#setTarget and from brain memories, before the new target counts.
//
// Sources: LivingChangeTargetEvent#getNewTarget / setNewTarget, LivingEvent#getEntity,
// forge 47.4.10 (javap). Changes need a game restart.

let whLogged = false

function whHold(event) {
  if (!global.EG_TAUNT_HOLD) return
  const player = global.EG_TAUNT_HOLD(event.getEntity())
  if (player) event.setNewTarget(player)
}

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingChangeTargetEvent', event => {
  try {
    whHold(event)
  } catch (e) {
    if (!whLogged) console.error(`[eg_war_cry_hold] ${e}`)
    whLogged = true
  }
})
