// Expedition Guild: the rules of 星痕 and 引星
//
// What it is, and the numbers: startup_scripts/eg_star_mark.js.
// - Stars belong to one player and one monster. None are added while that
//   player's thread is on it: first lay, then draw.
// - A star is eaten when its first hit lands, so tapping the button gains nothing.
//   The burst comes with the first hit of the last one: who lets go when the
//   stars are gone still gets it.
// - Casting ends the thread. The client keeps asking while the button is down,
//   so it comes back by itself after the cast.
// - The thread's damage is a script's, not a spell's: it lays no stars, and
//   loads neither 星紋 nor the lantern nor the turret.
// - Spell power carries the penalty for a later chapter (eg_weapon_penalty.js).
//
// Also here: a guild staff in an Arcanist's hand takes away the slowness of
// casting (irons_spellbooks:casting_movespeed; ClientPlayerEvents
// #onCalculatePlayerSpeed walks at 0.2 + value - 1, Iron's Spells 3.16.4, javap).
//
// Sources: invulnerableTime and indirectMagic: eg_soul_lantern.js. MagicData
// getMana / setMana / isCasting, PacketDistributor.sendToPlayer,
// SyncManaPacket(MagicData) (Iron's Spells 3.16.4, javap).

const ST = global.EG_STARMARK
const ST_MAGIC = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
const ST_SEND = Java.loadClass('io.redspace.ironsspellbooks.setup.PacketDistributor')
const ST_MANA = Java.loadClass('io.redspace.ironsspellbooks.network.SyncManaPacket')
const ST_HOSTILE = ['iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon']
const ST_VIEW = 64 * 64
const stMarks = {}      // '<player uuid> <mob id>' -> { player, mob, stars, full, at, last }
const stThreads = {}    // player uuid -> { player, mob, who, key, heard, seen, ticks, hot, ate }
const stNimble = {}     // player uuid -> entity id that has the walking bonus
let stTicks = 0

function stTry(what, run) {
  try {
    run()
  } catch (e) {
    console.error(`[eg_star_mark] ${what}: ${e}`)
  }
}

function stTell(player, data) {
  data.from = player.getId()
  player.level.getPlayers().forEach(other => { if (other.distanceToSqr(player) < ST_VIEW) other.sendData('egsf_star', data) })
}

function stShow(mark) {
  mark.player.sendData('egsf_star', { op: 'mark', to: mark.mob.getId(), stars: mark.stars, full: mark.full })
}

function stSound(entity, name, volume, pitch) {
  entity.getServer().runCommandSilent(`execute in ${entity.level.dimension} positioned ${entity.getX().toFixed(2)} ${entity.getY().toFixed(2)} ${entity.getZ().toFixed(2)} run playsound ${name} player @a[distance=..32] ~ ~ ~ ${volume} ${pitch}`)
}

function stStaff(player) {
  return player.stages.has('eg.class.arcanist') ? ST.staff(player.getMainHandItem()) : 0
}

function stIsPrey(mob) {
  return !mob.isPlayer() && mob.isLiving() && mob.isAlive() && (mob.isMonster() || ST_HOSTILE.indexOf(String(mob.getType())) >= 0)
}

// ---- laying
function stLay(player, mob) {
  if (!mob || !mob.isLiving() || !stIsPrey(mob) || !stStaff(player)) return
  c6Take(player, mob)                                     // eg_ch6_staff_skills.js
  const uuid = String(player.getStringUuid())
  const key = uuid + ' ' + mob.getId()
  const thread = stThreads[uuid]
  if (thread && thread.key === key) return
  const now = Date.now()
  const mark = stMarks[key] || { player: player, mob: mob, stars: 0, full: false, at: 0, last: 0 }
  if (now - mark.at < ST.gapMs) return
  stMarks[key] = mark
  mark.player = player
  mark.at = now
  mark.last = now
  if (mark.stars >= ST.max) return c6Full(player, mob)
  mark.stars++
  stSound(mob, 'minecraft:block.amethyst_block.chime', 0.8, (0.9 + mark.stars * 0.15).toFixed(2))
  if (mark.stars === ST.max) {
    mark.full = true
    player.setStatusMessage(Text.of('星痕已滿：對準目標，按住左鍵引星').gold())
  }
  stShow(mark)
  if (mark.stars === ST.max) c6Full(player, mob)
}

global.EG_STARMARK_HIT = (player, mob) => stTry('lay', () => stLay(player, mob))

// ---- drawing
function stMayReach(player, mob) {
  return mob.isAlive() && player.isAlive() && String(mob.level.dimension) === String(player.level.dimension) && mob.distanceToSqr(player) < ST.range * ST.range
}

