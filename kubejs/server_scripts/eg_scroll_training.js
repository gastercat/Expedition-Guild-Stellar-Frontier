// Expedition Guild: scroll levels capped by chapter
//
// docs/design/11_EGSF_Guild_Arsenal.md §1, 法術進修 (Project Maintainer,
// 2026-12-19). Iron's Spells 3.16.4 has two tables that make a scroll of a
// chosen level, and the guild caps both by the player's chapter:
// - Arcane Anvil: a scroll + one ink makes the scroll one level higher. The
//   ink's rarity must equal the rarity of the new level. (Two equal scrolls
//   do nothing: an earlier version of this comment got that wrong.)
// - Scroll Forge: ink + blank scroll + school focus makes a scroll of any
//   spell of that school, at the lowest level of the ink's rarity. Without a
//   cap here, higher inks would skip the anvil's.
// Where the higher inks come from: eg_create_supply.js and the 軍需處.
//
// How: once a tick, a player with one of these menus open is checked. If the
// result slot holds anything whose spell level is above the cap, one input
// goes back to the inventory with a message, so nothing can be taken. Only
// input slots are moved, never the result (a preview: moving it would
// duplicate the item). The same cap covers every Arcane Anvil result that
// carries a spell level (a scroll imbued into a weapon, too).
//
// Sources (irons_spellbooks-1.20.1-3.16.4.jar, javap -c):
// - gui.arcane_anvil.ArcaneAnvilMenu extends ItemCombinerMenu: slot 0 the
//   item, 1 the addition, 2 the result. createResult: Scroll + InkItem, when
//   spell.getRarity(level + 1) equals InkItem.getRarity().
// - gui.scroll_forge.ScrollForgeMenu: the constructor adds the 36 player slots
//   first, then ink 36, blank scroll 37, focus 38, result 39.
//   setupResultSlot: spell.getMinLevelForRarity(ink rarity).
// - Spell level in NBT: SpellContainer.SPELL_LEVEL = "level" inside the
//   container tag (ISpellContainer.NBT = "irons_spellbooks:spell_container",
//   legacy "ISB_Spells"); read from the SNBT string with a regex, as
//   eg_weapon_penalty.js reads EgGear.
// - Menu check, alReturn-style move back and PlayerEvents.tick:
//   eg_guild_gear_affix_lock.js. Chapter: global.EG_GEAR.finishedChapter
//   (startup_scripts/eg_weapon_penalty.js), the last chapter the player
//   finished (-1 before the handbook).
// The Arcane Anvil cap is confirmed in game (2026-12-19). Menus cannot be
// opened on the dedicated server: confirm the Scroll Forge in game.

// Menu class -> the result slot, and the input slot that goes back.
const ST_MENUS = {
  'io.redspace.ironsspellbooks.gui.arcane_anvil.ArcaneAnvilMenu': { result: 2, giveBack: 1 },
  'io.redspace.ironsspellbooks.gui.scroll_forge.ScrollForgeMenu': { result: 39, giveBack: 36 }
}
const ST_EMPTY = Java.loadClass('net.minecraft.world.item.ItemStack').EMPTY
const ST_LEVEL = /level:(\d+)/g
// No cap once Chapter 6 is done: Iron's own maximum per spell applies.
const ST_NO_CAP = 99

// Highest spell level the guild lets a player make.
// While working through chapter N (N-1 finished) the cap is N, so:
// Ch1 1 (no upgrades yet), Ch2 2, Ch3 3, Ch4 4, Ch5 5, Ch6 6, after Ch6 none.
// The 軍需處 sells level-2 scrolls from Ch2 done, inside this cap.
function stCap(finished) {
  if (finished >= 6) return ST_NO_CAP
  return Math.max(1, finished + 1)
}

function stHighestLevel(stack) {
  if (!stack || stack.isEmpty() || !stack.nbt) return 0
  const snbt = String(stack.nbt)
  let best = 0
  let match = null
  ST_LEVEL.lastIndex = 0
  while ((match = ST_LEVEL.exec(snbt)) !== null) best = Math.max(best, parseInt(match[1]))
  return best
}

function stCheck(player) {
  const menu = player.containerMenu
  const slots = menu ? ST_MENUS[String(menu.getClass().getName())] : null
  if (!slots) return
  const level = stHighestLevel(menu.getSlot(slots.result).getItem())
  if (level === 0) return
  const finished = global.EG_GEAR.finishedChapter(player)
  const cap = stCap(finished)
  if (level <= cap) return
  const slot = menu.getSlot(slots.giveBack)
  if (slot.getItem().isEmpty()) return
  const moved = slot.getItem().copy()
  slot.set(ST_EMPTY)
  player.getInventory().placeItemBackInInventory(moved)
  menu.broadcastChanges()
  player.tell(Text.gold(`[奧術院] 你現在在第 ${Math.max(1, finished + 1)} 章，法術最高只能到 ${cap} 級，這樣會做出 ${level} 級。`)
    .append(moved.getHoverName())
    .append(Text.gold(' 先退給你，過幾章再來。')))
}

PlayerEvents.tick(event => {
  try {
    stCheck(event.player)
  } catch (e) {
    console.error(`[Expedition Guild] Scroll training error: ${e}`)
  }
})
