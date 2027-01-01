// Expedition Guild: the outpost on the moon is attacked, and held
//
// docs/design/12_EGSF_Chapter_Content.md §3 "守備戰". It is won by the time the device lasts,
// not by what is killed. Where the outpost is: eg_moon_outpost.js; its blocks and its air:
// eg_moon_outpost_repair.js; who starts it: eg_moon_outpost_terminal.js.
//
// - DF_WAVES come a minute apart, from the gate or through a sealed port of a room, which they
//   cut open. DF_WARN seconds before, the way they will take is drawn on the floor.
// - The first battle is for the air alone (DF_WAVES). Once the power is back (grade p) it is for three devices at once
//   (DF_HARD): a wave is then several groups, each with a side to come from and a device to go for. Without the power the
//   turrets and the lights are out, without the alarm nobody sees the ways. Lost is it when all three are off.
// - The way is a field: for every place on the floor, the next one towards the device, away
//   from walls and furniture (dfField, 0.1 s). Told only where to go, monsters get lost: of 20
//   in the probe of 2026-12-30 three quarters never arrived; with the field 18 did.
// - A monster that has a player within DF_LEASH fights; all others go on and hit the device,
//   one point a second each. They are on one team, or the Prowler kills the rest.
// - A device at 0 is off, until somebody has stood by it for DF_MEND seconds. If all of them are
//   off for DF_LAST seconds, the fight is lost. Nothing is taken for that.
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
// at: the device itself, where hands mend it; goal: the floor before it, where monsters go
const DF_DEVICES = {
  air: { name: '供氧', at: [-30, 0, -6], goal: [-30, -4], half: '供氧只剩一半了，機器的聲音變得很吵。快回去！', off: '供氧停了！頭盔，先戴頭盔！然後站到終端旁邊，把它修回來。', on: '……有風了。供氧回來了，繼續守住它。' },
  power: { name: '電力', at: [30, 0, -7], goal: [30, -5], half: '配電盤那邊一直在跳。燈快撐不住了！', off: '電斷了……燈、砲台，全都停了。東邊的配電盤，去一個人！', on: '嗡——……回來了。砲台也抬頭了。' },
  alarm: { name: '警報', at: [4, 0, 36], goal: [2, 36], half: '警報塔在晃……再這樣下去，我會看不到它們從哪裡來。', off: '……糟了，我聽不清楚了。路線畫不出來，你們自己看四周！正門的鐘，快！', on: '好，我又看得到了。……它們就在那邊。' }
}
const DF_HP_HARD = 200                    // of each, when there are three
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
  [['S', 'air', [DF_HUSK, DF_HUSK, DF_BOW]]],
  [['N', 'air', [DF_HUSK, DF_AXE, DF_EYE]]],
  [['E', 'air', [DF_BOW, DF_BOW, DF_AXE, DF_EYE]]],
  [['W', 'air', [DF_HUSK, DF_HUSK, DF_EYE, DF_EYE]]],
  [['S', 'air', [DF_BEAST, DF_AXE, DF_EYE, DF_BOW]]]
]
// In the second battle the turrets help: with the first one's monsters eight of them won alone (2027-01-02).
const DF_TOUGH = 2                        // times their health
const DF_BLOW = 2                         // what one of them takes off a device in a second
// The second battle: [side, device, kinds] for every group.
const DF_HARD = [
  [['S', 'alarm', [DF_HUSK, DF_HUSK, DF_BOW]]],
  [['W', 'air', [DF_HUSK, DF_HUSK, DF_EYE]], ['E', 'power', [DF_BOW, DF_BOW]]],
  [['N', 'power', [DF_HUSK, DF_HUSK, DF_AXE, DF_EYE]], ['S', 'alarm', [DF_BOW, DF_BOW]]],
  [['S', 'alarm', [DF_HUSK, DF_AXE, DF_BOW]], ['W', 'air', [DF_HUSK, DF_EYE, DF_EYE]]],
  [['N', 'air', [DF_BEAST, DF_EYE]], ['E', 'power', [DF_AXE, DF_AXE, DF_BOW]], ['S', 'alarm', [DF_HUSK, DF_HUSK]]]
]
const DF_SIDE_NAMES = { S: '正門', N: '北側採礦站', E: '東側倉庫', W: '西側，就在供氧室後面' }
const DF_SIDE_SHORT = { S: '正門', N: '北側', E: '東側', W: '西側' }
const DF_HELD = 'eg.outpost.held'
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
  const plans = ['e'].concat(mtHas(place, 'p') ? ['p'] : [], place.sphere ? ['c'] : [], mtHas(place, 'c') ? ['l'] : [])
  const later = {}                         // what a later repair changed is in its plan, not in those before
  return plans.reverse().reduce((sum, grade) => sum + dfLayer(server, level, place, mgRead(level, grade), later), 0)
}

