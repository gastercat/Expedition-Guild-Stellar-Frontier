// Expedition Guild: the Stellar Rites (星界秘儀), an altar where stars are joined by hand
//
// docs/design/12_EGSF_Chapter_Content.md §3 "星界秘儀" (Project Maintainer, 2026-12-30). A trial of
// its own: nothing in the main line needs it yet.
//
// - The altar is 42 blocks (RT_PLAN) round a table on a seat. While something lacks, a click on
//   the table shows where (client, Patchouli). Whole, light runs round it while it works: under the
//   open sky, on the Earth in clear nights only.
// - Things are laid on the table one by one. The wand (RT_WAND) then asks the stars: if they are what a
//   chart needs (RT_CHARTS, eg_stellar_rites_list.js), they rise as its stars. Two stars picked with
//   the wand one after the other are joined if the chart says so; a wrong line costs nothing. Anybody may help.
// - Who has done a chart once needs not do it again: it joins by itself (tag RT_KNOWN + id).
// - Sneaking with the wand or an empty hand gives everything back.
// - An altar and what lies on it are kept in server.persistentData. Who has picked which star is not.
//
// Sources: persistentData as in eg_rocket_stand.js; block.set with properties, popItem: the same;
// unlockAdvancement: ServerPlayerJS (kubejs-forge-2001.6.5, javap), first use.

const RT_TABLE = 'egsf:astral_table'
const RT_BOOK = 'egsf:stellar_rites'
const RT_WAND = 'egsf:rite_wand'
const RT_BELT = 'egsf:astral_belt'
const RT_STORE = 'egsfStellarRites'
const RT_KNOWN = 'eg.rite.'
const RT_WAKES = 2                      // charts done until the veiled page is there
const RT_PAGE = 'egsf:rites/waking'
const RT_HOLDS = 12
const RT_HIGH = 3.4                     // middle of the picture over the table's floor
const RT_REACH = 9
const RT_SEEN = 40
const RT_RISE = 36                      // ticks from the last line to the result
const RT_BURST = 5                      // what the woken book adds to a hit
const RT_REST = 40
// row by row from the north-west: 1 tile, 2 belt, 3 seat
const RT_FLOOR = ['32223', '21112', '21312', '21112', '32223']
const RT_KINDS = { 1: 'egsf:astral_tile', 2: RT_BELT, 3: 'egsf:astral_seat' }
const RT_PILLAR = 'egsf:astral_pillar'
const RT_AGES = [1, 0, 2]               // of a pillar from below: foot, shaft, head
const rtPicked = {}                     // key -> { player name: star }
const rtEnds = {}                       // key -> tick the result is there
const rtBursts = {}                     // player uuid -> tick
let rtLogged = {}

function rtGuard(label, action) {
  try {
    return action()
  } catch (e) {
    if (!rtLogged[label]) console.error(`[eg_stellar_rites] ${label}: ${e}`)
    rtLogged[label] = true
    return null
  }
}

function rtPlan() {
  const all = []
  RT_FLOOR.forEach((row, z) => { for (let x = 0; x < 5; x++) all.push([x - 2, -1, z - 2, RT_KINDS[row[x]], 0]) })
  ;[[-2, -2], [2, -2], [2, 2], [-2, 2]].forEach(c => {
    for (let y = 0; y < 3; y++) all.push([c[0], y, c[1], RT_PILLAR, RT_AGES[y]])
    all.push([c[0], 3, c[1], 'egsf:astral_lens', 0])
  })
  return all
}
const RT_PLAN = rtPlan()

// ---- what is kept
function rtStore(server) {
  const data = server.persistentData
  if (!data.contains(RT_STORE)) data.put(RT_STORE, {})
  return data.getCompound(RT_STORE)
}
function rtKey(level, block) { return `${level.dimension}|${block.x}|${block.y}|${block.z}` }
function rtRead(server, key) { const text = String(rtStore(server).getString(key)); return text ? JSON.parse(text) : { whole: false, items: [], chart: '', order: [], lines: [], helped: [] } }
function rtWrite(server, key, altar) { rtStore(server).putString(key, JSON.stringify(altar)) }
function rtForget(server, key) { rtStore(server).remove(key); delete rtPicked[key]; delete rtEnds[key] }
function rtKeys(server) { const keys = []; rtStore(server).getAllKeys().forEach(k => { keys.push(String(k)) }); return keys }
function rtStack(kept) { return kept.nbt ? Item.of(kept.id, kept.nbt) : Item.of(kept.id) }

