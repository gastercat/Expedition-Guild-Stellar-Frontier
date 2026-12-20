// Expedition Guild: drawing 蒼雷天威 · 雷弦 with the bow held flat
//
// The Project Maintainer (2026-12-10) wanted the draw to look like
// Celestisynth's Rainfall Serenity, held flat across the body. Two parts:
// - The bow itself lies flat while drawing: the three pulling models roll it
//   90 degrees about the arrow (scripts/art/build_thunder_bow.py). That part
//   shows in first person too.
// - The arms: while a player draws this bow, a playerAnimator layer plays
//   egsf:thunder_bow_aim (kubejs/assets/egsf/player_animation/
//   thunder_bow_aim.json, our own pose; Rainfall's animation is the author's,
//   All Rights Reserved, so it is not copied). The layer is cleared when they
//   let go, and the vanilla pose comes back.
//
// Every client animates every player it can see, so in multiplayer others
// see the pose too; nothing goes through the server. Third person only:
// playerAnimator leaves the first-person arms to vanilla.
// The pose is right-handed: drawn from the off hand, it plays the same.
// The arms do not follow looking up or down while the pose plays.
//
// Sources (player-animation-lib-forge-1.0.2-rc1+1.20, javap):
// - PlayerAnimationAccess.getPlayerAnimLayer(AbstractClientPlayer) ->
//   AnimationStack#addAnimLayer(int, IAnimation).
// - ModifierLayer() / setAnimation(IAnimation); null clears it.
// - KeyframeAnimationPlayer(KeyframeAnimation).
// - PlayerAnimationRegistry.getAnimation(ResourceLocation): files in
//   assets/<ns>/player_animation/, id = <ns>:<"name" in the file, lower case>.
// - ClientEvents.tick (kubejs-forge-2001.6.5, bindings/event/ClientEvents).
// First use of playerAnimator from KubeJS: confirm in game.

const TBA_ACCESS = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess')
const TBA_REGISTRY = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry')
const TBA_LAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.ModifierLayer')
const TBA_PLAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer')
const TBA_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const TBA_WEAK = Java.loadClass('java.util.WeakHashMap')

const TBA_ANIMATION = 'egsf:thunder_bow_aim'
const TBA_GEAR = /EgGear:"thunder_bow"/
// Above other mods' layers (Celestisynth and Epic Fight use low numbers).
const TBA_PRIORITY = 1500

// AnimationStack of a player -> { layer, on }; weak, so players that leave are
// dropped. Not by player: entities are equal when their ids are, and a respawned
// player has the old id, so the map gave back the layer on the dead body and the
// pose stayed away (client test with the same pattern, 2026-12-20).
const tbaState = new TBA_WEAK()
let tbaErrorLogged = false

function tbaIsThunderBow(stack) {
  if (!stack || stack.isEmpty()) return false
  const nbt = stack.nbt
  return !!nbt && TBA_GEAR.test(String(nbt))
}

function tbaStateOf(player) {
  const stack = TBA_ACCESS.getPlayerAnimLayer(player)
  let state = tbaState.get(stack)
  if (!state) {
    const layer = new TBA_LAYER()
    stack.addAnimLayer(TBA_PRIORITY, layer)
    state = { layer: layer, on: false }
    tbaState.put(stack, state)
  }
  return state
}

function tbaUpdate(player) {
  const drawing = player.isUsingItem() && tbaIsThunderBow(player.getUseItem())
  const state = tbaState.get(TBA_ACCESS.getPlayerAnimLayer(player))
  if (!drawing) {
    if (state && state.on) {
      state.layer.setAnimation(null)
      state.on = false
    }
    return
  }
  const current = tbaStateOf(player)
  if (current.on) return
  const animation = TBA_REGISTRY.getAnimation(new TBA_RL(TBA_ANIMATION))
  if (!animation) return
  current.layer.setAnimation(new TBA_PLAYER(animation))
  current.on = true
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
