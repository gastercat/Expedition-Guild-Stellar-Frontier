// Expedition Guild: the guild repair bench
//
// docs/design/11_EGSF_Guild_Arsenal.md §10 (Project Maintainer, 2026-12-17/18):
// guild gear and guns are repaired with repair kits at the guild repair
// bench, not with XP at the anvil. The bench keeps every NBT tag (affixes,
// gems, EgGear, engravings): only the damage value changes.
// - What it repairs: the guild gear table global.EG_GEAR
//   (startup_scripts/eg_weapon_penalty.js). Other gear keeps the anvil.
//   TaCZ guns are handled too, but only once a mod makes them damageable:
//   TACZ: Durability 2.2.2 was added on 2026-12-18 and removed on 2026-12-19
//   (its client mixin crashes on TaCZ 1.2.0-hotfix), so guns have no
//   durability for now and isDamageableItem() turns them away.
// - Kit tier by the gear's chapter: Ch1-3 iron, Ch4 rift, Ch5-6 dragon, Ch7-9 astral. A
//   higher kit fixes lower gear; the bench uses the cheapest kit that fits.
//   A gun no quest hands out counts as Ch1.
// - One kit per click repairs RB_REPAIR_SHARE of full durability: the whole
//   piece since 2026-12-21 (Project Maintainer, after the multiplayer test;
//   a quarter was too little once armor got sturdier).
// - No Create power needed (Project Maintainer, 2026-12-18); the kits are the
//   Create part: iron sheet + andesite alloy on a deployer, then rift flux,
//   then dragon bone dust, then a desh plate (proposed 2027-01-02).
//
// Sources:
// - BlockEvents.rightClicked, event.block.getId(): eg_dragonsteel.js.
//   event.player / event.item / event.hand / event.cancel() are
//   BlockRightClickedEventJS in kubejs-forge-2001.6.5 (javap). event.cancel()
//   throws EventExit to leave the handler, so it is called after the
//   try/catch, never inside it (found in the 2026-12-19 smoke test: inside,
//   the catch swallowed it and the repair code after it never ran).
// - ItemEvents.rightClicked fires before Item#use: eg_gunner_weak_point.js.
//   getServer().getTickCount(): same file.
// - getInventory / getContainerSize / getItem / shrink: eg_guild_gear_gem_refund.js,
//   eg_stolen_arms.js. isDamageableItem / getMaxDamage / getDamageValue:
//   eg_gear_durability_warning.js; setDamageValue is the vanilla setter
//   (Mojang name, remapped in server scripts). First use: confirm in game.
// - GunId from stack.nbt as SNBT: eg_weapon_penalty.js (wpGearOf).
// - create:deploying keys: eg_dragonsteel.js.

const RB_BENCH = 'egsf:guild_repair_bench'
const RB_GUN = 'tacz:modern_kinetic_gun'
const RB_REPAIR_SHARE = 1
// Cheapest first, so the bench never spends a dragon kit on a pistol.
const RB_KITS = [
  { id: 'egsf:repair_kit_iron', maxChapter: 3, name: '鐵製修補包' },
  { id: 'egsf:repair_kit_rift', maxChapter: 4, name: '裂隙修補包' },
  { id: 'egsf:repair_kit_dragon', maxChapter: 6, name: '龍骨修補包' },
  { id: 'egsf:repair_kit_astral', maxChapter: 9, name: '星界修補包' }
]
const RB_GUN_ID = /GunId:"([^"]+)"/

ServerEvents.recipes(event => {
  const deploy = (base, held, result) => event.custom({
    type: 'create:deploying',
    ingredients: [{ item: base }, held],
    results: [{ item: result }]
  }).id(result.replace(':', ':repair/'))
  deploy('create:iron_sheet', { item: 'create:andesite_alloy' }, 'egsf:repair_kit_iron')
  deploy('egsf:repair_kit_iron', { item: 'invmod:rift_flux' }, 'egsf:repair_kit_rift')
  deploy('egsf:repair_kit_rift', { item: 'egsf:dragonbone_dust' }, 'egsf:repair_kit_dragon')
  deploy('egsf:repair_kit_dragon', { item: 'ad_astra:desh_plate' }, 'egsf:repair_kit_astral')

  event.custom({
    type: 'minecraft:crafting_shaped',
    pattern: ['SSS', 'CAC', 'LLL'],
    key: {
      S: { item: 'create:iron_sheet' },
      C: { item: 'create:andesite_casing' },
      A: { tag: 'minecraft:anvil' },
      L: { item: 'create:andesite_alloy' }
    },
    result: { item: RB_BENCH }
  }).id('egsf:repair/guild_repair_bench')
})

// The chapter of a gun or a piece of guild gear, or 0 if the bench won't take it.
function rbChapter(stack) {
  if (stack.isEmpty() || !stack.isDamageableItem()) return 0
  if (String(stack.getId()) === RB_GUN) {
    const match = stack.nbt ? RB_GUN_ID.exec(String(stack.nbt)) : null
    const guns = global.EG_GEAR ? global.EG_GEAR.guns : {}
    return (match && guns[match[1]]) || 1
  }
  const gear = global.EG_GEAR ? global.EG_GEAR.gearOf(stack) : null
  return gear ? (gear.chapter || 1) : 0
}

