// Expedition Guild: guild gear keeps no Apotheosis affixes and gets no extra sockets
//
// Project Maintainer 2026-12-11: guild gear (global.EG_GEAR) may hold gems in
// the sockets the guild gives it (eg_guild_gear_sockets.js), but players may
// not reforge it, augment it or add sockets with a Sigil of Socketing.
//
// Two layers:
// 1. At the table. While a player has the reforging table (also the simple
//    one), the augmenting table or a smithing table open, guild gear in the
//    item slot goes back to their inventory before anything is paid. Only the
//    input slot is touched: the reforging choices (slots 3-5) and the smithing
//    result (slot 3) are previews, and moving them would duplicate the item.
//    In the smithing table only the sigil is refused (slot 2); gems and the
//    Sigil of Withdrawal still work.
// 2. Fallback. If guild gear still turns up with affixes or a rarity (e.g. a
//    shift-click faster than one tick), they are stripped on the next
//    inventory change. Gems and the socket list stay.
//
// Slot order (Apotheosis-1.20.1-7.4.8, javap of the menu constructors):
//   ReforgingMenu  0 item, 1-2 materials, 3-5 choices, then the player
//   AugmentingMenu 0 item, 1 sigils, then the player
//   SmithingMenu   0 template, 1 base, 2 addition, 3 result (vanilla 1.20.1);
//                  AddSocketsRecipe reads the gear from 1 and the sigil from 2.
// NBT (AffixHelper/SocketHelper constants): affix_data{affixes, rarity, name,
// sockets, gems}.
// PlayerEvents.tick: eg_gear_durability_warning.js. Menus cannot be opened on
// the dedicated server smoke test: confirm both layers in game.

const AL_MENUS = {
  'dev.shadowsoffire.apotheosis.adventure.affix.reforging.ReforgingMenu': { slot: 0, msg: 'reforge' },
  'dev.shadowsoffire.apotheosis.adventure.affix.augmenting.AugmentingMenu': { slot: 0, msg: 'augment' },
  'net.minecraft.world.inventory.SmithingMenu': { slot: 1, sigilSlot: 2, msg: 'socket' }
}
const AL_SIGIL = 'apotheosis:sigil_of_socketing'
const AL_MESSAGES = {
  reforge: '[鍛造部] 公會裝備是鍛造部調好的，拿去重鑄我們就不保固了。先退給你。',
  augment: '[鍛造部] 公會裝備不接受強化台改造，詞條一動我們很難跟上面交代。先退給你。',
  socket: '[鍛造部] 公會裝備的寶石孔照階級配發，不能自己打孔。打孔的道具沒用掉，裝備先退給你。'
}
const AL_EMPTY = Java.loadClass('net.minecraft.world.item.ItemStack').EMPTY
const AL_STRIP_KEYS = ['affixes', 'rarity', 'name']

function alIsGuildGear(stack) {
  if (!stack || stack.isEmpty()) return false
  // Every TaCZ gun counts: guns come only from guild quests (the gun ladder),
  // and Modern Ragnarok makes them reforgeable (2026-12-11).
  if (String(stack.getId()) === 'tacz:modern_kinetic_gun') return true
  const gear = global.EG_GEAR
  return !!(gear && gear.gearOf && gear.gearOf(stack))
}

// Layer 1: push guild gear out of the table's input slot.
function alCheckMenu(player) {
  const menu = player.containerMenu
  if (!menu) return
  const rule = AL_MENUS[menu.getClass().getName()]
  if (!rule) return
  const slot = menu.getSlot(rule.slot)
  const stack = slot.getItem()
  if (!alIsGuildGear(stack)) return
  if (rule.sigilSlot !== undefined && String(menu.getSlot(rule.sigilSlot).getItem().getId()) !== AL_SIGIL) return
  const moved = stack.copy()
  slot.set(AL_EMPTY)
  player.getInventory().placeItemBackInInventory(moved)
  menu.broadcastChanges()
  player.tell(Text.gold(AL_MESSAGES[rule.msg]))
}

// Layer 2: strip affixes that got through anyway.
function alStrip(stack) {
  if (!alIsGuildGear(stack)) return false
  const data = stack.getTagElement('affix_data')
  if (!data) return false
  let changed = false
  AL_STRIP_KEYS.forEach(k => {
    if (data.contains(k)) { data.remove(k); changed = true }
  })
  return changed
}

PlayerEvents.tick(event => {
  try {
    if (event.player.age % 2 !== 0) return
    alCheckMenu(event.player)
  } catch (e) {
    console.error(`[Expedition Guild] Guild gear affix lock (menu) error: ${e}`)
  }
})

PlayerEvents.inventoryChanged(event => {
  try {
    if (alStrip(event.item)) {
      event.player.tell(Text.gold('[鍛造部] 公會裝備上多出來的詞條已經拆掉了，寶石還在。'))
    }
  } catch (e) {
    console.error(`[Expedition Guild] Guild gear affix lock (strip) error: ${e}`)
  }
})
