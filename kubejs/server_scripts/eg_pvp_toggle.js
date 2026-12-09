// Expedition Guild: server-wide PvP switch (Ch0「公會切磋規則」)
//
// Project Maintainer, 2026-12-09: a repeatable Ch0 quest lets the guild turn
// player-vs-player damage on or off, the same way 公會死亡保險 toggles
// keepInventory. Default is whatever server.properties says (pvp=true unless
// the host changed it); the quest only overrides it once someone picks.
//
// How: vanilla's own PvP flag, MinecraftServer#setPvpAllowed. ServerPlayer
// #hurt refuses damage whose attacker (DamageSource#getEntity, the shooter or
// caster, not the bullet) is a player when ServerPlayer#canHarmPlayer is
// false, and canHarmPlayer returns false when the server does not allow PvP.
// So melee, arrows, TaCZ bullets and Iron's spells cast by players are all
// covered without a damage event of our own. Mobs still hurt players.
//
// The flag is not written back to server.properties, so it is kept in
// server.persistentData (saved with the world) and applied again on load.
//
// The quest reward runs function egsf:pvp/on|off, which calls
// `kubejs custom_command egsf_pvp_on|off` (KubeJSCommands#customCommand
// posts ServerEvents.CUSTOM_COMMAND with the id as the extra id, javap of
// kubejs-forge-2001.6.5) and then announces the change.
//
// First use of ServerEvents.customCommand and of server.setPvpAllowed /
// isPvpAllowed (mojmap names, remapped by KubeJS): the load line in
// logs/kubejs/server.log shows the state; confirm the switch in game.

const PVP_KEY = 'egsf_pvp_allowed'

function pvpApply(server, allowed) {
  server.setPvpAllowed(allowed)
  server.persistentData.putBoolean(PVP_KEY, allowed)
}

function pvpRestore(server) {
  if (server.persistentData.contains(PVP_KEY)) {
    server.setPvpAllowed(server.persistentData.getBoolean(PVP_KEY))
  }
  console.info(`[Expedition Guild] PvP allowed: ${server.isPvpAllowed()}`)
}

// Rhino pitfall (VERIFIED_FORMATS.md): logic in plain functions, handlers only
// wrap the call.
ServerEvents.loaded(event => {
  try {
    pvpRestore(event.server)
  } catch (e) {
    console.error(`[Expedition Guild] PvP restore error: ${e}`)
  }
})

ServerEvents.customCommand('egsf_pvp_on', event => {
  try {
    pvpApply(event.server, true)
  } catch (e) {
    console.error(`[Expedition Guild] PvP toggle error: ${e}`)
  }
})

ServerEvents.customCommand('egsf_pvp_off', event => {
  try {
    pvpApply(event.server, false)
  } catch (e) {
    console.error(`[Expedition Guild] PvP toggle error: ${e}`)
  }
})
