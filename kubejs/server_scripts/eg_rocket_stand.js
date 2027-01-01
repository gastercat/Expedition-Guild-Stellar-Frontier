// Expedition Guild: putting the rocket together at the launch console
//
// docs/design/12_EGSF_Chapter_Content.md §3 "火箭組裝台". The console stands within
// RK_REACH blocks of a launch pad. Parts go in one at a time by right-click, in the order
// of global.EG_ROCKET_STEPS (startup_scripts/eg_rocket_stand.js), by anybody. Then a bucket
// of RP-1 and a canister of liquid oxygen, a static fire, and Ad Astra's own
// tier_1_rocket stands on the pad.
//
// - The world keeps every stand under RK_STORE: "dimension|x|y|z" of the console -> JSON
//   { pad, turn, done, rp1, lox }. The fire itself is not saved: with both propellants in
//   and no fire running, the next click lights it (server stopped in the middle).
// - RK_UPKEEP looks whether console and pad are still there, whatever took them away, and
//   gives every part back. Nothing is given back twice: the entry goes first.
// - Clients near get the state with every change and again every upkeep, so somebody who
//   walks up sees it too. They only animate what is new to them.
// - The space is checked with the shape of the model, not Ad Astra's narrow box, and the
//   sky, because Ad Astra blows up a rocket that hits something on its way.
//
// Sources: store and keys as eg_guild_npc.js; scheduleInTicks and sendData as
// eg_upgrade_altar.js; launch_pad[part=center]: LaunchPadPartProperty (javap, ad_astra
// 1.15.20). BlockContainerJS#popItem: kubejs-forge-2001.6.5 (javap), first use.

const RK_STORE = 'egsfRocketStands'
const RK_BLOCK = 'egsf:rocket_console'
const RK_PAD = 'ad_astra:launch_pad'
const RK_SHIP = 'ad_astra:tier_1_rocket'
const RK_REACH = 8
const RK_REACH_UP = 3
const RK_VIEW = 128
const RK_UPKEEP = 40
const RK_SETTLE = 34            // ticks until the last part has arrived, before the engine may light
const RK_FIRE = 100             // ticks of static fire
const RK_RP1 = 'egsf:rp1_bucket'
const RK_LOX = 'egsf:lox_canister'
const RK_SIDES = { north: [0, -1, 180], south: [0, 1, 0], west: [-1, 0, 90], east: [1, 0, -90] }
const RK_AABB = Java.loadClass('net.minecraft.world.phys.AABB')
const RK_POS = Java.loadClass('net.minecraft.core.BlockPos')
const RK_DUST = Java.loadClass('net.minecraft.core.particles.DustParticleOptions')
const RK_VEC = Java.loadClass('org.joml.Vector3f')
const RK_RED = new RK_DUST(new RK_VEC(1, 0.15, 0.1), 2)
const RK_NAMES = {
  'egsf:rocket_engine': '推進器', 'egsf:rocket_hull': '機身段', 'egsf:propellant_bay': '推進劑艙', 'egsf:rune_circuit': '符文電路板',
  'egsf:heat_tile': '龍鋼隔熱瓦', 'egsf:nav_gyro': '導航陀螺儀', 'ad_astra:rocket_fin': '火箭尾翼',
  'egsf:rp1_bucket': '一桶 RP-1', 'egsf:lox_canister': '一瓶液氧'
}
const RK_BUILT = 'eg.built.rocket'     // a tag, not a stage: gamestage tasks read tags (VERIFIED_FORMATS.md). Ends the assembly quest of Ch7
const rkBurning = {}            // stand key -> tick its fire ends
const rkReady = {}              // stand key -> tick its last part has arrived
let rkLogged = {}

function rkGuard(label, action) {
  try {
    return action()
  } catch (e) {
    if (!rkLogged[label]) console.error(`[eg_rocket_stand] ${label}: ${e}`)
    rkLogged[label] = true
    return null
  }
}

function rkSteps() { return global.EG_ROCKET_STEPS }

// ---- what is saved
function rkBook(server) {
  const data = server.persistentData
  if (!data.contains(RK_STORE)) data.put(RK_STORE, {})
  return data.getCompound(RK_STORE)
}

function rkRead(server, key) {
  const text = String(rkBook(server).getString(key))
  return text ? JSON.parse(text) : null
}

function rkWrite(server, key, stand) {
  rkBook(server).putString(key, JSON.stringify(stand))
  rkLid(server, key, stand.done === rkSteps().length)
  rkTell(server, key, stand, 'stand')
}

