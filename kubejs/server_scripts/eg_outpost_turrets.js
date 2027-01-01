// Expedition Guild: the turrets of the outpost on the moon
//
// docs/design/12_EGSF_Chapter_Content.md §3 "守備戰" (Project Maintainer, 2026-12-30 and 2027-01-02).
//
// - Eight sockets in the floor (LZ_SPOTS), there once the power is back (grade p). The guild gives two turrets with it,
//   the others are made. A turret held to a socket is set up; an empty hand, sneaking, takes it out again. They stay after
//   a battle, and monsters do not hurt them: what can break is the power.
// - They shoot lasers, the two rails in turn: a straight line, at once, LZ_HIT every LZ_EVERY ticks, half of it for what
//   is large. A hit also slows: they hold monsters up, the players kill them. What a Gunner has marked comes first.
// - Every shot takes LZ_COST FE from the outpost's own battery (place.cell). Without it they hang their heads.
// - The panels on the roof fill that battery, day and night (LZ_SUN a second), and so do the starlight panels by the
//   terminal. An Arcanist who casts in the outpost while it is attacked gives it LZ_SPELL.
// - The coupler in the store (LZ_PLUG) fills what somebody holds: a capacitor, a jet suit. LZ_KEEP stays for the turrets.
//   No cables: nobody can lay any in here.
// - The store of the outpost (moRead) keeps turrets: for every socket 1 or 0, and cell.
//
// Models, pivot and muzzles: scripts/art/build_turret.py; the picture of it all: client_scripts/eg_outpost_turrets.js.
// Sources: Level#clip (Minecraft 1.20.1); ForgeCapabilities.ENERGY of a stack (forge 1.20.1-47.4.10), first use; marks: global.EG_WEAK_POINT (eg_weak_point_vulnerability.js).

const LZ_ITEM = 'egsf:outpost_turret'
const LZ_BASE = 'egsf:outpost_turret_base'
const LZ_SOCKET = 'egsf:turret_socket'
const LZ_SPOTS = [[-36, 4], [-24, 4], [-11, 3], [10, 3], [25, 4], [36, -4], [-6, 30], [6, 33]]
const LZ_GIFT = [1, 5]                  // which sockets the guild fills: by the air and by the power
const LZ_HIGH = 12.65 / 16              // of the axis the barrels lean on
const LZ_REACH = 18
const LZ_EVERY = 20
const LZ_HIT = 6
const LZ_LARGE = 100                    // whole health from which something is large
const LZ_COST = 200
const LZ_HOLDS = 200000
const LZ_SUN = { day: 800, night: 250 }
const LZ_SPELL = 1500
const LZ_PLUG = [36, 0, 2]
const LZ_PLUG_ID = 'egsf:power_coupler'
const LZ_KEEP = 50000
const LZ_ENERGY = Java.loadClass('net.minecraftforge.common.capabilities.ForgeCapabilities').ENERGY
const LZ_LEAN = [-25, 50]               // degrees
const LZ_SEEN = 64
const LZ_FOES = Java.loadClass('net.minecraft.world.entity.monster.Enemy')
const LZ_MOB = Java.loadClass('net.minecraft.world.entity.Mob')
const LZ_BOX = Java.loadClass('net.minecraft.world.phys.AABB')
const LZ_VEC = Java.loadClass('net.minecraft.world.phys.Vec3')
const LZ_CLIP = Java.loadClass('net.minecraft.world.level.ClipContext')
const lzGuns = LZ_SPOTS.map((spot, i) => ({ foe: null, ready: i * 3, side: 1 }))       // not all at once

function lzHas(place, i) { return !!place.turrets && place.turrets[i] === 1 }
function lzSpot(place, i, y) { return mtSpot(place, [LZ_SPOTS[i][0], y, LZ_SPOTS[i][1]]) }
function lzWhich(place, pos) { return LZ_SPOTS.findIndex((spot, i) => lzSpot(place, i, 0).getX() === pos.getX() && lzSpot(place, i, 0).getZ() === pos.getZ()) }

// ---- the blocks, as the store says
function lzSet(level, pos, id, on) {
  const block = level.getBlock(pos)
  if (String(block.id) !== id || String(block.properties.powered) !== String(on)) block.set(id, { powered: String(on) })
}

