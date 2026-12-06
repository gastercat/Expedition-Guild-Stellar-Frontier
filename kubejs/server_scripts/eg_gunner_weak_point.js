// Expedition Guild: Gunner weak point mark
//
// A Gunner (eg.class.gunner) who right-clicks a spyglass marks the mob they
// are looking at, up to MARK_RANGE blocks away: it glows for the whole team
// and loses MARK_ARMOR_CUT of its armor for MARK_SECONDS. Everyone hits it
// harder, which matters most against high-armor bosses such as the Ch5 dragon.
// Decided 2026-12-06 (Project Maintainer, 03 §11.5 "弱點標記"). Any spyglass
// works; Gunner registration hands one out, and it can be crafted (2 copper
// ingots + 1 amethyst shard).
//
// Why armor and not damage: damage cannot be changed from the hurt event in
// this pack (eg_gunner_arrows.js), but an attribute modifier on the mob can.
// Armor in 1.20.1 cuts damage by up to 80%, so halving it is a clear but not
// absolute gain; armor toughness is left alone.
//
// The spyglass gets the cooldown, so it is greyed out while the mark recharges
// (the same feedback as the war horn). The zoom in progress keeps working.
// A miss (nothing in sight) costs no cooldown.
//
// Sources (kubejs-forge-2001.6.5-build.26, javap):
// - ItemEvents.rightClicked: fires before Item#use, after the vanilla cooldown
//   check (see eg_vanguard_war_cry.js).
// - EntityKJS kjs$rayTrace(double, boolean) -> RayTraceResultJS, field entity
//   is the entity hit, or null.
// - LivingEntityKJS modifyAttribute / removeAttribute: transient modifiers,
//   so a restart also clears a running mark.
// - getCooldowns().addCooldown, getStringUuid, getProfile().getName(): as in
//   eg_vanguard_war_cry.js; /title needs a player name, not a UUID.
// First use of rayTrace in this repo: confirm in game.

const MARK_ITEM = 'minecraft:spyglass'
const MARK_STAGE = 'eg.class.gunner'
const MARK_RANGE = 48             // blocks
const MARK_SECONDS = 10
const MARK_COOLDOWN_TICKS = 20 * 20
const MARK_ARMOR_CUT = 0.5        // -50% armor
const MARK_MODIFIER_ID = 'eg_gunner_weak_point'

// Mob UUID -> mark number, so an older mark's timer does not end a newer one.
const markTokens = {}
let markCounter = 0
let markLogged = false

function markTargetOf(player) {
  const hit = player.rayTrace(MARK_RANGE, false)
  const entity = hit ? hit.entity : null
  if (!entity || !entity.isLiving() || !entity.isAlive() || entity.isPlayer()) return null
  return entity
}

function applyMark(mob) {
  const server = mob.getServer()
  const mobUuid = String(mob.getStringUuid())
  markCounter++
  const token = markCounter
  markTokens[mobUuid] = token
  mob.removeAttribute('minecraft:generic.armor', MARK_MODIFIER_ID)
  mob.modifyAttribute('minecraft:generic.armor', MARK_MODIFIER_ID, -MARK_ARMOR_CUT, 'multiply_total')
  server.runCommand(`effect give ${mobUuid} minecraft:glowing ${MARK_SECONDS} 0 true`)
  server.scheduleInTicks(MARK_SECONDS * 20, () => {
    if (markTokens[mobUuid] !== token) return
    delete markTokens[mobUuid]
    if (mob.isAlive()) mob.removeAttribute('minecraft:generic.armor', MARK_MODIFIER_ID)
  })
}

function weakPointMark(player, item) {
  if (!player.stages.has(MARK_STAGE)) return
  const server = player.getServer()
  const name = player.getProfile().getName()
  const mob = markTargetOf(player)
  if (!mob) {
    server.runCommand(`title ${name} actionbar ${JSON.stringify({ text: '弱點標記：沒有瞄準到目標', color: 'gray' })}`)
    return
  }
  applyMark(mob)
  const mobName = mob.getName().getString()
  // JSON.stringify: a custom mob name may contain quotes
  const text = `弱點標記：${mobName}，護甲 -${Math.round(MARK_ARMOR_CUT * 100)}% ${MARK_SECONDS} 秒`
  server.runCommand(`title ${name} actionbar ${JSON.stringify({ text: text, color: 'aqua' })}`)
  server.runCommand(`execute at ${name} run playsound minecraft:entity.arrow.hit_player player ${name} ~ ~ ~ 1 1.4`)
  server.scheduleInTicks(1, () => player.getCooldowns().addCooldown(item, MARK_COOLDOWN_TICKS))
  if (!markLogged) {
    markLogged = true
    console.info(`[Expedition Guild] Gunner weak point mark used by ${name} on ${mob.getType()}`)
  }
}

function handleSpyglass(event) {
  const player = event.getEntity()
  if (!player || !player.isPlayer()) return
  weakPointMark(player, event.getItem().getItem())
}

ItemEvents.rightClicked(MARK_ITEM, event => {
  try {
    handleSpyglass(event)
  } catch (e) {
    console.error(`[Expedition Guild] Gunner weak point error: ${e}`)
  }
})
