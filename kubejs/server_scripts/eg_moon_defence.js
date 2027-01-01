// Expedition Guild: the outpost on the moon is attacked, and held
//
// docs/design/12_EGSF_Chapter_Content.md §3 "守備戰". It is won by the time the device lasts,
// not by what is killed. Where the outpost is: eg_moon_outpost.js; its blocks and its air:
// eg_moon_outpost_repair.js; who starts it: eg_moon_outpost_terminal.js.
//
// - DF_WAVES come a minute apart, from the gate or through a sealed port of a room, which they
//   cut open. DF_WARN seconds before, the way they will take is drawn on the floor.
// - The way is a field: for every place on the floor, the next one towards the device, away
//   from walls and furniture (dfField, 0.1 s). Told only where to go, monsters get lost: of 20
//   in the probe of 2026-12-30 three quarters never arrived; with the field 18 did.
// - A monster that has a player within DF_LEASH fights; all others go on and hit the device,
//   one point a second each. They are on one team, or the Prowler kills the rest.
// - The device at 0: the air is off, until somebody has stood by it for DF_MEND seconds. If
//   nobody has after DF_LAST seconds, the fight is lost. Nothing is taken for that.
// - No air here means DF_COLD degrees: under -20 Ad Astra only freezes water and leaves
//   lanterns and crops alone, over -50 it does not hurt players. The water keeps its air.
// - The fight itself is only in memory. The store has { fight: true } meanwhile, so a server
//   that stopped in the middle puts everything back when it starts (dfClean).
//
// Sources: PathNavigation#moveTo, Mob#setTarget, the bossbar and team commands (Minecraft
// 1.20.1); probed on the local server, 2026-12-30.

const DF_SECONDS = 300
const DF_WARN = 15
const DF_COUNT = 45                       // seconds from the warning to the first wave's warning
const DF_CALM = 180                       // seconds with somebody there, before they first come by themselves
const DF_HP = 300
const DF_MENDED = 120                     // what it has after it was off
const DF_MEND = 5
const DF_LAST = 30
const DF_EMPTY = 30
const DF_LEASH = 8
const DF_REACH = 4
const DF_COLD = -30
const DF_MORE = 0.6                       // of a wave, for every player after the first
const DF_MOST = 16
const DF_GOAL = [-30, -4]                 // the floor before the terminal
const DF_BAR = 'egsf:outpost'
const DF_TEAM = 'egsf_moon_foes'
const DF_FOE = 'egsf_moon_foe'
const DF_WON = 'eg.outpost.defended'
const DF_HUSK = 'minecraft:husk'
const DF_BOW = 'minecraft:pillager'
const DF_AXE = 'minecraft:vindicator'
const DF_EYE = 'cataclysm:the_watcher'
const DF_BEAST = 'cataclysm:the_prowler'
const DF_WAVES = [
  { side: 'S', name: '正門', kinds: [DF_HUSK, DF_HUSK, DF_BOW] },
  { side: 'N', name: '北側採礦站', kinds: [DF_HUSK, DF_AXE, DF_EYE] },
  { side: 'E', name: '東側倉庫', kinds: [DF_BOW, DF_BOW, DF_AXE, DF_EYE] },
  { side: 'W', name: '西側，就在供氧室後面', kinds: [DF_HUSK, DF_HUSK, DF_EYE, DF_EYE] },
  { side: 'S', name: '正門', kinds: [DF_BEAST, DF_AXE, DF_EYE, DF_BOW] }
]
const DF_FROM = { S: [0, 45], N: [0, -45], E: [45, 0], W: [-45, 0] }
const DF_ARMS = {}
DF_ARMS[DF_BOW] = 'minecraft:crossbow'
DF_ARMS[DF_AXE] = 'minecraft:iron_axe'
const DF_TOP = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types').MOTION_BLOCKING_NO_LEAVES
const DF_BOX = Java.loadClass('net.minecraft.world.phys.AABB')
let dfFight = null
let dfChecked = false
let dfCalm = 0

ServerEvents.tags('entity_type', event => { event.add('ad_astra:can_survive_in_space', [DF_HUSK, DF_BOW, DF_AXE, DF_EYE, DF_BEAST]) })

function dfPos(place, x, y, z) { return new MO_POS(place.cx * 16 + 48 + x, place.y + y, place.cz * 16 + 48 + z) }

function dfRun(server, text) { server.runCommandSilent(`execute in ${MO_MOON} run ${text}`) }