function lzDress(server, level, place) {
  if (!place.turrets) {
    place.turrets = LZ_SPOTS.map((spot, i) => LZ_GIFT.indexOf(i) >= 0 ? 1 : 0)
    place.cell = place.cell || LZ_KEEP
    moWrite(server, place)
  }
  const on = lzPowered(place)
  LZ_SPOTS.forEach((spot, i) => {
    const floor = lzSpot(place, i, -1)
    if (!level.hasChunk(floor.getX() >> 4, floor.getZ() >> 4)) return
    lzSet(level, floor, LZ_SOCKET, on)
    if (lzHas(place, i)) lzSet(level, floor.above(), LZ_BASE, on)
    else if (String(level.getBlock(floor.above()).id) === LZ_BASE) level.getBlock(floor.above()).set('minecraft:air')
  })
  const plug = level.getBlock(mtSpot(place, LZ_PLUG))
  if (String(plug.id) === 'minecraft:air') plug.set(LZ_PLUG_ID, { facing: 'west' })
}

// ---- power
function lzFill(server, level, place) {
  const room = LZ_HOLDS - (place.cell || 0)
  if (room <= 0 || place.dark) return
  let got = level.getDayTime() % 24000 < 12000 ? LZ_SUN.day : LZ_SUN.night
  mtPanels(level, place).forEach(pos => {
    const store = level.getBlockEntity(pos).getEnergyStorage()
    const take = Math.min(Number(store.getStoredEnergy()), room - got)
    if (take > 0) got += Number(store.internalExtract(take, false))
  })
  place.cell = Math.min(LZ_HOLDS, (place.cell || 0) + got)
  moWrite(server, place)
}

// An item takes only so much at a time (a capacitor 250 FE): again and again, until it is full.
// No const inside the loop: Rhino keeps its first value (VERIFIED_FORMATS.md).
function lzPour(store, spare) {
  let took = 0
  let more = 1
  for (let k = 0; k < 4000 && took < spare && more > 0; k++) {
    more = Number(store.receiveEnergy(spare - took, false))
    took += more
  }
  return took
}

function lzPlug(player, server, level) {
  const place = mtOpen(server)
  if (!place || !mtHas(place, 'p')) return
  const store = player.getMainHandItem().getCapability(LZ_ENERGY).orElse(null)
  if (!store || !store.canReceive()) return player.setStatusMessage(Text.gray(`前哨站的電池 ${Math.floor(place.cell / LZ_HOLDS * 100)}%。拿著電容器或能充電的裝備點它`))
  const spare = Math.floor(place.cell - LZ_KEEP)
  if (spare <= 0 || dfBusyNow()) return player.setStatusMessage(Text.gold(dfBusyNow() ? '現在的電要留給砲台' : '電池快空了，剩下的留給砲台'))
  const took = lzPour(store, spare)
  if (took <= 0) return player.setStatusMessage(Text.aqua('這個已經滿了'))
  place.cell -= took
  moWrite(server, place)
  const p = mtSpot(place, LZ_PLUG)
  server.runCommandSilent(`execute in ${MO_MOON} run playsound minecraft:block.respawn_anchor.charge block @a ${p.getX()} ${p.getY()} ${p.getZ()} 0.8 1.6`)
  player.setStatusMessage(Text.aqua(`充了 ${took} FE，電池還有 ${Math.floor(place.cell / LZ_HOLDS * 100)}%`))
}
BlockEvents.rightClicked(LZ_PLUG_ID, event => {
  if (event.hand !== 'MAIN_HAND') return
  moGuard('coupler', () => lzPlug(event.player, event.server, event.level))
  event.cancel()
})

function lzCast(event) {
  const player = event.getEntity()
  if (!player.isPlayer() || !dfBusyNow() || String(player.level.dimension) !== MO_MOON) return
  const place = mtOpen(player.getServer())
  if (!place || !mtHas(place, 'p') || place.dark || lzNear(player.level, place).filter(one => one === player).length === 0) return
  place.cell = Math.min(LZ_HOLDS, place.cell + LZ_SPELL)
  moWrite(player.getServer(), place)
}

