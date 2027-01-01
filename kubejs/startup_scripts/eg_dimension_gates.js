// Expedition Guild: dimension gates
//
// Players need a guild gate stage before they can enter some dimensions:
// - Twilight Forest needs eg.gate.first_hunt_ready, granted by Chapter 2
//   "四個部門都點頭了". Without it, anyone could throw a diamond into a flower
//   pool on day one and skip the Chapter 2 preparation.
// - The Nether needs eg.gate.nether_permit, granted by Chapter 3
//   "探險部：下界通行證" after the Naga (decided 2026-12-06,
//   closed draft PR #116 §2): the Nether is a side trip, not the way to brass.
// - The End needs eg.chapter.5.calamity_foreshadowing, granted by Chapter 5
//   "終章：災變與龍": the Ender Dragon and elytra wait until the campaign's
//   own dragon is down.
// - Space needs the stamp for that place on the 星界執照 (ASTRAL_STAMPS, 2026-12-29).
//   The first stamp opens Earth's orbit, the moon and the moon's orbit; every
//   planet after that has its own, so a licence for the moon is not one for the
//   whole of Ad Astra. Chapter 7 is still a preview and no quest grants any of
//   these stages yet, so space stays closed. The guild's own record decides, not
//   the paper: egsf:astral_license (eg_astral_license.js) only shows the stamps.
//   A rocket is stopped before this, at ignition (server_scripts/eg_rocket_fuel.js):
//   cancelled here, its pilot has already lost it and falls. This is the last resort
//   for every other way there.
// Leaving a gated dimension is never blocked, except the moon (Project Maintainer, 2027-01-02):
// until the outpost there is grade C nothing but a rocket goes to or from it. Waystones and
// Recall are stopped before they begin: a waystone has taken its levels by then, and Recall,
// refused only at the border, still moves its caster to the coordinates of their bed, on the
// moon. (The Warp Whistle stays within one world by itself, Terramity 0.9, javap.) Who stands where is asked of server_scripts/eg_moon_signal.js,
// through global.EG_MOON_HOLDS. Dying is not travelling: the way back to one's bed stays open.
//
// Why a startup script: EntityTravelToDimensionEvent is a Forge event that
// KubeJS server scripts do not expose, so it needs ForgeEvents.onEvent. Changes
// here need a game restart, not /reload. The handler is wrapped in try/catch
// because an uncaught error in a Forge event handler crashes the server.
//
// Sources:
// - net.minecraftforge.event.entity.EntityTravelToDimensionEvent in
//   forge-1.20.1-47.4.10-universal.jar: @Cancelable, getDimension() returns a
//   ResourceKey<Level>. ForgeHooks.onTravelToDimension posts it from both
//   ServerPlayer#changeDimension (portals) and ServerPlayer#teleportTo
//   (Ad Astra's ModUtils uses teleportTo for rockets), checked in the patched
//   ServerPlayer in forge-1.20.1-47.4.10-server.jar.
// - Dimension ids: data/twilightforest/dimension/twilight_forest.json and
//   data/ad_astra/dimension/*.json (earth_orbit, moon, moon_orbit, mars,
//   mars_orbit, venus, venus_orbit, mercury, mercury_orbit, glacio,
//   glacio_orbit) in the installed jars.
// - entity.isPlayer(), player.stages (GameStages) and player.tell come from
//   KubeJS (kubejs-forge-2001.6.5); stages are the same ones the quest
//   commands grant.
// First use of a startup script and of this event: confirm in game that the
// portal and the rocket are refused, and that the message is shown once.

const DIMENSION_GATES = [
  {
    matches: dimension => dimension === 'twilightforest:twilight_forest',
    stage: 'eg.gate.first_hunt_ready',
    message: '§e[公會] 討伐課還沒收到你們的申請。先完成第 2 章「四個部門都點頭了」並領取獎勵，傳送門才會放行。'
  },
  {
    matches: dimension => dimension === 'minecraft:the_nether',
    stage: 'eg.gate.nether_permit',
    message: '§e[公會] 探險部還沒簽下界通行證。先在第 3 章擊敗 Naga，再領「探險部：下界通行證」。'
  },
  {
    matches: dimension => dimension === 'minecraft:the_end',
    stage: 'eg.chapter.5.calamity_foreshadowing',
    message: '§e[公會] 終界要等公會打完火龍、完成「終章：災變與龍」才開放。'
  },
  // An Ad Astra place that is not in ASTRAL_STAMPS (a later version adding one)
  // stays closed until the last stamp.
  {
    matches: dimension => dimension.startsWith('ad_astra:'),
    stage: 'eg.gate.glacio_license',
    message: '§e[公會] 星界局的星圖上沒有這個地方，火箭不准過去。'
  }
]