// The transforming weapon while it is a TaCZ gun, which has no durability.
function rbIsFormGun(stack) {
  if (stack.isEmpty() || String(stack.getId()) !== RB_GUN) return false
  const gun = global.EG_GEAR ? global.EG_GEAR.gunOf(stack) : null
  return !!gun && gun.id === 'egsf:setting_sun'
}

// The first inventory stack of the cheapest kit that can fix this chapter.
// Plain index loops with the counters declared up front, as in
// eg_guild_gear_gem_refund.js (Rhino and block-scoped loop variables).
function rbFindKit(player, chapter) {
  const inv = player.getInventory()
  let k = 0
  let i = 0
  let stack = null
  for (k = 0; k < RB_KITS.length; k++) {
    if (RB_KITS[k].maxChapter < chapter) continue
    for (i = 0; i < inv.getContainerSize(); i++) {
      stack = inv.getItem(i)
      if (!stack.isEmpty() && String(stack.getId()) === RB_KITS[k].id) return { kit: RB_KITS[k], stack: stack }
    }
  }
  return null
}

function rbKitNeeded(chapter) {
  const fits = RB_KITS.filter(kit => kit.maxChapter >= chapter)
  return (fits.length ? fits[0] : RB_KITS[RB_KITS.length - 1]).name
}

function rbFinish(player, block, text) {
  player.setStatusMessage(Text.green(text))
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:block.smithing_table.use block @s ~ ~ ~ 0.8 1.0`)
  // a burst over the table
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run particle minecraft:end_rod ${block.x + 0.5} ${block.y + 1.1} ${block.z + 0.5} 0.2 0.2 0.2 0.05 14`)
}

// ---- the scene
// The repair is done when it starts; this is for show. The weapon lies on the
// bench as an item display, which everybody sees, for RB_SCENE.ticks; the
// camera and the hammering are in client_scripts/eg_repair_bench_scene.js.
// Sneaking repairs at once, without it. A click during the blows does nothing;
// after the last one the next repair starts, so the key can be held.
// The numbers belong to scripts/art/build_repair_scene.py.
const RB_SCENE = { hits: [12, 19, 26], again: 27, ticks: 36, weapon: 0.18, height: 0.76, size: 0.6, range: 32 }
const RB_SCENE_TAG = 'egsf_repair_scene'
const rbScenes = {}         // player uuid -> { tag, bench, again, until }
let rbSceneCount = 0

function rbSceneOf(player) {
  const scene = rbScenes[String(player.getStringUuid())]
  return scene && scene.until > player.getServer().getTickCount() ? scene : null
}

function rbHammering(player) {
  const scene = rbSceneOf(player)
  return !!scene && scene.again > player.getServer().getTickCount()
}

function rbBenchKey(player, block) {
  return `${player.level.dimension} ${block.x} ${block.y} ${block.z}`
}

// Somebody else is at work here.
function rbBenchTaken(player, block) {
  const now = player.getServer().getTickCount()
  const me = String(player.getStringUuid())
  const key = rbBenchKey(player, block)
  return Object.keys(rbScenes).some(uuid => uuid !== me && rbScenes[uuid].until > now && rbScenes[uuid].bench === key)
}

function rbScene(player, block, held, text) {
  const now = player.getServer().getTickCount()
  const uuid = String(player.getStringUuid())
  const key = rbBenchKey(player, block)
  const old = rbSceneOf(player)
  // the side the player stands on, from the bench
  const x = player.getX() - block.x - 0.5
  const z = player.getZ() - block.z - 0.5
  const dx = Math.abs(x) > Math.abs(z) ? (x > 0 ? 1 : -1) : 0
  const dz = dx === 0 ? (z > 0 ? 1 : -1) : 0
  if (old) rbClear(player.level, old.tag)
  rbSceneCount++
  const scene = { tag: `${RB_SCENE_TAG}_${rbSceneCount}`, bench: key, again: now + RB_SCENE.again, until: now + RB_SCENE.ticks }
  rbScenes[uuid] = scene
  const level = player.level
  const at = [block.x + 0.5 + dx * RB_SCENE.weapon, block.y + RB_SCENE.height, block.z + 0.5 + dz * RB_SCENE.weapon]
  // its inventory picture, laid flat, the top away from the player
  const yaw = dz === 1 ? 180 : dz === -1 ? 0 : dx === 1 ? 90 : -90
  bospCommand(level, at[0], at[1], at[2], `summon minecraft:item_display ~ ~ ~ {Tags:["${RB_SCENE_TAG}","${scene.tag}"],Rotation:[${yaw}f,0f],item_display:"gui",item:{id:"${held.getId()}",Count:1b${held.nbt ? `,tag:${held.nbt}` : ''}},brightness:{sky:15,block:13},transformation:{left_rotation:[0.7071f,0f,0f,0.7071f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[${RB_SCENE.size}f,${RB_SCENE.size}f,${RB_SCENE.size}f]}}`)
  const data = { id: player.getId(), x: block.x, y: block.y, z: block.z, dx: dx, dz: dz }
  level.getPlayers().forEach(other => {
    if (other.distanceToSqr(player) < RB_SCENE.range * RB_SCENE.range) other.sendData('egsf_repair_scene', data)
  })
  RB_SCENE.hits.forEach((tick, index) => bospLater(player, tick, () => rbBlow(level, at, index)))
  bospLater(player, RB_SCENE.hits[2] + 1, () => rbFinish(player, block, text))
  bospLater(player, RB_SCENE.ticks, () => {
    rbClear(level, scene.tag)
    if (rbScenes[uuid] === scene) delete rbScenes[uuid]
  })
}