function lzPowered(place) { return mtHas(place, 'p') && (place.cell || 0) >= LZ_COST && !place.dark }

// ---- hands
function lzClick(player, server, level, pos) {
  const place = mtOpen(server)
  const i = place && mtHas(place, 'p') ? lzWhich(place, pos) : -1
  if (i < 0) return
  const held = player.getMainHandItem()
  if (lzHas(place, i)) {
    if (!player.isShiftKeyDown() || !held.isEmpty()) return player.setStatusMessage(Text.aqua(lzPowered(place) ? `砲台正常，前哨站的電還有 ${Math.floor(place.cell)} FE。空手蹲下點可以拆下來` : '沒有電，砲台抬不起頭'))
    if (dfBusyNow()) return player.setStatusMessage(Text.gold('打完再拆！'))
    place.turrets[i] = 0
    player.give(Item.of(LZ_ITEM))
  } else {
    if (String(held.id) !== LZ_ITEM) return player.setStatusMessage(Text.gray('這是砲座。拿著前哨站砲台點它就能裝上去'))
    if (!level.getBlockState(lzSpot(place, i, 0)).isAir()) return player.setStatusMessage(Text.gold('上面有東西擋著'))
    place.turrets[i] = 1
    if (!player.isCreative()) held.shrink(1)
    player.addTag(MT_HELPED)
  }
  moWrite(server, place)
  mtSound(server, place, 'minecraft:block.beacon.activate', 0.01, 1)
  level.server.runCommandSilent(`execute in ${MO_MOON} run playsound minecraft:block.netherite_block.place block @a ${pos.getX()} ${pos.getY()} ${pos.getZ()} 1 1.3`)
  lzDress(server, level, place)
}
;[LZ_SOCKET, LZ_BASE].forEach(id => BlockEvents.rightClicked(id, event => {
  if (event.hand !== 'MAIN_HAND') return
  moGuard('turret', () => lzClick(event.player, event.server, event.level, event.block.pos))
  event.cancel()
}))

// ---- aiming
function lzEye(place, i) { const p = lzSpot(place, i, 0); return new LZ_VEC(p.getX() + 0.5, p.getY() + LZ_HIGH, p.getZ() + 0.5) }
function lzMiddle(foe) { return new LZ_VEC(foe.getX(), foe.getY() + foe.getBbHeight() * 0.55, foe.getZ()) }

function lzCan(level, eye, foe) {
  if (!foe || !foe.isAlive() || foe.level !== level) return false
  const at = lzMiddle(foe)
  const far = eye.distanceTo(at)
  const lean = Math.asin((at.y() - eye.y()) / Math.max(far, 0.01)) * 57.29578
  if (far > LZ_REACH || lean < LZ_LEAN[0] || lean > LZ_LEAN[1]) return false
  const from = eye.add(at.subtract(eye).normalize())      // outside the turret's own block, or that is all it sees
  const hit = level.clip(new LZ_CLIP(from, at, 'collider', 'none', foe))
  return String(hit.getType()) === 'MISS' || hit.getLocation().distanceTo(eye) > far - 0.8
}

function lzMarked(foe) { return !!global.EG_WEAK_POINT && global.EG_WEAK_POINT.get(foe) !== null && global.EG_WEAK_POINT.get(foe) !== undefined }

function lzChoose(level, place, i) {
  const eye = lzEye(place, i)
  const order = []                       // a plain array: sort on a Java list gives nothing back
  level.getEntitiesOfClass(LZ_MOB, new LZ_BOX(eye.x() - LZ_REACH, eye.y() - 8, eye.z() - LZ_REACH, eye.x() + LZ_REACH, eye.y() + 14, eye.z() + LZ_REACH)).forEach(mob => {
    if (mob instanceof LZ_FOES) order.push({ mob: mob, far: eye.distanceTo(lzMiddle(mob)) - (lzMarked(mob) ? 100 : 0) })
  })
  order.sort((a, b) => a.far - b.far)
  const best = order.find(one => lzCan(level, eye, one.mob))
  return best ? best.mob : null
}

