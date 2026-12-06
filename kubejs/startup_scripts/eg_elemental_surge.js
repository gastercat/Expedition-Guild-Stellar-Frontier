// Expedition Guild: Arcanist class spell "Elemental Surge" (registration)
//
// Decided 2026-12-06 (Project Maintainer, 03 §11.5): the Arcanist's class skill
// is a real Iron's Spells spell. Each cast picks one of four elements (fire,
// ice, lightning, holy) at random, and the action bar announces the element
// of the next cast so the player can choose when to cast it. Only Arcanists
// (eg.class.arcanist) can cast it. A scroll comes from the Ch1 quest
// 奧術院：元素湧現 (any Arcanist, old saves included).
//
// This file only registers the spell (startup, needs a game restart). What a
// cast does lives in kubejs/server_scripts/eg_elemental_surge.js as
// global.egElementalSurge, which /reload can change.
//
// Sources: KubeJS Iron's Spells (irons_spells_js-1.20.1-6.5-3.16-r3):
// - StartupEvents.registry('irons_spellbooks:spells') and the builder calls
//   setCastType / setSchool / setMinRarity / setMaxLevel / setCooldownSeconds /
//   setBaseManaCost / setManaCostPerLevel / onCast / checkPreCastConditions:
//   https://kubejs.com/wiki/addons/irons-spells and CustomSpell$Builder (javap).
// - Cast contexts (CustomSpell$CastContext, $PreCastConditionsContext, javap):
//   getEntity, getSpellLevel, getLevel.
// - Icon: AbstractSpell#getSpellIconResource reads
//   <namespace>:textures/gui/spell_icons/<name>.png (16x16), here
//   kubejs/assets/egsf/textures/gui/spell_icons/elemental_surge.png.
// - Name and description: lang keys spell.egsf.elemental_surge and
//   spell.egsf.elemental_surge.guide (AbstractSpell#getComponentId).
// - getStages / setStatusMessage: PlayerKJS (kjs$), safe in startup scripts.
// First use of this addon: confirm in game.

const SURGE_STAGE = 'eg.class.arcanist'

// Only Arcanists. Mobs that cast spells are not players and are let through.
function surgeCanCast(ctx) {
  const entity = ctx.getEntity()
  if (!entity || !entity.isPlayer()) return true
  if (entity.stages.has(SURGE_STAGE)) return true
  entity.setStatusMessage(Text.red('元素湧現：只有奧術師能施放'))
  return false
}

function surgeOnCast(ctx) {
  // defined by the server script; absent only before server scripts load
  if (global.egElementalSurge) global.egElementalSurge(ctx)
}

StartupEvents.registry('irons_spellbooks:spells', event => {
  event.create('egsf:elemental_surge')
    .setCastType('instant')
    .setSchool('irons_spellbooks:evocation')
    .setMinRarity('common')
    .setMaxLevel(5)
    .setCooldownSeconds(20)
    .setBaseManaCost(30)
    .setManaCostPerLevel(5)
    .checkPreCastConditions(ctx => {
      try {
        return surgeCanCast(ctx)
      } catch (e) {
        console.error(`[eg_elemental_surge] ${e}`)
        return false
      }
    })
    .onCast(ctx => {
      try {
        surgeOnCast(ctx)
      } catch (e) {
        console.error(`[eg_elemental_surge] ${e}`)
      }
    })
})
