// Expedition Guild: Gateways to Eternity, guild warrant gates
//
// 1. Gates are handed out by the guild (Ch4 warrant quests), never crafted.
//    Gateways to Eternity 4.2.6 ships seven example gates with crafting
//    recipes (data/gateways/recipes/**, type gateways:gate_recipe, all under
//    the gateways namespace). Players could craft those to farm loot, so every
//    recipe from the mod is removed. The example gates stay registered; only
//    their recipes go.
//
// 2. Party size (Project Maintainer, 2026-12-08). Each warrant has three
//    gates: <id> for one player, <id>_squad for 2-3 and <id>_full for 4 or
//    more. The quests no longer hand out a pearl themselves: their command
//    reward runs "egsf_warrant <id>", which counts the claimer's FTB team
//    members online right now and gives the matching pearl (gateWarrantSuffix).
//    The bigger gates have more mobs, longer timers and more rewards; they are
//    generated from the solo JSON by scripts/build_gateway_variants.py. Mob
//    health is no longer multiplied by the players nearby (until 2026-12-08 it
//    was x1.4 / x1.7 / x2.0): more mobs gives every class something to do,
//    while tougher mobs only made the same fight longer.
//
//    Bosses that scale themselves still do. Iron's Spells' Dead King counts
//    players within 60 blocks (not spectators or creative) in finalizeSpawn
//    and multiplies its max health by 1 + 0.4n + 0.1n^2, n = players - 1
//    (x1.5 for 2, x2.2 for 3, x3.1 for 4; DeadKingBoss#finalizeSpawn, modifier
//    "player_scale", MULTIPLY_TOTAL). Gateways calls finalizeSpawn after the
//    wave modifiers, so this scales the gate's 3000. Those bosses
//    (GATE_SELF_SCALING) only get GATE_BOSS_MAX_HEALTH as a ceiling. Its two
//    phases split the same pool: the first boss bar is the top half, and at
//    half health it fakes a death and comes back for the second half
//    (DeadKingBoss#tick).
//    Tyros (FireBossEntity#finalizeSpawn, irons_spellbooks 3.16.4) uses the
//    same formula, on top of the gate's 3500.
//    The Prowler (GATE_PARTY_SCALING) neither scales nor caps the damage it
//    takes, so a full party would melt it in seconds: it gets the Dead King's
//    formula here, under the same ceiling. The other Cataclysm bosses have a
//    damage cap instead and stay as they are.
//
// Sources:
// - Wave#spawnWaveEntity writes the gate's UUID under "gateways.owner" in the
//   mob's Forge persistent data before adding it to the world, and fills its
//   health after the wave modifiers (javap of GatewaysToEternity-1.20.1-4.2.6
//   gate/Wave). Read through entity.nbt ForgeData, as eg_difficulty_tiers.js.
// - ServerEvents.recipes and event.remove({ mod }) from kubejs-forge-2001.6.5
//   (RecipesEventJS); event.remove({ id }) is used the same way in
//   eg_armor_gates.js.
// - EntityEvents.spawned, scheduleInTicks, modifyAttribute with
//   'multiply_total' (eg_gunner_weak_point.js), setHealth: as in
//   eg_difficulty_tiers.js and eg_dragon_finale.js. player.give(Item.of(id,
//   nbt)) and player.tell: PlayerKJS / KubeJS Item binding.
// - FTBTeamsAPI.api().getManager().getTeamForPlayer(ServerPlayer) ->
//   Optional<Team>, Team#getOnlineMembers() -> Collection<ServerPlayer>
//   (ftb-teams-forge-2001.3.2, javap). A player outside a party is in their
//   own player team, so a solo player counts 1.
// - ServerEvents.commandRegistry: CommandRegistryEventJS#register, commands
//   (net.minecraft.commands.Commands), arguments (ArgumentTypeWrappers.WORD,
//   create(event) / getResult(ctx, name)) (kubejs-forge-2001.6.5-build.26,
//   javap). First custom command in this repo: confirm in game.

const GATE_OWNER_KEY = 'gateways.owner'
const GATE_SELF_SCALING = ['irons_spellbooks:dead_king', 'irons_spellbooks:fire_boss']
const GATE_PARTY_SCALING = ['cataclysm:the_prowler']
const GATE_PARTY_RANGE = 60
const GATE_PARTY_KEY = 'egsfGateParty'         // persistent data: the factor it spawned with
const GATE_PARTY_MODIFIER_ID = 'egsf.gate_party'
const GATE_BOSS_MAX_HEALTH = 10000   // ceiling for bosses that scale themselves
const GATE_CAP_MODIFIER_ID = 'egsf.gate_boss_cap'
// Warrants the quests hand out; egsf_warrant refuses anything else.
const GATE_WARRANTS = ['ch4_dead_king', 'ch5_scorched_vanguard', 'ch5_fire_dragon', 'ch6_ice_dragon', 'ch6_lightning_dragon', 'ch6_ignis', 'ch6_netherite_monstrosity', 'ch5_affix_bounty', 'ch6_affix_bounty', 'ch5_stolen_arms', 'ch6_stolen_arms']
const GATE_PARTY_NAMES = { '': '單人', '_squad': '小隊', '_full': '滿隊' }
const FTBTeamsAPI = Java.loadClass('dev.ftb.mods.ftbteams.api.FTBTeamsAPI')

ServerEvents.recipes(event => {
  event.remove({ mod: 'gateways' })
})