// ---- the building
function rtLacks(at) { return RT_PLAN.filter(p => String(at.level.getBlock(at.x + p[0], at.y + p[1], at.z + p[2]).id) !== p[3]).length }

function rtWorks(at) {
  const above = new BlockPos(at.x, at.y + 1, at.z)
  return at.level.canSeeSky(above) && (lpAway(at.level) || at.level.getSkyDarken() >= 4 && !at.level.isRaining())
}

function rtSet(block, id, want) {
  const now = block.properties
  if (String(block.id) === id && Object.keys(want).some(k => String(now[k]) !== want[k])) block.set(id, want)
}

// look: idle (not whole), off, on
function rtDress(at, look) {
  const lit = String(look === 'on')
  RT_PLAN.forEach(p => {
    if (p[3] === RT_KINDS[1]) return
    rtSet(at.level.getBlock(at.x + p[0], at.y + p[1], at.z + p[2]), p[3], p[3] === RT_PILLAR ? { age: String(look === 'idle' ? 0 : p[4]), lit: lit } : { lit: lit })
  })
  rtSet(at.level.getBlock(at.x, at.y, at.z), RT_TABLE, { lit: lit })
}

// ---- what the clients see
function rtTell(server, key, altar, more) {
  const at = npcPlace(server, key)
  const chart = altar.chart ? RT_CHARTS[altar.chart] : null
  const data = { x: at.x, y: at.y, z: at.z, whole: altar.whole, lit: !!altar.lit, done: !!altar.done, turn: altar.turn || 0, picked: rtPicked[key] || {}, wrong: more && more.wrong || null,
    items: (chart ? altar.order.map(i => altar.items[i]) : altar.items).map(kept => [kept.id, kept.nbt || '']),
    stars: chart ? chart.stars.map(s => rtSpot(at, altar, s)) : null, guide: chart && !chart.veiled ? chart.lines : [], lines: chart ? altar.lines.map(i => chart.lines[i]) : [] }
  const text = JSON.stringify(data)
  at.level.getPlayers().forEach(player => { if (npcFar(player, at.x, at.y, at.z) < RT_SEEN * RT_SEEN) player.sendData('egsf_rite', { key: key, altar: text }) })
}

function rtSpot(at, altar, star) {
  return [at.x + 0.5 + Math.cos(altar.turn) * star[0], at.y + RT_HIGH + star[1], at.z + 0.5 - Math.sin(altar.turn) * star[0]]
}

function rtGone(server, key) { npcPlace(server, key).level.getPlayers().forEach(player => { player.sendData('egsf_rite', { key: key, altar: '' }) }) }

function rtShow(player, at, on) {
  player.sendData('egsf_rite_plan', { on: on, x: at.x, y: at.y, z: at.z, plan: JSON.stringify(RT_PLAN.map(p => p.slice(0, 4))) })
}

function rtSound(at, name, loud, pitch) {
  bospCommand(at.level, at.x + 0.5, at.y + 1.5, at.z + 0.5, `playsound ${name} block @a[distance=..24] ~ ~ ~ ${loud} ${pitch.toFixed(2)}`)
}

function rtSay(player, words) { player.setStatusMessage(Text.aqua(words)) }

