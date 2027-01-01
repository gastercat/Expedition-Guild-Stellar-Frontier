// Expedition Guild: the Harbinger, asleep in its circle on the moon, and the fight with it
//
// docs/design/12_EGSF_Chapter_Content.md §3 "先驅者與終章" (agreed with the Project Maintainer, 2027-01-02). The place:
// eg_harbinger_site.js. What needs a startup script: startup_scripts/eg_harbinger.js. What is seen of shield and lights:
// client_scripts/eg_harbinger.js.
//
// - It kneels in the middle, asleep, and nothing hurts it then. The first time it is woken with a Nether star, after that by
//   hand. Nobody left within HG_NEAR for HG_EMPTY seconds: it sleeps again, whole. Nothing is taken for that.
// - Its own limit of damage (22 a blow, 14 a second for everybody together) counts before armour, so armour only made blades and
//   arrows waste what the others could have used: it has none here, and HG_HEALTH instead of 390.
// - At HG_SHIELDS of its health it raises a shield: blows are worth a tenth (hgHurt). Four lights stand on every second stone;
//   each goes out at the first blow of a player. After HG_SINK seconds they come down, so a blade reaches them too.
// - All four out: it is stunned for HG_STUN ticks, and the limit gives way faster (HG_GIVES). Every spell cast within
//   HG_HELP blocks meanwhile adds HG_LONGER, up to HG_STUN_MOST.
// - A charge met with the raised tachi (agGuards, eg_astral_tachi.js) stuns it for HG_STAGGER, once in HG_AGAIN.
// - The lights are guardians without a mind, unseen: big enough for every arrow and spell, and the Harbinger does not
//   aim at their kind (tag harbinger_none_targets).
//
// Sources: The_Harbinger_Entity, LLibrary_Boss_Monster (damageBucket), AnimationHandler (L_Enders_Cataclysm 3.31,
// lionfishapi, javap), probed 2027-01-02.

const HG_KIND = 'cataclysm:the_harbinger'
const HG_TAG = 'egsf_harbinger'
const HG_LIGHT = 'egsf_harbinger_light'
const HG_HEALTH = 1500
const HG_NEAR = 60
const HG_EMPTY = 20
const HG_LEASH = 38
const HG_HIGH = 7                       // it follows whoever its blasts threw up, 13 blocks and more, out of the others' reach
const HG_SHIELDS = [0.5, 0.25]
const HG_LEFT = 0.1
const HG_TOP = 9.2                      // of the lights, over the ground
const HG_LOW = 1.3
const HG_SINK = 25
const HG_FALL = 60                      // ticks on the way down
const HG_STUN = 120
const HG_STUN_MOST = 200
const HG_LONGER = 20
const HG_HELP = 12
const HG_GIVES = 0.7                    // a tick more than its own 0.7
const HG_STAGGER = 40
const HG_AGAIN = 400
const HG_WAY = Java.loadClass('net.minecraft.world.phys.Vec3')
const HG_ARROWS = Java.loadClass('net.minecraft.world.entity.projectile.AbstractArrow')
const HG_MOVES = Java.loadClass('com.github.L_Ender.lionfishapi.server.animation.AnimationHandler').INSTANCE
const HG_CLASS = Java.loadClass('com.github.L_Ender.cataclysm.entity.AnimationMonster.BossMonsters.The_Harbinger_Entity')
const HG_STILL = Java.loadClass('com.github.L_Ender.lionfishapi.server.animation.IAnimatedEntity').NO_ANIMATION
let hgFight = null                      // { boss, site, tick, empty, used, shield: { lights, at }, stun, stunned, again }
let hgAsked = {}
let hgSaid = {}

// What is left of the limit of damage, from the class above its own. Only an entity gives the class itself to a script.
function hgBucket(boss) {
  const field = boss.getClass().getSuperclass().getDeclaredField('damageBucket')
  field.setAccessible(true)
  return field
}

function hgGuard(label, run) {
  try { return run() } catch (e) {
    if (!hgSaid[label]) console.error(`[eg_harbinger] ${label}: ${e}`)
    hgSaid[label] = true
    return null
  }
}

function hgHere(level, site) { return level.getPlayers().filter(p => Math.abs(p.getX() - site.x) < HG_NEAR && Math.abs(p.getZ() - site.z) < HG_NEAR) }
function hgFighters(level, site) { return hgHere(level, site).filter(p => p.isAlive() && !p.isSpectator()) }
function hgTell(level, site, text) { hgHere(level, site).forEach(p => { p.setStatusMessage(text) }) }

function hgSound(server, at, sound, volume, pitch) {
  server.runCommandSilent(`execute in ${MO_MOON} run playsound ${sound} hostile @a ${at[0].toFixed(1)} ${at[1].toFixed(1)} ${at[2].toFixed(1)} ${volume} ${pitch}`)
}

