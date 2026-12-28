// Expedition Guild: the rules of 元素刃
//
// What it is, and the numbers: startup_scripts/eg_star_mark.js (blade). Stars,
// power and helpers (st...): eg_star_mark.js, which shares this scope.
// - Hold: mana burns away bit by bit up to half of the most the player can
//   have. A share, so more mana never makes it cheap. Letting go early costs
//   less and hits as much less.
// - Let go: two cuts. The second one plants a star in the biggest catch and
//   eats the 星痕 on it; the star bursts later, also when its bearer is dead.
// - Somebody in a robe stands still in front of a boss for this, so they are
//   hard to hurt while the blade is out.
// - Changing the item, dying or casting ends it; the mana is gone.

const SB = global.EG_STARMARK.blade
const SB_CLOCK = Java.loadClass('net.minecraft.world.item.Items').AMETHYST_SHARD     // the picture of eg_class_skill.js; its grey is the wait
const sbBlades = {}     // player uuid -> { player, chapter, ticks, free, cut, spent, budget }
const sbBlooms = []     // { player, mob, level, x, y, z, at, damage, stars }
const sbRest = {}       // player uuid -> tick from which it can be drawn again
let sbTicks = 0

function sbStart(player) {
  const uuid = String(player.getStringUuid())
  const chapter = stStaff(player)
  if (!chapter || sbBlades[uuid] || !player.isAlive() || player.isPassenger()) return
  const magic = ST_MAGIC.getPlayerMagicData(player)
  if (magic.isCasting()) return
  if (sbRest[uuid] && sbTicks < sbRest[uuid]) {
    player.setStatusMessage(Text.of(`元素刃還要 ${Math.ceil((sbRest[uuid] - sbTicks) / 20)} 秒`).gray())
    return
  }
  const budget = player.getAttributeTotalValue('irons_spellbooks:max_mana') * SB.mana
  if (magic.getMana() < budget) {
    player.setStatusMessage(Text.of('魔力不到一半，元素刃凝不起來').lightPurple())
    return
  }
  stSnap(uuid)
  sbBlades[uuid] = { player: player, chapter: chapter, ticks: 0, free: false, cut: -1, spent: 0, budget: budget }
  stTell(player, { op: 'blade' })
  stSound(player, 'egsf:element_blade.open', 1, 1)       // full at 1.3 s, as SB.charge
}

function sbCharge(blade) {
  const player = blade.player
  if (blade.ticks <= SB.charge) {
    const magic = ST_MAGIC.getPlayerMagicData(player)
    const bit = Math.min(magic.getMana(), blade.budget / SB.charge)
    blade.spent += bit
    magic.setMana(magic.getMana() - bit)
    ST_SEND.sendToPlayer(player, new ST_MANA(magic))
  }
  if (!(blade.free && blade.ticks >= SB.least) && blade.ticks < SB.charge + SB.keep) return
  blade.cut = 0
  sbHush(player)
  stTell(player, { op: 'cut' })
}

// It was let go early, or put away: the blade does not go on opening.
function sbHush(player) {
  player.getServer().runCommandSilent(`execute at ${player.getStringUuid()} run stopsound @a[distance=..40] player egsf:element_blade.open`)
}

// Everything in reach, before the player and at both sides, not behind.
function sbCaught(player) {
  const look = player.getLookAngle()
  const flat = Math.max(0.01, Math.sqrt(look.x() * look.x() + look.z() * look.z()))
  const found = []
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(SB.reach)).forEach(mob => {
    if (!stIsPrey(mob)) return
    const x = mob.getX() - player.getX()
    const z = mob.getZ() - player.getZ()
    const away = Math.sqrt(x * x + z * z)
    if (away - mob.getBbWidth() / 2 > SB.reach) return
    if (away > 1.5 + mob.getBbWidth() / 2 && (x * look.x() + z * look.z()) / flat < -0.2 * away) return
    if (player.hasLineOfSight(mob)) found.push(mob)
  })
  return found
}

function sbStars(player, mob) {
  const mark = stMarks[String(player.getStringUuid()) + ' ' + mob.getId()]
  return mark ? mark.stars : 0
}

