// Expedition Guild: the class bonus of a full 曜星龍魂鎧甲
//
// Approved by the Project Maintainer, 2026-12-13. One set for every class, so
// the fourth piece answers to the class the wearer is registered as:
// - Vanguard: +10 max health.
// - Gunner: +10% movement speed.
// - Arcanist: +35% spell power and +500 max mana. The Ch5 Electromancer robe
//   already gives +20% spell power, +40% lightning power and +500 mana
//   (server probe, 2026-12-13), so less than this would be a step back.
// The x0.85 damage taken is in startup_scripts/eg_dragon_soul_armor.js, with
// the rule for what counts as a full set (global.EG_DRAGON_SOUL.active).
//
// How: every 10 ticks, compare what the player should have with what was
// applied last. Equipment, class and chapter changes are all caught by the
// same check. KubeJS modifiers are transient, so a new player entity (login,
// respawn) starts without them and the memory is cleared.
// Sources: modifyAttribute / removeAttribute as in eg_classes.js;
// PlayerEvents.tick as in eg_gear_durability_warning.js.

const DSA_EVERY_TICKS = 10
const DSA_ID = 'eg_dragon_soul'
const DSA_BONUS = {
  vanguard: [{ attribute: 'minecraft:generic.max_health', amount: 10, operation: 'addition' }],
  gunner: [{ attribute: 'minecraft:generic.movement_speed', amount: 0.1, operation: 'multiply_base' }],
  arcanist: [
    { attribute: 'irons_spellbooks:spell_power', amount: 0.35, operation: 'multiply_base' },
    { attribute: 'irons_spellbooks:max_mana', amount: 500, operation: 'addition' }
  ]
}
const dsaApplied = {}   // player uuid -> class whose bonus is on, or ''

function dsaWanted(player) {
  if (!global.EG_DRAGON_SOUL.active(player)) return ''
  return Object.keys(DSA_BONUS).find(cls => player.stages.has('eg.class.' + cls)) || ''
}

function dsaSync(player) {
  const key = String(player.getStringUuid())
  const wanted = dsaWanted(player)
  if ((dsaApplied[key] || '') === wanted) return
  dsaApplied[key] = wanted
  Object.keys(DSA_BONUS).forEach(cls => {
    DSA_BONUS[cls].forEach(b => {
      player.removeAttribute(b.attribute, DSA_ID)
      if (cls === wanted) player.modifyAttribute(b.attribute, DSA_ID, b.amount, b.operation)
    })
  })
  if (player.getHealth() > player.getMaxHealth()) player.setHealth(player.getMaxHealth())
}

function dsaForget(player) {
  delete dsaApplied[String(player.getStringUuid())]
}

PlayerEvents.loggedIn(event => dsaForget(event.player))
PlayerEvents.respawned(event => dsaForget(event.player))
PlayerEvents.tick(event => {
  if (event.player.age % DSA_EVERY_TICKS !== 0) return
  dsaSync(event.player)
})
