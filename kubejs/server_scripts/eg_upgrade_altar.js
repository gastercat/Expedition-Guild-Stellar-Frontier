// Expedition Guild: the show on the upgrade altar
//
// Project Maintainer, 2026-12-28: the old piece rises over the altar, the
// materials circle it and go into it, and the new one is there. It grows with
// the chapters, so that Chapter 5 still feels like something:
//   3  a short one, one ring
//   4  a second ring
//   5  the four crystals burn and a column of light goes up
//   6  the same in the colour of the dragonsteel
//
// Materials and gear have changed hands before this starts (foRaise in
// eg_forge_orders.js), so it can be left or cut off at any moment. Sneaking
// leaves it out. While somebody's show is on, another player's piece is done
// without one.
//
// What is seen is drawn by client_scripts/eg_upgrade_altar.js for everybody
// within UA_SHOW.range (egsf_altar_scene). The sounds are played here.
//
// Sources: scheduleInTicks (bospLater) and bospCommand: eg_boss_spells.js.
// sendData: eg_guild_repair.js. The block's recipe is like those of the
// counters (eg_guild_npc.js); the first altar comes from a quest of Chapter 3.

const UA_SHOW = {
  range: 32,
  3: { ticks: 78, merge: 40 },
  4: { ticks: 90, merge: 48 },
  5: { ticks: 112, merge: 62 },
  6: { ticks: 112, merge: 62 }
}
const UA_COLOURS = { 3: [0.45, 1, 0.72], 4: [0.74, 0.42, 1], 5: [1, 0.72, 0.32] }
const UA_STEEL = {
  'iceandfire:dragonsteel_fire_ingot': [1, 0.45, 0.2],
  'iceandfire:dragonsteel_ice_ingot': [0.5, 0.88, 1],
  'iceandfire:dragonsteel_lightning_ingot': [0.7, 0.4, 1]
}
const uaBusy = {}                   // altar key -> tick its show ends

function uaColour(chapter, way) {
  return way.reduce((found, need) => UA_STEEL[need.any[0][0]] || found, UA_COLOURS[chapter] || UA_COLOURS[5])
}

// What comes out: a new form if it learned one, the raised weapon, or the new piece.
function uaResult(player, order) {
  const job = order.job ? VQ_JOBS[order.job] : null
  return job && !job.learn ? foLook(vgWeapon(player)) : order.icon
}

function uaChapter(order) {
  return Number(order.chapter.replace(/\D/g, ''))
}

// Ticks until the new piece has been seen for a while, 0 when there is no show.
function uaWait(player, key, order) {
  if (player.isShiftKeyDown() || (uaBusy[key] || 0) > player.getServer().getTickCount()) return 0
  return (UA_SHOW[uaChapter(order)] || UA_SHOW[5]).ticks - 14
}

// before: [id, tag] of the old piece. way: what was paid. wait: from uaWait.
function uaPerform(player, key, order, before, way, wait) {
  const server = player.getServer()
  const now = server.getTickCount()
  const place = npcPlace(server, key)
  const chapter = uaChapter(order)
  const show = UA_SHOW[chapter] || UA_SHOW[5]
  if (!wait) return uaSound(place, 'minecraft:block.beacon.power_select', 0.7, 1.4)
  uaBusy[key] = now + show.ticks
  const front = NPC_SIDES[String(place.level.getBlock(place.x, place.y, place.z).properties.facing)] || NPC_SIDES.north
  const data = {
    id: player.getId(), x: place.x, y: place.y, z: place.z, dx: front[0], dz: front[1],
    show: JSON.stringify({ ticks: show.ticks, merge: show.merge, level: chapter, colour: uaColour(chapter, way), before: before, after: uaResult(player, order),
      gifts: way.slice(1).filter(need => !need.keep).map(need => [need.any[0][0], need.any[0][1], need.count]) })
  }
  place.level.getPlayers().forEach(other => {
    if (other.distanceToSqr(player) < UA_SHOW.range * UA_SHOW.range) other.sendData('egsf_altar_scene', data)
  })
  uaSounds(player, place, show, chapter)
}

function uaSounds(player, place, show, chapter) {
  uaSound(place, 'minecraft:block.beacon.activate', 0.6, 1.5)
  for (let i = 0; i < 6; i++) {
    let at = 10 + Math.round((show.merge - 14) * i / 5)
    let pitch = 0.7 + i * 0.16
    bospLater(player, at, () => uaSound(place, 'minecraft:block.amethyst_block.chime', 1.1, pitch))
  }
  bospLater(player, show.merge, () => {
    uaSound(place, 'minecraft:block.end_portal_frame.fill', 1, 0.8)
    uaSound(place, 'minecraft:block.anvil.land', 0.25, 1.5)
    if (chapter >= 4) uaSound(place, 'minecraft:block.amethyst_cluster.break', 1, 0.6)
    if (chapter >= 5) uaSound(place, 'minecraft:block.bell.resonate', 0.9, 1.2)
  })
  bospLater(player, show.merge + 6, () => uaSound(place, 'minecraft:block.beacon.power_select', 0.7, 1.4))
}

function uaSound(place, name, loud, pitch) {
  bospCommand(place.level, place.x + 0.5, place.y + 1, place.z + 0.5, `playsound ${name} block @a[distance=..20] ~ ~ ~ ${loud} ${pitch.toFixed(2)}`)
}

ServerEvents.recipes(event => {
  event.shaped('egsf:guild_upgrade_altar', ['ASA', 'GTG', 'DDD'], {
    A: 'minecraft:amethyst_shard', S: 'minecraft:lapis_block', G: 'minecraft:gold_ingot', T: 'minecraft:smithing_table', D: 'minecraft:polished_deepslate'
  }).id('egsf:guild_upgrade_altar')
})
