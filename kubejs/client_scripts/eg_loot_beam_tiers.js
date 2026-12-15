// Expedition Guild: Loot Beams colour guild gear by its tier
//
// Project Maintainer, 2026-12-15: a dropped guild weapon's beam takes the
// colour of its 裝備等級 (the rank line on its tooltip), and the rarity line
// above the item reads that rank, e.g. "C · 曜星". Before this, guns were white
// beams: they are all one item, tacz:modern_kinetic_gun, of common rarity, and
// the gradient names give Loot Beams no colour to read (NameColorOverride only
// reads the root style of the name, which has no colour).
//
// How Loot Beams picks a rarity (loot-beams-refork forge-1.20.1-3.4.7, javap):
// InternalLBItemEntityProvider asks every ILBRarityApplier in turn and keeps
// the first Some; the vanilla rarity is the last one. The list is gathered by
// posting RegisterLBRarityEvent.Pre on LootBeamsConstants.EVENT_BUS (Nirvana
// Lib's relocated NeoForge bus, not the Forge one, so ForgeEvents cannot see
// it). It is posted once, in the provider's static initialiser, the first time
// a dropped item is looked at: after client scripts have loaded. Listening at
// HIGHEST priority puts ours first, so the tier beats Apotheosis' rarity on a
// reforged guild weapon (the name still shows the affix rarity).
//
// Which gear and which chapter: global.EG_GEAR (eg_weapon_penalty.js), as in
// eg_gear_tier_tooltip.js, whose GT_TOOLTIP_RANKS gives the colours; client
// scripts share one scope. Whether an item gets a beam at all is still
// config/lootbeams (only equipment and the whitelist).
//
// Client scripts load again on F3+T, and the bus keeps old listeners, so the
// listener is added once per game (global.EG_LOOT_BEAM_TIERS).
// First use of LootBeamsConstants.EVENT_BUS from a script: confirm in game.

const LBT_BUS = Java.loadClass('me.clefal.lootbeams.LootBeamsConstants').EVENT_BUS
const LBT_PRE = Java.loadClass('me.clefal.lootbeams.events.RegisterLBRarityEvent$Pre')
const LBT_PRIORITY = Java.loadClass('com.clefal.nirvana_lib.relocated.net.neoforged.bus.api.EventPriority')
const LBT_OPTION = Java.loadClass('com.clefal.nirvana_lib.relocated.io.vavr.control.Option')
const LBT_ENTITY = Java.loadClass('me.clefal.lootbeams.data.lbitementity.LBItemEntity')
const LBT_RARITY = Java.loadClass('me.clefal.lootbeams.data.lbitementity.rarity.LBRarity')
const LBT_COLOR = Java.loadClass('me.clefal.lootbeams.data.lbitementity.rarity.LBColor')
// Loot Beams' "rare" is ordinal 3 and up (custom_config rare_ordinal_min);
// guild gear counts as rare, like an epic item.
const LBT_ORDINAL = 3

// The chapter of a guild weapon, or undefined for anything else.
function lbtChapter(stack) {
  const gear = global.EG_GEAR
  if (!gear || stack.isEmpty()) return undefined
  if (String(stack.getId()) === 'tacz:modern_kinetic_gun') {
    const nbt = stack.nbt
    return nbt ? gear.guns[String(nbt.getString('GunId'))] : undefined
  }
  const g = gear.gearOf ? gear.gearOf(stack) : gear.items[String(stack.getId())]
  return g ? g.chapter : undefined
}

function lbtApply(itemEntity) {
  const chapter = lbtChapter(itemEntity.getItem())
  if (chapter === undefined) return LBT_OPTION.none()
  const rank = GT_TOOLTIP_RANKS[Math.max(0, Math.min(chapter, GT_TOOLTIP_RANKS.length - 1))]
  const name = Text.of({ text: '', extra: gtTooltipRankParts(chapter) })
  const rarity = LBT_RARITY.of(name, LBT_COLOR.fromRGB(rank.color), LBT_ORDINAL)
  return LBT_OPTION.some(LBT_ENTITY.of(itemEntity, rarity))
}

function lbtRegister(event) {
  event['register(me.clefal.lootbeams.data.lbitementity.rarity.ILBRarityApplier)'](itemEntity => {
    try {
      return lbtApply(itemEntity)
    } catch (e) {
      console.error(`[Expedition Guild] loot beam tier failed: ${e}`)
      return LBT_OPTION.none()
    }
  })
  console.info('[Expedition Guild] Loot Beams: guild gear beams follow the tier colour')
}

if (!global.EG_LOOT_BEAM_TIERS) {
  global.EG_LOOT_BEAM_TIERS = true
  LBT_BUS['addListener(com.clefal.nirvana_lib.relocated.net.neoforged.bus.api.EventPriority,java.lang.Class,java.util.function.Consumer)'](
    LBT_PRIORITY.HIGHEST, LBT_PRE, event => lbtRegister(event))
}