// who: the UUID of the monster, or nothing to let go. Not its id: on a server
// level KubeJS takes getEntity(<number>) for the UUID form and finds nobody.
function stAsk(player, who) {
  const uuid = String(player.getStringUuid())
  const old = stThreads[uuid]
  if (!who) return stSnap(uuid)
  if (old && old.who === who) {
    old.heard = Date.now()
    return
  }
  const mob = player.level.getEntity(who)
  if (!mob || !mob.isLiving() || !stStaff(player) || !stIsPrey(mob) || !stMayReach(player, mob) || sbBlades[uuid]) return
  if (ST_MAGIC.getPlayerMagicData(player).isCasting() || !player.hasLineOfSight(mob)) return
  if (old) stSnap(uuid)
  const now = Date.now()
  const id = mob.getId()
  stThreads[uuid] = { player: player, mob: mob, who: who, key: uuid + ' ' + id, heard: now, seen: now, ticks: 0, hot: false }
  stTell(player, { op: 'thread', to: id, hot: !!stMarks[uuid + ' ' + id] })
  stSound(player, 'minecraft:block.beacon.power_select', 0.5, 1.8)
}

function stSnap(uuid) {
  const thread = stThreads[uuid]
  if (!thread) return
  delete stThreads[uuid]
  stTell(thread.player, { op: 'off' })
}

function stHurt(player, mob, amount) {
  const wait = mob.invulnerableTime
  mob.invulnerableTime = 0
  mob.attack(player.damageSources().indirectMagic(player, player), amount)
  mob.invulnerableTime = wait
}

function stGiveMana(player, amount) {
  const magic = ST_MAGIC.getPlayerMagicData(player)
  const most = player.getAttributeTotalValue('irons_spellbooks:max_mana')
  if (magic.getMana() >= most) return
  magic.setMana(Math.min(most, magic.getMana() + amount))
  ST_SEND.sendToPlayer(player, new ST_MANA(magic))
}

function stPower(player, chapter) {
  return (ST.damage[chapter] || ST.damage[2]) * player.getAttributeTotalValue('irons_spellbooks:spell_power')
}

function stBurst(player, mob, mark, power) {
  mark.full = false
  stShow(mark)
  stTell(player, { op: 'burst', to: mob.getId() })
  stSound(mob, 'minecraft:entity.firework_rocket.large_blast', 1, 0.8)
  stSound(mob, 'minecraft:block.amethyst_cluster.break', 1, 0.6)
  player.heal(ST.heal)
  stHurt(player, mob, power * ST.burst)
}

// One hit. A star is taken by the first of its two.
function stPulse(uuid, thread, chapter) {
  const mark = stMarks[thread.key]
  const share = ST.every / 20
  const power = stPower(thread.player, chapter)
  const second = thread.hot
  if (second) thread.hot = false
  else if (mark && mark.stars > 0) {
    mark.stars--
    thread.hot = true
    stShow(mark)
    stSound(thread.mob, 'minecraft:block.amethyst_block.hit', 0.9, 1.5)
    if (!thread.ate) c6Eaten(thread.player, thread.mob)
    thread.ate = true
  }
  const lit = second || thread.hot
  if (mark) mark.last = Date.now()
  stTell(thread.player, { op: 'thread', to: thread.mob.getId(), hot: lit })
  stHurt(thread.player, thread.mob, power * share * (lit ? 1 : ST.trickle))
  stGiveMana(thread.player, (lit ? ST.mana : ST.manaTrickle) * share)
  if (lit && mark && mark.full && mark.stars === 0) stBurst(thread.player, thread.mob, mark, power)
}

function stStep(uuid) {
  const thread = stThreads[uuid]
  const player = thread.player
  const now = Date.now()
  const chapter = player.isRemoved() ? 0 : stStaff(player)
  if (!chapter || now - thread.heard > ST.heardMs || !stMayReach(player, thread.mob)) return stSnap(uuid)
  if (ST_MAGIC.getPlayerMagicData(player).isCasting()) return stSnap(uuid)
  if (stTicks % 5 === 0 && player.hasLineOfSight(thread.mob)) thread.seen = now
  if (now - thread.seen > ST.sightMs) return stSnap(uuid)
  thread.ticks++
  if (thread.ticks % ST.every === 0) stPulse(uuid, thread, chapter)
}

function stForget() {
  const now = Date.now()
  Object.keys(stMarks).forEach(key => {
    const mark = stMarks[key]
    if (mark.mob.isAlive() && !mark.player.isRemoved() && now - mark.last < ST.lastsMs) return
    delete stMarks[key]
    mark.stars = 0
    if (!mark.player.isRemoved()) stShow(mark)
  })
}

// ---- walking while casting
function stWalk(player) {
  const uuid = String(player.getStringUuid())
  const wants = stStaff(player) > 0
  const has = stNimble[uuid] === player.getId()
  if (wants === has) return
  player.removeAttribute('irons_spellbooks:casting_movespeed', 'eg_star_mark')
  delete stNimble[uuid]
  if (!wants) return
  player.modifyAttribute('irons_spellbooks:casting_movespeed', 'eg_star_mark', ST.castSpeed, 'addition')
  stNimble[uuid] = player.getId()
}

NetworkEvents.dataReceived('egsf_star_draw', event => stTry('ask', () => stAsk(event.player, String(event.data.getString('to')))))

ServerEvents.tick(event => {
  stTicks++
  Object.keys(stThreads).forEach(uuid => stTry('thread', () => stStep(uuid)))
  if (stTicks % 10 !== 0) return
  stTry('forget', () => stForget())
  event.server.getPlayerList().getPlayers().forEach(player => stTry('walk', () => stWalk(player)))
})
