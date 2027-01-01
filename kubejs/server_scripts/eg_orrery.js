// Expedition Guild: grade C of the outpost on the moon: the orrery, its cores, and 星音 coming up
//
// docs/design/12_EGSF_Chapter_Content.md §3 "C 級的台詞", 13 §5. The lines were agreed with the
// Project Maintainer on 2027-01-02.
//
// - The terminal sets the rings right (grade_c.json); the planet stays dark (store: sphere). The
//   spare core is in the fuel crate of the store in the east. Put into the seat it lights the
//   sphere (grade_l.json): that is grade C. The way for waystones and Recall is open then
//   (eg_moon_signal.js), and a waystone stands in the hall.
// - The guild's voices reach the moon again: eg_guild_radio.js, which waits for oyLinked.
// - Everybody with a mended clockwork core may leave it in the seat, where the names are shown, or
//   keep it. The choice is made in the window of the counters (NPC_STAFF, eg_guild_npc.js), and
//   is no worse either way. OY_HOME: it is not handed out again. Who keeps it may come back.
// - OY_WAIT after the light, once somebody is there, 星音 comes through the waystone and has a
//   counter of its own in the hall. At the one on the Earth is only a note from then on: nobody is
//   at two places. It still hands out lost licences.
//
// Sources: WaystoneBlockEntityBase#initializeWaystone, #initializeFromBase, WaystoneManager#updateWaystone,
// PlayerWaystoneManager#activateWaystone (waystones 14.1.20, javap), first use; text_display: vanilla 1.20.1.

const OY_SEAT = 'egsf:orrery_seat'
const OY_SEAT_AT = [0, 1, 2]
const OY_CORE = 'egsf:spare_core'
const OY_LIT = 'eg.outpost.c'
const OY_HERE = 'eg.outpost.seiin'
const OY_HOME = 'eg.core.home'
const OY_KEPT = 'eg.core.kept'
const OY_MET = 'eg.met.seiin_moon'
const OY_STONE = [7, 0, 9]
const OY_DESK = 'egsf:guild_counter_astral_moon'
const OY_DESK_AT = [-6, 0, 9]
const OY_WAIT = 180000                  // ms
const OY_LINK = 16000                   // ms from the light to the first voice from the Earth
const OY_ROW = 1204                     // next to those of eg_astral_desk.js; and the one after it
const OY_PLATE = 'egsf_orrery_plate'
const OY_LINES = 5                      // on a plate, of which there are two
const OY_STONES = {
  origin: Java.loadClass('net.blay09.mods.waystones.api.WaystoneOrigin').UNKNOWN,
  all: Java.loadClass('net.blay09.mods.waystones.core.WaystoneManager'),
  known: Java.loadClass('net.blay09.mods.waystones.core.PlayerWaystoneManager'),
  told: Java.loadClass('net.blay09.mods.waystones.core.WaystoneSyncManager')
}
const OY_NOTE = '桌上壓著一張紙條：「我在月球。執照弄丟的話，抽屜裡有底稿，自己拿一張。——星音」'
const OY_DRAWER = '抽屜裡疊得很整齊，你的那一張已經寫好名字了。'
let oyChecked = false

function oyStage(player, stage) { if (!player.stages.has(stage)) player.stages.add(stage) }

function oySound(server, place, at, sound, volume, pitch) {
  const p = mtSpot(place, at)
  server.runCommandSilent(`execute in ${MO_MOON} run playsound ${sound} block @a ${p.getX()} ${p.getY()} ${p.getZ()} ${volume} ${pitch}`)
}

// ---- the rings are up
function oyStands(server, level, place) {
  place.sphere = true
  place.next = null
  moWrite(server, place)
  oySound(server, place, OY_SEAT_AT, 'minecraft:block.anvil.land', 1, 0.6)
  mtAll(server, '§7星象儀的環扶正了，軌道也擦亮了。可是它不轉，最裡面是空的。')
  mtShow(server, level, place)
}

// At the fuel crate. True when it gave the core.
function oySpare(player) {
  const place = mtOpen(player.getServer())
  if (!place || !place.sphere || mtHas(place, 'c') || ccCount(player, OY_CORE) > 0) return false
  player.give(OY_CORE)
  player.tell('§7箱子最底下還有一個布包，包得很仔細。標籤上寫著：「不要用到最好。」')
  return true
}

// ---- the light
// The planet first, from its middle outwards.
function oyShine(server, level, place) {
  const plan = mgRead(level, 'l')
  const job = { place: place, plan: plan, set: 0, kept: 0, dropped: 0 }
  const heart = mtSpot(place, [0, 9, 0])
  plan.cells.forEach(cell => {
    const p = mgSpot(place, cell[0])
    const far = Math.sqrt(p.distSqr(heart))
    server.scheduleInTicks(1 + Math.round(far * 4), () => { moGuard('shine', () => mgCell(server, level, job, cell)) })
  })
}