function dfSound(server, pos, sound, volume, pitch) { dfRun(server, `playsound ${sound} block @a ${pos.getX()} ${pos.getY()} ${pos.getZ()} ${volume} ${pitch}`) }

// ---- who is there
function dfHere(level, place) {
  return level.getPlayers().filter(player => Math.abs(player.getX() - place.cx * 16 - 48) < 60 && Math.abs(player.getZ() - place.cz * 16 - 48) < 60)
}

function dfGuards(level, place) { return dfHere(level, place).filter(player => player.isAlive() && !player.isCreative() && !player.isSpectator()) }

function dfTell(fight, face, words) { dfHere(fight.level, fight.place).forEach(player => { asSay(player, face, words) }) }

// ---- the ports
function dfPort(place, side) {
  const cells = []
  if (side === 'S') return cells
  for (let a = -3; a <= 3; a++) for (let y = 0; y < 5; y++) cells.push(side === 'N' ? [a, y, -39] : [side === 'W' ? -39 : 39, y, a])
  return cells
}

function dfCut(fight, side) {
  const cells = dfPort(fight.place, side)
  if (cells.length === 0 || fight.cut[side]) return
  fight.cut[side] = true
  cells.forEach(at => { fight.level.setBlock(dfPos(fight.place, at[0], at[1], at[2]), MO_AIR, 18) })
  const p = dfPos(fight.place, cells[17][0], 2, cells[17][2])
  dfRun(fight.server, `particle minecraft:explosion ${p.getX() + 0.5} ${p.getY() + 0.5} ${p.getZ() + 0.5} 1.5 1.5 1.5 0 12`)
  dfRun(fight.server, `particle minecraft:flame ${p.getX() + 0.5} ${p.getY() + 0.5} ${p.getZ() + 0.5} 1.5 1.5 1.5 0.08 60`)
  dfSound(fight.server, p, 'minecraft:entity.generic.explode', 3, 0.7)
}

// Back to what the plan of the repair has there: the ports, the glass their lasers broke, and
// the fires they lit. What is not empty is left alone.
function dfShut(server, level, place) {
  const wired = mtHas(place, 'p')
  const east = {}                          // what the repair of the power changed: its plan, not the one of grade E
  if (wired) mgRead(level, 'p').cells.forEach(cell => { east[cell[0]] = true })
  return dfFill(server, level, place, mgRead(level, 'e'), east) + (wired ? dfFill(server, level, place, mgRead(level, 'p'), {}) : 0)
}

function dfFill(server, level, place, plan, but) {
  const job = { place: place, plan: plan, set: 0, kept: 0, dropped: 0 }
  plan.cells.forEach(cell => { if (!but[cell[0]] && cell[2] >= 0 && !plan.states[cell[2]].isAir() && level.getBlockState(mgSpot(place, cell[0])).isAir()) mgCell(server, level, job, cell) })
  plan.air.forEach(at => { if (String(level.getBlockState(mgSpot(place, at)).getBlock().getId()) === 'minecraft:fire') level.setBlock(mgSpot(place, at), MO_AIR, 18) })
  return job.set
}

// ---- the way in
function dfAt(x, z) { return (z + 48) * 96 + x + 48 }

function dfOpen(level, base, x, z) {
  for (let y = 0; y < 3; y++) if (!level.getBlockState(base.offset(x, y, z)).getCollisionShape(level, base.offset(x, y, z)).isEmpty()) return false
  return !level.getBlockState(base.offset(x, -1, z)).getCollisionShape(level, base.offset(x, -1, z)).isEmpty()
}

function dfFloor(level, place, side) {
  const base = dfPos(place, 0, 0, 0)
  const open = []
  for (let z = -48; z < 48; z++) for (let x = -48; x < 48; x++) open.push(dfOpen(level, base, x, z))
  dfPort(place, side).forEach(at => { open[dfAt(at[0], at[2])] = true })
  return open
}

const DF_SIDES = [1, -1, 96, -96]
const DF_ROUND = [1, -1, 96, -96, 97, -97, 95, -95]

function dfStep(field, i, far) {
  if (field.far[i] !== far) return
  for (let k = 0; k < 4; k++) dfSpread(field, i, i + DF_SIDES[k], far)
}

