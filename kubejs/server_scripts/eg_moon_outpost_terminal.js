// Expedition Guild: grades E and D of the outpost, and its power, on the moon, and what the players do for them
//
// docs/design/12_EGSF_Chapter_Content.md §3 "前哨站". Materials and power are handed in at the
// terminal in the west room, by everybody on the server together; who clicks it once all of it
// is there starts the repair (eg_moon_outpost_repair.js). What is seen over the terminal:
// client_scripts/eg_moon_outpost_terminal.js.
//
// - The store of the outpost (moRead) keeps it: given, a number for every need; power, in FE;
//   grade: nothing, 'building' (to E), 'e', 'd' or 'p' (in this order, mtHas). next: 'p' while the
//   power is being repaired: the grade stays, so nobody loses the air. A server that stopped while
//   building goes on. for: which work given and power belong to.
// - Between E and D the outpost has to be held (eg_moon_defence.js): the store then has won, and
//   the terminal takes what the alarm tower needs. Clicked before that, it calls them.
// - The power (p) is the solar panels and the store in the east, between D and C: the second
//   battle needs it (docs/design/12 §3). Same way as E, with a plan of its own.
// - Once the second battle is held, the sphere (c) the same way. The grade is c only when its core is in
//   (eg_orrery.js): until then the store has sphere.
// - Grade D is three blocks (MT_TOWER), set at once. Its bell starts a fight whenever wanted.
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
const MT_ALARM = 'eg.outpost.d'
const MT_POWERED = 'eg.outpost.p'
const MT_GRADES = ['e', 'd', 'p', 'c']
const MT_BELL = 'egsf:alarm_bell'
const MT_TOWER = [[[4, 0, 36], MT_BELL, { facing: 'west' }], [[0, 16, 38], 'minecraft:red_stained_glass', {}], [[0, 18, 38], 'egsf:alarm_beacon', {}]]
const MT_VIEW = 24
const MT_LAMP = 200
const MT_CROP = Java.loadClass('net.minecraft.world.level.block.CropBlock')
const MT_DROPS = Java.loadClass('net.minecraft.world.level.block.Block')
const mtClicked = {}

function mtSpot(place, at) { return new MO_POS(place.cx * 16 + 48 + at[0], place.y + at[1], place.cz * 16 + 48 + at[2]) }

function mtOpen(server) {
  const place = moRead(server)
  if (!place || place.step !== 'done') return null
  const work = mtWork(place)
  if (place.for && place.for !== work || !place.for && (work === 'p' || work === 'c')) {       // the store of 2026 has no for
    place.given = null
    place.power = 0
  }
  place.for = work
  if (!place.given) place.given = mtNeeds(place).map(() => 0)
  place.power = place.power || 0
  return place
}

// Whether the outpost is at this grade or past it.
function mtHas(place, grade) { return !!place && MT_GRADES.indexOf(place.grade) >= MT_GRADES.indexOf(grade) }

