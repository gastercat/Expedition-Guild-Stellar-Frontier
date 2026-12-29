// Expedition Guild: the arms that draw 紫電神諭 · 雷弦, and 月面複合弓
//
// 雷弦 is a compound bow since 2026-12-27 (Project Maintainer): held upright, the
// body turned side on, one arm straight ahead, the other pulling the string back
// to the cheek. Before that it was held flat like Celestisynth's Rainfall
// Serenity. Two parts, both made by scripts/art/build_thunder_bow.py so that they
// fit each other tick by tick:
// - the bow: one model for nearly every tick of the draw (vanilla's `pull`
//   predicate), each with its own place in the hand. It is all there is in first
//   person.
// - the arms: while a player draws this bow, a playerAnimator layer plays
//   egsf:thunder_bow_aim (kubejs/assets/egsf/player_animation/
//   thunder_bow_aim.json, our own). The layer is cleared when they let go, and the
//   vanilla pose comes back.
// The animation only knows straight ahead, so the arms are turned on top of it to
// where the player looks (AdjustmentModifier).
//
// Every client animates every player it can see, so in multiplayer others
// see the pose too; nothing goes through the server. Third person only:
// playerAnimator leaves the first-person arms to vanilla.
// The pose is right-handed: drawn from the off hand, vanilla's own pose is kept.
//
// Sources (player-animation-lib-forge-1.0.2-rc1+1.20, javap):
// - PlayerAnimationAccess.getPlayerAnimLayer(AbstractClientPlayer) ->
//   AnimationStack#addAnimLayer(int, IAnimation).
// - ModifierLayer() / setAnimation(IAnimation); null clears it.
//   addModifierLast(AbstractModifier).
// - AdjustmentModifier(Function<String, Optional<PartModifier>>): PartModifier
//   (rotation, offset) is added to the part's own angles, in radians. First use:
//   confirm in game.
// - KeyframeAnimationPlayer(KeyframeAnimation).
// - PlayerAnimationRegistry.getAnimation(ResourceLocation): files in
//   assets/<ns>/player_animation/, id = <ns>:<"name" in the file, lower case>.
// - ClientEvents.tick (kubejs-forge-2001.6.5, bindings/event/ClientEvents).
// - LivingEntity#getMainArm, yBodyRot, getYHeadRot (Minecraft 1.20.1), as in
//   eg_broken_staff_model.js. getPitch is the KubeJS name of getXRot.

const TBA_ACCESS = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess')
const TBA_REGISTRY = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry')
const TBA_LAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.ModifierLayer')
const TBA_PLAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer')
const TBA_ADJUST = Java.loadClass('dev.kosmx.playerAnim.api.layered.modifier.AdjustmentModifier')
const TBA_PART = Java.loadClass('dev.kosmx.playerAnim.api.layered.modifier.AdjustmentModifier$PartModifier')
const TBA_VEC = Java.loadClass('dev.kosmx.playerAnim.core.util.Vec3f')
const TBA_OPTIONAL = Java.loadClass('java.util.Optional')
const TBA_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const TBA_MC = Java.loadClass('net.minecraft.client.Minecraft')
const TBA_WEAK = Java.loadClass('java.util.WeakHashMap')

const TBA_ANIMATION = 'egsf:thunder_bow_aim'
const TBA_GEAR = /EgGear:"thunder_bow"/
// Above other mods' layers (Celestisynth and Epic Fight use low numbers).
const TBA_PRIORITY = 1500
const TBA_RAD = 0.01745329
const TBA_RAISED = 5               // ticks until the arms are up: RAISE of the build script

// AnimationStack of a player -> { layer, on, look }; weak, so players that leave are
// dropped. Not by player: entities are equal when their ids are, and a respawned
// player has the old id, so the map gave back the layer on the dead body and the
// pose stayed away (client test with the same pattern, 2026-12-20).
const tbaState = new TBA_WEAK()
let tbaErrorLogged = false

function tbaIsThunderBow(stack) {
  if (!stack || stack.isEmpty()) return false
  if (String(stack.getId()) === global.EG_LUNAR_BOW) return true      // drawn the same way: scripts/art/build_lost_power.py
  const nbt = stack.nbt
  return !!nbt && TBA_GEAR.test(String(nbt))
}

function tbaClamp(value, most) { return Math.max(-most, Math.min(most, value)) }

// What is added to a part. look: up and side of this tick and the last one, in
// radians; between the two by the frame, or the arms would move in steps.
function tbaTurned(name, look) {
  const part = String(name)
  if (part !== 'rightArm' && part !== 'leftArm') return TBA_OPTIONAL.empty()
  const k = TBA_MC.getInstance().getFrameTime()
  return TBA_OPTIONAL.of(new TBA_PART(new TBA_VEC(look.upOld + (look.up - look.upOld) * k, look.sideOld + (look.side - look.sideOld) * k, 0), TBA_VEC.ZERO))
}

function tbaNewState(stack) {
  const look = { up: 0, side: 0, upOld: 0, sideOld: 0 }
  const layer = new TBA_LAYER()
  layer.addModifierLast(new TBA_ADJUST(name => tbaTurned(name, look)))
  stack.addAnimLayer(TBA_PRIORITY, layer)
  return { layer: layer, on: false, look: look, since: 0 }
}

function tbaStateOf(player) {
  const stack = TBA_ACCESS.getPlayerAnimLayer(player)
  let state = tbaState.get(stack)
  if (!state) {
    state = tbaNewState(stack)
    tbaState.put(stack, state)
  }
  return state
}

function tbaLook(player, look, share) {
  look.upOld = look.up
  look.sideOld = look.side
  look.up = tbaClamp(player.getPitch(), 75) * TBA_RAD * share
  look.side = tbaClamp(((player.getYHeadRot() - player.yBodyRot) % 360 + 540) % 360 - 180, 50) * TBA_RAD * share
}

function tbaDraws(player) {
  return player.isUsingItem() && String(player.getUsedItemHand()) === 'MAIN_HAND' && String(player.getMainArm()) === 'RIGHT' && tbaIsThunderBow(player.getUseItem())
}

function tbaUpdate(player) {
  const drawing = tbaDraws(player)
  const state = tbaState.get(TBA_ACCESS.getPlayerAnimLayer(player))
  if (!drawing) {
    if (state && state.on) {
      state.layer.setAnimation(null)
      state.on = false
    }
    return
  }
  const current = tbaStateOf(player)
  if (!current.on) {
    const animation = TBA_REGISTRY.getAnimation(new TBA_RL(TBA_ANIMATION))
    if (!animation) return
    current.layer.setAnimation(new TBA_PLAYER(animation))
    current.on = true
    current.since = 0
    current.look.up = 0
    current.look.side = 0
  }
  current.since++
  tbaLook(player, current.look, Math.min(1, current.since / TBA_RAISED))
}

// const 要放在函式最外層：放在 handler 的 try 裡，Rhino 每個 tick 都會丟
// redeclaration of var level（2026-12-10 client.log 與 Rhino 探針確認）。
function tbaTick(event) {
  const level = event.player ? event.player.level : null
  if (!level) return
  // Not level.players(): KubeJS' getPlayers() turns players into a list, so calling it throws.
  level.getPlayers().forEach(player => tbaUpdate(player))
}

ClientEvents.tick(event => {
  try {
    tbaTick(event)
  } catch (e) {
    if (!tbaErrorLogged) {
      tbaErrorLogged = true
      console.error(`[eg_thunder_bow_aim] ${e}`)
    }
  }
})