function hgTagged(level, site, tag) {
  const found = []
  level.getEntities().forEach(e => { if (e.getTags().contains(tag) && e.isAlive() && Math.abs(e.getX() - site.x) < 90 && Math.abs(e.getZ() - site.z) < 90) found.push(e) })
  return found
}

// ---- asleep
function hgSleep(level, site) {
  const boss = level.createEntity(HG_KIND)
  const yaw = Math.atan2(site.way[0], -site.way[1]) * 57.29578         // it looks along the way, to whoever comes
  boss.setPositionAndRotation(site.x + 0.5, site.y, site.z + 0.5, yaw, 0)
  boss.setYHeadRot(yaw)
  boss.setYBodyRot(yaw)
  boss.setIsAct(false)
  boss.addTag(HG_TAG)
  boss.setPersistenceRequired()
  boss.setMaxHealth(HG_HEALTH)
  boss.setHealth(HG_HEALTH)
  boss.setAttributeBaseValue('minecraft:generic.armor', 0)
  boss.spawn()
}

// One of it, asleep, as long as there is no fight. Awake without a fight: the server stopped in the middle of one.
function hgKeep(level, site) {
  if (hgFight || site.won || !hxReady(level, site) || !level.areEntitiesLoaded(NPC_CHUNK.asLong(site.x >> 4, site.z >> 4))) return
  const all = hgTagged(level, site, HG_TAG)
  all.filter((one, i) => i > 0 || one.getIsAct()).forEach(one => { one.discard() })
  hgTagged(level, site, HG_LIGHT).forEach(one => { one.discard() })
  if (all.length === 0 || all[0].getIsAct()) hgSleep(level, site)
}

// True when the click was for it. The star is taken once for the whole server.
function hgWake(player, boss) {
  if (!boss.getTags().contains(HG_TAG) || boss.getIsAct() || hgFight) return boss.getTags().contains(HG_TAG)
  const server = player.getServer()
  const site = hxRead(server)
  const id = String(player.getStringUuid())
  const star = String(player.getMainHandItem().id) === 'minecraft:nether_star'
  if (!site.woken && !star) return player.setStatusMessage(Text.gray('胸口的座位是空的，大小剛好放一顆地獄之星。')) || true
  const now = server.getTickCount()
  if (!hgAsked[id] || now - hgAsked[id] > 200) {
    hgAsked[id] = now
    player.setStatusMessage(Text.gold(site.woken ? '再點一次，叫醒牠。' : '再點一次，把地獄之星放進去。'))
    return true
  }
  if (now - hgAsked[id] < 8) return true                                       // one click may come twice
  if (!site.woken && !player.isCreative()) player.getMainHandItem().shrink(1)
  site.woken = true
  hxWrite(server, site)
  hgBegin(server, boss, site)
  return true
}

function hgBegin(server, boss, site) {
  boss.setHealth(boss.getMaxHealth())
  boss.setIsAct(true)
  hgFight = { boss: boss, bucket: hgBucket(boss), site: site, tick: 0, empty: 0, used: 0, shield: null, stun: 0, stunned: 0, again: 0 }
  hgSound(server, [site.x, site.y + 2, site.z], 'minecraft:block.beacon.power_select', 4, 0.5)
  hgFighters(boss.level, site).forEach(player => { hrWakes(player) })            // eg_harbinger_story.js
}

// ---- the shield and its lights
function hgRaise(fight) {
  const level = fight.boss.level
  const lights = HX_STONES.filter((spot, i) => i % 2 === fight.used % 2).map(spot => hgLight(level, fight.site, spot))
  fight.used++
  fight.shield = { lights: lights, at: fight.tick }
  hgSound(fight.boss.getServer(), [fight.site.x, fight.site.y + 3, fight.site.z], 'minecraft:block.beacon.activate', 4, 0.6)
  hgTell(level, fight.site, Text.red('牠張開護盾了！打掉石柱上的四顆光球'))
}

function hgLight(level, site, spot) {
  const light = level.createEntity('minecraft:guardian')
  light.setPosition(site.x + spot[0] + 0.5, site.y + HG_TOP - 0.42, site.z + spot[1] + 0.5)
  light.mergeNbt('{NoAI:1b,NoGravity:1b,Silent:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty"}')
  light.addTag(HG_LIGHT)
  light.setInvisible(true)
  light.spawn()
  return light
}

