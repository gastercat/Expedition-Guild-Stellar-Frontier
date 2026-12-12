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
//   "終章：遠征公會": the Ender Dragon and elytra wait until the campaign's
//   own dragon is down.
// - Every Ad Astra dimension (planets and orbits) needs
//   eg.gate.astral_license_preapproved. Chapter 7 is still a preview, so no
//   quest grants this stage yet and space stays closed in v1.0.0.
// Leaving a gated dimension is never blocked.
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
    message: '§e[公會] 終界要等公會打完火龍、完成「終章：遠征公會」才開放。'
  },
  {
    matches: dimension => dimension.startsWith('ad_astra:'),
    stage: 'eg.gate.astral_license_preapproved',
    message: '§e[公會] 星界局還沒核發星界遠征執照，火箭不准離開地球。'
  }
]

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