// The lid over the switch, up or down. Nothing when the console is gone.
function rkLid(server, key, up) {
  const place = npcPlace(server, key)
  const block = place.level.getBlock(place.x, place.y, place.z)
  if (String(block.id) !== RK_BLOCK || String(block.properties.open) === String(up)) return
  block.set(RK_BLOCK, { facing: String(block.properties.facing), open: String(up) })
}

function rkKeys(server) {
  const keys = []
  rkBook(server).getAllKeys().forEach(k => keys.push(String(k)))
  return keys
}

// op: stand, fire, gone (taken apart), done (the rocket is there now)
function rkTell(server, key, stand, op) {
  const place = npcPlace(server, key)
  const data = { op: op, key: key, ticks: RK_FIRE, stand: JSON.stringify(stand) }
  place.level.getPlayers().forEach(player => {
    if (npcFar(player, place.x, place.y, place.z) < RK_VIEW * RK_VIEW) player.sendData('egsf_rocket_stand', data)
  })
}

// ---- the pad
function rkIsPad(level, x, y, z) {
  const block = level.getBlock(x, y, z)
  return String(block.id) === RK_PAD && String(block.properties.part) === 'center'
}

function rkFindPad(level, x, y, z) {
  let best = null
  let far = 9999
  for (let dx = -RK_REACH; dx <= RK_REACH; dx++) {
    for (let dz = -RK_REACH; dz <= RK_REACH; dz++) {
      for (let dy = -RK_REACH_UP; dy <= RK_REACH_UP; dy++) {
        let d = dx * dx + dy * dy + dz * dz
        if (d >= far || !rkIsPad(level, x + dx, y + dy, z + dz)) continue
        best = [x + dx, y + dy, z + dz]
        far = d
      }
    }
  }
  return best
}

// The windows look at the console, or at least to its side of the pad.
function rkTurn(pad, x, z) {
  const dx = x - pad[0]
  const dz = z - pad[2]
  if (Math.abs(dx) > Math.abs(dz)) return dx > 0 ? 'east' : 'west'
  return dz > 0 ? 'south' : 'north'
}

// Offsets the ship takes up: [to its right, up, towards its back].
function rkShape() {
  const cells = []
  for (let up = 1; up <= 11; up++) {
    let wide = up > 8 ? 1 : 2
    for (let r = -wide; r <= wide; r++) for (let b = -1; b <= 1; b++) cells.push([r, up, b])
    if (up > 3) continue
    for (let r = 3; r <= 5; r++) cells.push([r, up, 0], [-r, up, 0])
    for (let r = -2; r <= 2; r++) cells.push([r, up, 2])
  }
  return cells
}
const RK_SHAPE = rkShape()

function rkBlocked(level, stand) {
  const side = RK_SIDES[stand.turn]
  const found = []
  RK_SHAPE.forEach(c => {
    const pos = new RK_POS(stand.pad[0] - side[1] * c[0] + side[0] * c[2], stand.pad[1] + c[1], stand.pad[2] + side[0] * c[0] + side[1] * c[2])
    if (!level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()) found.push(pos)
  })
  return found
}

function rkRocketThere(level, pad) {
  const box = new RK_AABB(pad[0] - 1, pad[1] - 1, pad[2] - 1, pad[0] + 2, pad[1] + 4, pad[2] + 2)
  return level.getEntitiesWithin(box).some(e => String(e.getType()).indexOf('ad_astra:tier_') === 0)
}

// Says why not and returns false, or true.
function rkRoom(player, level, stand) {
  if (rkRocketThere(level, stand.pad)) {
    rkSay(player, '發射台上已經有一架了，先飛走，或把它收起來。')
    return false
  }
  const blocked = rkBlocked(level, stand)
  if (blocked.length > 0) {
    blocked.slice(0, 60).forEach(p => level.sendParticles(player, RK_RED, true, p.getX() + 0.5, p.getY() + 0.5, p.getZ() + 0.5, 6, 0.25, 0.25, 0.25, 0))
    rkSay(player, `火箭站不下，有 ${blocked.length} 格擋到了，紅色的地方要清掉。左右各留 5 格，上面留 11 格。`)
    return false
  }
  if (!level.canSeeSky(new RK_POS(stand.pad[0], stand.pad[1] + 12, stand.pad[2]))) {
    rkSay(player, '發射台上面有東西。火箭是往上飛的，屋頂要先拆。')
    return false
  }
  return true
}