// ---- looked at twice a second
function rtSee(server, key) {
  const at = npcPlace(server, key)
  if (!at.level || !at.level.hasChunk(at.x >> 4, at.z >> 4)) return
  const altar = rtRead(server, key)
  const before = JSON.stringify(altar)
  if (String(at.level.getBlock(at.x, at.y, at.z).id) !== RT_TABLE) return rtFall(server, key, at, altar)
  const whole = rtLacks(at) === 0
  if (whole !== altar.whole) rtTurned(server, key, at, altar, whole)
  altar.lit = whole && rtWorks(at)
  rtDress(at, !whole ? 'idle' : altar.lit ? 'on' : 'off')
  if (altar.done) {
    if (!rtEnds[key] || server.getTickCount() >= rtEnds[key]) return rtGive(server, key, at, altar)
  } else if (altar.chart && altar.alone) rtNext(server, key, at, altar)
  if (JSON.stringify(altar) !== before) rtWrite(server, key, altar)
  rtTell(server, key, altar)
}

function rtFall(server, key, at, altar) {
  altar.items.forEach(kept => { at.level.getBlock(at.x, at.y, at.z).popItem(rtStack(kept)) })
  rtDress(at, 'idle')
  rtForget(server, key)
  rtGone(server, key)
}

function rtTurned(server, key, at, altar, whole) {
  altar.whole = whole
  if (!whole) {
    if (!altar.done) rtStop(key, altar)
    return
  }
  rtSound(at, 'minecraft:block.beacon.activate', 1, 1.3)
  rtSound(at, 'minecraft:block.amethyst_block.resonate', 1.4, 0.8)
  RT_PLAN.forEach(p => { if (p[3] === 'egsf:astral_lens') bospCommand(at.level, at.x + p[0] + 0.5, at.y + 4, at.z + p[2] + 0.5, 'particle minecraft:end_rod ~ ~ ~ 0.15 0.5 0.15 0.03 14 force') })
  at.level.getPlayers().forEach(player => { if (npcFar(player, at.x, at.y, at.z) < 256) { rtShow(player, at, false); player.addTag('eg.rites.altar') } })
}

function rtStop(key, altar) {
  altar.chart = ''
  altar.order = []
  altar.lines = []
  altar.helped = []
  altar.alone = false
  delete rtPicked[key]
}

// ---- the table
function rtUse(player, block) {
  const server = player.getServer()
  const key = rtKey(player.level, block)
  if (!rtStore(server).contains(key)) {               // one that no hand has placed, as by the star printer
    rtWrite(server, key, rtRead(server, key))
    rtSee(server, key)
  }
  const at = npcPlace(server, key)
  const altar = rtRead(server, key)
  const held = player.getMainHandItem()
  const lacks = rtLacks(at)
  if (altar.done) return
  const wand = String(held.id) === RT_WAND
  if (player.isShiftKeyDown() && (wand || held.isEmpty())) return rtBack(player, server, key, altar)
  if (lacks > 0) return rtPlanFor(player, at, lacks, server, key, altar)
  player.addTag('eg.rites.altar')                      // for the quest: one that others have built counts too
  if (wand) rtAsk(player, server, key, at, altar)
  else if (held.isEmpty()) rtSay(player, altar.items.length > 0 ? '拿秘儀之杖點一下，星星才會升起來' : '把材料一樣一樣放上來，再用秘儀之杖點一下')
  else rtLay(player, server, key, at, altar, held)
}

function rtPlanFor(player, at, lacks, server, key, altar) {
  rtWrite(server, key, altar)
  if (String(at.level.getBlock(at.x, at.y - 1, at.z).id) !== RT_KINDS[3]) return rtSay(player, '星盤台要放在座磚上。先在地上放一塊座磚，再把它放上去')
  rtShow(player, at, true)
  rtSay(player, `照著浮出來的方塊蓋，還差 ${lacks} 塊`)
}

function rtLay(player, server, key, at, altar, held) {
  if (altar.chart) return rtSay(player, '星星已經升起來了。蹲下點星盤台可以收回')
  if (altar.items.length >= RT_HOLDS) return rtSay(player, '放不下了')
  altar.items.push(held.nbt ? { id: String(held.id), nbt: String(held.nbt) } : { id: String(held.id) })
  held.shrink(1)
  rtWrite(server, key, altar)
  rtSound(at, 'minecraft:block.amethyst_block.place', 1, 0.9 + altar.items.length * 0.06)
  rtTell(server, key, altar)
}