// In the order they are stamped. The licence's tooltip reads this list
// (client_scripts/eg_astral_license.js).
const ASTRAL_STAMPS = [
  { name: '月球', stage: 'eg.gate.astral_license_preapproved', places: ['ad_astra:earth_orbit', 'ad_astra:moon', 'ad_astra:moon_orbit'],
    message: '§e[公會] 星界局還沒核發星界執照，火箭不准離開地球。' },
  { name: '火星', stage: 'eg.gate.mars_license', places: ['ad_astra:mars', 'ad_astra:mars_orbit'] },
  { name: '金星', stage: 'eg.gate.venus_license', places: ['ad_astra:venus', 'ad_astra:venus_orbit'] },
  { name: '水星', stage: 'eg.gate.mercury_license', places: ['ad_astra:mercury', 'ad_astra:mercury_orbit'] },
  { name: '霜原星', stage: 'eg.gate.glacio_license', places: ['ad_astra:glacio', 'ad_astra:glacio_orbit'] }
]
global.EG_ASTRAL_STAMPS = ASTRAL_STAMPS
ASTRAL_STAMPS.forEach(stamp => {
  DIMENSION_GATES.push({
    matches: dimension => stamp.places.indexOf(dimension) >= 0,
    stage: stamp.stage,
    message: stamp.message || '§e[公會] 你的星界執照上沒有' + stamp.name + '的章，火箭不准過去。'
  })
})

// A player standing in a portal triggers the event every tick, so the message
// is shown at most once per MESSAGE_COOLDOWN_MS per player.
const MESSAGE_COOLDOWN_MS = 5000
const lastMessageAt = {}

ForgeEvents.onEvent('net.minecraftforge.event.entity.EntityTravelToDimensionEvent', event => {
  try {
    checkDimensionGate(event)
  } catch (e) {
    console.error('[eg_dimension_gates] ' + e)
  }
})

function checkDimensionGate(event) {
  const entity = event.getEntity()
  if (!entity.isPlayer()) return

  // ResourceKey prints as ResourceKey[minecraft:dimension / <id>]; reading the
  // id from the string avoids relying on remapped method names in a startup
  // script.
  const match = String(event.getDimension()).match(/\/ ([a-z0-9_.-]+:[a-z0-9_./-]+)\]/)
  if (!match) return
  const dimension = match[1]

  if (global.EG_MOON_HOLDS && global.EG_MOON_HOLDS(entity, dimension)) return event.setCanceled(true)

  let gate = null
  for (let i = 0; i < DIMENSION_GATES.length; i++) {
    if (DIMENSION_GATES[i].matches(dimension)) gate = DIMENSION_GATES[i]
  }
  if (!gate || entity.stages.has(gate.stage)) return

  event.setCanceled(true)

  const id = String(entity.getStringUuid())
  const now = Date.now()
  if (!lastMessageAt[id] || now - lastMessageAt[id] > MESSAGE_COOLDOWN_MS) {
    lastMessageAt[id] = now
    entity.tell(gate.message)
    console.info('[eg_dimension_gates] blocked ' + entity.getStringUuid() + ' from ' + dimension)
  }
}

// A waystone takes its levels before it travels, so it is stopped here already.
ForgeEvents.onEvent('net.blay09.mods.waystones.api.WaystoneTeleportEvent$Pre', event => {
  try {
    checkWaystone(event)
  } catch (e) {
    console.error('[eg_dimension_gates] waystone: ' + e)
  }
})

function checkWaystone(event) {
  const context = event.getContext()
  const entity = context.getEntity()
  if (!context.isDimensionalTeleport() || !entity.isPlayer() || !global.EG_MOON_HOLDS) return
  const match = String(context.getTargetWaystone().getDimension()).match(/\/ ([a-z0-9_.-]+:[a-z0-9_./-]+)\]/)
  if (match && global.EG_MOON_HOLDS(entity, match[1])) event.setCanceled(true)
}

ForgeEvents.onEvent('io.redspace.ironsspellbooks.api.events.SpellPreCastEvent', event => {
  try {
    checkRecall(event)
  } catch (e) {
    console.error('[eg_dimension_gates] recall: ' + e)
  }
})

function checkRecall(event) {
  if (String(event.getSpellId()) !== 'irons_spellbooks:recall' || !global.EG_MOON_HOLDS) return
  if (global.EG_MOON_HOLDS(event.getEntity(), 'minecraft:overworld')) event.setCanceled(true)
}
