// Expedition Guild: Enchanted Arsenal gun enchantments are quest-only
//
// Enchanted Arsenal adds 10 gun enchantments. Hollow Point and Armour Piercing
// are treasure enchantments with COMMON rarity, so vanilla loot, fishing and
// librarian trades would hand them out from Chapter 0; the non-treasure ones
// can also show up on books at the enchanting table. The mod has no config,
// and 1.20.1 has no enchantment tags to filter random enchanting.
//
// TaCZ guns cannot be enchanted at the table (ModernKineticGunItem keeps the
// vanilla enchantment value of 0 and has no durability), so a book on an anvil
// is the only way onto a gun. That makes the book the one place to gate:
// - Quest rewards give books with GUILD_ISSUED_KEY set in their NBT.
// - Any other enchanted book that reaches a player's inventory with one of
//   these enchantments goes through stripUnissuedBook below.
//
// Sources (kubejs-forge-2001.6.5-build.26): PlayerEvents.inventoryChanged
// (bindings/event/PlayerEvents.INVENTORY_CHANGED, fired by
// player/KubeJSInventoryListener for the player's own inventory slots), with
// event.item / event.slot / event.player (InventoryChangedEventJS). The
// listener only fires for slots whose container is the player's Inventory and
// passes the menu slot index (KubeJSInventoryListener#slotChanged, bytecode).
// player.inventoryMenu.getSlot(i).set(stack) are Mojang names, fine in server
// scripts.
// Enchantment ids are registered by EnchantedArsenalModEnchantments in
// enchanted_arsenal-1.0.1-forge-1.20.1.jar. Enchanted books store their
// enchantments in the StoredEnchantments NBT list (vanilla EnchantedBookItem).
// First use of inventoryChanged in this repo: confirm in game.

const GUN_ENCHANT_NAMESPACE = 'enchanted_arsenal:'
const GUILD_ISSUED_KEY = 'egsf_guild_issued'
let gunEnchantGateLogged = false

PlayerEvents.inventoryChanged(event => {
  try {
    checkGunEnchantBook(event)
  } catch (e) {
    console.error('[eg_gun_enchant_gates] ' + e)
  }
})

function checkGunEnchantBook(event) {
  const item = event.item
  if (String(item.id) !== 'minecraft:enchanted_book') return

  const nbt = item.nbt
  if (!nbt || nbt.getBoolean(GUILD_ISSUED_KEY)) return

  const stored = nbt.getList('StoredEnchantments', 10)
  let hasGunEnchant = false
  for (let i = 0; i < stored.size(); i++) {
    if (String(stored.getCompound(i).getString('id')).startsWith(GUN_ENCHANT_NAMESPACE)) hasGunEnchant = true
  }
  if (!hasGunEnchant) return

  if (!gunEnchantGateLogged) {
    console.info('[eg_gun_enchant_gates] found an unissued gun enchantment book; stripping it')
    gunEnchantGateLogged = true
  }
  stripUnissuedBook(event.player, event.slot, item)
}

// Removes only the gun enchantments and keeps any vanilla ones on the same
// book (a looted "Sharpness V + Hollow Point III" stays Sharpness V). A book
// left with nothing becomes a plain book. No compensation, so fishing and
// librarian trades cannot be farmed for it.
//
// event.slot is the InventoryMenu slot index, not the Inventory index (the
// listener passes the menu index through), so the slot is replaced through
// player.inventoryMenu. Slot.set also syncs the change to the client and
// fires this event again; the new stack has no gun enchantment, so that
// second pass returns early.
function stripUnissuedBook(player, slot, book) {
  const kept = book.copy()
  const keptList = kept.nbt.getList('StoredEnchantments', 10)
  for (let i = keptList.size() - 1; i >= 0; i--) {
    if (String(keptList.getCompound(i).getString('id')).startsWith(GUN_ENCHANT_NAMESPACE)) keptList.remove(i)
  }
  const result = keptList.size() > 0 ? kept : Item.of('minecraft:book', book.count)
  player.inventoryMenu.getSlot(slot).set(result)
  player.tell('§7[公會] 這本書上的槍械附魔是軍械部的管制品，已經回收了。要用的話，去任務書找軍械部。')
}
