// Expedition Guild: the Harbinger on the moon, what only a startup script can do for it
//
// docs/design/12_EGSF_Chapter_Content.md §3 "先驅者與終章". The fight: server_scripts/eg_harbinger.js, its place:
// server_scripts/eg_harbinger_site.js.
//
// - It hovers, so on the moon it drifted out of reach (76 blocks in 40 s, 2026-12-21): for it the weight is that of the Earth.
// - It breaks no blocks: GRIEFING_BOSSES in eg_cataclysm_griefing.js, with ignore_mobgriefing = false for it.
// - Below half of its health it takes no arrows at all (The_Harbinger_Entity#hurt), and on the moon a Gunner has only a bow:
//   EG_HARBINGER_ARROW lets the same blow land as one that was thrown.
// - Behind its shield a blow is worth a tenth: EG_HARBINGER_HURT.
//
// Sources: AdAstraEvents$EntityGravityEvent (ad_astra 1.15.20), ProjectileImpactEvent (Forge 47.4.10), javap, first use;
// LivingHurtEvent as in eg_weak_point_vulnerability.js. What is called on global lives in server scripts, where the
// names of the game are mapped.

const HS_NAME = 'The_Harbinger_Entity'
const hsSaid = {}

function hsTry(label, run) {
  try { return run() } catch (e) {
    if (!hsSaid[label]) console.error(`[eg_harbinger] ${label}: ${e}`)
    hsSaid[label] = true
    return null
  }
}

function hsIs(entity) { return !!entity && String(entity.getClass().getSimpleName()) === HS_NAME }

Java.loadClass('earth.terrarium.adastra.api.events.AdAstraEvents$EntityGravityEvent').register((entity, value) => hsIs(entity) ? 1 : value)

ForgeEvents.onEvent('net.minecraftforge.event.entity.ProjectileImpactEvent', event => {
  if (global.EG_HARBINGER_ARROW && hsTry('arrow', () => global.EG_HARBINGER_ARROW(event))) event.setCanceled(true)
})

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingHurtEvent', event => {
  if (hsIs(event.getEntity()) && global.EG_HARBINGER_HURT) hsTry('hurt', () => global.EG_HARBINGER_HURT(event))
})

// The steps of the first expedition. No wind up there.
function hsSteps(name) {
  const turns = { north: 0, east: 90, south: 180, west: 270 }
  const variants = {}
  Object.keys(turns).forEach(side => { variants[`facing=${side}`] = { model: 'egsf:block/' + name, y: turns[side] } })
  return { variants: variants }
}

StartupEvents.registry('block', event => {
  ['old_footprints_a', 'old_footprints_b'].forEach(name => {
    const steps = event.create('egsf:' + name, 'cardinal').soundType('sand').unbreakable().noDrops().model('egsf:block/' + name).renderType('translucent').box(0, 0, 0, 16, 0.5, 16).noCollision().notSolid().noItem()
    steps.blockstateJson = hsSteps(name)
  })
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_HARBINGER_DRAW) global.EG_HARBINGER_DRAW(event) })
}