// ---- hands
function rkSay(player, text) { player.tell('§e[工程部] ' + text) }

// What it wants next: an item id, or null when nothing is missing.
function rkWants(stand) {
  const steps = rkSteps()
  if (stand.done < steps.length) return [steps[stand.done].item]
  const fuel = []
  if (!stand.rp1) fuel.push(RK_RP1)
  if (!stand.lox) fuel.push(RK_LOX)
  return fuel
}

function rkStatus(player, stand) {
  const want = rkWants(stand)
  const total = rkSteps().length
  if (want.length === 0) return
  player.setStatusMessage(stand.done < total ? Text.gold(`${stand.done}/${total}　下一個：${RK_NAMES[want[0]]}`)
    : Text.aqua('零件齊了。點火測試還要：' + want.map(id => RK_NAMES[id]).join('、')))
}

function rkPay(player, item) {
  if (player.isCreative()) return
  player.getMainHandItem().shrink(1)
  if (item === RK_RP1) player.give('minecraft:bucket')
}

function rkClick(player, level, block) {
  const server = player.getServer()
  const key = npcKey(level, block.x, block.y, block.z)
  const now = server.getTickCount()
  if (rkBurning[key]) return player.setStatusMessage(Text.red('點火中，退後。'))
  let stand = rkRead(server, key)
  if (!stand || (stand.done === 0 && !rkIsPad(level, stand.pad[0], stand.pad[1], stand.pad[2]))) stand = rkNew(player, server, level, block)
  if (!stand) return
  const held = String(player.getMainHandItem().id)
  const want = rkWants(stand)
  if (want.length === 0) return rkLight(player, server, key, stand)
  if (want.indexOf(held) < 0) return rkStatus(player, stand)
  if (stand.done === 0 && !rkRoom(player, level, stand)) return
  rkPay(player, held)
  if (held === RK_RP1) stand.rp1 = true
  else if (held === RK_LOX) stand.lox = true
  else {
    stand.done++
    rkReady[key] = now + RK_SETTLE
  }
  rkWrite(server, key, stand)
  rkSound(level, stand.pad, held === RK_RP1 || held === RK_LOX ? 'minecraft:item.bucket.empty' : 'minecraft:block.piston.extend', 0.8, 0.7)
  if (held !== RK_RP1 && held !== RK_LOX) server.scheduleInTicks(RK_SETTLE - 6, () => rkGuard('clank', () => {
    rkSound(level, stand.pad, 'minecraft:block.anvil.land', 0.35, 0.8)
    rkSound(level, stand.pad, 'ad_astra:wrench', 1, 0.9)
  }))
  rkStatus(player, stand)
  if (rkWants(stand).length === 0) rkLight(player, server, key, stand)
}

function rkNew(player, server, level, block) {
  const pad = rkFindPad(level, block.x, block.y, block.z)
  if (!pad) {
    rkSay(player, `附近 ${RK_REACH} 格內沒有發射台。控制台要放在它旁邊。`)
    return null
  }
  const here = npcKey(level, block.x, block.y, block.z)
  const taken = rkKeys(server).some(key => {
    const other = rkRead(server, key)
    return key !== here && key.split('|')[0] === String(level.dimension) && other.done > 0 && other.pad.join() === pad.join()
  })
  if (taken) {
    rkSay(player, '另一台控制台正在用這座發射台。')
    return null
  }
  return { pad: pad, turn: rkTurn(pad, block.x, block.z), done: 0, rp1: false, lox: false }
}

// ---- the static fire
function rkLight(player, server, key, stand) {
  const level = npcPlace(server, key).level
  if (!rkRoom(player, level, stand)) return
  const wait = Math.max(1, (rkReady[key] || 0) - server.getTickCount())
  rkBurning[key] = server.getTickCount() + wait + RK_FIRE
  server.scheduleInTicks(wait, () => rkGuard('light', () => {
    if (!rkBurning[key]) return
    rkTell(server, key, stand, 'fire')
    rkSound(level, stand.pad, 'ad_astra:rocket', 1.5, 1)
    rkSound(level, stand.pad, 'minecraft:entity.generic.explode', 0.6, 0.5)
  }))
  server.scheduleInTicks(wait + RK_FIRE, () => rkGuard('finish', () => rkFinish(server, key)))
}

