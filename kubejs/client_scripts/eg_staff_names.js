// Expedition Guild: the gradient names of the guild staves
//
// The staves are Iron's StaffItem (irons_spells_js:staff), which ignores
// KubeJS's formattedDisplayName, so the first tooltip line is replaced here.
// The names are built in eg_corona_staff.js and eg_frost_staff.js (startup).
// A staff renamed in an anvil keeps the player's name.
// Source: addAdvanced, as in eg_gear_tier_tooltip.js; text is a Java List
// (ItemTooltipEventJS), so set(0, ...) is the name line. First use of set.

function snTitle(stack, text, name) {
  const nbt = stack.nbt
  if (nbt && String(nbt).indexOf('Name:') >= 0) return
  text.set(0, name)
}

ItemEvents.tooltip(event => {
  Object.keys(global.EG_STAFF_NAMES || {}).forEach(id => {
    event.addAdvanced(id, (stack, advanced, text) => snTitle(stack, text, global.EG_STAFF_NAMES[id]))
  })
})
