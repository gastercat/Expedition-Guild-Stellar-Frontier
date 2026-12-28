// Expedition Guild: Vanguard war cry (taunt)
//
// A Vanguard (eg.class.vanguard) who blows a goat horn pulls the aggro of
// nearby hostile mobs for TAUNT_SECONDS and gains Resistance for the same time.
// Taunted mobs glow for the same time so the whole team can see them. Players
// within RALLY_RADIUS, the Vanguard included, get Regeneration II for
// RALLY_SECONDS (decided 2026-12-05 with the 12-block taunt and 12 s cooldown).
//
// Since 2026-12-28 it belongs to the class and not to the horn: a key does it with
// the weapon in hand (Project Maintainer, after the playtest: nobody puts the
// weapon away in the middle of a fight). startup_scripts/eg_class_skill.js has
// the key, client_scripts/eg_class_skill.js sends egsf_war_cry. Blowing the horn
// still works. Both share the cooldown of the horn, which the client knows by
// itself, so the picture beside the hotbar needs nothing from here.
//
// The goat horn is the Vanguard's war horn from the Ch1 registration quest; any
// goat horn works, but only a Vanguard taunts with it. Its name, rarity and
// tooltip come from kubejs/startup_scripts/eg_class_item_rarity.js,
// kubejs/client_scripts/eg_war_horn_tooltip.js and kubejs/assets/minecraft/lang;
// keep the tooltip numbers in step with the constants below.
//
// Vanilla has no threat table: a mob keeps a single target, and
// HurtByTargetGoal switches it to whoever hit the mob last. Re-applying the
// target every 20 ticks was not enough: in game (2026-12-02) zombies hit by an
// iron golem turned to it and swung back and forth. So every taunted mob is
// kept in activeTaunts and its target is set back to the Vanguard every tick.
//
// That comes after the mob has moved, and some choose anew in the middle of
// it: Iron's fire boss (Tyros, the stolen arms of Ch5) turns to somebody else
// again and again while several people hit him (MomentHurtByTargetGoal) and
// strikes in the same tick (playtest, 2026-12-28). So a change of target is also
// caught while it happens: startup_scripts/eg_war_cry_hold.js asks EG_TAUNT_HOLD.
//
// Sources (kubejs-forge-2001.6.5-build.26, read with javap):
// - ItemEvents.rightClicked -> item/ItemClickedEventJS (getEntity, getHand,
//   getItem). Forge's RightClickItem fires after the vanilla cooldown check in
//   ServerPlayerGameMode.useItem, so a horn on cooldown never reaches here.
// - ServerEvents.tick -> bindings/event/ServerEvents "tick" (once per server tick).
// - level.getEntitiesWithin(AABB) -> core/LevelKJS kjs$getEntitiesWithin,
//   returns EntityArrayList (a java.util.ArrayList).
// - getBoundingBox().inflate, Mob.setTarget/getTarget, getCooldowns().addCooldown
//   are vanilla; Mojang names work in server scripts (VERIFIED_FORMATS.md).
// - InstrumentItem.use sets its own cooldown (the instrument's use duration,
//   140 ticks for goat horns) after this event, so ours is set one tick later
//   to override it.
// - getStringUuid: KubeJS rename of getStringUUID (VERIFIED_FORMATS.md).
// Confirmed in game on 2026-12-02: iron golems and horses are skipped; zombies,
// spiders, creepers, skeletons and iceandfire:fire_dragon are taunted. A taunted
// dragon targets the Vanguard but keeps flying and breathes fire from the air.
//
// Forced landing (Chapter 5, decided 2026-12-02): a taunted dragon is grounded
// for the whole taunt, so the team gets a window to hit it. Every tick the
// taunt holds, groundFlyer sets flying and hovering to false.
// EntityDragonBase#move (m_6478_) calls setNoGravity(isHovering() ||
// isFlying()), so with both false the dragon's own physics turns gravity on and
// it falls; pushing its position would just be undone by its flight AI.
// EntityDragonBase does not override fall damage, so the fall costs it vanilla
// fall damage, which is small next to its 10000 health.
// Sources: setFlying / setHovering / isFlying / isHovering are public on
// com.iafenvoy.iceandfire.entity.EntityDragonBase in IceAndFireCE-1.2.7
// (javap). Not yet confirmed in game: whether its flight AI fights the landing
// (jitter) and how fast it comes down.
//
// Pull (decided 2026-12-08 after RC: the dragon roams 30-50 blocks away, out
// of reach of both the war cry and the melee team). Dragons are taunted from
// DRAGON_TAUNT_RADIUS, and while the taunt holds, pullFlyer drags the grounded
// dragon toward the Vanguard until it is DRAGON_PULL_STOP blocks away, like a
// harpoon line. It sets the dragon's delta movement every tick
// (Entity.setDeltaMovement(double, double, double), vanilla) and keeps the
// vertical part, so gravity still brings it down. EntityDragonBase#travel
// (m_7023_) runs vanilla travel on that motion unless an animation stops it
// (canMove), so the pull pauses during its attack animations. Not yet
// confirmed in game: how far the pull really moves it in one taunt, and
// whether it gets stuck on terrain.

