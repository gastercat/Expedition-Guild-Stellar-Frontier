// Expedition Guild: Cataclysm warrant bosses do not break blocks
//
// The Ch6 warrants egsf:ch6_ignis and egsf:ch6_netherite_monstrosity open a
// gate next to wherever the guild stands, often its own base. Ignis and the
// Netherite Monstrosity break blocks as they fight (Ignis every few ticks,
// the Monstrosity a 15-wide area when it lands), which would tear the base
// down and open the gate's arena (Project Maintainer, 2026-12-10: no block
// breaking).
//
// Both ask ForgeEventFactory.getMobGriefingEvent(level, entity) before they
// break anything (javap of L_Enders_Cataclysm-3.31), unless their
// ignore_mobgriefing config is true; config/cataclysm-common.toml sets it to
// false for these two. This listener answers DENY for them only, so the
// mobGriefing game rule stays as it is for every other mob.
//
// The Watcher and the Prowler attack the outpost on the moon (server_scripts/eg_moon_defence.js);
// their lasers light fires and break glass (Laser_Beam_Entity, same javap, 2026-12-30).
//
// The bosses are told apart by their Java class name: in a startup script's
// ForgeEvents.onEvent vanilla entity methods are not remapped
// (VERIFIED_FORMATS.md), and getClass() is plain Java.
//
// Sources: net.minecraftforge.event.entity.EntityMobGriefingEvent (Forge
// 47.4.10, @HasResult; ForgeEventFactory.getMobGriefingEvent returns false on
// DENY), Event$Result. ForgeEvents.onEvent as in the repo's other startup
// scripts. First use: confirm in game that the bosses no longer dig.
// Names are prefixed with griefing because startup scripts share one scope.

const GRIEFING_RESULT = Java.loadClass('net.minecraftforge.eventbus.api.Event$Result')
const GRIEFING_BOSSES = ['Ignis_Entity', 'Netherite_Monstrosity_Entity', 'The_Watcher_Entity', 'The_Prowler_Entity', 'The_Harbinger_Entity']
let griefingErrorLogged = false

// Kept in a function with its consts at the top: a const inside the handler's
// try block threw "redeclaration of var entity" on every event (local server,
// 2026-12-10; VERIFIED_FORMATS.md, Rhino).
function griefingCheck(event) {
  const entity = event.getEntity()
  if (!entity) return
  const name = String(entity.getClass().getSimpleName())
  if (GRIEFING_BOSSES.indexOf(name) >= 0) event.setResult(GRIEFING_RESULT.DENY)
}

ForgeEvents.onEvent('net.minecraftforge.event.entity.EntityMobGriefingEvent', event => {
  try {
    griefingCheck(event)
  } catch (e) {
    if (!griefingErrorLogged) {
      griefingErrorLogged = true
      console.error(`[Expedition Guild] Cataclysm griefing guard failed: ${e}`)
    }
  }
})