function sbPlant(blade, caught, power) {
  const player = blade.player
  let best = caught[0]
  caught.forEach(mob => {
    const more = sbStars(player, mob) - sbStars(player, best)
    if (more > 0 || (more === 0 && mob.getMaxHealth() > best.getMaxHealth())) best = mob
  })
  const mark = stMarks[String(player.getStringUuid()) + ' ' + best.getId()]
  const stars = mark ? mark.stars : 0
  if (mark) {
    mark.stars = 0
    mark.full = false
    stShow(mark)
  }
  sbBlooms.push({ player: player, mob: best, level: best.level, x: best.getX(), y: best.getY() + best.getBbHeight() * 0.6, z: best.getZ(), at: sbTicks + SB.bloom, damage: power * (SB.boom + SB.star * stars), stars: stars })
  stTell(player, { op: 'seed', to: best.getId(), stars: stars })
  stSound(best, 'minecraft:block.amethyst_block.resonate', 1.2, 0.7)
}

function sbCut(blade, last) {
  const player = blade.player
  const power = stPower(player, blade.chapter) * blade.spent / blade.budget
  const caught = sbCaught(player)
  stSound(player, last ? 'egsf:element_blade.back' : 'egsf:element_blade.cut', 1, 1)
  if (caught.length === 0) return
  stSound(caught[0], 'egsf:element_blade.hit', 1, last ? 0.85 : 1)
  stTell(player, { op: 'struck', ids: caught.map(mob => mob.getId()).join(',') })
  caught.forEach(mob => {
    stHurt(player, mob, power * SB.cut)
    c6Take(player, mob)
  })
  if (last) sbPlant(blade, caught, power)
}

function sbEnd(uuid) {
  const blade = sbBlades[uuid]
  if (blade.cut < 0) sbHush(blade.player)
  delete sbBlades[uuid]
  sbRest[uuid] = sbTicks + SB.rest
  blade.player.getCooldowns().addCooldown(SB_CLOCK, SB.rest)
  stTell(blade.player, { op: 'sheathe' })
}

function sbStep(uuid) {
  const blade = sbBlades[uuid]
  const player = blade.player
  if (player.isRemoved() || !player.isAlive() || stStaff(player) !== blade.chapter) return sbEnd(uuid)
  if (blade.cut < 0 && ST_MAGIC.getPlayerMagicData(player).isCasting()) return sbEnd(uuid)
  if (blade.ticks % 10 === 0) player.potionEffects.add('minecraft:resistance', 15, 1, true, false)
  blade.ticks++
  if (blade.cut < 0) return sbCharge(blade)
  blade.cut++
  const cut = SB.cuts.indexOf(blade.cut)
  if (cut >= 0) sbCut(blade, cut === SB.cuts.length - 1)
  if (blade.cut >= SB.over) sbEnd(uuid)
}

// The star in the marked one goes off. True while it is still growing.
function sbBloom(bloom) {
  const mob = bloom.mob
  const there = mob.isAlive()
  if (there) {
    bloom.x = mob.getX()
    bloom.y = mob.getY() + mob.getBbHeight() * 0.6
    bloom.z = mob.getZ()
  }
  if (sbTicks < bloom.at) return true
  const player = bloom.player
  if (player.isRemoved() || String(player.level.dimension) !== String(bloom.level.dimension)) return false
  stTell(player, { op: 'boom', x: bloom.x, y: bloom.y, z: bloom.z, stars: bloom.stars, wide: mob.getBbWidth() })
  stSound(mob, 'minecraft:entity.firework_rocket.large_blast', 1.2, 0.8)
  stSound(mob, 'minecraft:entity.firework_rocket.twinkle', 1, 1.2)
  stSound(mob, 'minecraft:entity.generic.explode', 0.7, 1.4)
  stSound(mob, 'minecraft:block.amethyst_cluster.break', 1.4, 0.5)
  if (bloom.stars === ST.max) player.heal(ST.heal)
  const reach = SB.splashReach
  player.level.getEntitiesWithin(mob.getBoundingBox().inflate(reach)).forEach(other => {
    if (other.getId() !== mob.getId() && stIsPrey(other) && other.distanceToSqr(mob) < reach * reach) stHurt(player, other, bloom.damage * SB.splash)
  })
  if (there) stHurt(player, mob, bloom.damage)
  return false
}

function sbTick() {
  sbTicks++
  Object.keys(sbBlades).forEach(uuid => stTry('blade', () => sbStep(uuid)))
  for (let i = sbBlooms.length - 1; i >= 0; i--) {
    if (!sbBloom(sbBlooms[i])) sbBlooms.splice(i, 1)
  }
}

function sbAsk(player, down) {
  if (down) return sbStart(player)
  const blade = sbBlades[String(player.getStringUuid())]
  if (blade) blade.free = true
}

NetworkEvents.dataReceived('egsf_blade', event => stTry('blade ask', () => sbAsk(event.player, event.data.getBoolean('down'))))

ServerEvents.tick(event => stTry('blade tick', () => sbTick()))