function dfSpread(field, from, to, far) {
  if (to < 0 || to >= 9216 || !field.open[to]) return
  const cost = far + (DF_ROUND.some(d => !field.open[to + d]) ? 4 : 1)       // keeps off the furniture
  if (field.far[to] >= 0 && field.far[to] <= cost) return
  field.far[to] = cost
  field.next[to] = from
  if (!field.rings[cost]) field.rings[cost] = []
  field.rings[cost].push(to)
}

function dfField(level, place, side) {
  const field = { open: dfFloor(level, place, side), far: [], next: [], rings: [[]] }
  for (let i = 0; i < 9216; i++) { field.far.push(-1); field.next.push(-1) }
  const goal = dfAt(DF_GOAL[0], DF_GOAL[1])
  field.far[goal] = 0
  field.rings[0].push(goal)
  for (let far = 0; far < field.rings.length; far++) if (field.rings[far]) for (let k = 0; k < field.rings[far].length; k++) dfStep(field, field.rings[far][k], far)
  return field
}

// The nearest place on the way, seen from x, z; -1 is none.
function dfNear(field, x, z) {
  let best = -1
  let gap = 99
  for (let a = -5; a <= 5; a++) for (let b = -5; b <= 5; b++) {
    if (Math.abs(x + a) >= 48 || Math.abs(z + b) >= 48 || field.far[dfAt(x + a, z + b)] < 0 || a * a + b * b >= gap) continue
    gap = a * a + b * b
    best = dfAt(x + a, z + b)
  }
  return best
}

// The way of a wave as points for the players: every second place, the corners rounded off.
function dfRoute(field, side) {
  const from = DF_FROM[side]
  const path = []
  for (let i = dfNear(field, from[0], from[1]); i >= 0 && path.length < 400; i = field.next[i]) path.push([i % 96 - 48, Math.floor(i / 96) - 48])
  const points = []
  for (let i = 0; i < path.length; i += 2) points.push(dfSmooth(path, i))
  return points
}

function dfSmooth(path, i) {
  const part = path.slice(Math.max(0, i - 3), i + 4)
  return [part.reduce((sum, p) => sum + p[0], 0) / part.length + 0.5, part.reduce((sum, p) => sum + p[1], 0) / part.length + 0.5]
}

function dfDraw(fight, side) {
  const points = dfRoute(fight.field, side)
  if (points.length < 2) return
  const base = dfPos(fight.place, 0, 0, 0)
  const text = points.map(p => `${(base.getX() + p[0]).toFixed(2)},${(base.getZ() + p[1]).toFixed(2)}`).join(';')
  dfHere(fight.level, fight.place).forEach(player => { player.sendData('egsf_route', { y: base.getY(), points: text, warn: DF_WARN }) })
}

// ---- the monsters
function dfCrowd(kinds, players) {
  const most = Math.min(DF_MOST, Math.ceil(kinds.length * (1 + DF_MORE * (Math.max(1, players) - 1))))
  const small = kinds.filter(kind => kind !== DF_BEAST)
  const all = kinds.slice()
  while (all.length < most) all.push(small[all.length % small.length])
  return all
}

function dfSpawn(fight, side, kind, i, of) {
  const wide = (i - (of - 1) / 2) * Math.min(1.2, 6 / of)
  const x = DF_FROM[side][0] + (side === 'S' || side === 'N' ? wide : 0)
  const z = DF_FROM[side][1] + (side === 'S' || side === 'N' ? 0 : wide)
  const base = dfPos(fight.place, 0, 0, 0)
  const mob = fight.level.createEntity(kind)
  mob.setPosition(base.getX() + x + 0.5, fight.level.getHeight(DF_TOP, Math.floor(base.getX() + x), Math.floor(base.getZ() + z)), base.getZ() + z + 0.5)
  mob.setPersistenceRequired()
  mob.addTag(DF_FOE)
  if (DF_ARMS[kind]) mob.setMainHandItem(DF_ARMS[kind])
  mob.spawn()
  fight.server.runCommandSilent(`team join ${DF_TEAM} ${mob.getStringUuid()}`)
  fight.foes.push({ mob: mob, side: side, still: 0, was: null, to: -1 })
}

function dfAway(fight, foe) {
  const base = dfPos(fight.place, 0, 0, 0)
  return [foe.mob.getX() - base.getX() - 0.5, foe.mob.getZ() - base.getZ() - 0.5, foe.mob.getY() - base.getY()]
}

function dfAtDevice(at) { return Math.abs(at[2]) < 3 && Math.sqrt((at[0] - DF_GOAL[0]) * (at[0] - DF_GOAL[0]) + (at[1] - DF_GOAL[1]) * (at[1] - DF_GOAL[1])) < DF_REACH }

