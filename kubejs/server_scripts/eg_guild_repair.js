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
// - Kit tier by the gear's chapter: Ch1-3 iron, Ch4 rift, Ch5-6 dragon. A
//   higher kit fixes lower gear; the bench uses the cheapest kit that fits.
//   A gun no quest hands out counts as Ch1.
// - One kit per click repairs RB_REPAIR_SHARE of full durability.
// - No Create power needed (Project Maintainer, 2026-12-18); the kits are the
//   Create part: iron sheet + andesite alloy on a deployer, then rift flux,
//   then dragon bone dust.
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
const RB_REPAIR_SHARE = 0.25
// Cheapest first, so the bench never spends a dragon kit on a pistol.
const RB_KITS = [
  { id: 'egsf:repair_kit_iron', maxChapter: 3, name: '鐵製修補包' },
  { id: 'egsf:repair_kit_rift', maxChapter: 4, name: '裂隙修補包' },
  { id: 'egsf:repair_kit_dragon', maxChapter: 6, name: '龍骨修補包' }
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

// Returns true when the click was on the bench, so the caller cancels the
// vanilla interaction. event.cancel() throws EventExit, so it must not run
// inside the try/catch below.
function rbRepair(event) {
  if (String(event.block.getId()) !== RB_BENCH) return false
  if (String(event.hand) !== 'MAIN_HAND') return true
  const player = event.player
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
  player.setStatusMessage(Text.green(`[工程部] 用掉一個${found.kit.name}，耐久 ${max - left}/${max}。`))
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:block.smithing_table.use block @s ~ ~ ~ 0.8 1.0`)
  // a burst around the floating star
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run particle minecraft:end_rod ${event.block.x + 0.5} ${event.block.y + 1.1} ${event.block.z + 0.5} 0.2 0.2 0.2 0.05 14`)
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
