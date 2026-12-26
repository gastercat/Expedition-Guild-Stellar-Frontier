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
// Life Mending (生命修補, Apotheosis) turns healing into durability and got past
// the bench the same way (playtest, 2026-12-26). It is a curse, so grindstones
// leave it on. Other gear may keep both.
//
// Guild gear: global.EG_GEAR.gearOf (startup_scripts/eg_weapon_penalty.js).
// Guns have no durability, so Mending does nothing on them and they are left
// alone.
//
// Sources: PlayerEvents.inventoryChanged, event.item / event.slot /
// event.player, Slot.getItem as in eg_banned_enchants.js, and replacing the stack through
// player.inventoryMenu.getSlot(slot).set(...): eg_gun_enchant_gates.js.
// Gear keeps its enchantments in the Enchantments NBT list (vanilla
// ItemStack#getEnchantmentTags); nbt.getList(key, 10) / getCompound /
// getString / remove as in eg_gun_enchant_gates.js. Slot.set fires this event
// again with the cleaned stack, which returns early.

const NM_MENDING = { 'minecraft:mending': '經驗修補', 'apotheosis:life_mending': '生命修補' }

// Takes them off the stack; returns their names.
function nmTakeOff(stack) {
  const gone = []
  if (!stack.nbt) return gone
  const list = stack.nbt.getList('Enchantments', 10)
  let i = 0
  for (i = list.size() - 1; i >= 0; i--) {
    let name = NM_MENDING[String(list.getCompound(i).getString('id'))]
    if (!name) continue
    gone.push(name)
    list.remove(i)
  }
  return gone
}

function nmCheck(event) {
  // what is there now: eg_banned_enchants.js may have cleaned it already
  const slot = event.player.inventoryMenu.getSlot(event.slot)
  const item = slot.getItem()
  if (!item || item.isEmpty() || !item.isDamageableItem()) return
  const gear = global.EG_GEAR
  if (!gear || !gear.gearOf || !gear.gearOf(item)) return
  const kept = item.copy()
  const gone = nmTakeOff(kept)
  if (gone.length === 0) return
  slot.set(kept)
  event.player.tell(Text.gold('[工程部] 公會裝備改在公會維修台用修補包修，不靠附魔。')
    .append(kept.getHoverName())
    .append(Text.gold(` 上的「${gone.join('、')}」已經拿掉了，其他附魔都還在。`)))
}

PlayerEvents.inventoryChanged(event => {
  try {
    nmCheck(event)
  } catch (e) {
    console.error('[Expedition Guild] Guild gear mending check error: ' + e)
  }
})