// What is being worked for: 'e', 'd', 'p' or nothing.
function mtWork(place) { return !place.grade ? 'e' : place.grade === 'e' && place.won ? 'd' : place.grade === 'd' && !place.next ? 'p' : place.grade === 'p' && place.held && !place.sphere && !place.next ? 'c' : '' }
function mtNeeds(place) { return mtWork(place) ? global.EG_OUTPOST_WORKS[mtWork(place)].needs : [] }
function mtPower(place) { return mtWork(place) ? global.EG_OUTPOST_WORKS[mtWork(place)].power : 1 }
function mtFull(place) { return mtNeeds(place).every((need, i) => place.given[i] >= need.count) }
function mtReady(place) { return mtWork(place) !== '' && mtFull(place) && place.power >= mtPower(place) }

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
    const take = Math.min(Number(store.getStoredEnergy()), mtPower(place) - place.power - got)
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
  mtNeeds(place).forEach((need, i) => {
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
  const list = mtNeeds(place).map((need, i) => [need.name, need.count - place.given[i]]).filter(one => one[1] > 0).map(one => `${one[0]} ${one[1]}`)
  if (list.length > 0) return `還缺：${list.join('、')}`
  return `材料齊了，還在充電：${Math.floor(place.power / mtPower(place) * 100)}%。拿著星光板點終端，可以多裝幾台。`
}

function mtBegin(player, server, level, place) {
  place.grade = 'building'
  moWrite(server, place)
  mtAll(server, `§6[公會] ${player.username} 按下了前哨站的啟動鈕。`)
  mtSound(server, place, 'minecraft:block.beacon.power_select', 2, 0.7)
  mgAir(level, place, true)
  mgStart(server, level, place, 'e')
}

function mtWire(player, server, level, place) {
  place.next = 'p'
  moWrite(server, place)
  mtAll(server, `§6[公會] ${player.username} 接上了前哨站的主電纜。`)
  mtSound(server, place, 'minecraft:block.beacon.power_select', 2, 0.9)
  mgAir(level, place, true)
  mgStart(server, level, place, 'p')
}

function mtRings(player, server, level, place) {
  place.next = 'c'
  moWrite(server, place)
  mtAll(server, `§6[公會] ${player.username} 把星象儀的環扶了起來。`)
  mtSound(server, place, 'minecraft:block.beacon.power_select', 2, 1.1)
  mgAir(level, place, true)
  mgStart(server, level, place, 'c')
}

// The outpost is up, but was not held yet. Twice, because the first click may only be curious.
const mtAsked = {}
function mtCall(player, server, level, place) {
  const id = String(player.getStringUuid())
  const now = server.getTickCount()
  if (mtAsked[id] && now - mtAsked[id] < 200) return dfBegin(server, level, place)
  mtAsked[id] = now
  player.setStatusMessage(Text.gold(mtHas(place, 'p') ? '它們這次會分三邊來：供氧、電力、警報。裝好砲台了嗎？再點一次，一分鐘後開始。' : '供氧正常。外面有動靜，準備好守備戰了嗎？再點一次，一分鐘後開始。'))
}

function mtTower(player, server, level, place) {
  place.grade = 'd'
  moWrite(server, place)
  MT_TOWER.forEach(one => { level.getBlock(mtSpot(place, one[0])).set(one[1], one[2]) })
  mtAll(server, `§6[公會] ${player.username} 接通了前哨站的警報塔。`)
  mtSound(server, place, 'minecraft:ui.toast.challenge_complete', 2, 1)
  server.scheduleInTicks(40, () => { asSayAll(server, 'smile', '畫面……有了！看得到嗎？我看得到你們。') })
  server.scheduleInTicks(200, () => { asSayAll(server, 'smile', '前哨站，D 級。正門那口鐘接好了，想練習的時候就敲它。') })
  mtShow(server, level, place)
}

function mtClick(player, server, level) {
  const place = mtOpen(server)
  if (!place) return
  if (place.grade === 'building' || place.next) return player.setStatusMessage(Text.aqua('修復中，別站在牆邊。'))
  if (String(player.getMainHandItem().id) === MT_PANEL) return mtPutPanel(player, level, place)
  if (dfBusyNow()) return player.setStatusMessage(Text.gold('先守住它！'))
  if (place.grade === 'p' && !place.held) return mtCall(player, server, level, place)
  if (place.sphere && !mtHas(place, 'c')) return player.setStatusMessage(Text.gold('環都扶正了，最裡面還缺一顆核心。去東邊倉庫的燃料箱找找看。'))
  if (mtHas(place, 'c')) return player.setStatusMessage(Text.aqua('每一台都正常。想再守一次，去正門敲鐘。'))
  if (place.grade === 'e' && !place.won) return mtCall(player, server, level, place)
  if (mtReady(place)) return ({ e: mtBegin, d: mtTower, p: mtWire, c: mtRings })[mtWork(place)](player, server, level, place)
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
function mtStands(server, level, grade) {
  const place = mtOpen(server)
  if (grade === 'p') return mtLights(server, level, place)
  if (grade === 'c') return oyStands(server, level, place)
  place.grade = 'e'
  moWrite(server, place)
  mtSound(server, place, 'minecraft:ui.toast.challenge_complete', 2, 1)
  asSayAll(server, 'heard', '……等一下。訊號裡面，多了一種聲音。')
  server.scheduleInTicks(100, () => { asSayAll(server, 'smile', '是風。你們那邊有風了。前哨站，E 級。我這就記下來。') })
  mtShow(server, level, place)
}

function mtLights(server, level, place) {
  place.grade = 'p'
  place.next = null
  moWrite(server, place)
  mtSound(server, place, 'minecraft:ui.toast.challenge_complete', 2, 1)
  asSayAll(server, 'heard', '嗡——……聽到了嗎？這次不是訊號，是電。')
  server.scheduleInTicks(120, () => { asSayAll(server, '', '不過，外面那些腳步聲停了一下。……它們好像也聽到了。') })
  mtShow(server, level, place)
}

function mtTag(player, tag) { if (!player.getTags().contains(tag)) player.addTag(tag) }

function mtTags(player, place) {
  const dx = Math.abs(player.getX() - place.cx * 16 - 48)
  const dz = Math.abs(player.getZ() - place.cz * 16 - 48)
  if (dx > 44 || dz > 44) return
  if (mtHas(place, 'e')) mtTag(player, MT_LIVES)
  if (place.won) mtTag(player, DF_WON)
  if (mtHas(place, 'd')) mtTag(player, MT_ALARM)
  if (mtHas(place, 'p')) mtTag(player, MT_POWERED)
  if (place.held) mtTag(player, DF_HELD)
  if (mtHas(place, 'c')) mtTag(player, OY_LIT)
  if (place.seiin) oyStage(player, OY_HERE)
}

// ---- what is told to those who are near
// The block itself: off, waiting for more, ready (otTerminalStates in the startup script).
function mtLook(level, place, p) {
  if (!level.hasChunk(p.getX() >> 4, p.getZ() >> 4)) return
  const block = level.getBlock(p)
  const lit = String(place.power > 0 || !!place.grade)
  const ready = String(mtReady(place))
  if (String(block.id) !== MT_BLOCK || String(block.properties.lit) === lit && String(block.properties.powered) === ready) return
  block.set(MT_BLOCK, { facing: String(block.properties.facing), lit: lit, powered: ready })
}

function mtShow(server, level, place) {
  const p = mtSpot(place, MT_AT)
  mtLook(level, place, p)
  const near = level.getPlayers().filter(player => Math.abs(player.getX() - p.getX()) < MT_VIEW && Math.abs(player.getZ() - p.getZ()) < MT_VIEW && Math.abs(player.getY() - p.getY()) < MT_VIEW)
  if (near.length === 0) return
  const data = { x: p.getX(), y: p.getY(), z: p.getZ(), given: place.given.join(','), power: Math.floor(place.power), panels: mtPanels(level, place).length, grade: place.next ? 'building' : place.grade || '', work: mtWork(place), fight: dfBusyNow(), held: !!place.held, sphere: !!place.sphere, cell: Math.floor((place.cell || 0) / LZ_HOLDS * 100) }
  near.forEach(player => { player.sendData('egsf_outpost', data) })
}

// The bell and the lamp, for the client script; red while the outpost is attacked.
function mtAlarm(level, place, rung) {
  if (!mtHas(place, 'd')) return
  const red = dfBusyNow()
  const spots = [MT_TOWER[0], MT_TOWER[2]].map(one => mtSpot(place, one[0]))
  spots.forEach((pos, i) => { mtRed(level, pos, i === 0 ? { facing: 'west', powered: String(red) } : { powered: String(red) }) })
  const words = spots.map(p => `${p.getX()},${p.getY()},${p.getZ()}`)
  level.getPlayers().filter(player => Math.abs(player.getX() - spots[1].getX()) < MT_LAMP && Math.abs(player.getZ() - spots[1].getZ()) < MT_LAMP).forEach(player => { player.sendData('egsf_alarm', { bell: words[0], lamp: words[1], red: red, rung: rung }) })
}

function mtRed(level, pos, look) {
  if (!level.hasChunk(pos.getX() >> 4, pos.getZ() >> 4)) return
  const block = level.getBlock(pos)
  const id = String(block.id)
  if (id.indexOf('egsf:alarm_') === 0 && String(block.properties.powered) !== look.powered) block.set(id, look)
}

function mtTick(server) {
  const level = server.getLevel(MO_MOON)
  const place = level ? mtOpen(server) : null
  if (!place) return
  if (place.grade === 'building' && !mgJob) {
    mgAir(level, place, true)
    mgStart(server, level, place, 'e')
  }
  if (place.next && !mgJob) mgStart(server, level, place, place.next)
  // not while it is attacked: the fight keeps the store it began with, and writes it at the end
  const got = mtWork(place) && !dfBusyNow() ? mtCharge(level, place) : 0
  if (got > 0) {
    place.power += got
    moWrite(server, place)
  }
  level.getPlayers().forEach(player => { mtTags(player, place) })
  mtShow(server, level, place)
  mtAlarm(level, place, false)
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

// ---- the bell of grade D
BlockEvents.rightClicked(MT_BELL, event => {
  if (event.hand !== 'MAIN_HAND') return
  moGuard('bell', () => mtRing(event.player, event.server, event.level))
  event.cancel()
})

function mtRing(player, server, level) {
  const place = mtOpen(server)
  if (!mtHas(place, 'd') || place.next) return
  const begun = dfBegin(server, level, place)
  mtSound(server, place, 'minecraft:block.bell.use', 1, 1)
  mtAlarm(level, place, true)
  if (!begun) return
  mtAll(server, `§6[公會] ${player.username} 敲響了前哨站的警報鐘。一分鐘後開始。`)
}

// A click with a block in the hand counts as placing, which the claim stops before it gets
// here. These may be clicked with anything, and cannot be broken anyhow.
ServerEvents.tags('block', event => {
  ['ftbchunks:interact_whitelist', 'ftbchunks:edit_whitelist'].forEach(tag => { event.add(tag, [MT_BLOCK, 'egsf:harvest_basket', MO_CRATE, MT_BELL]) })
})
