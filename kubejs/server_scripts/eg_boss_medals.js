// Expedition Guild: Boss 討伐獎章, handed out when a boss dies
//
// Every player within MEDAL_RADIUS blocks of the boss, in the same dimension,
// gets one medal of the boss's tier. The relic appraisal desk takes the
// medals (config/ftbquests/quests/chapters/relic_appraisal.snbt). Items are
// registered in startup_scripts/eg_boss_medals.js, which explains why.
//
// Bosses (Project Maintainer, 2026-12-12): the eight Twilight Forest bosses
// by their old trophy pools, plus the Warden and the Terramity bosses.
// Terramity tiers follow its guidebook's progression: Gob (first boss,
// diamond/netherite gear) and Super Sniffer (second) silver; Shadow Wizards
// (last boss) and Ultra Sniffer (hardest) gold. Trial Guardian is silver too,
// but its Trial Spire does not generate in this pack, so it only matters if
// the spire comes back. The Warden is gold: the old Warden Soul trade also
// paid one hidden-pool draw per Warden.
//
// Some fights have more than one boss entity. A medal is only given when the
// last one of its group dies:
//  - Knight Phantom is six knights. Twilight Forest drops the loot when no
//    other knight is within 64 blocks (KnightPhantom#die).
//  - Shadow Wizards: the Chthonic Cathedral pedestal summons Enchanter Merlin
//    and Sorceress Circe (OfferingPedestalOnBlockRightClickedProcedure), and
//    Circe brings in Gundalf (SorceressCirceOnEntityTickUpdateProcedure).
//    Virtue is a player's summon (UnholyLanceProcProcedure), not a boss.
// The Lich splits off shadow clones, which are also twilightforest:lich;
// Lich#isShadowClone() tells them apart (checked on a local server
// 2026-12-12: the death event fires for Naga, Lich and Knight Phantom).
// Hydra heads, Naga segments, Ur-Ghast's ghastguards and Snow Queen's ice
// crystals are other entity types, so they never match.
//
// Sources (kubejs-forge-2001.6.5): EntityEvents.death (bindings/event/
// EntityEvents, event name "death", LivingEntityDeathEventJS#getEntity),
// level.getEntitiesWithin(AABB) and AABB#inflate as in eg_frost_staff.js,
// server.getPlayers() as in eg_dragon_finale.js, player.give as in
// eg_gateways.js. Boss classes from the-twilight-forest and
// terramity-0.9.8 jars.

const BOSS_MEDALS = {
  'twilightforest:naga': 'egsf:boss_medal_bronze',
  'twilightforest:lich': 'egsf:boss_medal_bronze',
  'twilightforest:minoshroom': 'egsf:boss_medal_silver',
  'twilightforest:knight_phantom': 'egsf:boss_medal_silver',
  'twilightforest:hydra': 'egsf:boss_medal_silver',
  'twilightforest:ur_ghast': 'egsf:boss_medal_silver',
  'twilightforest:alpha_yeti': 'egsf:boss_medal_gold',
  'twilightforest:snow_queen': 'egsf:boss_medal_gold',
  'terramity:gob': 'egsf:boss_medal_silver',
  'terramity:super_sniffer': 'egsf:boss_medal_silver',
  'terramity:trial_guardian': 'egsf:boss_medal_silver',
  'terramity:enchanter_merlin': 'egsf:boss_medal_gold',
  'terramity:sorceress_circe': 'egsf:boss_medal_gold',
  'terramity:gundalf': 'egsf:boss_medal_gold',
  'terramity:ultra_sniffer': 'egsf:boss_medal_gold',
  'minecraft:warden': 'egsf:boss_medal_gold'
}
// Entities that are one fight: the medal waits for the last of them.
const BOSS_GROUPS = [
  ['twilightforest:knight_phantom'],
  ['terramity:enchanter_merlin', 'terramity:sorceress_circe', 'terramity:gundalf']
]
const MEDAL_NAMES = {
  'egsf:boss_medal_bronze': '銅討伐獎章',
  'egsf:boss_medal_silver': '銀討伐獎章',
  'egsf:boss_medal_gold': '金討伐獎章'
}
// Ur-Ghast's tower room and the Hydra lair are large; 48 covers a party
// spread around either arena.
const MEDAL_RADIUS = 48
const GROUP_RANGE = 64

function groupStillFighting(boss, type) {
  const group = BOSS_GROUPS.find(g => g.includes(type))
  if (!group) return false
  let alive = false
  boss.level.getEntitiesWithin(boss.getBoundingBox().inflate(GROUP_RANGE)).forEach(e => {
    if (e !== boss && e.isAlive() && group.includes(String(e.getType()))) alive = true
  })
  return alive
}

EntityEvents.death(event => {
  const boss = event.entity
  const type = String(boss.getType())
  const medal = BOSS_MEDALS[type]
  if (!medal) return
  if (type === 'twilightforest:lich' && boss.isShadowClone()) return
  if (groupStillFighting(boss, type)) return

  const r2 = MEDAL_RADIUS * MEDAL_RADIUS
  boss.getServer().getPlayers().forEach(player => {
    if (player.level !== boss.level || player.isSpectator()) return
    if (player.distanceToSqr(boss) > r2) return
    player.give(Item.of(medal))
    player.tell(Text.gold(`[公會] 討伐成功！在場的隊員都領到一枚${MEDAL_NAMES[medal]}，可以拿去找遺物鑑定師。`))
  })
})