const WAR_CRY_ITEM = 'minecraft:goat_horn'
const WAR_CRY_STAGE = 'eg.class.vanguard'
const TAUNT_RADIUS = 12         // blocks, horizontal and vertical
const TAUNT_SECONDS = 6
const COOLDOWN_TICKS = 12 * 20  // 12 seconds
const RESISTANCE_AMPLIFIER = 0  // 0 = Resistance I (-20% damage)
// Rally: heals the team holding the line behind the Vanguard.
const RALLY_RADIUS = 20         // blocks, horizontal and vertical
const RALLY_SECONDS = 5
const RALLY_AMPLIFIER = 1       // 1 = Regeneration II
// Hostile mobs whose mob category may not be MONSTER, so isMonster() could
// miss them. Bosses take the taunt on purpose: Vanguard holds the boss.
const TAUNT_EXTRA_TYPES = ['iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon']
// Dragons fly well out of the normal 12-block reach, so the extra types above
// are taunted from a larger box (24 until 2026-12-08; RC saw 30-50 blocks).
const DRAGON_TAUNT_RADIUS = 64
// The pull stops this far from the Vanguard: close enough for melee, not on
// top of the line. Speed is blocks per tick (1.0 = 20 blocks a second).
const DRAGON_PULL_STOP = 8
const DRAGON_PULL_SPEED = 1.0
// Testing aid: log each war cry and, when each taunt ends, how many ticks
// another entity held the mob's target before it was set back. The check runs
// before the re-target in the same tick, so it sees what the mob's AI did.
const WAR_CRY_DEBUG = false
let warCryLogged = false

// { mob, player, playerUuid, ticksLeft, stolen, total } per taunted mob.
// Lives in memory only: /reload or a restart drops running taunts.
let activeTaunts = []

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

// Compare UUID strings: Rhino wraps Java objects, so === is unreliable.
function targetsPlayer(mob, playerUuid) {
  const target = mob.getTarget()
  return !!target && String(target.getStringUuid()) === playerUuid
}

// seconds: 永晝's small war cry (eg_vanguard_forms_skills.js) taunts for less.
function startTaunt(mob, player, playerUuid, seconds) {
  const length = seconds || TAUNT_SECONDS
  const mobUuid = String(mob.getStringUuid())
  // A second war cry on the same mob restarts its timer instead of stacking.
  activeTaunts = activeTaunts.filter(t => String(t.mob.getStringUuid()) !== mobUuid)
  activeTaunts.push({ mob: mob, player: player, playerUuid: playerUuid, ticksLeft: length * 20, stolen: 0, total: 0 })
  mob.setTarget(player)
  mob.getServer().runCommand(`effect give ${mobUuid} minecraft:glowing ${length} 0 true`)
}

function endTaunt(taunt) {
  if (!WAR_CRY_DEBUG) return
  console.info(`[Expedition Guild] War cry result: ${taunt.mob.getType()} target taken by others for ${taunt.stolen} of ${taunt.total} ticks`)
}

// Keeps a taunted flyer on the ground. Only Ice and Fire dragons have these
// setters; other mobs are left alone.
function groundFlyer(mob) {
  if (typeof mob.setFlying !== 'function' || typeof mob.setHovering !== 'function') return
  mob.setFlying(false)
  mob.setHovering(false)
}

// Drags a grounded dragon toward its Vanguard; see the Pull note at the top.
// Only flyers with setFlying (Ice and Fire dragons) are pulled.
function pullFlyer(taunt) {
  const mob = taunt.mob
  if (typeof mob.setFlying !== 'function') return
  // Horizontal distance only: the dragon may still be high in the air.
  const dx = taunt.player.getX() - mob.getX()
  const dz = taunt.player.getZ() - mob.getZ()
  const dist = Math.sqrt(dx * dx + dz * dz)
  if (dist <= DRAGON_PULL_STOP) return
  // Slow down near the stop line so it does not overshoot onto the Vanguard.
  const speed = Math.min(DRAGON_PULL_SPEED, dist - DRAGON_PULL_STOP)
  mob.setDeltaMovement(dx / dist * speed, mob.getDeltaMovement().y(), dz / dist * speed)
}

