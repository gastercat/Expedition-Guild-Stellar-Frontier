// Expedition Guild: Apotheosis rarity ladder and the staff category
//
// 1. The ladder (Project Maintainer, 2026-12-13). Guild gear may be reforged,
//    up to the rarity its own chapter hands out; players may cut gems up to
//    the rarity of the chapter they are in. Same steps as the gateway rewards
//    (COMPATIBILITY.md, Apotheosis). Enforced at the tables by
//    server_scripts/eg_guild_gear_affix_lock.js.
//
// 2. Staffs get their own loot category, egsf_staff. Apotheosis sorts every
//    item with attack damage under "sword", so a staff mostly rolled attack
//    damage and life steal. Now it rolls data/egsf/affixes/staff/ instead.
//    Gems are matched by category too: data/apotheosis/gems/ and
//    data/apotheosis_modern_ragnarok/gems/ add staffs to every sword bonus, so
//    gems already socketed in a staff keep working. All of these files come
//    from scripts/build_staff_affixes.py.
//
// Sources (Apotheosis-1.20.1-7.4.8, javap): LootCategory.register(LootCategory
// before, String, Predicate, EquipmentSlot[]) inserts in front of `before`,
// and forItem returns the first category whose predicate passes. The name in
// tooltips is text.apotheosis.category.<name>[.plural]. Iron's staffs are
// io.redspace.ironsspellbooks.item.weapons.StaffItem (ours too, through
// irons_spells_js). An Ingredient is a Java Predicate<ItemStack>, so forItem,
// which runs all the time, never has to enter a script.
// First use of LootCategory.register from KubeJS: confirm in game.

const RF_RARITIES = ['common', 'uncommon', 'rare', 'epic', 'mythic']
const RF_LABELS = { common: '普通（common）', uncommon: '罕見（uncommon）', rare: '稀有（rare）', epic: '史詩（epic）', mythic: '神話（mythic）' }
// [first chapter, highest rarity], highest first.
const RF_STEPS = [[10, 'mythic'], [8, 'epic'], [5, 'rare'], [0, 'uncommon']]

// The highest rarity for a chapter, e.g. 'rare'.
function rfCap(chapter) {
  for (let i = 0; i < RF_STEPS.length; i++) {
    if (chapter >= RF_STEPS[i][0]) return RF_STEPS[i][1]
  }
  return 'uncommon'
}

// Position of a rarity id ('apotheosis:rare' or 'rare'). Anything unknown,
// e.g. ancient, sorts above mythic.
function rfRank(rarity) {
  const rank = RF_RARITIES.indexOf(String(rarity).replace('apotheosis:', ''))
  return rank < 0 ? RF_RARITIES.length : rank
}

global.EG_REFORGE = { cap: rfCap, rank: rfRank, label: rarity => RF_LABELS[rarity] }

const RF_CATEGORY = 'egsf_staff'
const RF_LOOT_CATEGORY = Java.loadClass('dev.shadowsoffire.apotheosis.adventure.loot.LootCategory')
const RF_STAFF_ITEM = Java.loadClass('io.redspace.ironsspellbooks.item.weapons.StaffItem')
const RF_SLOT = Java.loadClass('net.minecraft.world.entity.EquipmentSlot')
const RF_ITEMS = Java.loadClass('net.minecraftforge.registries.ForgeRegistries').ITEMS

function rfRegisterStaffs() {
  const ids = []
  RF_ITEMS.getKeys().forEach(id => {
    if (RF_ITEMS.getValue(id) instanceof RF_STAFF_ITEM) ids.push(String(id))
  })
  RF_LOOT_CATEGORY.register(RF_LOOT_CATEGORY.SWORD, RF_CATEGORY, Ingredient.of(ids), [RF_SLOT.MAINHAND])
  console.info(`[Expedition Guild] Loot category ${RF_CATEGORY}: ${ids.length} staffs (${ids.join(', ')})`)
}

StartupEvents.postInit(event => {
  try {
    rfRegisterStaffs()
  } catch (e) {
    console.error(`[Expedition Guild] Staff loot category error: ${e}`)
  }
})
