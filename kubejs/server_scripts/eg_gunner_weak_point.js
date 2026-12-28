// Expedition Guild: Gunner weak point mark
//
// Aiming (Project Maintainer, 2026-12-28, after the playtest: nobody changes to
// a spyglass in the middle of a fight): a Gunner who aims a gun, or draws a bow,
// at the same mob for AIM_TICKS marks it. It is weaker than the sweep below, about
// four tenths of what a sweep used without a pause gives a team against 20 armor,
// because it will be on all the time. Both share the cooldown of the spyglass.
// The spyglass is no longer handed out, but still works.
//
// A Gunner (eg.class.gunner) who looks through a spyglass sweeps it over the
// mobs they want to mark, up to MARK_RANGE blocks away. Each mob the
// crosshair passes over is marked: it glows for the whole team, loses
// MARK_ARMOR_CUT of its armor and takes more damage from every source for
// MARK_SECONDS.
//
// Sweep (Project Maintainer, 2026-12-08): the sweep window opens with the
// first mob marked and lasts SWEEP_TICKS while the spyglass stays up. It
// marks at most SWEEP_BASE_TARGETS + guild tier mobs, and the damage bonus is
// MARK_VULN_BASE + MARK_VULN_PER_TIER x tier (tier = diffPlayerTier, the
// finished chapters 0-5, as the Vanguard bonuses in eg_classes.js). During
// Ch5 (tier 4) that is 7 mobs and +35%. The cooldown starts when the sweep
// ends, so it does not stop the sweep half way.
//
// The damage bonus is applied in kubejs/startup_scripts/
// eg_weak_point_vulnerability.js (LivingHurtEvent); this script puts the mob
// and its bonus into global.EG_WEAK_POINT.
// Decided 2026-12-06 (Project Maintainer, 03 §11.5 "弱點標記"). Any spyglass
// works; Gunner registration hands one out, and it can be crafted (2 copper
// ingots + 1 amethyst shard).
//
// Armor and damage: the armor cut (an attribute modifier on the mob) was the
// first version and still matters most against high-armor bosses; armor in
// 1.20.1 cuts damage by up to 80%. Most small mobs have 0-2 armor, so the
// damage bonus is what makes the mark worth it against a wave. Armor
// toughness is left alone.
//
// The spyglass gets the cooldown, so it is greyed out while the mark recharges
// (the same feedback as the war horn). The zoom in progress keeps working.
// A sweep that marks nothing costs no cooldown.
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
// - PlayerEvents.tick, LivingEntity#isUsingItem / getUseItem (Mojang names,
//   remapped in server scripts).
// First use of PlayerEvents.tick and of the sweep: confirm in game.

const MARK_ITEM = 'minecraft:spyglass'
const MARK_STAGE = 'eg.class.gunner'
const MARK_RANGE = 48             // blocks
const MARK_SECONDS = 10
const MARK_COOLDOWN_TICKS = 20 * 20
const MARK_ARMOR_CUT = 0.5        // -50% armor
const MARK_VULN_BASE = 0.15       // +15% damage taken
const MARK_VULN_PER_TIER = 0.05   // +5% per guild tier
const MARK_MODIFIER_ID = 'eg_gunner_weak_point'
const SWEEP_TICKS = 3 * 20        // from the first mob marked
const SWEEP_BASE_TARGETS = 3      // +1 per guild tier
const SWEEP_CHECK_TICKS = 2       // ray trace every 2 ticks while sweeping
const AIM = {
  ticks: 16,                      // on the same mob
  slip: 6,                        // may be off it for this long
  range: 64,
  seconds: 8,
  cooldown: 16 * 20,
  cut: 0.2,                       // -20% armor
  base: 0.06,                     // +6% damage taken, +2% per guild tier
  perTier: 0.02
}
// IGunOperator: fromLivingEntity, getSynIsAiming (tacz 1.2.0-hotfix, javap).
const MARK_OPERATOR = Java.loadClass('com.tacz.guns.api.entity.IGunOperator')
const MARK_GUN = 'tacz:modern_kinetic_gun'
const markAims = {}               // player UUID -> { mob, ticks, slip }