function rtBack(player, server, key, altar) {
  altar.items.forEach(kept => { player.give(rtStack(kept)) })
  if (altar.items.length > 0) rtSay(player, '東西收回來了')
  altar.items = []
  rtStop(key, altar)
  rtWrite(server, key, altar)
  rtTell(server, key, altar)
}

function rtIs(id, want) { return want.endsWith('*') ? id.startsWith(want.slice(0, -1)) : want.split('|').indexOf(id) >= 0 }

// Which thing is which star, or null when they are not just what the chart needs.
function rtOrder(chart, items) {
  if (items.length !== chart.stars.length) return null
  const left = items.map((kept, i) => i)
  const order = chart.stars.map(star => {
    const n = left.findIndex(i => rtIs(items[i].id, star[2]))
    return n < 0 ? -1 : left.splice(n, 1)[0]
  })
  return order.indexOf(-1) < 0 && (!chart.fits || chart.fits(rtStack(items[order[chart.base]]))) ? order : null
}

function rtAsk(player, server, key, at, altar) {
  if (altar.chart) return
  if (altar.items.length === 0) return rtSay(player, rtWorks(at) ? '把材料一樣一樣放上來，再用秘儀之杖點一下' : '要看得到星星才行')
  if (!rtWorks(at)) return rtSay(player, '現在看不到星星。上面不能有東西擋著，地球上還要等天黑、雨停')
  const id = Object.keys(RT_CHARTS).filter(k => rtOrder(RT_CHARTS[k], altar.items) && (!RT_CHARTS[k].veiled || rtHasPage(player)))[0]
  if (!id) {
    rtSound(at, 'minecraft:block.amethyst_block.hit', 0.8, 0.6)
    return rtSay(player, '星盤亮了一下，又暗掉了')
  }
  const no = RT_CHARTS[id].asks ? RT_CHARTS[id].asks(player) : ''
  if (no) {
    rtSound(at, 'minecraft:block.amethyst_block.hit', 0.8, 0.6)
    return rtSay(player, no)
  }
  altar.chart = id
  altar.order = rtOrder(RT_CHARTS[id], altar.items)
  altar.turn = Math.round(Math.atan2(player.getX() - at.x - 0.5, player.getZ() - at.z - 0.5) / 1.5707963) * 1.5707963
  altar.alone = player.getTags().contains(RT_KNOWN + id)
  altar.lines = []
  altar.helped = [String(player.getStringUuid())]
  rtWrite(server, key, altar)
  rtSound(at, 'minecraft:block.beacon.power_select', 0.8, 1.5)
  rtSay(player, altar.alone ? `${RT_CHARTS[id].name}：這張你連過了，星星自己動了起來` : RT_CHARTS[id].veiled ? '沒有線。這一張要自己找' : `${RT_CHARTS[id].name}：用杖指著一顆星按右鍵，再指下一顆`)
  rtTell(server, key, altar)
}

// ---- joining
function rtPick(player, key, star) {
  const server = player.getServer()
  if (!rtStore(server).contains(key) || String(player.getMainHandItem().id) !== RT_WAND) return
  const altar = rtRead(server, key)
  const at = npcPlace(server, key)
  const chart = RT_CHARTS[altar.chart]
  if (!chart || altar.done || altar.alone || star < 0 || star >= chart.stars.length || at.level !== player.level) return
  const spot = rtSpot(at, altar, chart.stars[star])
  if (Math.sqrt(Math.pow(player.getX() - spot[0], 2) + Math.pow(player.getEyeY() - spot[1], 2) + Math.pow(player.getZ() - spot[2], 2)) > RT_REACH) return
  rtPickStar(server, key, at, altar, chart, player, star)
}