function dfLayer(server, level, place, plan, later) {
  const set = dfFill(server, level, place, plan, later)
  plan.cells.forEach(cell => { later[cell[0]] = true })
  return set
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

function dfField(level, place, side, to) {
  const field = { open: dfFloor(level, place, side), far: [], next: [], rings: [[]] }
  for (let i = 0; i < 9216; i++) { field.far.push(-1); field.next.push(-1) }
  const goal = dfAt(to[0], to[1])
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

function dfDraw(fight, group) {
  const points = dfRoute(group.field, group.side)
  if (points.length < 2 || dfDevice(fight, 'alarm') && dfDevice(fight, 'alarm').off) return
  const base = dfPos(fight.place, 0, 0, 0)
  const text = points.map(p => `${(base.getX() + p[0]).toFixed(2)},${(base.getZ() + p[1]).toFixed(2)}`).join(';')
  dfHere(fight.level, fight.place).forEach(player => { player.sendData('egsf_route', { id: group.id, y: base.getY(), points: text, warn: Math.max(1, group.comes - fight.second) }) })
}

// ---- the monsters
function dfCrowd(kinds, players) {
  const most = Math.min(DF_MOST, Math.ceil(kinds.length * (1 + DF_MORE * (Math.max(1, players) - 1))))
  const small = kinds.filter(kind => kind !== DF_BEAST)
  const all = kinds.slice()
  while (all.length < most) all.push(small[all.length % small.length])
  return all
}

function dfSpawn(fight, group, kind, i, of) {
  const side = group.side
  const wide = (i - (of - 1) / 2) * Math.min(1.2, 6 / of)
  const x = DF_FROM[side][0] + (side === 'S' || side === 'N' ? wide : 0)
  const z = DF_FROM[side][1] + (side === 'S' || side === 'N' ? 0 : wide)
  const base = dfPos(fight.place, 0, 0, 0)
  const mob = fight.level.createEntity(kind)
  mob.setPosition(base.getX() + x + 0.5, fight.level.getHeight(DF_TOP, Math.floor(base.getX() + x), Math.floor(base.getZ() + z)), base.getZ() + z + 0.5)
  mob.setPersistenceRequired()
  mob.addTag(DF_FOE)
  if (DF_ARMS[kind]) mob.setMainHandItem(DF_ARMS[kind])
  if (fight.hard) {
    mob.setMaxHealth(mob.getMaxHealth() * DF_TOUGH)
    mob.setHealth(mob.getMaxHealth())
  }
  mob.spawn()
  fight.server.runCommandSilent(`team join ${DF_TEAM} ${mob.getStringUuid()}`)
  fight.foes.push({ mob: mob, side: side, aim: dfDevice(fight, group.aim), field: group.field, still: 0, was: null, to: -1 })
}

function dfAway(fight, foe) {
  const base = dfPos(fight.place, 0, 0, 0)
  return [foe.mob.getX() - base.getX() - 0.5, foe.mob.getZ() - base.getZ() - 0.5, foe.mob.getY() - base.getY()]
}

function dfAtDevice(at, goal) { return Math.abs(at[2]) < 3 && Math.sqrt((at[0] - goal[0]) * (at[0] - goal[0]) + (at[1] - goal[1]) * (at[1] - goal[1])) < DF_REACH }

// True when it has somebody to fight.
function dfBusy(foe) {
  const prey = foe.mob.getTarget()
  if (!prey) return false
  if (!prey.isPlayer()) {                     // husks go for villagers, and the one here cannot be hurt
    foe.mob.setTarget(null)
    return false
  }
  if (foe.mob.distanceToEntity(prey) < DF_LEASH) return true
  foe.mob.setTarget(null)
  return false
}

function dfLead(fight, foe) {
  const at = dfAway(fight, foe)
  if (dfBusy(foe) || dfAtDevice(at, foe.aim.goal)) { foe.still = 0; return }
  const moved = foe.was ? Math.abs(at[0] - foe.was[0]) + Math.abs(at[1] - foe.was[1]) : 9
  foe.was = at
  foe.still = moved < 0.4 ? foe.still + 1 : Math.max(0, foe.still - 1)
  let i = dfNear(foe.field, Math.round(at[0]), Math.round(at[1]))
  if (i < 0) i = dfNear(foe.field, Math.round(DF_FROM[foe.side][0] * 0.91), Math.round(DF_FROM[foe.side][1] * 0.91))
  if (i < 0) return
  const ahead = foe.still > 4 ? 2 : 7
  for (let k = 0; k < ahead; k++) if (foe.field.next[i] >= 0) i = foe.field.next[i]
  const goal = dfPos(fight.place, i % 96 - 48, 0, Math.floor(i / 96) - 48)
  if (foe.still > 12) {                                                         // six seconds at one place: put back on the way
    foe.mob.setPosition(goal.getX() + 0.5, goal.getY(), goal.getZ() + 0.5)
    foe.still = 0
  } else if (foe.still > 0 || foe.to !== i) foe.mob.getNavigation().moveTo(goal.getX() + 0.5, goal.getY(), goal.getZ() + 0.5, 1)
  foe.to = i
}

// ---- the devices
function dfDevice(fight, key) { return fight.devices.filter(one => one.key === key)[0] }
function dfDeviceAt(fight, one) { return mtSpot(fight.place, one.at) }

function dfHits(fight, one) {
  let hits = 0
  fight.foes.forEach(foe => {
    if (foe.aim !== one || !dfAtDevice(dfAway(fight, foe), one.goal) || foe.mob.getTarget()) return
    foe.mob.swing('main_hand')
    hits++
  })
  if (hits === 0 || one.off) return
  one.hp = Math.max(0, one.hp - hits * (fight.hard ? DF_BLOW : 1))
  dfSound(fight.server, dfDeviceAt(fight, one), 'minecraft:entity.iron_golem.damage', 0.8, 0.8)
  if (!one.halved && one.hp <= fight.hp / 2) {
    one.halved = true
    dfTell(fight, 'heard', one.half)
  }
  if (one.hp === 0) dfOff(fight, one)
}

function dfAir(level, place, on) {
  if (on) return mgAir(level, place, true)
  const plan = mgRead(level, 'e')
  const wet = {}
  const cells = new MG_LIST()
  plan.cells.forEach(cell => { if (cell[2] >= 0 && String(plan.states[cell[2]].getBlock().getId()) === 'minecraft:water') wet[cell[0]] = true })
  plan.air.forEach(at => { if (!wet[at]) cells.add(mgSpot(place, at)) })
  if (mtHas(place, 'p')) mgRead(level, 'p').air.forEach(at => { cells.add(mgSpot(place, at)) })
  if (place.sphere) mgRead(level, 'c').air.forEach(at => { cells.add(mgSpot(place, at)) })
  MG_OXYGEN[MG_MANY.set](level, cells, false)
  MG_HEAT[MG_MANY.heat](level, cells, DF_COLD)
  return cells.size()
}

// Without power the lanterns burn blue: weaker, but no floor is dark enough for more monsters.
function dfLights(level, place, on) {
  const from = on ? 'minecraft:soul_lantern' : 'minecraft:lantern'
  const plan = mgRead(level, 'e')
  plan.cells.forEach(cell => { if (cell[2] >= 0 && String(plan.states[cell[2]].getBlock().getId()) === 'minecraft:lantern') dfLight(level, mgSpot(place, cell[0]), from, on ? 'minecraft:lantern' : 'minecraft:soul_lantern') })
}

function dfLight(level, pos, from, to) {
  const block = level.getBlock(pos)
  if (String(block.id) === from) block.set(to, { hanging: String(block.properties.hanging) })
}

// What is gone with a device, and back with it. The store is read anew: the turrets write in it meanwhile.
function dfSwitch(fight, one, on) {
  if (one.key === 'air') dfAir(fight.level, fight.place, on)
  if (one.key === 'power') {
    dfDark(fight.server, !on)
    dfLights(fight.level, fight.place, on)
  }
  if (one.key === 'alarm' && !on) dfWipe(fight)
  if (one.key === 'alarm' && on) fight.groups.filter(group => group.field && group.comes > fight.second - 30).forEach(group => { dfDraw(fight, group) })
}

function dfDark(server, dark) {
  const place = moRead(server)
  place.dark = dark
  moWrite(server, place)
}

function dfWipe(fight) { dfHere(fight.level, fight.place).forEach(player => { player.sendData('egsf_route', { id: 'all', y: 0, points: '', warn: 0 }) }) }

function dfOff(fight, one) {
  one.off = true
  one.mend = 0
  dfSwitch(fight, one, false)
  dfSound(fight.server, dfDeviceAt(fight, one), 'minecraft:block.beacon.deactivate', 3, 0.6)
  dfTell(fight, 'heard', one.out)
}

function dfBeside(player, p) { return Math.abs(player.getX() - p.getX() - 0.5) < 3.2 && Math.abs(player.getZ() - p.getZ() - 0.5) < 3.2 && Math.abs(player.getY() - p.getY()) < 3 }

function dfMend(fight, one) {
  const p = dfDeviceAt(fight, one)
  const hands = dfGuards(fight.level, fight.place).filter(player => dfBeside(player, p)).length
  if (hands > 0) {
    one.mend += Math.min(2, hands)
    dfSound(fight.server, p, 'minecraft:block.anvil.use', 0.5, 1.6)
  }
  if (one.mend < DF_MEND) return
  one.off = false
  one.hp = Math.round(fight.hp * DF_MENDED / DF_HP)
  dfSwitch(fight, one, true)
  dfSound(fight.server, p, 'minecraft:block.beacon.activate', 2, 1)
  dfTell(fight, 'smile', one.on)
}

// ---- the bar on top of the screen
function dfWord(one) { return one.off ? `${one.name} 停止${one.mend > 0 ? ` 修復 ${Math.floor(one.mend / DF_MEND * 100)}%` : ''}` : `${one.name} ${one.hp}` }

function dfBar(fight) {
  const left = Math.max(0, DF_SECONDS - fight.second)
  const clock = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`
  const off = fight.devices.filter(one => one.off).length
  const all = off === fight.devices.length
  let words = `${fight.devices.map(one => dfWord(one)).join('　')}　撐過 ${clock}`
  if (fight.second < 0) words = `敵人 ${-fight.second} 秒後抵達　${fight.hard ? '分頭守住供氧、電力、警報' : '先回供氧室'}`
  else if (all) words = `${fight.hard ? '全部停止' : '供氧停止'}　站在旁邊修復 ${Math.floor(Math.max.apply(null, fight.devices.map(one => one.mend)) / DF_MEND * 100)}%　剩 ${DF_LAST - fight.dead} 秒`
  fight.server.runCommandSilent(`bossbar set ${DF_BAR} name ${JSON.stringify({ text: words })}`)
  fight.server.runCommandSilent(`bossbar set ${DF_BAR} color ${off > 0 || fight.devices.some(one => one.hp < fight.hp / 3) ? 'red' : fight.second < 0 ? 'yellow' : 'blue'}`)
  fight.server.runCommandSilent(`bossbar set ${DF_BAR} value ${fight.devices.reduce((sum, one) => sum + (one.off ? 0 : one.hp), 0)}`)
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

function dfNew(key, hp) {
  const kind = DF_DEVICES[key]
  return { key: key, name: kind.name, at: kind.at, goal: kind.goal, half: kind.half, out: kind.off, on: kind.on, hp: hp, off: false, mend: 0, halved: false }
}

function dfBegin(server, level, place) {
  if (dfFight) return false
  place.fight = true
  place.tried = true
  moWrite(server, place)
  moLoad(server, place, 'add')
  server.runCommandSilent(`team add ${DF_TEAM}`)
  server.runCommandSilent(`team modify ${DF_TEAM} friendlyFire false`)
  server.runCommandSilent(`bossbar add ${DF_BAR} {"text":""}`)
  const hard = mtHas(place, 'p')
  const hp = hard ? DF_HP_HARD : DF_HP
  const devices = (hard ? ['air', 'power', 'alarm'] : ['air']).map(key => dfNew(key, hp))
  server.runCommandSilent(`bossbar set ${DF_BAR} max ${hp * devices.length}`)
  dfFight = { server: server, level: level, place: place, hard: hard, waves: hard ? DF_HARD : DF_WAVES, devices: devices, hp: hp, dead: 0, second: -DF_COUNT - DF_WARN, wave: 0, told: 0, groups: [], empty: 0, foes: [], cut: {}, seen: [], changed: true }
  dfSound(server, mtSpot(place, MT_AT), 'minecraft:block.bell.use', 3, 0.6)
  if (hard) dfTell(dfFight, 'heard', '它們這次分開走了。……供氧、電力、警報，三邊都有。一個人守不完，讓砲台幫你們。')
  else if (mtHas(place, 'd')) dfTell(dfFight, 'heard', '鐘聲我聽到了。……它們也聽到了。先回供氧室。')
  else dfTell(dfFight, 'heard', '等等，你們先別動。外面有腳步聲，很多，是金屬的。……它們朝供氧室來了。')
  return true
}

// A way takes 0.1 s to work out: one a second, there are DF_WARN of them.
function dfWarn(fight, i) {
  fight.told = i + 1
  fight.waves[i].forEach((group, k) => { fight.groups.push({ id: `${i}_${k}`, wave: i, comes: i * 60, side: group[0], aim: group[1], kinds: group[2], field: null }) })
  dfSound(fight.server, mtSpot(fight.place, MT_AT), 'minecraft:block.note_block.bell', 3, 0.7)
  const alarm = dfDevice(fight, 'alarm')
  if (alarm && alarm.off) return dfTell(fight, 'heard', '……又有東西靠近了，方向聽不出來！')
  const where = fight.waves[i].map(group => fight.hard ? `${DF_SIDE_SHORT[group[0]]}去${DF_DEVICES[group[1]].name}` : DF_SIDE_NAMES[group[0]]).join('、')
  dfTell(fight, 'heard', i === fight.waves.length - 1 ? `最後一批，${where}！裡面有一個走得很重，小心。` : `下一批：${where}。路線畫在地上了。`)
}

function dfPaths(fight) {
  const group = fight.groups.filter(one => !one.field)[0]
  if (!group) return
  group.field = dfField(fight.level, fight.place, group.side, DF_DEVICES[group.aim].goal)
  dfDraw(fight, group)
}

function dfWave(fight, i) {
  const guards = dfGuards(fight.level, fight.place).length
  fight.wave = i + 1
  fight.groups.filter(group => group.wave === i).forEach(group => { dfComes(fight, group, guards) })
}

function dfComes(fight, group, guards) {
  if (!group.field) group.field = dfField(fight.level, fight.place, group.side, DF_DEVICES[group.aim].goal)
  const crowd = dfCrowd(group.kinds, guards)
  dfCut(fight, group.side)
  crowd.forEach((kind, k) => { dfSpawn(fight, group, kind, k, crowd.length) })
}

function dfSecond(fight) {
  fight.second++
  const guards = dfGuards(fight.level, fight.place).length
  fight.empty = guards > 0 ? 0 : fight.empty + 1
  if (fight.empty >= DF_EMPTY) return dfEnd(fight, 'left')
  const all = fight.devices.every(one => one.off)
  fight.dead = all ? fight.dead + 1 : 0
  if (fight.dead >= DF_LAST) return dfEnd(fight, 'lost')
  if (fight.second >= DF_SECONDS && !all) return dfEnd(fight, 'won')
  if (fight.told < fight.waves.length && fight.second >= fight.told * 60 - DF_WARN) dfWarn(fight, fight.told)
  else dfPaths(fight)
  if (fight.wave < fight.waves.length && fight.second >= fight.wave * 60) dfWave(fight, fight.wave)
  fight.devices.forEach(one => {
    dfHits(fight, one)
    if (one.off) dfMend(fight, one)
  })
  dfBar(fight)
}

function dfEnd(fight, how) {
  dfFight = null
  fight.server.runCommandSilent(`bossbar remove ${DF_BAR}`)
  const place = moRead(fight.server)           // not the one the fight began with: the turrets have used power since
  place.fight = false
  place.dark = false
  if (how === 'won' && !place.won) {
    place.won = true
    place.given = null
    place.power = 0
  }
  if (how === 'won' && fight.hard) place.held = true
  moWrite(fight.server, place)
  dfWipe(fight)
  dfPut(fight.server, fight.level, place)
  if (how === 'won') dfWin(fight)
  else if (how === 'lost') dfTell(fight, '', '……它們走了，備用供氧撐住了。人都在就好。準備好了，再點一次終端。')
  else asSayAll(fight.server, '', '前哨站那邊沒有腳步聲了，兩邊的都沒有。供氧還在，下次再守。')
}

function dfWin(fight) {
  const here = dfHere(fight.level, fight.place)
  here.forEach(player => { player.addTag(DF_WON); if (fight.hard) player.addTag(DF_HELD) })
  dfSound(fight.server, mtSpot(fight.place, MT_AT), 'minecraft:ui.toast.challenge_complete', 2, 1)
  const off = fight.devices.filter(one => one.off).length
  if (fight.hard) dfTell(fight, 'smile', off > 0 ? '……安靜了。有東西還在冒煙，可是你們都在。守住了。' : '三邊都守住了。……我剛剛一直在數腳步聲，最後只剩下你們的。')
  else dfTell(fight, 'smile', mtHas(fight.place, 'd') ? '全部退了。這次我聽得很清楚，一步都沒漏。' : '腳步聲……遠了。你們守住了！警報塔修好的話，下次我就能早點告訴你們。')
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
  dfLights(level, place, true)
  console.info(`[eg_moon_defence] ${dfShut(server, level, place)} blocks put back`)
  moLoad(server, place, 'remove')
}

function dfClean(server, level) {
  const place = moRead(server)
  if (!place || !place.fight) { dfChecked = true; return }
  if (!moReady(level, place)) return moLoad(server, place, 'add')
  dfChecked = true
  place.fight = false
  place.dark = false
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
