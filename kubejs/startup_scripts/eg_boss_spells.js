// Expedition Guild: the two Ch6 boss spells (registration)
//
// Project Maintainer, 2026-12-13: Cataclysm: Spellbooks does not work with our
// Cataclysm version (docs/design/05 §7.1), so the guild makes its own spells from
// the Ch6 bosses. Arcanist only, one level, scrolls only from the Ch6 quests:
// - egsf:burning_city 焚城 (Ignis): a row of flame pillars in front of the
//   caster; marks what it hits so the whole team hurts it more.
// - egsf:hell_quake 震獄 (Netherite Monstrosity): throws back everything
//   around the caster.
// The effects are in kubejs/server_scripts/eg_boss_spells.js (/reload).
//
// Sources: CustomSpell$Builder (irons_spells_js-1.20.1-6.5-3.16-r3, javap).
// setCastType / setSchool / setMinRarity / setMaxLevel / setCooldownSeconds /
// setBaseManaCost / checkPreCastConditions / onCast as in
// eg_elemental_surge.js. First use here: setCastTime (ticks), setAllowLooting
// (SpellFilter skips the spell in random scroll loot), canBeCraftedBy (Scroll
// Forge) and setUniqueInfo (level, caster -> tooltip lines; the caster may be
// null). ui.irons_spellbooks.damage is Iron's own "Damage" line.

global.EG_BOSS_SPELLS = {
  burn: { id: 'egsf:burning_city', damage: 24 },
  quake: { id: 'egsf:hell_quake', damage: 12 }
}

function bossSpellCanCast(ctx) {
  const entity = ctx.getEntity()
  if (!entity || !entity.isPlayer()) return false
  if (entity.stages.has('eg.class.arcanist')) return true
  entity.setStatusMessage(Text.red('這個法術只有奧術師能施放'))
  return false
}

// spell_power, times the fire bonus for 焚城. 震獄 uses spell_power alone, so
// every robe casts it equally well.
global.egBossSpellPower = (caster, fire) => {
  const general = caster.getAttributeTotalValue('irons_spellbooks:spell_power')
  return fire ? general * caster.getAttributeTotalValue('irons_spellbooks:fire_spell_power') : general
}

function bossSpellInfo(caster, base, fire, effect) {
  const power = caster ? global.egBossSpellPower(caster, fire) : 1
  return [Text.translate('ui.irons_spellbooks.damage', (base * power).toFixed(1)), Text.translate(effect)]
}

function bossSpellRegister(event, spell) {
  event.create(spell.id)
    .setCastType('long')
    .setCastTime(spell.castTime)
    .setSchool(spell.school)
    .setMinRarity('epic')
    .setMaxLevel(1)
    .setCooldownSeconds(spell.cooldown)
    .setBaseManaCost(spell.mana)
    .setManaCostPerLevel(0)
    .setAllowLooting(false)
    .canBeCraftedBy(player => false)
    .setUniqueInfo((level, caster) => bossSpellInfo(caster, spell.damage, spell.fire, spell.effect))
    .checkPreCastConditions(ctx => {
      try {
        return bossSpellCanCast(ctx)
      } catch (e) {
        console.error(`[eg_boss_spells] ${e}`)
        return false
      }
    })
    .onCast(ctx => {
      try {
        // defined by the server script
        if (global[spell.cast]) global[spell.cast](ctx.getEntity())
      } catch (e) {
        console.error(`[eg_boss_spells] ${e}`)
      }
    })
}

StartupEvents.registry('irons_spellbooks:spells', event => {
  bossSpellRegister(event, {
    id: 'egsf:burning_city', school: 'irons_spellbooks:fire', castTime: 30, cooldown: 20, mana: 90,
    damage: global.EG_BOSS_SPELLS.burn.damage, fire: true, effect: 'spell.egsf.burning_city.effect', cast: 'egBurningCity'
  })
  bossSpellRegister(event, {
    id: 'egsf:hell_quake', school: 'irons_spellbooks:evocation', castTime: 10, cooldown: 18, mana: 70,
    damage: global.EG_BOSS_SPELLS.quake.damage, fire: false, effect: 'spell.egsf.hell_quake.effect', cast: 'egHellQuake'
  })
})
