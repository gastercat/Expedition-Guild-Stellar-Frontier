// Expedition Guild: Vanguard armor spell resistance tooltip
//
// The resist is set on the player by
// kubejs/server_scripts/eg_vanguard_spell_resist.js, not on the item, so the
// armor's own attribute lines do not show it. This adds one line per piece.
// Keep the numbers in step with SPELL_RESIST_PER_PIECE there.
// Source: ItemEvents.tooltip and Text.* as in eg_war_horn_tooltip.js.

const SPELL_RESIST_TOOLTIP = {
  'immersive_armors:warrior': '2.5',
  'immersive_armors:heavy': '3.75',
  'immersive_armors:prismarine': '5',
  'immersive_armors:divine': '6.25'
}

ItemEvents.tooltip(event => {
  Object.keys(SPELL_RESIST_TOOLTIP).forEach(set => {
    const percent = SPELL_RESIST_TOOLTIP[set]
    ;['helmet', 'chestplate', 'leggings', 'boots'].forEach(slot => {
      event.add(`${set}_${slot}`, Text.blue(`穿上時法術抗性 +${percent}%（Iron's Spells 法術）`))
    })
  })
})
