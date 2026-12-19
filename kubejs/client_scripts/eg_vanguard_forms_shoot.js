// Expedition Guild: PROBE, the left click of the heavy crossbow
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. Tells the server to shoot (server_scripts/eg_vanguard_forms_shoot.js)
// when the weapon is ready. Holding the button keeps shooting, as Better Combat
// does with the other forms. A short click is remembered for a moment, because
// the key is only looked at once a tick.
//
// resetAttackStrengthTicker lowers the hand and brings it up again over the
// time to the next shot, which here reads as loading. Vanilla 1.20.1.

const VS_WEAPON = 'egsf:triform_crossbow'
const VS_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const VS_BUFFER = 4               // ticks a click is remembered
let vsClicked = 0
let vsErrorLogged = false

function vsHolds(player) {
  return !!player && String(player.getMainHandItem().getId()) === VS_WEAPON
}

// From startup_scripts/eg_vanguard_forms_shoot.js, for every left click. True:
// no punch, no mining, no swing.
global.EG_FORM_TRIGGER = () => {
  if (!vsHolds(VS_MINECRAFT.getInstance().player)) return false
  vsClicked = VS_BUFFER
  return true
}

function vsTick(player) {
  const mc = VS_MINECRAFT.getInstance()
  const wanted = vsClicked > 0 || mc.options.keyAttack.isDown()
  if (vsClicked > 0) vsClicked--
  if (!wanted || mc.screen || global.EG_FORM_WHEEL_OPEN || !vsHolds(player) || !player.isAlive()) return
  if (player.getAttackStrengthScale(0) < 1) return
  vsClicked = 0
  player.resetAttackStrengthTicker()
  player.sendData('egsf_triform_shoot', {})
}

ClientEvents.tick(event => {
  if (!event.player) return
  try {
    vsTick(event.player)
  } catch (e) {
    if (vsErrorLogged) return
    vsErrorLogged = true
    console.error(`[eg_vanguard_forms_shoot] ${e}`)
  }
})