// Mob UUID -> { number, bonus }, so an older mark's timer does not end a newer one
// and a weak mark does not take the place of a strong one.
const markTokens = {}
let markCounter = 0
let markLogged = false

// Player UUID -> sweep in progress:
// { item, tier, max, marked: { mobUuid: true }, count, names: [], firstTick }
const markSweeps = {}

function markTargetOf(player, range) {
  const hit = player.rayTrace(range, false)
  const entity = hit ? hit.entity : null
  if (!entity || !entity.isLiving() || !entity.isAlive() || entity.isPlayer()) return null
  return entity
}

function markActionbar(player, text, color) {
  const name = player.getProfile().getName()
  player.getServer().runCommand(`title ${name} actionbar ${JSON.stringify({ text: text, color: color })}`)
}

function applyMark(mob, bonus, cut, seconds) {
  const server = mob.getServer()
  const mobUuid = String(mob.getStringUuid())
  markCounter++
  const token = markCounter
  markTokens[mobUuid] = { number: token, bonus: bonus }
  mob.removeAttribute('minecraft:generic.armor', MARK_MODIFIER_ID)
  mob.modifyAttribute('minecraft:generic.armor', MARK_MODIFIER_ID, -cut, 'multiply_total')
  if (global.EG_WEAK_POINT) global.EG_WEAK_POINT.put(mob, bonus)
  server.runCommand(`effect give ${mobUuid} minecraft:glowing ${seconds} 0 true`)
  server.scheduleInTicks(seconds * 20, () => {
    if (!markTokens[mobUuid] || markTokens[mobUuid].number !== token) return
    delete markTokens[mobUuid]
    if (global.EG_WEAK_POINT) global.EG_WEAK_POINT.remove(mob)
    if (mob.isAlive()) mob.removeAttribute('minecraft:generic.armor', MARK_MODIFIER_ID)
  })
}

// Right-click with the spyglass: open a sweep. Nothing is marked yet; the
// tick handler marks what the crosshair passes over while the spyglass is up.
function startSweep(player, item) {
  if (!player.stages.has(MARK_STAGE)) return
  const tier = Math.min(diffPlayerTier(player), 5)
  markSweeps[String(player.getStringUuid())] = {
    item: item, tier: tier, max: SWEEP_BASE_TARGETS + tier,
    marked: {}, count: 0, names: [], firstTick: -1
  }
}

function endSweep(player, key, sweep) {
  delete markSweeps[key]
  if (sweep.count === 0) {
    markActionbar(player, '弱點標記：沒有掃到目標', 'gray')
    return
  }
  player.getCooldowns().addCooldown(sweep.item, MARK_COOLDOWN_TICKS)
  const bonus = Math.round((MARK_VULN_BASE + MARK_VULN_PER_TIER * sweep.tier) * 100)
  markActionbar(player, `弱點標記 ${sweep.count} 隻：護甲 -${Math.round(MARK_ARMOR_CUT * 100)}%、受到傷害 +${bonus}%，${MARK_SECONDS} 秒`, 'aqua')
  if (!markLogged) {
    markLogged = true
    console.info(`[Expedition Guild] Gunner weak point sweep by ${player.getProfile().getName()}: ${sweep.count} mob(s), tier ${sweep.tier}`)
  }
}