function hgSink(fight) {
  const age = fight.tick - fight.shield.at - HG_SINK * 20
  if (age < 0 || age > HG_FALL) return
  if (age === 0) hgTell(fight.boss.level, fight.site, Text.gold('光球往下沉了，走過去就打得到'))
  const y = fight.site.y - 0.42 + HG_TOP + (HG_LOW - HG_TOP) * age / HG_FALL
  fight.shield.lights.forEach(light => { hgOut(light, fight.site, age / HG_FALL, y) })
}

// Down in front of the stone, not in it.
function hgOut(light, site, k, y) {
  const dx = light.getX() - site.x - 0.5, dz = light.getZ() - site.z - 0.5
  const far = Math.sqrt(dx * dx + dz * dz)
  const want = HX_RING - 3 * k
  light.setPos(site.x + 0.5 + dx / far * want, y, site.z + 0.5 + dz / far * want)
}

// A blow on a light. Only those of players count.
function hgBroken(light, source) {
  const by = source.getActual()
  if (!hgFight || !hgFight.shield || !by || !by.isPlayer()) return
  const at = [light.getX(), light.getY() + 0.4, light.getZ()]
  hgFight.shield.lights = hgFight.shield.lights.filter(one => one !== light && one.isAlive())
  light.discard()
  const server = hgFight.boss.getServer()
  hgSound(server, at, 'minecraft:block.amethyst_cluster.break', 3, 0.7)
  hgSound(server, at, 'minecraft:entity.player.levelup', 1, 1.6)
  server.runCommandSilent(`execute in ${MO_MOON} run particle minecraft:electric_spark ${at[0]} ${at[1]} ${at[2]} 0.4 0.4 0.4 0.6 60 force`)
  const left = hgFight.shield.lights.length
  if (left > 0) return hgTell(hgFight.boss.level, hgFight.site, Text.aqua(`還有 ${left} 顆`))
  hgFight.shield = null
  hgStun(hgFight, HG_STUN)
  hgTell(hgFight.boss.level, hgFight.site, Text.green('護盾破了！牠動不了，快打！'))
}

// ---- stunned
function hgStun(fight, ticks) {
  fight.stun = Math.max(fight.stun, ticks)
  fight.stunned = 0
  hgSound(fight.boss.getServer(), [fight.boss.getX(), fight.boss.getY(), fight.boss.getZ()], 'minecraft:block.beacon.deactivate', 4, 0.7)
}

function hgStunned(fight) {
  const boss = fight.boss
  fight.stun--
  fight.stunned++
  if (boss.getAnimation() !== HG_CLASS.STUN_ANIAMATION || boss.getAnimationTick() > 98) {
    boss.setIsCharge(false)
    HG_MOVES.sendAnimationMessage(boss, HG_CLASS.STUN_ANIAMATION)
  }
  fight.bucket.setFloat(boss, Math.max(0, fight.bucket.getFloat(boss) - HG_GIVES))
  if (fight.stun <= 0) HG_MOVES.sendAnimationMessage(boss, HG_STILL)
}

function hgCast(event) {
  const player = event.getEntity()
  if (!hgFight || hgFight.stun <= 0 || !player.isPlayer() || player.level !== hgFight.boss.level || player.distanceToEntity(hgFight.boss) > HG_HELP) return
  const more = Math.min(HG_LONGER, HG_STUN_MOST - hgFight.stun - hgFight.stunned)
  if (more <= 0) return
  hgFight.stun += more
  player.setStatusMessage(Text.lightPurple('法術絆住牠了'))
}

// From eg_astral_tachi.js: a blow that the raised tachi met.
function hgMet(player, source) {
  const by = source.getActual()
  if (!hgFight || by !== hgFight.boss || !by.getIsCharge() || hgFight.tick < hgFight.again || hgFight.shield) return
  hgFight.again = hgFight.tick + HG_AGAIN
  hgStun(hgFight, HG_STAGGER)
  player.setStatusMessage(Text.aqua('你把牠的衝撞架住了！'))
}

// ---- what the startup script asks
global.EG_HARBINGER_HURT = function (event) { if (hgFight && hgFight.shield && event.getEntity() === hgFight.boss) event.setAmount(event.getAmount() * HG_LEFT) }

// True when the arrow was used up here.
global.EG_HARBINGER_ARROW = function (event) {
  const arrow = event.getProjectile()
  const hit = event.getRayTraceResult()
  if (!(arrow instanceof HG_ARROWS) || String(hit.getType()) !== 'ENTITY' || !hgFight || hit.getEntity() !== hgFight.boss || !hgFight.boss.isPowered()) return false
  const by = arrow.getOwner()
  if (!by || !by.isPlayer()) return false
  const hard = Math.ceil(arrow.getDeltaMovement().length() * arrow.getBaseDamage()) * (arrow.isCritArrow() ? 1.25 : 1)
  hgFight.boss.attack(by.damageSources().thrown(by, by), hard)
  arrow.discard()
  return true
}

