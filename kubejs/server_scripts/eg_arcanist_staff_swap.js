// Expedition Guild: the staffs handed out before become the guild's own
//
// Until 2026-12-28 the guild gave the Arcanist staffs of Iron's Spells in Ch2 to
// Ch4. Now it has its own (startup_scripts/eg_arcanist_staffs.js) with the same
// numbers. An old one turns into the new one of its step as soon as it is in
// somebody's bag, with everything on it: enchantments, affixes, gems, its name. So
// the quests need to ask for the new ones only (an item task cannot take either of
// two items, docs/collaboration/VERIFIED_FORMATS.md).
//
// 焚天 and 凜冬 are the same items as before and need no exchange. Their recipes
// are locked in eg_iss_gates.js; the Lightning Rod of Iron's Spells can still drop
// from a mob and is exchanged as well.
//
// Sources: PlayerEvents.inventoryChanged and inventoryMenu.getSlot(slot).set as in
// eg_guild_gear_no_mending.js.

const SWAP_STAFFS = {
  'irons_spellbooks:graybeard_staff': 'egsf:daystar_staff',
  'irons_spellbooks:artificer_cane': 'egsf:star_law_staff',
  'irons_spellbooks:pyrium_staff': 'egsf:fire_law_staff',
  'irons_spellbooks:ice_staff': 'egsf:ice_law_staff',
  'irons_spellbooks:lightning_rod': 'egsf:thunder_law_staff'
}

function swapStaff(player, slot) {
  const old = slot.getItem()
  const id = SWAP_STAFFS[String(old.id)]
  if (!id) return
  const staff = Item.of(id)
  if (old.nbt) staff.nbt = old.nbt.copy()
  slot.set(staff)
  player.tell(Text.gold('[奧術院] 舊法杖換成公會自己的了：').append(staff.getHoverName()).append(Text.gold('。數值一樣，上面的附魔、詞綴和寶石都還在。')))
}

function swapAll(player) {
  const slots = player.inventoryMenu.slots
  for (let i = 0; i < slots.size(); i++) swapStaff(player, slots.get(i))
}

function swapTry(run) {
  try {
    run()
  } catch (e) {
    console.error('[eg_arcanist_staff_swap] ' + e)
  }
}

PlayerEvents.inventoryChanged(event => swapTry(() => swapStaff(event.player, event.player.inventoryMenu.getSlot(event.slot))))
PlayerEvents.loggedIn(event => swapTry(() => swapAll(event.player)))
