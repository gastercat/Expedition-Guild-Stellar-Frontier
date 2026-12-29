// Expedition Guild: the stamps on a 星界執照
//
// Lists the places in global.EG_ASTRAL_STAMPS (startup_scripts/eg_dimension_gates.js)
// with a mark for each one the player holding the paper may fly to. The stamps shown
// are those of whoever looks: the stages are the bureau's record, the paper a copy.
// A place without its stamp is not named past the next one, so the list does not
// give away how far the campaign goes.
//
// Sources: ItemEvents.tooltip addAdvanced(item, (stack, advanced, lines)) and
// player.stages on the client: eg_dragon_soul_tooltip.js, eg_class_skill.js.
// VW_MINECRAFT: eg_vanguard_forms_wheel.js; client scripts share one scope.

function alLines(player) {
  const stamps = global.EG_ASTRAL_STAMPS
  const lines = []
  for (let i = 0; i < stamps.length; i++) {
    if (!player || !player.stages.has(stamps[i].stage)) {
      lines.push(Text.of({ text: '☐ ' + stamps[i].name + '：還沒蓋章', color: 'dark_gray' }))
      break
    }
    lines.push(Text.of({ text: '✔ ' + stamps[i].name + '：准許前往', color: 'gold' }))
  }
  return lines
}

ItemEvents.tooltip(event => {
  event.addAdvanced('egsf:astral_license', (stack, advanced, text) => {
    text.add(1, Text.darkGray('星界局留了底。弄丟的是紙，不是資格。').italic())
    alLines(VW_MINECRAFT.getInstance().player).forEach((line, i) => text.add(2 + i, line))
  })
})