// ---- its course
function hgStep(server, fight) {
  const boss = fight.boss
  fight.tick++
  if (!boss.isAlive() || boss.isRemoved()) return boss.isRemoved() ? hgEnd(server, fight) : null
  const share = boss.getHealth() / boss.getMaxHealth()
  if (!fight.shield && fight.stun <= 0 && fight.used < HG_SHIELDS.length && share <= HG_SHIELDS[fight.used]) hgRaise(fight)
  if (fight.shield) hgSink(fight)
  if (fight.stun > 0) hgStunned(fight)
  if (boss.getY() > fight.site.y + HG_HIGH) boss.setDeltaMovement(new HG_WAY(boss.getDeltaMovement().x(), -0.35, boss.getDeltaMovement().z()))
  if (fight.tick % 5 === 0) hgShow(fight)
  if (fight.tick % 20 === 0) hgSecond(server, fight)
}

function hgSecond(server, fight) {
  const site = fight.site, boss = fight.boss
  fight.empty = hgFighters(boss.level, site).length > 0 ? 0 : fight.empty + 1
  if (fight.empty >= HG_EMPTY) return hgEnd(server, fight)
  const dx = boss.getX() - site.x, dz = boss.getZ() - site.z
  if (dx * dx + dz * dz > HG_LEASH * HG_LEASH || boss.getY() < site.y - 12) boss.setPos(site.x + 0.5, site.y + 3, site.z + 0.5)
  // somebody burst a light without a blow of a player: it still has to be gone
  if (fight.shield && fight.shield.lights.every(light => !light.isAlive())) {
    fight.shield = null
    hgStun(fight, HG_STUN)
  }
}

function hgClear(level, site) {
  hgTagged(level, site, HG_LIGHT).forEach(light => { light.discard() })
  level.getPlayers().forEach(player => { player.sendData('egsf_harbinger', { boss: -1, lights: '', stun: false }) })
}

// Nobody is left: asleep again (hgKeep).
function hgEnd(server, fight) {
  hgFight = null
  hgClear(fight.boss.level, fight.site)
  if (!fight.boss.isRemoved()) fight.boss.discard()
  server.getPlayers().forEach(player => { if (player.getTags().contains(HG_TAG + '_fought')) player.tell('§7先驅者回到石圈中間，又睡著了。') })
}

function hgShow(fight) {
  const lights = fight.shield ? fight.shield.lights.map(light => `${light.getX().toFixed(2)},${(light.getY() + 0.42).toFixed(2)},${light.getZ().toFixed(2)}`).join(';') : ''
  hgHere(fight.boss.level, fight.site).forEach(player => {
    player.sendData('egsf_harbinger', { boss: fight.boss.getId(), lights: lights, stun: fight.stun > 0 })
    if (!player.getTags().contains(HG_TAG + '_fought')) player.addTag(HG_TAG + '_fought')
  })
}

function hgWon(event) {
  const boss = event.entity
  if (!boss.getTags().contains(HG_TAG)) return
  const server = boss.getServer()
  const site = hxRead(server)
  site.won = true
  site.fell = Date.now()
  hxWrite(server, site)
  hrFell(server, hgHere(boss.level, site).filter(player => !player.isSpectator()))
  hgClear(boss.level, site)
  hgFight = null
}

function hgEvery(server) {
  if (hgFight) return hgStep(server, hgFight)
  if (server.getTickCount() % 20 !== 9) return
  const level = server.getLevel(MO_MOON)
  const site = level ? hxRead(server) : null
  if (site && site.step === 'done') hgKeep(level, site)
}

ServerEvents.tick(event => { hgGuard('tick', () => hgEvery(event.server)) })
EntityEvents.death(HG_KIND, event => { hgGuard('won', () => hgWon(event)) })
EntityEvents.hurt('minecraft:guardian', event => {
  if (!event.entity.getTags().contains(HG_LIGHT)) return
  hgGuard('light', () => hgBroken(event.entity, event.source))
  event.cancel()
})
ISSEvents.spellOnCast(event => { hgGuard('cast', () => hgCast(event)) })
ItemEvents.entityInteracted(event => {
  if (String(event.target.getType()) !== HG_KIND) return
  const ours = String(event.hand) !== 'MAIN_HAND' ? event.target.getTags().contains(HG_TAG) : hgGuard('wake', () => hgWake(event.player, event.target))
  if (ours) event.cancel()
})

ServerEvents.tags('entity_type', event => {
  event.add('ad_astra:can_survive_in_space', [HG_KIND, 'minecraft:guardian'])
  event.add('cataclysm:harbinger_none_targets', 'minecraft:guardian')
})
