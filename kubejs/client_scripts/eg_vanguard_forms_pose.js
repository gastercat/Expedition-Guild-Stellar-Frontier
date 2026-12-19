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
// While the shield is up the arm raises it (triform_block) instead.
//
// Skills (server_scripts/eg_vanguard_forms_skills.js) tell every client near
// which player casts what, and it plays our own animation (scripts/art/
// build_triform_poses.py), in first person too, as Better Combat does. The
// borrowed attack animations of the first version felt empty (Project
// Maintainer, 2026-12-19). The caster also steps into the blow: that is done
// here because a player's own client decides where they move. Sources:
// NetworkEvents.dataReceived and DataSenderKJS#sendData
// (kubejs-forge-2001.6.5-build.26, javap), KeyframeAnimationPlayer
// #setFirstPersonMode (player-animation-lib 1.0.2, javap). First use: confirm
// in game.
//
// The poses are third person only, like eg_thunder_bow_aim.js, which has the sources for
// playerAnimator. The switch time is on the weapon (EgMorph).

const VP_ACCESS = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess')
const VP_REGISTRY = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry')
const VP_LAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.ModifierLayer')
const VP_PLAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer')
const VP_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const VP_FP_MODE = Java.loadClass('dev.kosmx.playerAnim.api.firstPerson.FirstPersonMode')
const VP_FP_CONFIG = Java.loadClass('dev.kosmx.playerAnim.api.firstPerson.FirstPersonConfiguration')
const VP_WEAK = Java.loadClass('java.util.WeakHashMap')

// Above Better Combat's idle poses.
const VP_PRIORITY = 1500
const VP_FRESH_TICKS = 10
// Better Combat adds its attacks at 2000 (AbstractClientPlayerEntityMixin, javap).
const VP_GUARD_PRIORITY = 2100
const VP_GUARD = 'egsf:triform_guard'
const VP_BLOCK = 'egsf:triform_block'
const VP_GUARD_WEAPON = 'egsf:triform_sword'
const VP_SHIELD = 'egsf:triform_shield'
const VP_CHANGE_TICKS = 16      // the shield is on its way back until then
// Numbers as in EG_FORM_SETS: 0 永晝, 1 碎星, 2 裂空, then the extra forms, which
// close into the greatsword first and so share its moves.
function vpPoseOf(from, to) {
  if (from === 0) return to === 2 ? 'undock_back' : 'dock'
  if (to === 0) return from === 1 ? 'dock_back' : 'undock'
  if (to === 1) return 'spread_back'
  return from === 1 || to === 2 ? 'spread' : 'spread_back'
}

// skill -> animation, and the caster's steps: ticks after the click, speed
// along the look (blocks a tick). The blow lands at SK_WINDUP, 10.
const VP_SKILL_PRIORITY = 2050
const VP_SKILLS = {
  sweep: 'egsf:triform_sweep',
  spin: 'egsf:triform_spin',
  thrust: 'egsf:triform_haul',
  whirl: 'egsf:triform_whirl',
  plant: 'egsf:triform_plant',
  reap: 'egsf:triform_reap',
  shot: 'egsf:triform_shot',
  pin: 'egsf:triform_pin'
}
// Third person only: in first person the hand itself goes down and up again.
const VP_OUTSIDE = ['shot', 'pin']
const VP_STEPS = {
  sweep: [[8, 0.42]],
  spin: [[8, 0.25]],
  thrust: [[8, 0.5], [14, -0.35]],
  whirl: [],
  plant: [],
  reap: [[8, 0.4]],
  shot: [],
  pin: [[10, -0.3]]
}
const vpSteps = []

const vpState = new VP_WEAK()
let vpErrorLogged = false