// True when it has somebody to fight.
function dfBusy(foe) {
  const prey = foe.mob.getTarget()
  if (!prey) return false
  if (foe.mob.distanceToEntity(prey) < DF_LEASH) return true
  foe.mob.setTarget(null)
  return false
}

function dfLead(fight, foe) {
  const at = dfAway(fight, foe)
  if (dfBusy(foe) || dfAtDevice(at)) { foe.still = 0; return }
  const moved = foe.was ? Math.abs(at[0] - foe.was[0]) + Math.abs(at[1] - foe.was[1]) : 9
  foe.was = at
  foe.still = moved < 0.4 ? foe.still + 1 : Math.max(0, foe.still - 1)
  let i = dfNear(fight.field, Math.round(at[0]), Math.round(at[1]))
  if (i < 0) i = dfNear(fight.field, Math.round(DF_FROM[foe.side][0] * 0.91), Math.round(DF_FROM[foe.side][1] * 0.91))
  if (i < 0) return
  const ahead = foe.still > 4 ? 2 : 7
  for (let k = 0; k < ahead; k++) if (fight.field.next[i] >= 0) i = fight.field.next[i]
  const goal = dfPos(fight.place, i % 96 - 48, 0, Math.floor(i / 96) - 48)
  if (foe.still > 12) {                                                         // six seconds at one place: put back on the way
    foe.mob.setPosition(goal.getX() + 0.5, goal.getY(), goal.getZ() + 0.5)
    foe.still = 0
  } else if (foe.still > 0 || foe.to !== i) foe.mob.getNavigation().moveTo(goal.getX() + 0.5, goal.getY(), goal.getZ() + 0.5, 1)
  foe.to = i
}

// ---- the device
function dfHits(fight) {
  let hits = 0
  fight.foes.forEach(foe => {
    if (!dfAtDevice(dfAway(fight, foe)) || foe.mob.getTarget()) return
    foe.mob.swing('main_hand')
    hits++
  })
  if (hits === 0 || fight.off) return
  fight.hp = Math.max(0, fight.hp - hits)
  dfSound(fight.server, mtSpot(fight.place, MT_AT), 'minecraft:entity.iron_golem.damage', 0.8, 0.8)
  if (!fight.halved && fight.hp <= DF_HP / 2) {
    fight.halved = true
    dfTell(fight, 'heard', '供氧只剩一半了，機器的聲音變得很吵。快回去！')
  }
  if (fight.hp === 0) dfOff(fight)
}

function dfAir(level, place, on) {
  if (on) return mgAir(level, place, true)
  const plan = mgRead(level, 'e')
  const wet = {}
  const cells = new MG_LIST()
  plan.cells.forEach(cell => { if (cell[2] >= 0 && String(plan.states[cell[2]].getBlock().getId()) === 'minecraft:water') wet[cell[0]] = true })
  plan.air.forEach(at => { if (!wet[at]) cells.add(mgSpot(place, at)) })
  if (mtHas(place, 'p')) mgRead(level, 'p').air.forEach(at => { cells.add(mgSpot(place, at)) })
  MG_OXYGEN[MG_MANY.set](level, cells, false)
  MG_HEAT[MG_MANY.heat](level, cells, DF_COLD)
  return cells.size()
}

function dfOff(fight) {
  fight.off = DF_LAST
  fight.mend = 0
  dfAir(fight.level, fight.place, false)
  dfSound(fight.server, mtSpot(fight.place, MT_AT), 'minecraft:block.beacon.deactivate', 3, 0.6)
  dfTell(fight, 'heard', '供氧停了！頭盔，先戴頭盔！然後站到終端旁邊，把它修回來。')
}

function dfBeside(player, p) { return Math.abs(player.getX() - p.getX() - 0.5) < 3.2 && Math.abs(player.getZ() - p.getZ() - 0.5) < 3.2 && Math.abs(player.getY() - p.getY()) < 3 }

function dfMend(fight) {
  const p = mtSpot(fight.place, MT_AT)
  const hands = dfGuards(fight.level, fight.place).filter(player => dfBeside(player, p)).length
  fight.off--
  if (hands > 0) {
    fight.mend += Math.min(2, hands)
    dfSound(fight.server, p, 'minecraft:block.anvil.use', 0.5, 1.6)
  }
  if (fight.mend >= DF_MEND) {
    fight.off = 0
    fight.hp = DF_MENDED
    dfAir(fight.level, fight.place, true)
    dfSound(fight.server, p, 'minecraft:block.beacon.activate', 2, 1)
    dfTell(fight, 'smile', '……有風了。供氧回來了，繼續守住它。')
  } else if (fight.off <= 0) dfEnd(fight, 'lost')
}

