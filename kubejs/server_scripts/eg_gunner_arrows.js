// Expedition Guild: Gunner arrow-damage bonus
//
// Arrows shot by a player with the eg.class.gunner stage get a higher base
// damage when they enter the world. Vanilla then multiplies base damage by the
// arrow's speed, so bows and crossbows both benefit and nothing has to touch
// the hurt event.
//
// Why not LivingHurtEvent: in a startup-script ForgeEvents.onEvent handler,
// DamageSource exposed none of getEntity / m_7639_ / getMsgId / m_19385_
// (confirmed in game, kubejs-forge-2001.6.5), and KubeJS's own
// EntityEvents.hurt has getDamage but no way to change it.
//
// Sources (kubejs-forge-2001.6.5): EntityEvents.spawned (EntitySpawnedEventJS,
// architectury EntityEvent.ADD, so it also fires when a chunk reloads the
// arrow), entity.getType(), entity.getPersistentData(), isPlayer(), stages.
// getOwner / getBaseDamage / setBaseDamage are AbstractArrow methods; Mojang
// names work in server scripts.

const GUNNER_ARROW_MULTIPLIER = 1.25
const GUNNER_ARROW_TYPES = ['minecraft:arrow', 'minecraft:spectral_arrow']
const GUNNER_BOOSTED_KEY = 'eg_gunner_boosted'
let gunnerArrowLogged = false

function boostGunnerArrow(arrow) {
  if (!GUNNER_ARROW_TYPES.includes(String(arrow.getType()))) return

  // A boosted arrow that is unloaded and loaded again fires this event again.
  const data = arrow.getPersistentData()
  if (data.getBoolean(GUNNER_BOOSTED_KEY)) return

  const owner = arrow.getOwner()
  if (!owner || !owner.isPlayer()) return
  if (!owner.stages.has('eg.class.gunner')) return

  const before = arrow.getBaseDamage()
  arrow.setBaseDamage(before * GUNNER_ARROW_MULTIPLIER)
  data.putBoolean(GUNNER_BOOSTED_KEY, true)

  if (!gunnerArrowLogged) {
    gunnerArrowLogged = true
    console.info(`[Expedition Guild] Gunner arrow boosted: base damage ${before} -> ${arrow.getBaseDamage()}`)
  }
}

EntityEvents.spawned(event => {
  try {
    boostGunnerArrow(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Gunner arrow bonus error: ${e}`)
  }
})