function lzShoot(server, level, place, i) {
  const gun = lzGuns[i]
  const hard = gun.foe.getMaxHealth() >= LZ_LARGE ? LZ_HIT / 2 : LZ_HIT
  const at = lzMiddle(gun.foe)
  place.cell -= LZ_COST
  gun.side = -gun.side
  gun.foe.invulnerableTime = 0
  gun.foe.attack(level.damageSources().magic(), hard)
  gun.foe.potionEffects.add('minecraft:slowness', 30, 1, false, false)
  lzNear(level, place).forEach(player => { player.sendData('egsf_turret_shot', { i: i, side: gun.side, x: at.x(), y: at.y(), z: at.z() }) })
  const p = lzSpot(place, i, 0)
  server.runCommandSilent(`execute in ${MO_MOON} run playsound minecraft:block.amethyst_block.hit block @a ${p.getX()} ${p.getY() + 1} ${p.getZ()} 1.4 ${gun.side > 0 ? 1.7 : 1.9}`)
  server.runCommandSilent(`execute in ${MO_MOON} run playsound minecraft:entity.firework_rocket.blast block @a ${p.getX()} ${p.getY() + 1} ${p.getZ()} 0.5 1.9`)
}

// ---- what the clients need
function lzNear(level, place) { return level.getPlayers().filter(player => Math.abs(player.getX() - place.cx * 16 - 48) < LZ_SEEN && Math.abs(player.getZ() - place.cz * 16 - 48) < LZ_SEEN) }

function lzTell(level, place, on) {
  const near = lzNear(level, place)
  if (near.length === 0) return
  const guns = []
  LZ_SPOTS.forEach((spot, i) => { if (lzHas(place, i)) guns.push(lzWords(place, i, on)) })
  near.forEach(player => { player.sendData('egsf_turrets', { on: on, guns: guns.join(';') }) })
}

function lzWords(place, i, on) {
  const p = lzSpot(place, i, 0)
  const foe = on ? lzGuns[i].foe : null
  const at = foe ? lzMiddle(foe) : null
  return [i, p.getX(), p.getY(), p.getZ()].concat(at ? [at.x().toFixed(2), at.y().toFixed(2), at.z().toFixed(2)] : []).join(',')
}

function lzTick(server) {
  const level = server.getLevel(MO_MOON)
  const place = level ? mtOpen(server) : null
  if (!place || !mtHas(place, 'p')) return
  const now = server.getTickCount()
  const on = lzPowered(place)
  if (now % 20 === 0) {
    lzFill(server, level, place)
    lzDress(server, level, place)
  }
  if (lzNear(level, place).length === 0) return
  let shots = 0
  LZ_SPOTS.forEach((spot, i) => { if (lzHas(place, i) && on) shots += lzGun(server, level, place, i, now) })
  if (shots > 0) moWrite(server, place)
  lzTell(level, place, on)
}

function lzGun(server, level, place, i, now) {
  const gun = lzGuns[i]
  if (now % 20 === 0 || !lzCan(level, lzEye(place, i), gun.foe)) gun.foe = lzChoose(level, place, i)
  if (!gun.foe) { gun.ready = Math.max(gun.ready, now + 8); return 0 }          // it has to turn first
  if (now < gun.ready || place.cell < LZ_COST) return 0
  gun.ready = now + LZ_EVERY
  lzShoot(server, level, place, i)
  return 1
}

ServerEvents.tick(event => { if (event.server.getTickCount() % 4 === 0) moGuard('turrets', () => lzTick(event.server)) })

ISSEvents.spellOnCast(event => { moGuard('cast', () => lzCast(event)) })

ServerEvents.tags('block', event => { ['ftbchunks:interact_whitelist', 'ftbchunks:edit_whitelist'].forEach(tag => { event.add(tag, [LZ_SOCKET, LZ_BASE, LZ_PLUG_ID]) }) })
ServerEvents.recipes(event => {
  event.custom({
    type: 'create:mechanical_crafting', acceptMirrored: false, result: { item: LZ_ITEM },
    pattern: [' DAD ', 'DR RD', 'A P A', 'DR RD', ' DAD '],
    key: { D: { item: 'ad_astra:desh_ingot' }, A: { item: 'minecraft:amethyst_shard' }, R: { item: 'minecraft:redstone_block' }, P: { item: 'create:precision_mechanism' } }
  }).id(LZ_ITEM)
})
