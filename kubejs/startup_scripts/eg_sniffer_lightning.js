// Expedition Guild: no Super Sniffer from lightning
//
// Terramity turns a vanilla sniffer struck by lightning into the Super
// Sniffer boss, and a Super Sniffer in phase two struck again into the Ultra
// Sniffer. Both drop high-tier smithing templates and the Super Sniffer a
// full Evil King armor set. Sniffer eggs come from Overworld chests and a
// crafting recipe, and a thunderstorm or a Channeling trident is all it
// takes, so a Ch0 player could fight them, or a new player could meet one by
// accident. Project Maintainer decided 2026-12-09 to block the transformation
// (/loot-gate audit, kubejs/data/terramity/README.md). A warrant can bring
// them back later.
//
// This cancels EntityStruckByLightningEvent for those two mobs. The sniffer
// takes no lightning damage either, which is harmless.
//
// Why a startup script: the event is a Forge event that KubeJS server scripts
// do not expose, so it needs ForgeEvents.onEvent. Changes need a game restart.
// The handler is wrapped in try/catch because an uncaught error in a Forge
// event handler crashes the server.
//
// Sources:
// - net.minecraftforge.event.entity.EntityStruckByLightningEvent in
//   forge-1.20.1-47.4.10-universal.jar is @Cancelable. LightningBolt only
//   calls Entity#thunderHit when the event is not canceled.
// - terramity-0.9.8: SuperSnifferSpawnProcProcedure subscribes to that event
//   with a plain @SubscribeEvent (NORMAL priority, receiveCanceled false) and
//   spawns terramity:super_sniffer when the entity is a Sniffer.
//   SuperSnifferEntity#thunderHit calls SuperSnifferItIsStruckByLightningProcedure,
//   which spawns terramity:ultra_sniffer.
// Both listeners run at NORMAL priority, so this only works if KubeJS
// registers first. Checked on a local dedicated server 2026-12-09 with a
// temporary server-script probe: ForgeEventFactory.onEntityStruckByLightning
// on a sniffer returned canceled=true and no terramity:super_sniffer
// appeared; as a control, calling SuperSnifferSpawnProcProcedure.execute
// directly on another sniffer did spawn one. (/summon minecraft:lightning_bolt
// over RCON cannot test this: with no player online, entities stop ticking
// after 300 ticks, so the bolt never strikes.)

const SNIFFER_LIGHTNING_BLOCKED = ['minecraft:sniffer', 'terramity:super_sniffer']

ForgeEvents.onEvent('net.minecraftforge.event.entity.EntityStruckByLightningEvent', event => {
  try {
    // getEncodeId() is the registry id ("minecraft:sniffer"), or null for
    // entities that are never saved.
    var target = event.getEntity()
    if (target && SNIFFER_LIGHTNING_BLOCKED.indexOf(String(target.getEncodeId())) >= 0) {
      event.setCanceled(true)
    }
  } catch (e) {
    console.error('Sniffer lightning gate error: ' + e)
  }
})