// ---- the bar on top of the screen
function dfBar(fight) {
  const left = Math.max(0, DF_SECONDS - fight.second)
  const clock = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`
  let words = `供氧 ${fight.hp}/${DF_HP}　撐過 ${clock}`
  if (fight.second < 0) words = `敵人 ${-fight.second} 秒後抵達　先回供氧室`
  else if (fight.off) words = `供氧停止　站在終端旁修復 ${Math.floor(fight.mend / DF_MEND * 100)}%　剩 ${fight.off} 秒`
  fight.server.runCommandSilent(`bossbar set ${DF_BAR} name ${JSON.stringify({ text: words })}`)
  fight.server.runCommandSilent(`bossbar set ${DF_BAR} color ${fight.off || fight.hp < DF_HP / 3 ? 'red' : fight.second < 0 ? 'yellow' : 'blue'}`)
  fight.server.runCommandSilent(`bossbar set ${DF_BAR} value ${fight.off ? Math.floor(fight.mend / DF_MEND * DF_HP) : fight.hp}`)
  const names = dfHere(fight.level, fight.place).map(player => String(player.username))
  names.concat(fight.seen.filter(name => names.indexOf(name) < 0)).forEach(name => { if (names.indexOf(name) < 0 || fight.seen.indexOf(name) < 0) fight.changed = true })
  if (fight.changed) dfWatchers(fight, names)
}

function dfWatchers(fight, names) {
  fight.seen = names
  fight.changed = false
  fight.server.runCommandSilent(`bossbar set ${DF_BAR} players`)
  if (names.length > 0) fight.server.runCommandSilent(`execute in ${MO_MOON} positioned ${fight.place.cx * 16 + 48} ${fight.place.y} ${fight.place.cz * 16 + 48} run bossbar set ${DF_BAR} players @a[distance=..100]`)
}

// ---- its course
function dfBusyNow() { return dfFight !== null }

function dfBegin(server, level, place) {
  if (dfFight) return false
  place.fight = true
  place.tried = true
  moWrite(server, place)
  moLoad(server, place, 'add')
  server.runCommandSilent(`team add ${DF_TEAM}`)
  server.runCommandSilent(`team modify ${DF_TEAM} friendlyFire false`)
  server.runCommandSilent(`bossbar add ${DF_BAR} {"text":""}`)
  server.runCommandSilent(`bossbar set ${DF_BAR} max ${DF_HP}`)
  dfFight = { server: server, level: level, place: place, second: -DF_COUNT - DF_WARN, wave: 0, told: 0, hp: DF_HP, off: 0, mend: 0, empty: 0, foes: [], cut: {}, field: null, seen: [], changed: true, halved: false }
  dfSound(server, mtSpot(place, MT_AT), 'minecraft:block.bell.use', 3, 0.6)
  if (mtHas(place, 'd')) dfTell(dfFight, 'heard', '鐘聲我聽到了。……它們也聽到了。先回供氧室。')
  else dfTell(dfFight, 'heard', '等等，你們先別動。外面有腳步聲，很多，是金屬的。……它們朝供氧室來了。')
  return true
}

function dfWarn(fight, i) {
  const wave = DF_WAVES[i]
  fight.told = i + 1
  fight.field = dfField(fight.level, fight.place, wave.side)
  dfDraw(fight, wave.side)
  dfSound(fight.server, mtSpot(fight.place, MT_AT), 'minecraft:block.note_block.bell', 3, 0.7)
  dfTell(fight, 'heard', i === DF_WAVES.length - 1 ? '最後一批，正門！裡面有一個走得很重，小心。' : `下一批：${wave.name}。路線畫在地上了。`)
}

function dfWave(fight, i) {
  const wave = DF_WAVES[i]
  const crowd = dfCrowd(wave.kinds, dfGuards(fight.level, fight.place).length)
  fight.wave = i + 1
  dfCut(fight, wave.side)
  crowd.forEach((kind, k) => { dfSpawn(fight, wave.side, kind, k, crowd.length) })
}

function dfSecond(fight) {
  fight.second++
  const guards = dfGuards(fight.level, fight.place).length
  fight.empty = guards > 0 ? 0 : fight.empty + 1
  if (fight.empty >= DF_EMPTY) return dfEnd(fight, 'left')
  if (fight.second >= DF_SECONDS && !fight.off) return dfEnd(fight, 'won')
  if (fight.told < DF_WAVES.length && fight.second >= fight.told * 60 - DF_WARN) dfWarn(fight, fight.told)
  if (fight.wave < DF_WAVES.length && fight.second >= fight.wave * 60) dfWave(fight, fight.wave)
  dfHits(fight)
  if (fight.off) dfMend(fight)
  if (dfFight) dfBar(fight)
}

function dfEnd(fight, how) {
  dfFight = null
  fight.server.runCommandSilent(`bossbar remove ${DF_BAR}`)
  fight.place.fight = false
  if (how === 'won' && !fight.place.won) {
    fight.place.won = true
    fight.place.given = null
    fight.place.power = 0
  }
  moWrite(fight.server, fight.place)
  dfHere(fight.level, fight.place).forEach(player => { player.sendData('egsf_route', { y: 0, points: '', warn: 0 }) })
  dfPut(fight.server, fight.level, fight.place)
  if (how === 'won') dfWin(fight)
  else if (how === 'lost') dfTell(fight, '', '……它們走了，備用供氧撐住了。人都在就好。準備好了，再點一次終端。')
  else asSayAll(fight.server, '', '前哨站那邊沒有腳步聲了，兩邊的都沒有。供氧還在，下次再守。')
}

function dfWin(fight) {
  const here = dfHere(fight.level, fight.place)
  here.forEach(player => { player.addTag(DF_WON) })
  dfSound(fight.server, mtSpot(fight.place, MT_AT), 'minecraft:ui.toast.challenge_complete', 2, 1)
  dfTell(fight, 'smile', mtHas(fight.place, 'd') ? '全部退了。這次我聽得很清楚，一步都沒漏。' : '腳步聲……遠了。你們守住了！警報塔修好的話，下次我就能早點告訴你們。')
}

// Everything as it was before: no monsters, walls shut, air. Also after a stop in the middle.
function dfPut(server, level, place) {
  const p = dfPos(place, 0, 0, 0)
  level.getEntitiesOfClass(Java.loadClass('net.minecraft.world.entity.Mob'), new DF_BOX(p.getX() - 90, p.getY() - 40, p.getZ() - 90, p.getX() + 90, p.getY() + 60, p.getZ() + 90)).forEach(mob => {
    if (!mob.getTags().contains(DF_FOE)) return
    dfRun(server, `particle minecraft:large_smoke ${mob.getX().toFixed(1)} ${(mob.getY() + 1).toFixed(1)} ${mob.getZ().toFixed(1)} 0.3 0.5 0.3 0.02 12`)
    mob.discard()
  })
  dfAir(level, place, true)
  console.info(`[eg_moon_defence] ${dfShut(server, level, place)} blocks put back`)
  moLoad(server, place, 'remove')
}

function dfClean(server, level) {
  const place = moRead(server)
  if (!place || !place.fight) { dfChecked = true; return }
  if (!moReady(level, place)) return moLoad(server, place, 'add')
  dfChecked = true
  place.fight = false
  moWrite(server, place)
  server.runCommandSilent(`bossbar remove ${DF_BAR}`)
  dfPut(server, level, place)
  console.info('[eg_moon_defence] put back after a stop in the middle of a fight')
}

// The first time they come by themselves, once somebody has been there for a while.
function dfWait(server, level) {
  const place = mtOpen(server)
  if (!place || place.grade !== 'e' || place.tried || dfGuards(level, place).length === 0) return
  if (++dfCalm >= DF_CALM) dfBegin(server, level, place)
}

function dfTick(server) {
  const tick = server.getTickCount()
  if (dfFight && tick % 10 === 3) {
    dfFight.foes = dfFight.foes.filter(foe => foe.mob.isAlive() && !foe.mob.isRemoved())
    dfFight.foes.forEach(foe => { dfLead(dfFight, foe) })
  }
  if (tick % 20 !== 13) return
  if (dfFight) return dfSecond(dfFight)
  const level = server.getLevel(MO_MOON)
  if (!level) return
  if (!dfChecked) return dfClean(server, level)
  dfWait(server, level)
}

ServerEvents.tick(event => { moGuard('defence', () => dfTick(event.server)) })