function rkFinish(server, key) {
  if (!rkBurning[key]) return
  delete rkBurning[key]
  delete rkReady[key]
  const stand = rkRead(server, key)
  if (!stand) return
  if (!rkStanding(server, key, stand)) return rkRefund(server, key, stand)
  const level = npcPlace(server, key).level
  const pad = stand.pad
  rkBook(server).remove(key)
  rkLid(server, key, false)
  const rocket = level.createEntity(RK_SHIP)
  rocket.setPosition(pad[0] + 0.5, pad[1] + 0.125, pad[2] + 0.5)
  rocket.setYaw(RK_SIDES[stand.turn][2])
  rocket.spawn()
  rkTell(server, key, stand, 'done')
  bospCommand(level, pad[0] + 0.5, pad[1] + 1, pad[2] + 0.5, 'stopsound @a[distance=..64] block ad_astra:rocket')
  rkSound(level, pad, 'minecraft:block.beacon.power_select', 1, 1.2)
  level.getPlayers().forEach(player => {
    if (npcFar(player, pad[0], pad[1], pad[2]) < 48 * 48) rkBuilt(player)
  })
}

function rkBuilt(player) {
  player.tell('§b[工程部] 靜態點火通過，推力正常。……好，它現在是一架火箭了。')
  player.addTag(RK_BUILT)
}

function rkSound(level, pad, name, loud, pitch) {
  bospCommand(level, pad[0] + 0.5, pad[1] + 1, pad[2] + 0.5, `playsound ${name} block @a[distance=..48] ~ ~ ~ ${loud} ${pitch}`)
}

// ---- taken apart
function rkRefund(server, key, stand) {
  rkBook(server).remove(key)
  delete rkBurning[key]
  delete rkReady[key]
  const place = npcPlace(server, key)
  rkLid(server, key, false)
  const back = {}
  rkSteps().slice(0, stand.done).forEach(step => { back[step.item] = (back[step.item] || 0) + 1 })
  if (stand.rp1) back[RK_RP1] = 1
  if (stand.lox) back[RK_LOX] = 1
  const block = place.level.getBlock(place.x, place.y, place.z)
  Object.keys(back).forEach(id => { for (let i = 0; i < back[id]; i++) block.popItem(Item.of(id)) })
  bospCommand(place.level, stand.pad[0] + 0.5, stand.pad[1] + 1, stand.pad[2] + 0.5, 'stopsound @a[distance=..64] block ad_astra:rocket')
  rkTell(server, key, stand, 'gone')
}

function rkKeep(server, key) {
  const stand = rkRead(server, key)
  const place = npcPlace(server, key)
  if (!rkLoaded(place.level, place.x, place.z) || !rkLoaded(place.level, stand.pad[0], stand.pad[2])) return
  if (rkStanding(server, key, stand)) rkTell(server, key, stand, 'stand')
  else rkRefund(server, key, stand)
}

function rkStanding(server, key, stand) {
  const place = npcPlace(server, key)
  return String(place.level.getBlock(place.x, place.y, place.z).id) === RK_BLOCK && rkIsPad(place.level, stand.pad[0], stand.pad[1], stand.pad[2])
}

function rkLoaded(level, x, z) { return level && level.hasChunkAt(new RK_POS(x, 0, z)) }

BlockEvents.rightClicked(RK_BLOCK, event => {
  if (event.hand !== 'MAIN_HAND' || event.player.isShiftKeyDown()) return
  rkGuard('click', () => rkClick(event.player, event.level, event.block))
  event.cancel()
})

// at once when somebody breaks the console; the upkeep finds every other way
BlockEvents.broken(RK_BLOCK, event => {
  rkGuard('broken', () => rkBroken(event.server, npcKey(event.level, event.block.x, event.block.y, event.block.z)))
})

function rkBroken(server, key) {
  server.scheduleInTicks(1, () => rkGuard('broken', () => { if (rkRead(server, key)) rkKeep(server, key) }))
}

ServerEvents.tick(event => {
  if (event.server.getTickCount() % RK_UPKEEP === 0) rkKeys(event.server).forEach(key => rkGuard('upkeep', () => rkKeep(event.server, key)))
})

ServerEvents.recipes(event => {
  event.shaped(RK_BLOCK, ['GLG', 'RBR', 'SSS'], {
    G: 'minecraft:glass_pane', L: 'minecraft:lever', R: 'minecraft:redstone', B: 'create:brass_casing', S: '#ad_astra:steel_plates'
  }).id('egsf:rocket_console')
})
