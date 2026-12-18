// Expedition Guild: scroll training at the Arcane Anvil, capped by chapter
//
// docs/design/11_EGSF_Guild_Arsenal.md §1, 法術進修 (Project Maintainer,
// 2026-12-19): Iron's Spells 3.16.4 already upgrades scrolls at the Arcane
// Anvil (two scrolls of the same spell and level make one a level higher; JEI
// lists it as Scroll_Upgrade). The guild keeps that and only caps the result
// by the player's chapter, so looted scrolls are worth keeping without
// letting an Arcanist reach late-game spell levels early.
//
// How: once a tick, a player with the Arcane Anvil open is checked. If the
// result slot holds anything whose spell level is above the cap, the
// second input goes back to the inventory with a message, so nothing can be
// taken. Only input slots are moved, never the result (a preview: moving it
// would duplicate the item). The same cap covers every Arcane Anvil result
// that carries a spell level (a scroll imbued into a weapon, too).
//
// Sources:
// - io.redspace.ironsspellbooks.gui.arcane_anvil.ArcaneAnvilMenu extends
//   ItemCombinerMenu: slot 0 the item, 1 the addition, 2 the result
//   (irons_spellbooks-1.20.1-3.16.4.jar, javap). ArcaneAnvilJeiRecipe$Type
//   lists Scroll_Upgrade.
// - Spell level in NBT: SpellContainer.SPELL_LEVEL = "level" inside the
//   container tag (ISpellContainer.NBT = "irons_spellbooks:spell_container",
//   legacy "ISB_Spells"); read from the SNBT string with a regex, as
//   eg_weapon_penalty.js reads EgGear.
// - Menu check, alReturn-style move back and PlayerEvents.tick:
//   eg_guild_gear_affix_lock.js. Chapter: global.EG_GEAR.finishedChapter
//   (startup_scripts/eg_weapon_penalty.js), the last chapter the player
//   finished (-1 before the handbook).
// Menus cannot be opened on the dedicated server: confirm in game.

const ST_MENU = 'io.redspace.ironsspellbooks.gui.arcane_anvil.ArcaneAnvilMenu'
const ST_EMPTY = Java.loadClass('net.minecraft.world.item.ItemStack').EMPTY
const ST_LEVEL = /level:(\d+)/g
// No cap once Chapter 6 is done: Iron's own maximum per spell applies.
const ST_NO_CAP = 99

// Highest spell level the guild lets a player reach at the anvil.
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
  if (!menu || String(menu.getClass().getName()) !== ST_MENU) return
  const level = stHighestLevel(menu.getSlot(2).getItem())
  if (level === 0) return
  const finished = global.EG_GEAR.finishedChapter(player)
  const cap = stCap(finished)
  if (level <= cap) return
  const slot = menu.getSlot(1)
  if (slot.getItem().isEmpty()) return
  const moved = slot.getItem().copy()
  slot.set(ST_EMPTY)
  player.getInventory().placeItemBackInInventory(moved)
  menu.broadcastChanges()
  player.tell(Text.gold(`[奧術院] 你現在在第 ${Math.max(1, finished + 1)} 章，法術最高只能進修到 ${cap} 級，這張會變成 ${level} 級。捲軸先退給你，過幾章再來。`))
}

PlayerEvents.tick(event => {
  try {
    stCheck(event.player)
  } catch (e) {
    console.error(`[Expedition Guild] Scroll training error: ${e}`)
  }
})
