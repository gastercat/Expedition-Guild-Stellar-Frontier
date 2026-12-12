// Expedition Guild: what players may do to guild gear at Apotheosis' tables
//
// Project Maintainer 2026-12-11: guild gear (global.EG_GEAR) may hold gems in
// the sockets the guild gives it (eg_guild_gear_sockets.js), but players may
// not augment it or add sockets with a Sigil of Socketing.
// Project Maintainer 2026-12-13: reforging is open, up to the rarity of the
// gear's own chapter. Gem cutting stops at the rarity of the chapter the
// player is in: two equal gems always make one of the next rarity, so without
// a cap Ch5 made epic gems and Ch6 mythic ones. The ladder is
// startup_scripts/eg_reforge_rules.js.
//
// Two layers:
// 1. At the table, every tick, before anything can be paid:
//    - Reforging (also the simple table): a material above the gear's cap goes
//      back to the inventory. A gun outside the gun ladder has no chapter, so
//      the gun itself goes back.
//    - Augmenting, and a Sigil of Socketing in the smithing table: the gear
//      goes back. Gems and the Sigil of Withdrawal still work.
//    - Gem cutting: a gem that is already at the player's cap goes back.
//    Only input slots are touched: the reforging choices (slots 3-5) and the
//    smithing result (slot 3) are previews, and moving them would duplicate
//    the item.
// 2. Fallback. Guild gear that turns up above its cap loses its affixes on
//    the next inventory change. Gems and the socket list stay.
//
// Reforging keeps the gear's NBT (EgGear, GunId, EgEngraving) and its gems,
// and the socket count still comes from the guild (server probe, 2026-12-13).
// Forge upgrades hand out a new item, so affixes do not carry over.
//
// Slot order (Apotheosis-1.20.1-7.4.8, javap of the menu constructors):
//   ReforgingMenu  0 item, 1 material, 2 sigils, 3-5 choices, then the player
//   AugmentingMenu 0 item, 1 sigils, then the player
//   GemCuttingMenu 0 gem, 1 dust, 2 second gem, 3 material, then the player
//   SmithingMenu   0 template, 1 base, 2 addition, 3 result (vanilla 1.20.1);
//                  AddSocketsRecipe reads the gear from 1 and the sigil from 2.
// NBT (AffixHelper/SocketHelper constants): affix_data{affixes, rarity, name,
// sockets, gems}; a gem's rarity is affix_data.rarity too.
// RarityRegistry.getMaterialRarity(Item) -> DynamicHolder (isBound, getId).
// PlayerEvents.tick: eg_gear_durability_warning.js. Menus cannot be opened on
// the dedicated server smoke test: confirm both layers in game.

const AL_RARITIES = Java.loadClass('dev.shadowsoffire.apotheosis.adventure.loot.RarityRegistry')
const AL_EMPTY = Java.loadClass('net.minecraft.world.item.ItemStack').EMPTY
const AL_SIGIL = 'apotheosis:sigil_of_socketing'
const AL_GUN = 'tacz:modern_kinetic_gun'
const AL_GUN_ID = /GunId:"([^"]+)"/
const AL_STRIP_KEYS = ['affixes', 'rarity', 'name']
const AL_MENUS = {
  'dev.shadowsoffire.apotheosis.adventure.affix.reforging.ReforgingMenu': alCheckReforging,
  'dev.shadowsoffire.apotheosis.adventure.affix.augmenting.AugmentingMenu': alCheckAugmenting,
  'dev.shadowsoffire.apotheosis.adventure.socket.gem.cutting.GemCuttingMenu': alCheckGemCutting,
  'net.minecraft.world.inventory.SmithingMenu': alCheckSmithing
}

function alIsGuildGear(stack) {
  if (!stack || stack.isEmpty()) return false
  // Every TaCZ gun counts: guns come only from guild quests (the gun ladder),
  // and Modern Ragnarok makes them reforgeable (2026-12-11).
  if (String(stack.getId()) === AL_GUN) return true
  const gear = global.EG_GEAR
  return !!(gear && gear.gearOf && gear.gearOf(stack))
}

