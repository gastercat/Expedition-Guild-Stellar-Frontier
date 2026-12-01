// Expedition Guild: Vanguard war cry (taunt)
//
// A Vanguard (eg.class.vanguard) who blows a goat horn pulls the aggro of
// nearby hostile mobs for TAUNT_SECONDS and gains Resistance for the same time.
// The goat horn is the Vanguard's war horn from the Ch1 registration quest;
// any goat horn works, but only a Vanguard taunts with it.
//
// Vanilla has no threat table: a mob keeps a single target, and
// HurtByTargetGoal switches it to whoever hit the mob last. So the taunt sets
// the target again every REFRESH_TICKS until it runs out, instead of once.
//
// Sources (kubejs-forge-2001.6.5-build.26, read with javap):
// - ItemEvents.rightClicked -> item/ItemClickedEventJS (getEntity, getHand,
//   getItem). Forge's RightClickItem fires after the vanilla cooldown check in
//   ServerPlayerGameMode.useItem, so a horn on cooldown never reaches here.
// - level.getEntitiesWithin(AABB) -> core/LevelKJS kjs$getEntitiesWithin,
//   returns EntityArrayList (a java.util.ArrayList).
// - getBoundingBox().inflate, Mob.setTarget/getTarget, getCooldowns().addCooldown
//   are vanilla; Mojang names work in server scripts (VERIFIED_FORMATS.md).
// - InstrumentItem.use sets its own cooldown (the instrument's use duration,
//   140 ticks for goat horns) after this event, so ours is set one tick later
//   to override it.
// - getStringUuid: KubeJS rename of getStringUUID (VERIFIED_FORMATS.md).
// Confirmed in game on 2026-12-02 with WAR_CRY_DEBUG: the iron golem was
// skipped, and a summoned iceandfire:fire_dragon was taunted and still
// targeted the Vanguard 2 seconds later ("held").

const WAR_CRY_ITEM = 'minecraft:goat_horn'
const WAR_CRY_STAGE = 'eg.class.vanguard'
const TAUNT_RADIUS = 8          // blocks, horizontal and vertical
const TAUNT_SECONDS = 6
const REFRESH_TICKS = 20        // re-apply the target this often
const COOLDOWN_TICKS = 20 * 20  // 20 seconds
const RESISTANCE_AMPLIFIER = 0  // 0 = Resistance I (-20% damage)
// Hostile mobs whose mob category may not be MONSTER, so isMonster() could
// miss them. Bosses take the taunt on purpose: Vanguard holds the boss.
const TAUNT_EXTRA_TYPES = ['iceandfire:fire_dragon']
// Testing aid: log every war cry and, DEBUG_CHECK_TICKS later, whether each
// taunted mob still targets the Vanguard ("held") or its AI replaced the
// target ("lost"). Set to false once the taunt is confirmed in game.
const WAR_CRY_DEBUG = false
const DEBUG_CHECK_TICKS = 40
let warCryLogged = false

function describeTarget(target) {
  if (!target) return 'none'
  if (target.isPlayer()) return String(target.getProfile().getName())
  return String(target.getType())
}

function debugCheckTarget(mob, playerUuid) {
  if (!mob.isAlive()) {
    console.info(`[Expedition Guild] War cry check: ${mob.getType()} -> dead`)
    return
  }
  const target = mob.getTarget()
  // Compare UUID strings: Rhino wraps Java objects, so === is unreliable.
  const held = target && String(target.getStringUuid()) === playerUuid
  console.info(`[Expedition Guild] War cry check: ${mob.getType()} -> target=${describeTarget(target)} (${held ? 'held' : 'lost'})`)
}

// Decides whether one entity in range gets taunted.
// mob: any entity inside the box (players included); player: the Vanguard.
function shouldTaunt(mob, player) {
  if (mob.isPlayer() || !mob.isAlive()) return false
  // Only Mob subclasses have a target to steal.
  if (typeof mob.setTarget !== 'function') return false
  // Allow-list, not deny-list: a missed friendly mob (iron golem, tamed wolf)
  // would turn on the Vanguard, a missed hostile one just ignores the cry.
  // isMonster() = mob category MONSTER (core/EntityKJS kjs$isMonster).
  if (mob.isMonster()) return true
  return TAUNT_EXTRA_TYPES.includes(String(mob.getType()))
}

function holdTarget(mob, player, remaining) {
  if (remaining <= 0) return
  if (!mob.isAlive() || !player.isAlive()) return
  // Always set it: Rhino wraps Java objects, so comparing with !== is unreliable.
  mob.setTarget(player)
  mob.getServer().scheduleInTicks(REFRESH_TICKS, () => holdTarget(mob, player, remaining - REFRESH_TICKS))
}

function warCry(player, item) {
  if (!player.stages.has(WAR_CRY_STAGE)) return

  const server = player.getServer()
  const box = player.getBoundingBox().inflate(TAUNT_RADIUS)
  const durationTicks = TAUNT_SECONDS * 20
  const uuid = String(player.getStringUuid())
  const taunted = []
  const skipped = []
  player.level.getEntitiesWithin(box).forEach(mob => {
    if (!shouldTaunt(mob, player)) {
      if (WAR_CRY_DEBUG && !mob.isPlayer() && mob.isLiving()) skipped.push(String(mob.getType()))
      return
    }
    mob.setTarget(player)
    holdTarget(mob, player, durationTicks)
    taunted.push(mob)
  })
  const count = taunted.length

  if (WAR_CRY_DEBUG) {
    console.info(`[Expedition Guild] War cry: taunted [${taunted.map(m => String(m.getType())).join(', ')}], skipped [${skipped.join(', ')}]`)
    server.scheduleInTicks(DEBUG_CHECK_TICKS, () => taunted.forEach(mob => debugCheckTarget(mob, uuid)))
  }

  server.runCommand(`effect give ${uuid} minecraft:resistance ${TAUNT_SECONDS} ${RESISTANCE_AMPLIFIER}`)
  server.runCommand(`title ${uuid} actionbar {"text":"戰吼！吸引了 ${count} 個敵人","color":"gold"}`)
  server.scheduleInTicks(1, () => player.getCooldowns().addCooldown(item, COOLDOWN_TICKS))

  if (!warCryLogged) {
    warCryLogged = true
    console.info(`[Expedition Guild] Vanguard war cry used by ${player.getProfile().getName()}: ${count} taunted`)
  }
}

function handleWarHorn(event) {
  const player = event.getEntity()
  if (!player || !player.isPlayer()) return
  warCry(player, event.getItem().getItem())
}

// Rhino pitfall (VERIFIED_FORMATS.md): no const inside the try block.
function onWarHorn(event) {
  try {
    handleWarHorn(event)
  } catch (e) {
    console.error(`[Expedition Guild] War cry failed: ${e}`)
  }
}

ItemEvents.rightClicked(WAR_CRY_ITEM, event => onWarHorn(event))