function rtPickStar(server, key, at, altar, chart, player, star) {
  const name = String(player.getGameProfile().getName())
  const picked = rtPicked[key] || (rtPicked[key] = {})
  const from = picked[name]
  if (from === star) delete picked[name]
  else picked[name] = star
  if (from === undefined || from === star) {
    rtSound(at, 'minecraft:block.note_block.chime', 0.6, 1 + star * 0.08)
    return rtTell(server, key, altar)
  }
  const line = chart.lines.findIndex(l => l[0] === from && l[1] === star || l[1] === from && l[0] === star)
  if (line < 0) {
    delete picked[name]
    rtSound(at, 'minecraft:block.amethyst_block.hit', 0.9, 0.5)
    return rtTell(server, key, altar, { wrong: [from, star] })
  }
  if (altar.helped.indexOf(String(player.getStringUuid())) < 0) altar.helped.push(String(player.getStringUuid()))
  rtJoin(server, key, at, altar, chart, line)
  rtWrite(server, key, altar)
  rtTell(server, key, altar)
}

function rtJoin(server, key, at, altar, chart, line) {
  if (altar.lines.indexOf(line) >= 0) return
  altar.lines.push(line)
  rtSound(at, 'minecraft:block.amethyst_block.chime', 1.2, 0.7 + 0.8 * altar.lines.length / chart.lines.length)
  if (altar.lines.length < chart.lines.length) return
  altar.done = true
  delete rtPicked[key]
  rtEnds[key] = server.getTickCount() + RT_RISE
  rtSound(at, 'minecraft:block.beacon.power_select', 1, 0.9)
}

// A chart somebody knows: one line each time the altar is looked at.
function rtNext(server, key, at, altar) {
  const chart = RT_CHARTS[altar.chart]
  const next = chart.lines.findIndex((line, i) => altar.lines.indexOf(i) < 0)
  if (next >= 0) rtJoin(server, key, at, altar, chart, next)
}

function rtGive(server, key, at, altar) {
  const id = altar.chart
  const base = rtStack(altar.items[altar.order[RT_CHARTS[id].base]])
  const made = [RT_CHARTS[id].makes(base)].concat(RT_CHARTS[id].keeps ? [base] : []).concat(RT_CHARTS[id].also ? RT_CHARTS[id].also(base) : [])
  const people = at.level.getPlayers().filter(player => altar.helped.indexOf(String(player.getStringUuid())) >= 0 && npcFar(player, at.x, at.y, at.z) < 1024)
  altar.items = []
  altar.done = false
  rtStop(key, altar)
  delete rtEnds[key]
  rtWrite(server, key, altar)
  made.forEach(one => { if (people.length > 0) people[0].give(one); else at.level.getBlock(at.x, at.y, at.z).popItem(one) })
  rtSound(at, 'minecraft:block.end_portal_frame.fill', 1, 1.2)
  bospCommand(at.level, at.x + 0.5, at.y + 1.6, at.z + 0.5, 'particle minecraft:end_rod ~ ~ ~ 0.2 0.3 0.2 0.08 30 force')
  people.forEach(player => { rtLearn(player, id) })
  rtTell(server, key, altar)
}

// ---- what somebody has learnt
function rtHasPage(player) { return player.getTags().contains(RT_KNOWN + 'page') }

function rtLearn(player, id) {
  player.addTag(RT_KNOWN + id)
  if (RT_CHARTS[id].learns) player.addTag(RT_CHARTS[id].learns)
  const done = Object.keys(RT_CHARTS).filter(k => !RT_CHARTS[k].veiled && player.getTags().contains(RT_KNOWN + k)).length
  if (done < RT_WAKES || rtHasPage(player)) return
  player.addTag(RT_KNOWN + 'page')
  player.unlockAdvancement(RT_PAGE)
  asSay(player, 'heard', '欸，我那本筆記……後面多了一頁。不是我寫的。')          // eg_astral_comms.js
}

// ---- the woken book
function rtHit(player, mob) {
  const book = player.getMainHandItem()
  const now = player.getServer().getTickCount()
  const id = String(player.getStringUuid())
  if (String(book.id) !== RT_BOOK) return
  bospCommand(player.level, mob.getX(), mob.getY() + 1, mob.getZ(), 'playsound minecraft:item.book.page_turn player @a[distance=..16] ~ ~ ~ 1 0.8')
  if (!book.nbt || !book.nbt.getBoolean('EgStar') || rtBursts[id] && now - rtBursts[id] < RT_REST) return
  rtBursts[id] = now
  skStarburn(player, mob, RT_BURST)
  bospCommand(player.level, mob.getX(), mob.getY() + mob.getBbHeight() * 0.6, mob.getZ(), 'particle minecraft:end_rod ~ ~ ~ 0.2 0.3 0.2 0.12 14 force')
}