// The chapter guild gear comes from, or undefined for a gun off the ladder.
function alChapterOf(stack) {
  if (String(stack.getId()) === AL_GUN) {
    const match = AL_GUN_ID.exec(String(stack.nbt))
    return match ? global.EG_GEAR.guns[match[1]] : undefined
  }
  return global.EG_GEAR.gearOf(stack).chapter
}

// Move an input slot back to the player and say why.
function alReturn(player, menu, index, message) {
  const slot = menu.getSlot(index)
  const moved = slot.getItem().copy()
  slot.set(AL_EMPTY)
  player.getInventory().placeItemBackInInventory(moved)
  menu.broadcastChanges()
  player.tell(Text.gold(`[鍛造部] ${message}`))
}

function alCheckReforging(player, menu) {
  const stack = menu.getSlot(0).getItem()
  if (!alIsGuildGear(stack)) return
  const chapter = alChapterOf(stack)
  if (chapter === undefined) {
    alReturn(player, menu, 0, '這把槍不在公會的槍械表上，我們不敢動它。先退給你。')
    return
  }
  const material = menu.getSlot(1).getItem()
  if (material.isEmpty()) return
  const rarity = AL_RARITIES.getMaterialRarity(material.getItem())
  const cap = global.EG_REFORGE.cap(chapter)
  if (!rarity.isBound() || global.EG_REFORGE.rank(rarity.getId()) <= global.EG_REFORGE.rank(cap)) return
  alReturn(player, menu, 1, `第 ${chapter} 章的公會裝備最高重鑄到${global.EG_REFORGE.label(cap)}，這個材料太好了，用下去會炸爐。材料先退給你。`)
}

function alCheckAugmenting(player, menu) {
  if (!alIsGuildGear(menu.getSlot(0).getItem())) return
  alReturn(player, menu, 0, '公會裝備可以重鑄，但不接受強化台改造，單條詞綴一動我們很難跟上面交代。先退給你。')
}

function alCheckSmithing(player, menu) {
  if (!alIsGuildGear(menu.getSlot(1).getItem())) return
  if (String(menu.getSlot(2).getItem().getId()) !== AL_SIGIL) return
  alReturn(player, menu, 1, '公會裝備的寶石孔照階級配發，不能自己打孔。打孔的道具沒用掉，裝備先退給你。')
}

function alCheckGemCutting(player, menu) {
  const gem = menu.getSlot(0).getItem()
  if (gem.isEmpty()) return
  const data = gem.getTagElement('affix_data')
  if (!data) return
  const chapter = Math.max(0, global.EG_GEAR.finishedChapter(player) + 1)
  const cap = global.EG_REFORGE.cap(chapter)
  if (global.EG_REFORGE.rank(data.getString('rarity')) < global.EG_REFORGE.rank(cap)) return
  alReturn(player, menu, 0, `你現在在第 ${chapter} 章，寶石最高切到${global.EG_REFORGE.label(cap)}。這顆已經到頂了，先退給你，過幾章再來。`)
}

// Layer 1.
function alCheckMenu(player) {
  const menu = player.containerMenu
  if (!menu) return
  const check = AL_MENUS[menu.getClass().getName()]
  if (check) check(player, menu)
}

// Layer 2: strip affixes above the gear's cap.
function alStrip(stack) {
  if (!alIsGuildGear(stack)) return false
  const data = stack.getTagElement('affix_data')
  if (!data || !data.contains('rarity')) return false
  const chapter = alChapterOf(stack)
  if (chapter !== undefined && global.EG_REFORGE.rank(data.getString('rarity')) <= global.EG_REFORGE.rank(global.EG_REFORGE.cap(chapter))) return false
  AL_STRIP_KEYS.forEach(k => data.remove(k))
  return true
}

PlayerEvents.tick(event => {
  try {
    alCheckMenu(event.player)
  } catch (e) {
    console.error(`[Expedition Guild] Guild gear affix lock (menu) error: ${e}`)
  }
})

PlayerEvents.inventoryChanged(event => {
  try {
    if (alStrip(event.item)) {
      event.player.tell(Text.gold('[鍛造部] 這件公會裝備的詞綴超過它那一章的上限，已經拆掉了，寶石還在。'))
    }
  } catch (e) {
    console.error(`[Expedition Guild] Guild gear affix lock (strip) error: ${e}`)
  }
})