// Gate suffix for a team with this many members online (always at least 1):
// '' solo, '_squad' for 2-3, '_full' for 4 or more (Project Maintainer,
// 2026-12-08, the same steps as the old health curve).
function gateWarrantSuffix(online) {
  if (online >= 4) return '_full'
  if (online >= 2) return '_squad'
  return ''
}

function gateTeamOnline(player) {
  const team = FTBTeamsAPI.api().getManager().getTeamForPlayer(player)
  if (!team.isPresent()) return 1
  return Math.max(team.get().getOnlineMembers().size(), 1)
}

// egsf_warrant <warrant>: run by the quest's command reward as the claimer.
function gateGiveWarrant(player, warrant) {
  if (GATE_WARRANTS.indexOf(warrant) < 0) {
    player.tell(Text.red(`沒有這張討伐令：${warrant}`))
    return 0
  }
  const online = gateTeamOnline(player)
  const suffix = gateWarrantSuffix(online)
  const gate = `egsf:${warrant}${suffix}`
  player.give(Item.of('gateways:gate_pearl', `{gateway:"${gate}"}`))
  player.tell(Text.gold(`公會照隊伍在線的 ${online} 人，發了一張${GATE_PARTY_NAMES[suffix]}討伐令。人數變了的話，用「重新申請」換一張。`))
  console.info(`[Expedition Guild] Warrant ${gate} for ${player.getProfile().getName()} (${online} online)`)
  return 1
}

ServerEvents.commandRegistry(event => {
  const { commands: Commands, arguments: Arguments } = event
  event.register(Commands.literal('egsf_warrant')
    .requires(source => source.hasPermission(2))
    .then(Commands.argument('warrant', Arguments.WORD.create(event))
      .executes(ctx => {
        try {
          return gateGiveWarrant(ctx.source.getPlayerOrException(), String(Arguments.WORD.getResult(ctx, 'warrant')))
        } catch (e) {
          console.error(`[Expedition Guild] egsf_warrant error: ${e}`)
          return 0
        }
      })))
})

function gateIsWaveMob(entity) {
  const nbt = entity.nbt
  if (!nbt || !nbt.contains('ForgeData')) return false
  return nbt.getCompound('ForgeData').contains(GATE_OWNER_KEY)
}

// A self-scaling boss above the ceiling is pulled back down to it. The
// boss's own modifier is saved with it, so the cap is worked out again from
// the current max health whenever it loads (and stays put once under it).
function gateCapBoss(entity, fresh) {
  entity.removeAttribute('minecraft:generic.max_health', GATE_CAP_MODIFIER_ID)
  const max = entity.getMaxHealth()
  if (max <= GATE_BOSS_MAX_HEALTH) return
  entity.modifyAttribute('minecraft:generic.max_health', GATE_CAP_MODIFIER_ID, GATE_BOSS_MAX_HEALTH / max - 1, 'multiply_total')
  if (fresh) entity.setHealth(entity.getMaxHealth())
  console.info(`[Expedition Guild] Gate boss ${entity.getType()} capped from ${Math.round(max)} to ${GATE_BOSS_MAX_HEALTH} health`)
}

// Players who can fight within GATE_PARTY_RANGE, at least 1.
function gatePlayersNear(entity) {
  let near = 0
  entity.getServer().getPlayers().forEach(p => {
    if (p.level === entity.level && !p.isCreative() && !p.isSpectator() && p.distanceToSqr(entity) <= GATE_PARTY_RANGE * GATE_PARTY_RANGE) near++
  })
  return Math.max(near, 1)
}

// KubeJS adds the modifier as a transient one, so the factor is kept in the
// entity's data and put back whenever it loads.
function gateScaleByParty(entity) {
  const data = entity.getPersistentData()
  const fresh = !data.contains(GATE_PARTY_KEY)
  if (fresh) {
    const extra = gatePlayersNear(entity) - 1
    data.putDouble(GATE_PARTY_KEY, 0.4 * extra + 0.1 * extra * extra)
  }
  entity.modifyAttribute('minecraft:generic.max_health', GATE_PARTY_MODIFIER_ID, data.getDouble(GATE_PARTY_KEY), 'multiply_total')
  gateCapBoss(entity, fresh)
  if (!fresh) return
  entity.setHealth(entity.getMaxHealth())
  console.info(`[Expedition Guild] Gate boss ${entity.getType()} starts with ${Math.round(entity.getMaxHealth())} health`)
}

function gateOnSpawn(entity) {
  if (GATE_PARTY_SCALING.includes(String(entity.getType()))) gateScaleByParty(entity)
  if (GATE_SELF_SCALING.includes(String(entity.getType()))) {
    gateCapBoss(entity, entity.getHealth() >= entity.getMaxHealth())
  }
}

// The filter runs at once (gateways.owner is already in ForgeData); the change
// waits one tick so the entity is in the level before its health is set.
// Kept in functions, not in the event arrow: Rhino reports "redeclaration of
// var" when a const inside a handler is declared again on the next event (see
// eg_dragon_finale.js, commit 6c71093).
function gateOnSpawned(entity) {
  if (!entity.isLiving() || entity.isPlayer() || !gateIsWaveMob(entity)) return
  entity.getServer().scheduleInTicks(1, () => gateOnSpawnSafe(entity))
}

function gateOnSpawnSafe(entity) {
  try {
    if (entity.isAlive()) gateOnSpawn(entity)
  } catch (e) {
    console.error(`[Expedition Guild] Gate boss cap error: ${e}`)
  }
}

EntityEvents.spawned(event => {
  try {
    gateOnSpawned(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Gate boss cap error: ${e}`)
  }
})
