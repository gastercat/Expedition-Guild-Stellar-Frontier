// Expedition Guild: enchantments the guild has taken out of use
//
// The config (config/apotheosis/enchantments.cfg: Discoverable, Lootable and
// Tradeable false) keeps new ones from appearing. This script takes them off
// what is already out there: when an item with one enters a player's inventory,
// or is there when they join, only that enchantment goes; the others, affixes,
// gems and engravings stay. A book left with nothing becomes a plain book.
// No compensation, so that nobody can farm it.
//
// To ban another one: a line here, and its three switches in the config.
// - apotheosis:rebounding (彈飛), chest and legs: throws melee attackers away
//   from the wearer, out of a Vanguard's reach. Players could only get rid of it
//   together with every other enchantment (playtest, 2026-12-26).
//
// Sources: PlayerEvents.inventoryChanged, event.slot as an index of
// player.inventoryMenu, Slot.set, Enchantments and StoredEnchantments:
// eg_gun_enchant_gates.js, eg_guild_gear_no_mending.js. Those two answer the
// same event, so this one reads what is in the slot now, not event.item: an
// earlier answer may already have replaced it. Slot.set fires the event again
// with the cleaned stack, which returns early.

const BE_BANNED = { 'apotheosis:rebounding': '彈飛' }

// Takes the banned ones out of one list of the stack; returns their names.
function beClean(stack, key) {
  const gone = []
  if (!stack.nbt || !stack.nbt.contains(key)) return gone
  const list = stack.nbt.getList(key, 10)
  let i = 0
  for (i = list.size() - 1; i >= 0; i--) {
    let name = BE_BANNED[String(list.getCompound(i).getString('id'))]
    if (!name) continue
    gone.push(name)
    list.remove(i)
  }
  if (gone.length > 0 && list.size() === 0) stack.nbt.remove(key)
  return gone
}

function beCheck(player, index) {
  const slot = player.inventoryMenu.getSlot(index)
  const now = slot.getItem()
  if (now.isEmpty() || !now.nbt) return
  const kept = now.copy()
  const book = String(now.id) === 'minecraft:enchanted_book'
  const gone = beClean(kept, book ? 'StoredEnchantments' : 'Enchantments')
  if (gone.length === 0) return
  const name = now.getHoverName()
  slot.set(book && !kept.nbt.contains('StoredEnchantments') ? Item.of('minecraft:book', now.count) : kept)
  player.tell(Text.gold('[鍛造部] ').append(name).append(Text.gold(` 上的「${gone.join('、')}」已經拿掉了，其他的都還在。公會不再用這個附魔：怪都被彈走了，前鋒追得很累。`)))
}

PlayerEvents.inventoryChanged(event => {
  try {
    beCheck(event.player, event.slot)
  } catch (e) {
    console.error('[eg_banned_enchants] ' + e)
  }
})
