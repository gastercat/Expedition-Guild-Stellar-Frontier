// Expedition Guild: PROBE, the arms that put the transforming weapon together
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. When a player in view switches forms, play one of three short
// playerAnimator poses (kubejs/assets/egsf/player_animation/triform_*.json, our
// own): the left hand brings the shield to the sword, the claws open, or the
// left hand pulls the shield off again. They run 15 ticks, the same as the
// model steps, and the hands meet when the parts do (Project Maintainer,
// 2026-12-19: the shield must not fly there by itself).
//
// In the sword and shield form the left arm also holds still (triform_guard):
// Better Combat's one-handed swings throw the left arm about, and a shield this
// size went through the head and chest each time (Project Maintainer,
// 2026-12-19). That layer sits above its attacks and only sets the left arm.
//
// Third person only, like eg_thunder_bow_aim.js, which has the sources for
// playerAnimator. The switch time is on the weapon (EgMorph).

const VP_ACCESS = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess')
const VP_REGISTRY = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry')
const VP_LAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.ModifierLayer')
const VP_PLAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer')
const VP_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const VP_WEAK = Java.loadClass('java.util.WeakHashMap')

// Above Better Combat's idle poses.
const VP_PRIORITY = 1500
const VP_FRESH_TICKS = 10
// Better Combat adds its attacks at 2000 (AbstractClientPlayerEntityMixin, javap).
const VP_GUARD_PRIORITY = 2100
const VP_GUARD = 'egsf:triform_guard'
const VP_GUARD_WEAPON = 'simplyswords:sunfire'
const VP_SHIELD = 'egsf:triform_shield_probe'
const VP_CHANGE_TICKS = 16      // the shield is on its way back until then
// form switched to -> pose
const VP_POSES = {
  'simplyswords:hiveheart': 'egsf:triform_dock',
  'simplyswords:icewhisper': 'egsf:triform_spread',
  'simplyswords:sunfire': 'egsf:triform_undock'
}

const vpState = new VP_WEAK()
let vpErrorLogged = false

function vpStateOf(player) {
  let state = vpState.get(player)
  if (!state) {
    const layer = new VP_LAYER()
    VP_ACCESS.getPlayerAnimLayer(player).addAnimLayer(VP_PRIORITY, layer)
    const guard = new VP_LAYER()
    VP_ACCESS.getPlayerAnimLayer(player).addAnimLayer(VP_GUARD_PRIORITY, guard)
    state = { layer: layer, at: -1, guard: guard, guarding: false }
    vpState.put(player, state)
  }
  return state
}

function vpGuard(player, time) {
  const weapon = player.getMainHandItem()
  let hold = !weapon.isEmpty() && String(weapon.getId()) === VP_GUARD_WEAPON && String(player.getOffhandItem().getId()) === VP_SHIELD
  if (hold && weapon.nbt && weapon.nbt.contains('EgMorph')) {
    const age = time - Number(weapon.nbt.getLong('EgMorph'))
    if (age >= 0 && age < VP_CHANGE_TICKS) hold = false
  }
  if (!hold && !vpState.get(player)) return
  const state = vpStateOf(player)
  if (hold === state.guarding) return
  const animation = hold ? VP_REGISTRY.getAnimation(new VP_RL(VP_GUARD)) : null
  if (hold && !animation) return
  state.guard.setAnimation(hold ? new VP_PLAYER(animation) : null)
  state.guarding = hold
}

function vpUpdate(player, time) {
  const stack = player.getMainHandItem()
  const pose = stack.isEmpty() ? undefined : VP_POSES[String(stack.getId())]
  const nbt = pose ? stack.nbt : null
  if (!nbt || !nbt.contains('EgMorph')) return
  const at = Number(nbt.getLong('EgMorph'))
  if (Math.abs(time - at) > VP_FRESH_TICKS) return
  const state = vpStateOf(player)
  if (state.at === at) return
  state.at = at
  const animation = VP_REGISTRY.getAnimation(new VP_RL(pose))
  if (animation) state.layer.setAnimation(new VP_PLAYER(animation))
}

function vpTick(event) {
  const level = event.player ? event.player.level : null
  if (!level) return
  const time = Number(level.getTime())
  level.players().forEach(player => {
    vpUpdate(player, time)
    vpGuard(player, time)
  })
}

ClientEvents.tick(event => {
  try {
    vpTick(event)
  } catch (e) {
    if (!vpErrorLogged) {
      vpErrorLogged = true
      console.error(`[eg_vanguard_forms_pose] ${e}`)
    }
  }
})