function oyLight(player, server, level, place) {
  player.getMainHandItem().shrink(1)
  place.grade = 'c'
  place.lit = Date.now()
  moWrite(server, place)
  level.getBlock(mtSpot(place, OY_SEAT_AT)).set(OY_SEAT, { facing: 'south', lit: 'true' })
  oyShine(server, level, place)
  oyWaystone(server, level, place)
  mtAll(server, `§6[公會] ${player.username} 點亮了前哨站的星象儀。月球和地球之間可以傳送了。`)
  oySound(server, place, OY_SEAT_AT, 'minecraft:block.beacon.activate', 2, 0.8)
  oySound(server, place, OY_SEAT_AT, 'minecraft:ui.toast.challenge_complete', 1, 1)
  server.scheduleInTicks(60, () => { asSayAll(server, 'heard', '它轉了。……好安靜。我以為會很大聲。') })
  server.scheduleInTicks(200, () => { asSayAll(server, 'heard', '等一下，有人在線上。不是我這邊的。……我先不說話。') })
  server.scheduleInTicks(1080, () => { asSayAll(server, 'smile', '好熱鬧。……這幾天只有我一個人講話，我還以為是我太吵。') })
  mtShow(server, level, place)
}

// Whether the voices of the guild get through: eg_guild_radio.js.
function oyLinked(server) {
  const place = moRead(server)
  return mtHas(place, 'c') && Date.now() - (place.lit || 0) > OY_LINK
}

function oyWaystone(server, level, place) {
  const low = mtSpot(place, OY_STONE)
  if (String(level.getBlock(low).id) === 'waystones:waystone') return
  ;[['lower', low], ['upper', low.above()]].forEach(half => { level.getBlock(half[1]).set('waystones:waystone', { facing: 'north', half: half[0] }) })
  const stone = level.getBlockEntity(low)
  stone.initializeWaystone(level, null, OY_STONES.origin)
  level.getBlockEntity(low.above()).initializeFromBase(stone)
  const way = stone.getWaystone()
  way.setName('月球前哨站')
  OY_STONES.all.get(server).updateWaystone(way)
  dfHere(level, place).forEach(player => {
    OY_STONES.known.activateWaystone(player, way)
    OY_STONES.told.sendActivatedWaystones(player)
  })
}

// ---- the seat. True when the click was for the spare core, or there is nothing to talk to yet.
function oySeat(player, server, level) {
  const place = mtOpen(server)
  if (!place || mtHas(place, 'c')) return !place
  if (String(player.getMainHandItem().id) === OY_CORE) oyLight(player, server, level, place)
  else player.setStatusMessage(Text.gray('座位是空的，大小剛好放一顆核心。東邊倉庫的燃料箱底下好像還有東西。'))
  return true
}

function oyNames(server) { return (moRead(server) || {}).cores || [] }

function oyLeft(player) { return player.stages.has(OY_HOME) }

function oyHolds(player) { return ccCount(player, CC_ITEMS[2]) > 0 }

// What is heard first, or null for the usual hello (npcOpen).
function oyMeet(player, kind) {
  if (kind === AB_COUNTER && oyAway(player.getServer())) return { text: OY_NOTE, face: '' }
  if (kind === OY_DESK && !player.stages.has(OY_MET)) {
    player.stages.add(OY_MET)
    return { text: '「長桌旁邊第三塊地板會響，對吧？我每天都聽你們踩。」', face: 'smile' }
  }
  if (kind !== OY_SEAT) return null
  if (oyLeft(player)) return { text: '「喀噠、喀噠。」　它認得你的腳步。', face: '' }
  if (oyHolds(player)) return { text: player.stages.has(OY_KEPT) ? '「喀噠、喀噠。」' : '「喀噠。……謝謝你帶我看到天空。」', face: '' }
  if (ccSlot(player) >= 0) return { text: '「喀……喀……」　聲音很小。部長還沒把它修好。', face: '' }
  return { text: '備用的核心轉得很穩。旁邊還留著一圈位置，大小剛好。', face: '' }
}

function oyRows(player, kind) {
  if (kind !== OY_SEAT || oyLeft(player) || !oyHolds(player)) return []
  const row = (index, name, note, tip) => ({ errand: 1, index: index, name: name, icon: CC_ITEMS[2], tag: '', note: note, tip: tip, need: 1, have: 1, done: false, wait: 0, pay: [] })
  return [row(OY_ROW, '讓它留在這裡', '底座會刻上你的名字', '核心會留在星象儀旁邊，不能再拿回來。之後的故事不會少。'), row(OY_ROW + 1, '帶著它走', '它會繼續跟著你', '想放回來的話，隨時可以再來。')]
}

