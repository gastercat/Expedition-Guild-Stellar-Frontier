// Expedition Guild: Vanguard armor spell resistance
//
// RC feedback (2026-12-05): Vanguard armor stops swords but not spells, so the
// front line melts to the Dead King and other Iron's Spells casters. Each piece
// of the four Vanguard armor sets now adds Iron's Spells spell resistance.
// Anyone wearing the armor gets it, the same way the armor itself works.
//
// How Iron's Spells uses it (irons_spellbooks-1.20.1-3.16.4, javap of
// damage/DamageSources#getResist and api/util/Utils#softCapFormula):
// spell damage is multiplied by 2 - softCap(spell_resist). The attribute's base
// is 1.0, so multiply_base 0.2 = resist 1.2 = spell damage x0.8. softCap only
// bends values above 1.5, far beyond these numbers. It covers Iron's Spells
// spells only (Dead King, Iron's Spells mobs, Arcanist PvP), not dragon fire,
// witch potions or vanilla magic damage.
//
// Why on the player and not on the item: Immersive Armors builds each piece's
// modifiers once in its constructor (ExtendedArmorItem.attributeModifiers,
// an ImmutableMultimap returned by getDefaultAttributeModifiers), so KubeJS
// ItemEvents.modification cannot add to it. Instead, once a second this script
// totals the resist of the four worn pieces and sets one modifier on the
// player. The tooltip line is in kubejs/client_scripts/eg_vanguard_spell_resist_tooltip.js.
//
// Sources (kubejs-forge-2001.6.5):
// - player.modifyAttribute / removeAttribute with a string id: same as
//   eg_classes.js, confirmed in game.
// - getHeadArmorItem / getChestArmorItem / getLegsArmorItem / getFeetArmorItem
//   and ItemStack getId(): core/LivingEntityKJS and core/ItemStackKJS, as in
//   kubejs/startup_scripts/eg_gunner_stealth.js.
// - ServerEvents.tick: as in eg_vanguard_war_cry.js. getServer().getPlayers():
//   core/MinecraftServerKJS kjs$getPlayers.

const SPELL_RESIST = 'irons_spellbooks:spell_resist'
const SPELL_RESIST_ID = 'egsf.vanguard_armor_spell_resist'
const CHECK_EVERY_TICKS = 20

// Spell resistance per worn piece, by armor set (multiply_base; 0.05 = 5%
// less spell damage). Key = item id without the _helmet/_chestplate/... suffix.
// Full set: Ch2 10%, Ch3 15%, Ch4 20%, Ch5 25% (Project Maintainer, 2026-12-05).
const SPELL_RESIST_PER_PIECE = {
  'immersive_armors:warrior': 0.025,     // Ch2 戰士甲
  'immersive_armors:heavy': 0.0375,      // Ch3 重甲
  'immersive_armors:prismarine': 0.05,   // Ch4 海晶甲
  'immersive_armors:divine': 0.0625      // Ch5 神聖甲
}

// Last total applied per player UUID, so the modifier is only rewritten when
// the worn armor changes.
let appliedResist = {}
let resistTicks = 0

function pieceResist(stack) {
  const id = String(stack.getId())
  const set = id.replace(/_(helmet|chestplate|leggings|boots)$/, '')
  return set === id ? 0 : (SPELL_RESIST_PER_PIECE[set] || 0)
}

function wornResist(player) {
  return [
    player.getHeadArmorItem(),
    player.getChestArmorItem(),
    player.getLegsArmorItem(),
    player.getFeetArmorItem()
  ].reduce((sum, stack) => sum + pieceResist(stack), 0)
}

function updateResist(player) {
  const uuid = String(player.getStringUuid())
  const total = Math.round(wornResist(player) * 1000) / 1000
  if (appliedResist[uuid] === total) return
  player.removeAttribute(SPELL_RESIST, SPELL_RESIST_ID)
  if (total > 0) player.modifyAttribute(SPELL_RESIST, SPELL_RESIST_ID, total, 'multiply_base')
  appliedResist[uuid] = total
}

function tickResist(server) {
  resistTicks++
  if (resistTicks < CHECK_EVERY_TICKS) return
  resistTicks = 0
  server.getPlayers().forEach(player => updateResist(player))
}

// The modifier is transient, so a respawn or relog drops it: forget the cached
// total so the next check applies it again.
function forgetResist(player) {
  delete appliedResist[String(player.getStringUuid())]
}

ServerEvents.tick(event => {
  try {
    tickResist(event.getServer())
  } catch (e) {
    appliedResist = {}
    console.error(`[Expedition Guild] Vanguard spell resist failed: ${e}`)
  }
})
PlayerEvents.loggedIn(event => forgetResist(event.player))
PlayerEvents.respawned(event => forgetResist(event.player))
