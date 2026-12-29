// Expedition Guild: stage naming skeleton
//
// Purpose:
// - Centralize planned GameStages names for the Expedition Guild campaign.
// - Keep the current script passive and safe.
// - Do not grant, remove, check, or enforce stages in this file yet.
//
// Current status:
// - GameStages command syntax is verified in-game; see docs/collaboration/VERIFIED_FORMATS.md.
// - FTB Quests command rewards in config/ftbquests/quests/chapters/ grant the guild,
//   chapter, class, and gate stages. Quest files write the stage ids as literal
//   strings and do not read EG_STAGES, so renaming a value here changes nothing in game.
// - Class mutual exclusion and class bonuses are enforced by eg_classes.js
//   (Vanguard, Gunner and Arcanist).
// - The hybrid class and system stages below are names only; no quest grants them yet.
// - Stages that are actually checked (2026-12-02):
//   - eg.class.*: class bonuses and the class mirror tags (eg_classes.js), the war
//     cry (eg_vanguard_war_cry.js), the Gunner arrow bonus (eg_gunner_arrows.js),
//     and the gamestage task on class-only quests in Chapters 3-5.
//   - eg.gate.first_hunt_ready, eg.gate.nether_permit,
//     eg.chapter.5.calamity_foreshadowing and eg.gate.astral_license_preapproved:
//     dimension gates in kubejs/startup_scripts/eg_dimension_gates.js.
//   - eg.chapter.1-5 completion stages: difficulty tiers in eg_difficulty_tiers.js.
//   - The other chapter and gate stages are still only granted, not checked.
// - Equipment locks, Boss Gate checks, siege triggers, and damage changes are not implemented here.
//
// Naming rules:
// - Use lowercase.
// - Use dot-separated names.
// - Use the "eg" namespace.
// - Avoid spaces, slashes, and non-ASCII identifiers for stage ids.

const EG_STAGES = Object.freeze({
  guild: {
    joined: 'eg.guild.joined'
  },

  chapter: {
    handbook: 'eg.chapter.0.handbook',
    classTraining: 'eg.chapter.1.class_training',
    bossPrep: 'eg.chapter.2.boss_prep',
    firstHunt: 'eg.chapter.3.first_hunt',
    firstDefense: 'eg.chapter.4.first_defense',
    calamityForeshadowing: 'eg.chapter.5.calamity_foreshadowing',
    midGear: 'eg.chapter.6.mid_gear',
    astralPrep: 'eg.chapter.7.astral_prep',
    outpostRating: 'eg.chapter.8.outpost_rating',
    hybridization: 'eg.chapter.9.hybridization',
    endgameCalamity: 'eg.chapter.10.endgame_calamity',
    postgame: 'eg.chapter.11.postgame'
  },

  class: {
    vanguard: 'eg.class.vanguard',
    gunner: 'eg.class.gunner',
    arcanist: 'eg.class.arcanist',

    // Future hybrid class stages.
    spellblade: 'eg.class.spellblade',
    arcaneBallistics: 'eg.class.arcane_ballistics',
    assaultVanguard: 'eg.class.assault_vanguard'
  },

  gate: {
    firstHuntReady: 'eg.gate.first_hunt_ready',
    netherPermit: 'eg.gate.nether_permit',
    firstDefenseReady: 'eg.gate.first_defense_ready',
    calamityReported: 'eg.gate.calamity_reported',
    midGearCertified: 'eg.gate.mid_gear_certified',
    astralLicensePreapproved: 'eg.gate.astral_license_preapproved', // the moon
    marsLicense: 'eg.gate.mars_license',
    venusLicense: 'eg.gate.venus_license',
    mercuryLicense: 'eg.gate.mercury_license',
    glacioLicense: 'eg.gate.glacio_license',
    fusionCertified: 'eg.gate.fusion_certified',
    endgamePreapproved: 'eg.gate.endgame_preapproved',
    postgameArchived: 'eg.gate.postgame_archived'
  },

  system: {
    guildThreatKnown: 'eg.system.guild_threat_known',
    weaponMemoryKnown: 'eg.system.weapon_memory_known',
    lootIntegrationKnown: 'eg.system.loot_integration_known',
    astralOutpostKnown: 'eg.system.astral_outpost_known',
    astralUnits: 'eg.system.astral_units'
  }
})

// Passive load message only. This confirms the skeleton script loaded without
// changing gameplay or player data.
console.info('[Expedition Guild] Loaded EG_STAGES naming skeleton.')