// ---- events
BlockEvents.rightClicked(RT_TABLE, event => {
  if (String(event.hand) !== 'MAIN_HAND') return
  rtGuard('table', () => rtUse(event.player, event.block))
  event.cancel()
})
BlockEvents.placed(RT_TABLE, event => { rtGuard('placed', () => { if (event.player) rtPlaced(event.player, event.block) }) })
function rtPlaced(player, block) {
  const at = npcPlace(player.getServer(), rtKey(player.level, block))
  rtPlanFor(player, at, rtLacks(at), player.getServer(), rtKey(player.level, block), rtRead(player.getServer(), rtKey(player.level, block)))
}
// It opens in the hand, and the client then shows the page over it (client_scripts/eg_rites_book.js).
ItemEvents.rightClicked(RT_BOOK, event => { rtGuard('book', () => rtOpen(event.player)) })
function rtOpen(player) {
  player.sendData('egsf_rites_book', {})
  bospCommand(player.level, player.getX(), player.getY() + 1, player.getZ(), 'playsound minecraft:item.book.page_turn player @a[distance=..12] ~ ~ ~ 1 0.9')
}
EntityEvents.hurt(event => { rtGuard('book hit', () => rtHurt(event.source, event.entity)) })
function rtHurt(source, mob) {
  const actor = source.getActual()
  if (actor && actor.isPlayer() && source.immediate === actor) rtHit(actor, mob)
}
NetworkEvents.dataReceived('egsf_rite_pick', event => { rtGuard('pick', () => rtPick(event.player, String(event.data.getString('key')), event.data.getInt('star'))) })
ServerEvents.tick(event => {
  if (event.server.getTickCount() % 10 === 7) rtGuard('altars', () => rtKeys(event.server).forEach(key => { rtSee(event.server, key) }))
})

ServerEvents.recipes(event => {
  event.shaped('4x egsf:astral_tile', ['MM', 'MM'], { M: 'ad_astra:polished_moon_stone' }).id('egsf:astral_tile')
  event.shaped('4x ' + RT_BELT, [' T ', 'TAT', ' T '], { T: 'egsf:astral_tile', A: 'minecraft:amethyst_shard' }).id(RT_BELT)
  event.shaped('5x egsf:astral_seat', ['TGT', 'GEG', 'TGT'], { T: 'egsf:astral_tile', G: 'minecraft:gold_ingot', E: 'irons_spellbooks:arcane_essence' }).id('egsf:astral_seat')
  event.shaped('6x egsf:astral_pillar', ['TLT', 'TLT', 'TLT'], { T: 'egsf:astral_tile', L: 'minecraft:light_blue_stained_glass_pane' }).id('egsf:astral_pillar')
  event.shaped('2x egsf:astral_lens', [' P ', 'GAG', 'TTT'], { T: 'egsf:astral_tile', G: 'minecraft:gold_ingot', P: 'minecraft:glass_pane', A: 'minecraft:amethyst_shard' }).id('egsf:astral_lens')
  event.shaped(RT_TABLE, ['DCD', 'GSG'], { D: 'ad_astra:desh_ingot', C: 'minecraft:amethyst_block', G: 'minecraft:gold_ingot', S: 'egsf:astral_seat' }).id(RT_TABLE)
  event.shaped(RT_WAND, ['  A', ' T ', 'G  '], { A: 'minecraft:amethyst_shard', T: 'egsf:astral_tile', G: 'minecraft:gold_ingot' }).id(RT_WAND)
  event.shapeless(RT_BOOK, ['minecraft:book', 'minecraft:amethyst_shard', 'ad_astra:desh_ingot']).id(RT_BOOK)
})
