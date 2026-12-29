// Expedition Guild: grade E of the outpost on the moon, and what the players do for it
//
// docs/design/12_EGSF_Chapter_Content.md §3 "前哨站". Materials and power are handed in at the
// terminal in the west room, by everybody on the server together; who clicks it once all of it
// is there starts the repair (eg_moon_outpost_repair.js). What is seen over the terminal:
// client_scripts/eg_moon_outpost_terminal.js.
//
// - The store of the outpost (moRead) keeps it: given, a number for every need; power, in FE;
//   grade: nothing, 'building' or 'e'. A server that stopped while building goes on.
// - Nobody may place blocks there, so a starlight panel held to the terminal is set up by this
//   on one of MT_PADS, outside by the wall (PADS in scripts/build_moon_outpost.py). The panels
//   are real; their power is taken from them here, the cable is laid already.
// - The basket in the greenhouse picks all that is ripe: a harvest by hand counts as breaking.
// - Tags for the quests: MT_HELPED for who handed anything in, MT_LIVES for who is there when
//   it stands, or comes later.
//
// Sources: CropBlock#isMaxAge, #getStateForAge, Block.getDrops (Minecraft 1.20.1, javap);
// sendData as in eg_rocket_stand.js; getEnergyStorage: SolarPanelBlockEntity (ad_astra
// 1.15.20, javap).

const MT_BLOCK = 'egsf:repair_terminal'
const MT_PANEL = 'egsf:starlight_panel'
const MT_AT = [-30, 0, -6]                       // all from the middle of the hall, as in the generator
const MT_PADS = [[-36, 0, -12], [-33, 0, -12], [-27, 0, -12], [-24, 0, -12]]
const MT_BEDS = { x: [-35, -25], y: 9, z: [-4, 4] }
const MT_HELPED = 'eg.outpost.helped'
const MT_LIVES = 'eg.outpost.e'
const MT_VIEW = 24
const MT_CROP = Java.loadClass('net.minecraft.world.level.block.CropBlock')
const MT_DROPS = Java.loadClass('net.minecraft.world.level.block.Block')
const mtClicked = {}

function mtSpot(place, at) { return new MO_POS(place.cx * 16 + 48 + at[0], place.y + at[1], place.cz * 16 + 48 + at[2]) }

function mtOpen(server) {
  const place = moRead(server)
  if (!place || place.step !== 'done') return null
  if (!place.given) place.given = global.EG_OUTPOST_NEEDS.map(() => 0)
  place.power = place.power || 0
  return place
}

function mtFull(place) { return global.EG_OUTPOST_NEEDS.every((need, i) => place.given[i] >= need.count) }
function mtReady(place) { return mtFull(place) && place.power >= global.EG_OUTPOST_POWER }

function mtAll(server, text) { server.getPlayers().forEach(player => { player.tell(text) }) }

function mtSound(server, place, sound, volume, pitch) {
  const p = mtSpot(place, MT_AT)
  server.runCommandSilent(`execute in ${MO_MOON} run playsound ${sound} block @a ${p.getX()} ${p.getY()} ${p.getZ()} ${volume} ${pitch}`)
}

// ---- power
function mtPanels(level, place) {
  return MT_PADS.map(at => mtSpot(place, at)).filter(pos => level.hasChunk(pos.getX() >> 4, pos.getZ() >> 4) && String(level.getBlock(pos).id) === MT_PANEL)
}

function mtCharge(level, place) {
  let got = 0
  mtPanels(level, place).forEach(pos => {
    const store = level.getBlockEntity(pos).getEnergyStorage()
    const take = Math.min(Number(store.getStoredEnergy()), global.EG_OUTPOST_POWER - place.power - got)
    if (take > 0) got += Number(store.internalExtract(take, false))
  })
  return got
}

