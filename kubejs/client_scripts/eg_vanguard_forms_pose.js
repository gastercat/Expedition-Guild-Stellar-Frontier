// Expedition Guild: the arms that put the transforming weapon together
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// When a player in view switches forms, play one of three short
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
// 永晝's tower shield (2026-12-21): both arms hold it in front, under Better
// Combat's swings so the bash shows; raised while guarding, over everything.
const VP_TOWER = 'egsf:triform_tower'
const VP_TOWER_BLOCK = 'egsf:triform_tower_block'
// 碎星 guarding: hilt up to the right, left hand on the blade (2026-12-21)
const VP_GREAT = 'egsf:triform_greatsword'
const VP_GREAT_GUARD = 'egsf:triform_great_guard'
const VP_HOLD_PRIORITY = 1990
const VP_CHANGE_TICKS = 16      // the shield is on its way back until then
// Numbers as in EG_FORM_SETS: 0 永晝, 1 碎星, 2 裂空, then the extra forms, which
// close into the greatsword first and so share its moves. 7 晨昏 parts like the
// shield from the greatsword: the left hand pulls the second sword off. Between
// 永晝 and 晨昏 both hands keep what they have while it changes.
const VP_TWIN = 7
function vpPoseOf(from, to) {
  // 永晝 is a two-handed tower since 2026-12-21: nothing to bring over from the
  // left arm, the arms only spread as the tower draws in or grows
  if (from === 0) return 'spread'
  if (to === 0) return 'spread_back'
  if (to === VP_TWIN) return 'dock_back'
  if (from === VP_TWIN) return 'dock'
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
  dash: 'egsf:triform_dash',
  counter: 'egsf:triform_counter',
  starburst: 'egsf:triform_starburst',
  bash: 'egsf:triform_tower_bash'
}
const VP_STEPS = {
  sweep: [[8, 0.42]],
  spin: [[8, 0.25]],
  thrust: [[8, 0.5], [14, -0.35]],
  whirl: [],
  plant: [],
  reap: [[8, 0.4]],
  dash: [],
  counter: [[2, 0.3]],
  starburst: [],                      // on the spot (Project Maintainer, 2026-12-23)
  bash: [[3, 0.25]]
}
// The dash, in ticks after the click: straight ahead at this speed, also in the
// air, about 7 blocks. Sneaking still keeps the player from falling off an edge.
// setMotion(x, y, z) is KubeJS' name for setDeltaMovement
// (EntityMixin, javap), like addMotion. Seen in game, 2026-12-20.
const VP_DASH = { from: 3, ticks: 5, speed: 1.4, after: 0.3 }
let vpDash = 0
const vpSteps = []

// By the player's animation stack, not by the player: entities are equal when
// their ids are, and after a death the new player has the old one's id. The map
// then gave back layers that sat on the dead player, and no move showed until
// Java had cleared it away (client test, 2026-12-20).
const vpState = new VP_WEAK()
let vpErrorLogged = false

function vpStateOf(player) {
  const stack = VP_ACCESS.getPlayerAnimLayer(player)
  let state = vpState.get(stack)
  if (!state) {
    const layer = new VP_LAYER()
    stack.addAnimLayer(VP_PRIORITY, layer)
    const guard = new VP_LAYER()
    stack.addAnimLayer(VP_GUARD_PRIORITY, guard)
    const hold = new VP_LAYER()
    stack.addAnimLayer(VP_HOLD_PRIORITY, hold)
    const skill = new VP_LAYER()
    stack.addAnimLayer(VP_SKILL_PRIORITY, skill)
    state = { layer: layer, at: -1, guard: guard, guarding: '', hold: hold, holding: '', skill: skill }
    vpState.put(stack, state)
  }
  return state
}

function vpGuard(player, time) {
  const weapon = player.getMainHandItem()
  const tower = !weapon.isEmpty() && String(weapon.getId()) === VP_GUARD_WEAPON
  let hold = tower && String(player.getOffhandItem().getId()) === VP_SHIELD
  let carry = tower
  if (tower && weapon.nbt && weapon.nbt.contains('EgMorph')) {
    const age = time - Number(weapon.nbt.getLong('EgMorph'))
    if (age >= 0 && age < VP_CHANGE_TICKS) hold = carry = false
  }
  const raised = global.EG_FORM_BLOCK(player) === 1
  const great = !weapon.isEmpty() && String(weapon.getId()) === VP_GREAT
  const pose = raised ? (tower ? VP_TOWER_BLOCK : great ? VP_GREAT_GUARD : VP_BLOCK) : hold ? VP_GUARD : ''
  vpSetLayer(player, 'guard', 'guarding', pose)
  vpSetLayer(player, 'hold', 'holding', carry && !raised ? VP_TOWER : '')
}

function vpSetLayer(player, layer, key, pose) {
  if (!pose && !vpState.get(VP_ACCESS.getPlayerAnimLayer(player))) return
  const state = vpStateOf(player)
  if (pose === state[key]) return
  const animation = pose ? VP_REGISTRY.getAnimation(new VP_RL(pose)) : null
  if (pose && !animation) return
  state[layer].setAnimation(pose ? new VP_PLAYER(animation) : null)
  state[key] = pose
}

function vpSkill(event) {
  const level = event.player ? event.player.level : null
  const caster = level ? level.getEntity(event.data.getInt('id')) : null
  const skill = String(event.data.getString('skill'))
  const animation = VP_REGISTRY.getAnimation(new VP_RL(VP_SKILLS[skill]))
  if (!caster || !caster.isPlayer() || !animation) return
  const play = new VP_PLAYER(animation)
  play.setFirstPersonMode(VP_FP_MODE.THIRD_PERSON_MODEL)
  play.setFirstPersonConfiguration(new VP_FP_CONFIG(true, true, true, false))
  vpStateOf(caster).skill.setAnimation(play)
  if (skill === 'whirl') global.EG_FORM_WHIP_SET(caster.getId(), 350, 1120)
  if (caster.getId() !== event.player.getId()) return
  if (skill === 'dash') vpDash = VP_DASH.from + VP_DASH.ticks
  VP_STEPS[skill].forEach(step => vpSteps.push({ left: step[0], speed: step[1] }))
}

function vpDashOn(player) {
  if (vpDash === 0) return
  vpDash--
  if (vpDash > VP_DASH.ticks || player.isPassenger()) return
  const yaw = player.getYaw() * 0.017453292
  const speed = vpDash === 0 ? VP_DASH.after : VP_DASH.speed
  player.setMotion(-Math.sin(yaw) * speed, 0, Math.cos(yaw) * speed)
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
  vpDashOn(event.player)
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
  // 永晝's bash is a move of our own, over Better Combat's: its two-handed
  // stabs drew the tower back through the body (Project Maintainer, 2026-12-21)
  if (started && String(player.getMainHandItem().getId()) === VP_GUARD_WEAPON) player.sendData('egsf_triform_bash', {})
}

function vpWhip(player, blow) {
  global.EG_FORM_WHIP_SET(player.getId(), blow - 170, blow + 130)
  player.sendData('egsf_triform_whip', { blow: blow })
}

NetworkEvents.dataReceived('egsf_triform_whip', event => {
  const blow = event.data.getInt('blow')
  global.EG_FORM_WHIP_SET(event.data.getInt('id'), blow - 170, blow + 130)
})