function rbClear(level, tag) {
  bospCommand(level, 0, 0, 0, `kill @e[type=minecraft:item_display,tag=${tag}]`)
}

function rbBlow(level, at, index) {
  bospCommand(level, at[0], at[1] + 0.05, at[2], `particle minecraft:electric_spark ~ ~ ~ 0.08 0.03 0.08 0.35 ${10 + index * 5} force`)
  bospCommand(level, at[0], at[1] + 0.05, at[2], `particle minecraft:lava ~ ~ ~ 0.05 0 0.05 0 ${1 + index} force`)
  bospCommand(level, at[0], at[1], at[2], `playsound minecraft:block.anvil.land block @a[distance=..16] ~ ~ ~ 0.35 ${(1.5 + index * 0.12).toFixed(2)}`)
}

// One that was saved with its chunk has nobody to take it away.
function rbIsLostDisplay(entity) {
  const tags = entity.getTags()
  return tags.contains(RB_SCENE_TAG) && !Object.keys(rbScenes).some(uuid => tags.contains(rbScenes[uuid].tag))
}

// cancel() ends the handler by throwing: not inside a try
EntityEvents.spawned('minecraft:item_display', event => {
  if (rbIsLostDisplay(event.entity)) event.cancel()
})

// Returns true when the click was on the bench, so the caller cancels the
// vanilla interaction. event.cancel() throws EventExit, so it must not run
// inside the try/catch below.
function rbRepair(event) {
  if (String(event.block.getId()) !== RB_BENCH) return false
  if (String(event.hand) !== 'MAIN_HAND') return true
  const player = event.player
  if (rbHammering(player)) return true
  const held = event.item
  const chapter = rbChapter(held)
  if (chapter === 0 && rbIsFormGun(held)) {
    player.setStatusMessage(Text.gold('[工程部] 落日要先變成別的型態才能修，弓弦繃著我們不敢拆。'))
    return true
  }
  if (chapter === 0) {
    player.setStatusMessage(Text.gold('[工程部] 拿著受損的公會裝備點維修台，背包裡要有修補包。一般裝備請用鐵砧。'))
    return true
  }
  const damage = held.getDamageValue()
  if (damage <= 0) {
    player.setStatusMessage(Text.gold('[工程部] 這把好好的，不用修。'))
    return true
  }
  const found = rbFindKit(player, chapter)
  if (!found) {
    player.setStatusMessage(Text.red(`[工程部] 第 ${chapter} 章的裝備要用${rbKitNeeded(chapter)}或更高級的修補包。`))
    return true
  }
  const max = held.getMaxDamage()
  const left = Math.max(0, damage - Math.ceil(max * RB_REPAIR_SHARE))
  found.stack.shrink(1)
  held.setDamageValue(left)
  const text = `[工程部] 用掉一個${found.kit.name}，耐久 ${max - left}/${max}。`
  if (player.isShiftKeyDown() || rbBenchTaken(player, event.block)) rbFinish(player, event.block, text)
  else rbScene(player, event.block, held, text)
  return true
}

// Cancelling the block click does not stop the item: the client still sends
// a use-item packet, so a Simply Swords weapon fired its ability (and went on
// cooldown) when it touched the bench (Project Maintainer smoke test,
// 2026-12-19). The bench remembers the server tick of each player's click and
// cancels that player's item use in the same tick or the next one.
const RB_ITEM_WINDOW = 1
const rbClickTick = {}

BlockEvents.rightClicked(event => {
  let handled = false
  try {
    handled = rbRepair(event)
    if (handled) rbClickTick[String(event.player.getStringUuid())] = event.player.getServer().getTickCount()
  } catch (e) {
    console.error(`[Expedition Guild] Guild repair bench error: ${e}`)
  }
  if (handled) event.cancel()
})

function rbJustClickedBench(player) {
  const last = rbClickTick[String(player.getStringUuid())]
  return last !== undefined && player.getServer().getTickCount() - last <= RB_ITEM_WINDOW
}

ItemEvents.rightClicked(event => {
  let blocked = false
  try {
    blocked = rbJustClickedBench(event.player)
  } catch (e) {
    console.error(`[Expedition Guild] Guild repair bench item error: ${e}`)
  }
  if (blocked) event.cancel()
})