// ---- at the terminal
function mtPutPanel(player, level, place) {
  const free = MT_PADS.map(at => mtSpot(place, at)).filter(pos => String(level.getBlock(pos).id) !== MT_PANEL)[0]
  if (!free) return player.setStatusMessage(Text.gold('外面的四個座都裝滿了。'))
  level.getBlock(free).set(MT_PANEL, { facing: 'north' })
  if (!player.isCreative()) player.getMainHandItem().shrink(1)
  player.addTag(MT_HELPED)
  mtSound(level.server, place, 'minecraft:block.beacon.activate', 0.7, 1.5)
  player.setStatusMessage(Text.aqua(`裝到牆外的座上了，現在有 ${mtPanels(level, place).length} 台在發電。`))
}

function mtHand(player, server, place) {
  const gave = []
  global.EG_OUTPOST_NEEDS.forEach((need, i) => {
    const take = Math.min(need.count - place.given[i], ccCount(player, need.item))
    if (take <= 0) return
    ccTake(player, need.item, take)
    place.given[i] += take
    gave.push(`${need.name} ${take}`)
  })
  if (gave.length === 0) return false
  moWrite(server, place)
  player.addTag(MT_HELPED)
  mtSound(server, place, 'minecraft:block.amethyst_block.chime', 1, 1.2)
  player.tell(`§b[修復終端]§r 收到：${gave.join('、')}`)
  return true
}

function mtMissing(place) {
  const list = global.EG_OUTPOST_NEEDS.map((need, i) => [need.name, need.count - place.given[i]]).filter(one => one[1] > 0).map(one => `${one[0]} ${one[1]}`)
  if (list.length > 0) return `還缺：${list.join('、')}`
  return `材料齊了，還在充電：${Math.floor(place.power / global.EG_OUTPOST_POWER * 100)}%。拿著星光板點終端，可以多裝幾台。`
}

function mtBegin(player, server, level, place) {
  place.grade = 'building'
  moWrite(server, place)
  mtAll(server, `§6[公會] ${player.username} 按下了前哨站的啟動鈕。`)
  mtSound(server, place, 'minecraft:block.beacon.power_select', 2, 0.7)
  mgAir(level, place, true)
  mgStart(server, level, place)
}

function mtClick(player, server, level) {
  const place = mtOpen(server)
  if (!place) return
  if (place.grade === 'building') return player.setStatusMessage(Text.aqua('修復中，別站在牆邊。'))
  if (String(player.getMainHandItem().id) === MT_PANEL) return mtPutPanel(player, level, place)
  if (place.grade === 'e') return player.setStatusMessage(Text.aqua('供氧正常，室內 20 度。可以把頭盔拿下來了。'))
  if (mtReady(place)) return mtBegin(player, server, level, place)
  if (!mtHand(player, server, place)) player.setStatusMessage(Text.gold(mtMissing(place)))
  else if (mtReady(place)) player.setStatusMessage(Text.gold('都齊了。再點一下，啟動。'))
  mtShow(server, level, place)
}

BlockEvents.rightClicked(MT_BLOCK, event => {
  if (event.hand !== 'MAIN_HAND') return
  const id = String(event.player.getStringUuid())
  const tick = event.server.getTickCount()
  if (!mtClicked[id] || tick - mtClicked[id] > 4) moGuard('terminal', () => mtClick(event.player, event.server, event.level))
  mtClicked[id] = tick
  event.cancel()
})

// ---- when it stands
function mtStands(server, level) {
  const place = mtOpen(server)
  place.grade = 'e'
  moWrite(server, place)
  mtSound(server, place, 'minecraft:ui.toast.challenge_complete', 2, 1)
  mtAll(server, '§b[星界局] 星音：「……等一下。訊號裡面，多了一種聲音。」')
  server.scheduleInTicks(60, () => { mtAll(server, '§b[星界局] 星音：「是風。你們那邊有風了。前哨站，E 級。我這就記下來。」') })
  mtShow(server, level, place)
}

function mtTags(player, place) {
  const dx = Math.abs(player.getX() - place.cx * 16 - 48)
  const dz = Math.abs(player.getZ() - place.cz * 16 - 48)
  if (place.grade === 'e' && dx < 44 && dz < 44 && !player.getTags().contains(MT_LIVES)) player.addTag(MT_LIVES)
}

