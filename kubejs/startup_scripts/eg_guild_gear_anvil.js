// Expedition Guild: guild gear is not repaired at the anvil
//
// docs/design/11_EGSF_Guild_Arsenal.md §10 (Project Maintainer, 2026-12-17,
// done 2026-12-19): guild gear is repaired with repair kits at the guild
// repair bench (server_scripts/eg_guild_repair.js), not with XP. At the anvil,
// with guild gear on the left:
// - renaming (nothing on the right) works,
// - an enchanted book on the right works, unless it carries Mending or
//   Apotheosis' Life Mending (healing into durability; playtest, 2026-12-26),
// - Apotheosis' Tome of Extraction works: it takes the enchantments off into a
//   book and hands the item back (playtest, 2026-12-28),
// - anything else on the right is refused: repair materials, and a second
//   item of the same kind (which would repair it, or stack two guns'
//   enchantments).
// Refused means no result shows, so nothing is spent. Other gear keeps the
// anvil as it is.
//
// Guild gear: the table global.EG_GEAR (eg_weapon_penalty.js), plus every TaCZ
// gun, the same rule as eg_guild_gear_affix_lock.js (guns only come from
// guild quests).
// Mending already on guild gear (old saves) is removed by
// server_scripts/eg_guild_gear_no_mending.js.
//
// Why a startup script: AnvilUpdateEvent is a Forge event (ForgeEvents.onEvent,
// as in eg_sniffer_lightning.js). Changes need a game restart. The handler is
// wrapped in try/catch: an uncaught error in a Forge event handler crashes the
// server. Only Forge and KubeJS (kjs$) methods are used: vanilla names may not
// resolve in startup scripts.
//
// Sources: net.minecraftforge.event.AnvilUpdateEvent in
// forge-1.20.1-47.4.10-universal.jar is @Cancelable, with getLeft / getRight
// (javap); a cancelled event leaves the anvil without a result
// (ForgeHooks#onAnvilChange). Enchanted books keep their enchantments in the
// StoredEnchantments NBT list (eg_gun_enchant_gates.js); read here from the
// SNBT string, like wpGearOf reads EgGear. First use: confirm in game.

const GA_GUN = 'tacz:modern_kinetic_gun'
const GA_BOOK = 'minecraft:enchanted_book'
const GA_EXTRACTION = 'apotheosis:extraction_tome'
const GA_MENDING = /id:"(minecraft:mending|apotheosis:life_mending)"/

function gaIsGuildGear(stack) {
  if (!stack || stack.isEmpty()) return false
  if (String(stack.getId()) === GA_GUN) return true
  const gear = global.EG_GEAR
  return !!(gear && gear.gearOf && gear.gearOf(stack))
}

// True when the anvil must not combine left and right.
function gaRefuse(left, right) {
  if (!gaIsGuildGear(left) || !right || right.isEmpty()) return false
  if (String(right.getId()) === GA_EXTRACTION) return false
  if (String(right.getId()) !== GA_BOOK) return true
  return GA_MENDING.test(String(right.nbt))
}

ForgeEvents.onEvent('net.minecraftforge.event.AnvilUpdateEvent', event => {
  try {
    if (gaRefuse(event.getLeft(), event.getRight())) event.setCanceled(true)
  } catch (e) {
    console.error('Guild gear anvil gate error: ' + e)
  }
})
