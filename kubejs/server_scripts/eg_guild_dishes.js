// Expedition Guild: the last dish is the one that counts
//
// The table is startup_scripts/eg_guild_dishes.js. A new dish ends what the one
// before it gave; the same dish starts its time again. What a potion, a beacon or
// armour gives stays: a dish is level I and never lasts longer than its own time.
//
// Sources: ItemEvents.foodEaten: kubejs-forge-2001.6.5 (dev/latvian/mods/kubejs/
// item/FoodEatenEventJS, javap), new in this repo, first seen working
// on a server on 2026-12-24. potionEffects.add: eg_vanguard_forms_skills.js.

const GD_LAST = 'egsf_dish'             // the dish and when it was eaten, on the player

function gdEnd(player, last, now) {
  const dish = global.EG_DISHES[String(last.getString('id'))]
  if (!dish) return
  const since = now - Number(last.getLong('at'))
  dish.forEach(part => {
    const active = player.potionEffects.getActive(part[0])
    if (active && active.getAmplifier() === 0 && active.getDuration() > 0 && active.getDuration() <= part[1] * 20 - since + 5) player.removeEffect(part[0])
  })
}

function gdEat(player, id) {
  const now = Number(player.level.getTime())
  const last = player.getPersistentData().getCompound(GD_LAST)
  if (String(last.getString('id')) !== id) gdEnd(player, last, now)
  global.EG_DISHES[id].forEach(part => player.potionEffects.add(part[0], part[1] * 20, 0, false, false))
  last.putString('id', id)
  last.putLong('at', now)
  player.getPersistentData().put(GD_LAST, last)
}

// After the food's own effects.
ItemEvents.foodEaten(event => {
  const id = String(event.item.id)
  if (!event.player || !global.EG_DISHES[id]) return
  const player = event.player
  player.getServer().scheduleInTicks(1, () => {
    try {
      if (player.isAlive()) gdEat(player, id)
    } catch (e) {
      console.error(`[Expedition Guild] dish ${id}: ${e}`)
    }
  })
})