// ---- what is told to those who are near
// The block itself: off, waiting for more, ready (otTerminalStates in the startup script).
function mtLook(level, place, p) {
  if (!level.hasChunk(p.getX() >> 4, p.getZ() >> 4)) return
  const block = level.getBlock(p)
  const lit = String(place.power > 0 || !!place.grade)
  const ready = String(!place.grade && mtReady(place))
  if (String(block.id) !== MT_BLOCK || String(block.properties.lit) === lit && String(block.properties.powered) === ready) return
  block.set(MT_BLOCK, { facing: String(block.properties.facing), lit: lit, powered: ready })
}

function mtShow(server, level, place) {
  const p = mtSpot(place, MT_AT)
  mtLook(level, place, p)
  const near = level.getPlayers().filter(player => Math.abs(player.getX() - p.getX()) < MT_VIEW && Math.abs(player.getZ() - p.getZ()) < MT_VIEW && Math.abs(player.getY() - p.getY()) < MT_VIEW)
  if (near.length === 0) return
  const data = { x: p.getX(), y: p.getY(), z: p.getZ(), given: place.given.join(','), power: Math.floor(place.power), panels: mtPanels(level, place).length, grade: place.grade || '' }
  near.forEach(player => { player.sendData('egsf_outpost', data) })
}

function mtTick(server) {
  const level = server.getLevel(MO_MOON)
  const place = level ? mtOpen(server) : null
  if (!place) return
  if (place.grade === 'building' && !mgJob) {
    mgAir(level, place, true)
    mgStart(server, level, place)
  }
  const got = place.grade ? 0 : mtCharge(level, place)
  if (got > 0) {
    place.power += got
    moWrite(server, place)
  }
  level.getPlayers().forEach(player => { mtTags(player, place) })
  mtShow(server, level, place)
}

ServerEvents.tick(event => { if (event.server.getTickCount() % 20 === 7) moGuard('terminal tick', () => mtTick(event.server)) })

// ---- the greenhouse
function mtPick(player, level, place) {
  const found = {}
  for (let x = MT_BEDS.x[0]; x <= MT_BEDS.x[1]; x++) for (let z = MT_BEDS.z[0]; z <= MT_BEDS.z[1]; z++) mtPickOne(level, mtSpot(place, [x, MT_BEDS.y, z]), found)
  const ids = Object.keys(found)
  if (ids.length === 0) return player.setStatusMessage(Text.gray('還沒有熟的。'))
  ids.forEach(id => { for (let left = found[id]; left > 0; left -= 64) player.give(Item.of(id, Math.min(64, left))) })
  mtSound(level.server, place, 'minecraft:item.crop.plant', 1, 0.8)
  player.setStatusMessage(Text.green(`收了 ${ids.map(id => `${Item.of(id).getHoverName().getString()} ${found[id]}`).join('、')}`))
}

function mtPickOne(level, pos, found) {
  const state = level.getBlockState(pos)
  const crop = state.getBlock()
  if (!(crop instanceof MT_CROP) || !crop.isMaxAge(state)) return
  MT_DROPS.getDrops(state, level, pos, null).forEach(drop => { found[String(drop.id)] = (found[String(drop.id)] || 0) + drop.getCount() })
  level.setBlock(pos, crop.getStateForAge(0), 2)
}

BlockEvents.rightClicked('egsf:harvest_basket', event => {
  if (event.hand !== 'MAIN_HAND') return
  const place = mtOpen(event.server)
  if (place) moGuard('basket', () => mtPick(event.player, event.level, place))
  event.cancel()
})

// A click with a block in the hand counts as placing, which the claim stops before it gets
// here. These three may be clicked with anything, and cannot be broken anyhow.
ServerEvents.tags('block', event => {
  ['ftbchunks:interact_whitelist', 'ftbchunks:edit_whitelist'].forEach(tag => { event.add(tag, [MT_BLOCK, 'egsf:harvest_basket', MO_CRATE]) })
})