// Returns true while the taunt should keep running.
function holdTaunt(taunt) {
  if (taunt.ticksLeft <= 0 || !taunt.mob.isAlive() || !taunt.player.isAlive()) return false
  taunt.ticksLeft--
  taunt.total++
  if (!targetsPlayer(taunt.mob, taunt.playerUuid)) {
    taunt.stolen++
    taunt.mob.setTarget(taunt.player)
  }
  groundFlyer(taunt.mob)
  pullFlyer(taunt)
  return true
}

// Who a mob has to go for, or null when it may choose.
global.EG_TAUNT_HOLD = mob => {
  if (activeTaunts.length === 0) return null
  const id = mob.getId()
  const taunt = activeTaunts.find(t => t.mob.getId() === id)
  return taunt && taunt.ticksLeft > 0 && taunt.player.isAlive() ? taunt.player : null
}

function tickTaunts() {
  if (activeTaunts.length === 0) return
  const running = []
  activeTaunts.forEach(t => {
    if (holdTaunt(t)) running.push(t)
    else endTaunt(t)
  })
  activeTaunts = running
}

// Gives Regeneration to every living, non-spectator player in range and
// returns how many got it (the Vanguard counts).
function rallyAllies(player, server) {
  let count = 0
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(RALLY_RADIUS)).forEach(ally => {
    if (!ally.isPlayer() || !ally.isAlive() || ally.isSpectator()) return
    server.runCommand(`effect give ${ally.getStringUuid()} minecraft:regeneration ${RALLY_SECONDS} ${RALLY_AMPLIFIER}`)
    count++
  })
  return count
}

function warCry(player, item) {
  if (!player.stages.has(WAR_CRY_STAGE)) return

  const server = player.getServer()
  const uuid = String(player.getStringUuid())
  const taunted = []
  const tauntedUuids = []
  const skipped = []
  const tryTaunt = (mob, onlyExtraTypes) => {
    const mobUuid = String(mob.getStringUuid())
    if (tauntedUuids.includes(mobUuid)) return
    if (onlyExtraTypes && !TAUNT_EXTRA_TYPES.includes(String(mob.getType()))) return
    if (!shouldTaunt(mob, player)) {
      if (WAR_CRY_DEBUG && !onlyExtraTypes && !mob.isPlayer() && mob.isLiving()) skipped.push(String(mob.getType()))
      return
    }
    startTaunt(mob, player, uuid)
    tauntedUuids.push(mobUuid)
    taunted.push(String(mob.getType()))
  }
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(TAUNT_RADIUS)).forEach(mob => tryTaunt(mob, false))
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(DRAGON_TAUNT_RADIUS)).forEach(mob => tryTaunt(mob, true))
  const count = taunted.length

  if (WAR_CRY_DEBUG) {
    console.info(`[Expedition Guild] War cry: taunted [${taunted.join(', ')}], skipped [${skipped.join(', ')}]`)
  }

  server.runCommand(`effect give ${uuid} minecraft:resistance ${TAUNT_SECONDS} ${RESISTANCE_AMPLIFIER}`)
  const rallied = rallyAllies(player, server)
  // /title only takes a player selector; a bare UUID is parsed as a generic
  // entity selector and refused ("Only players may be affected by this
  // command"), so the action bar never showed before 2026-12-03 (/smoke on
  // #78). runCommand returns that error to the caller without logging it.
  // The player name is a player selector.
  server.runCommand(`title ${player.getProfile().getName()} actionbar {"text":"戰吼！吸引了 ${count} 個敵人，鼓舞了 ${rallied} 人","color":"gold"}`)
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

function onServerTick() {
  try {
    tickTaunts()
  } catch (e) {
    // One bad entry must not keep failing every tick.
    activeTaunts = []
    console.error(`[Expedition Guild] War cry hold failed, taunts cleared: ${e}`)
  }
}

// The key. All is asked again here: the client may send what it likes.
function warCryByKey(player) {
  const horn = Item.of(WAR_CRY_ITEM).getItem()
  if (!player.isAlive() || player.isSpectator() || !player.stages.has(WAR_CRY_STAGE) || player.getCooldowns().isOnCooldown(horn)) return
  player.getCooldowns().addCooldown(horn, COOLDOWN_TICKS)
  // the horn the class hands out: minecraft:yell_goat_horn
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:item.goat_horn.sound.6 player @a[distance=..48] ~ ~ ~ 3 1`)
  warCry(player, horn)
}

NetworkEvents.dataReceived('egsf_war_cry', event => {
  try {
    warCryByKey(event.player)
  } catch (e) {
    console.error(`[Expedition Guild] War cry by key failed: ${e}`)
  }
})

ItemEvents.rightClicked(WAR_CRY_ITEM, event => onWarHorn(event))
ServerEvents.tick(event => onServerTick())