function sweepTick(player) {
  const key = String(player.getStringUuid())
  const sweep = markSweeps[key]
  if (!sweep) return
  const now = player.getServer().getTickCount()
  const scoping = player.isUsingItem() && String(player.getUseItem().getId()) === MARK_ITEM
  const timeUp = sweep.firstTick >= 0 && now - sweep.firstTick >= SWEEP_TICKS
  if (!scoping || timeUp || sweep.count >= sweep.max) {
    endSweep(player, key, sweep)
    return
  }
  if (now % SWEEP_CHECK_TICKS !== 0) return
  const mob = markTargetOf(player, MARK_RANGE)
  if (!mob) return
  const mobUuid = String(mob.getStringUuid())
  if (sweep.marked[mobUuid]) return
  sweep.marked[mobUuid] = true
  sweep.count++
  if (sweep.firstTick < 0) sweep.firstTick = now
  applyMark(mob, MARK_VULN_BASE + MARK_VULN_PER_TIER * sweep.tier, MARK_ARMOR_CUT, MARK_SECONDS)
  const name = player.getProfile().getName()
  markActionbar(player, `弱點標記 ${sweep.count}/${sweep.max}：${mob.getName().getString()}`, 'aqua')
  player.getServer().runCommand(`execute at ${name} run playsound minecraft:entity.arrow.hit_player player ${name} ~ ~ ~ 1 ${(1.2 + 0.1 * sweep.count).toFixed(1)}`)
}

// ---- by aiming
function markAiming(player) {
  const held = player.getMainHandItem()
  if (String(held.getId()) === MARK_GUN) return MARK_OPERATOR.fromLivingEntity(player).getSynIsAiming()
  return player.isUsingItem() && String(player.getUseItem().getUseAnimation()) === 'BOW'
}

function markReady(player) {
  return player.stages.has(MARK_STAGE) && !player.isSpectator() && !player.getCooldowns().isOnCooldown(Item.of(MARK_ITEM).getItem())
}

// Cheap questions first: this is asked for everybody, ten times a second.
function aimTick(player) {
  const key = String(player.getStringUuid())
  if (player.getServer().getTickCount() % SWEEP_CHECK_TICKS !== 0) return
  if (!markAiming(player) || !markReady(player)) {
    delete markAims[key]
    return
  }
  const mob = markTargetOf(player, AIM.range)
  const aim = markAims[key]
  if (!mob) {
    if (aim && (aim.slip += SWEEP_CHECK_TICKS) > AIM.slip) delete markAims[key]
    return
  }
  const uuid = String(mob.getStringUuid())
  if (!aim || aim.mob !== uuid) {
    markAims[key] = { mob: uuid, ticks: 0, slip: 0 }
    return
  }
  aim.slip = 0
  aim.ticks += SWEEP_CHECK_TICKS
  if (aim.ticks >= AIM.ticks) aimMark(player, key, mob, uuid)
}

function aimMark(player, key, mob, uuid) {
  const bonus = AIM.base + AIM.perTier * Math.min(diffPlayerTier(player), 5)
  delete markAims[key]
  // somebody else's mark is on it, as good or better: keep one's own for later
  if (markTokens[uuid] && markTokens[uuid].bonus >= bonus) return
  applyMark(mob, bonus, AIM.cut, AIM.seconds)
  player.getCooldowns().addCooldown(Item.of(MARK_ITEM).getItem(), AIM.cooldown)
  markActionbar(player, `弱點標記：護甲 -${Math.round(AIM.cut * 100)}%、受到傷害 +${Math.round(bonus * 100)}%，${AIM.seconds} 秒`, 'aqua')
  player.getServer().runCommandSilent(`execute as ${key} at @s run playsound minecraft:entity.arrow.hit_player player @s ~ ~ ~ 0.8 1.6`)
}

function handleSpyglass(event) {
  const player = event.getEntity()
  if (!player || !player.isPlayer()) return
  startSweep(player, event.getItem().getItem())
}

// Rhino pitfall (VERIFIED_FORMATS.md): no const inside the try block. The
// const player that was here threw "redeclaration of var player" from the
// second right-click on, so no sweep ever opened (found 2026-12-09).
ItemEvents.rightClicked(MARK_ITEM, event => {
  try {
    handleSpyglass(event)
  } catch (e) {
    console.error(`[Expedition Guild] Gunner weak point error: ${e}`)
  }
})

PlayerEvents.tick(event => {
  try {
    sweepTick(event.player)
    aimTick(event.player)
  } catch (e) {
    console.error(`[Expedition Guild] Gunner weak point sweep error: ${e}`)
  }
})