function vpStateOf(player) {
  let state = vpState.get(player)
  if (!state) {
    const layer = new VP_LAYER()
    VP_ACCESS.getPlayerAnimLayer(player).addAnimLayer(VP_PRIORITY, layer)
    const guard = new VP_LAYER()
    VP_ACCESS.getPlayerAnimLayer(player).addAnimLayer(VP_GUARD_PRIORITY, guard)
    const skill = new VP_LAYER()
    VP_ACCESS.getPlayerAnimLayer(player).addAnimLayer(VP_SKILL_PRIORITY, skill)
    state = { layer: layer, at: -1, guard: guard, guarding: '', skill: skill }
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
  const raised = global.EG_FORM_BLOCK(player) === 1
  const pose = raised ? VP_BLOCK : hold ? VP_GUARD : ''
  if (!pose && !vpState.get(player)) return
  const state = vpStateOf(player)
  if (pose === state.guarding) return
  const animation = pose ? VP_REGISTRY.getAnimation(new VP_RL(pose)) : null
  if (pose && !animation) return
  state.guard.setAnimation(pose ? new VP_PLAYER(animation) : null)
  state.guarding = pose
}

function vpSkill(event) {
  const level = event.player ? event.player.level : null
  const caster = level ? level.getEntity(event.data.getInt('id')) : null
  const skill = String(event.data.getString('skill'))
  const animation = VP_REGISTRY.getAnimation(new VP_RL(VP_SKILLS[skill]))
  if (!caster || !caster.isPlayer() || !animation) return
  const play = new VP_PLAYER(animation)
  if (VP_OUTSIDE.indexOf(skill) < 0) {
    play.setFirstPersonMode(VP_FP_MODE.THIRD_PERSON_MODEL)
    play.setFirstPersonConfiguration(new VP_FP_CONFIG(true, true, true, false))
  }
  vpStateOf(caster).skill.setAnimation(play)
  if (skill === 'shot') global.EG_FORM_SHOT_SET(caster.getId(), caster.getCurrentItemAttackStrengthDelay() * 40)
  if (skill === 'pin') global.EG_FORM_SHOT_SET_LATER(caster.getId(), 500, 1200)
  if (skill === 'whirl') global.EG_FORM_WHIP_SET(caster.getId(), 350, 1120)
  if (caster.getId() === event.player.getId()) VP_STEPS[skill].forEach(step => vpSteps.push({ left: step[0], speed: step[1] }))
}

// Not while sneaking (to stay on an edge) or in the air.
function vpStep(player) {
  for (let i = vpSteps.length - 1; i >= 0; i--) {
    vpSteps[i].left--
    if (vpSteps[i].left > 0) continue
    let speed = vpSteps[i].speed
    vpSteps.splice(i, 1)
    if (player.isShiftKeyDown() || !player.onGround()) continue
    let yaw = player.getYaw() * 0.017453292
    player.addMotion(-Math.sin(yaw) * speed, 0, Math.cos(yaw) * speed)
  }
}

function vpNumber(stack) {
  const id = String(stack.getId())
  let number = -1
  global.EG_FORM_SETS.forEach(set => set.forEach((form, index) => {
    if (form.id === id) number = index
  }))
  return number
}

function vpUpdate(player, time) {
  const stack = player.getMainHandItem()
  const number = stack.isEmpty() ? -1 : vpNumber(stack)
  const nbt = number >= 0 ? stack.nbt : null
  if (!nbt || !nbt.contains('EgMorph')) return
  const at = Number(nbt.getLong('EgMorph'))
  if (Math.abs(time - at) > VP_FRESH_TICKS) return
  const state = vpStateOf(player)
  if (state.at === at) return
  state.at = at
  const animation = VP_REGISTRY.getAnimation(new VP_RL('egsf:triform_' + vpPoseOf(global.EG_FORM_FROM(stack), number)))
  if (animation) state.layer.setAnimation(new VP_PLAYER(animation))
}

function vpTick(event) {
  const level = event.player ? event.player.level : null
  if (!level) return
  const time = Number(level.getTime())
  vpStep(event.player)
  vpWatchSwing(event.player)
  // not level.players(): KubeJS' getPlayers() makes players a list, and the call
  // failed every tick in game (client log, 2026-12-19)
  level.getPlayers().forEach(player => {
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

NetworkEvents.dataReceived('egsf_triform_skill', event => {
  try {
    vpSkill(event)
  } catch (e) {
    console.error(`[eg_vanguard_forms_pose] ${e}`)
  }
})

// The chain blade's own swings. Better Combat counts down the ticks to the blow
// (MinecraftClient_BetterCombat#getUpswingTicks, 1.9.0, javap); when that number
// goes up, a swing has started. The server passes it on to the others.
//
// Do not use its ATTACK_START.register(...): the parameter has no type, so
// KubeJS hands over the bare script function, and the game crashed on the next
// swing of any weapon (crash report, 2026-12-19). A try/catch inside the
// function does not help.
const VP_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const VP_WHIP = 'egsf:triform_chain'
let vpUpswing = 0

function vpWatchSwing(player) {
  const left = VP_MINECRAFT.getInstance().getUpswingTicks()
  const started = left > vpUpswing
  vpUpswing = left
  if (started && String(player.getMainHandItem().getId()) === VP_WHIP) vpWhip(player, left * 50)
}

function vpWhip(player, blow) {
  global.EG_FORM_WHIP_SET(player.getId(), blow - 170, blow + 130)
  player.sendData('egsf_triform_whip', { blow: blow })
}

NetworkEvents.dataReceived('egsf_triform_whip', event => {
  const blow = event.data.getInt('blow')
  global.EG_FORM_WHIP_SET(event.data.getInt('id'), blow - 170, blow + 130)
})