function oyClick(player, index) {
  if (oyLeft(player) || !oyHolds(player)) return null
  if (index === OY_ROW + 1) {
    oyStage(player, OY_KEPT)
    ccTick(player, 2)
    return { text: '「好。……下一個天空，也一起看。」', face: '' }
  }
  const server = player.getServer()
  const place = moRead(server)
  ccTake(player, CC_ITEMS[2], 1)
  player.stages.add(OY_HOME)
  place.cores = (place.cores || []).concat([String(player.username)])
  moWrite(server, place)
  ccTick(player, 2)
  oyPlates(server, place)
  return { text: '「這裡看得最清楚。」', face: '' }
}

// Instead of what a counter would tell, or null (npcTalkLine).
function oyTalk(player, staff) {
  if (staff === NPC_STAFF[AB_COUNTER] && oyAway(player.getServer())) return { text: OY_NOTE, face: '' }
  if (staff !== NPC_STAFF[OY_SEAT]) return null
  const names = oyNames(player.getServer())
  return { text: names.length > 0 ? `底座上刻著：${names.join('、')}` : '底座上還沒有刻名字。', face: '' }
}

// The last ones to come, on both sides of the seat.
function oyPlates(server, place) {
  server.runCommandSilent(`execute in ${MO_MOON} run kill @e[type=minecraft:text_display,tag=${OY_PLATE}]`)
  const names = (place.cores || []).slice(-OY_LINES * 2)
  ;[-1, 1].forEach((side, i) => {
    const part = names.slice(i * OY_LINES, (i + 1) * OY_LINES)
    if (part.length > 0) oyPlate(server, mtSpot(place, [side, 1, 3]), part)
  })
}

function oyPlate(server, p, names) {
  const text = JSON.stringify({ text: names.map(name => `${name} 帶它來的。`).join('\n'), color: '#FFE9A8' }).replace(/\\/g, '\\\\')
  server.runCommandSilent(`execute in ${MO_MOON} run summon minecraft:text_display ${p.getX() + 0.5} ${(p.getY() + 0.86 - names.length * 0.075).toFixed(3)} ${p.getZ() + 0.02} {Tags:["${OY_PLATE}"],billboard:"fixed",alignment:"center",background:0,line_width:400,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.28f,0.28f,0.28f]},text:'${text}'}`)
}

// ---- 星音 comes up
function oyAway(server) {
  const place = moRead(server)
  return !!place && !!place.seiin
}

function oyDesk(server, level, place) {
  const p = mtSpot(place, OY_DESK_AT)
  const key = npcKey(level, p.getX(), p.getY(), p.getZ())
  if (String(level.getBlock(p).id) !== OY_DESK) level.getBlock(p).set(OY_DESK, { facing: 'north' })
  npcStore(server).putString(key, OY_DESK)
  npcKeep(server, key, OY_DESK)
}

function oyArrives(server, level, place) {
  place.seiin = true
  moWrite(server, place)
  oyDesk(server, level, place)
  const s = mtSpot(place, OY_STONE)
  server.runCommandSilent(`execute in ${MO_MOON} run particle minecraft:portal ${s.getX() + 0.5} ${s.getY() + 1} ${s.getZ() - 0.5} 0.4 0.8 0.4 0.4 120`)
  oySound(server, place, OY_STONE, 'minecraft:entity.enderman.teleport', 0.8, 1.2)
  asSayAll(server, 'smile', '……原來這裡是這個味道。聲音我都認得，味道是第一次。')
}

// A server that stopped while the light went on, or a counter that is gone: once after every start.
function oyCheck(server, level, place) {
  if (!moReady(level, place)) return
  oyChecked = true
  oyShine(server, level, place)
  oyWaystone(server, level, place)
  if (place.seiin) oyDesk(server, level, place)
}

function oyEvery(server) {
  const level = server.getLevel(MO_MOON)
  const place = level ? moRead(server) : null
  if (!mtHas(place, 'c')) return
  if (!oyChecked) oyCheck(server, level, place)
  if (place.seiin || dfBusyNow() || Date.now() - (place.lit || 0) < OY_WAIT || dfHere(level, place).length === 0) return
  if (moReady(level, place)) oyArrives(server, level, place)
}

ServerEvents.tick(event => { if (event.server.getTickCount() % 20 === 15) moGuard('orrery', () => oyEvery(event.server)) })

ServerEvents.tags('block', event => {
  ['ftbchunks:interact_whitelist', 'ftbchunks:edit_whitelist'].forEach(tag => { event.add(tag, [OY_SEAT, OY_DESK]) })
})
