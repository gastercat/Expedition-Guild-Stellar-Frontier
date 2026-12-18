// Expedition Guild: no Mending on guild gear
//
// docs/design/11_EGSF_Guild_Arsenal.md §10 (Project Maintainer, 2026-12-17,
// done 2026-12-19): guild gear is repaired at the guild repair bench, not with
// XP. startup_scripts/eg_guild_gear_anvil.js stops Mending books at the anvil;
// this script catches what is already out there: guild gear from an old save,
// or from any other way Mending could reach it. When such gear enters a
// player's inventory, Mending is taken off and every other enchantment stays.
// No compensation (Project Maintainer, 2026-12-19): the message points to the
// bench instead. Apotheosis keeps Mending a treasure enchantment (not in
// config/apotheosis/enchantments.cfg), so the enchanting table cannot add it.
//
// Guild gear: global.EG_GEAR.gearOf (startup_scripts/eg_weapon_penalty.js).
// Guns have no durability, so Mending does nothing on them and they are left
// alone.
//
// Sources: PlayerEvents.inventoryChanged, event.item / event.slot /
// event.player, and replacing the stack through
// player.inventoryMenu.getSlot(slot).set(...): eg_gun_enchant_gates.js.
// Gear keeps its enchantments in the Enchantments NBT list (vanilla
// ItemStack#getEnchantmentTags); nbt.getList(key, 10) / getCompound /
// getString / remove as in eg_gun_enchant_gates.js. Slot.set fires this event
// again with the cleaned stack, which returns early.

const NM_MENDING = 'minecraft:mending'

function nmMendingIndex(stack) {
  const nbt = stack.nbt
  if (!nbt) return -1
  const list = nbt.getList('Enchantments', 10)
  let i = 0
  for (i = 0; i < list.size(); i++) {
    if (String(list.getCompound(i).getString('id')) === NM_MENDING) return i
  }
  return -1
}

function nmCheck(event) {
  const item = event.item
  if (!item || item.isEmpty() || !item.isDamageableItem()) return
  const gear = global.EG_GEAR
  if (!gear || !gear.gearOf || !gear.gearOf(item)) return
  if (nmMendingIndex(item) < 0) return
  const kept = item.copy()
  kept.nbt.getList('Enchantments', 10).remove(nmMendingIndex(kept))
  event.player.inventoryMenu.getSlot(event.slot).set(kept)
  event.player.tell(Text.gold('[工程部] 公會裝備改在公會維修台用修補包修，不吃經驗。')
    .append(kept.getHoverName())
    .append(Text.gold(' 上的經驗修補已經拿掉了，其他附魔都還在。')))
}

PlayerEvents.inventoryChanged(event => {
  try {
    nmCheck(event)
  } catch (e) {
    console.error('[Expedition Guild] Guild gear mending check error: ' + e)
  }
})
