// Expedition Guild: class bonuses and mutual exclusion
//
// - Chapter 1 quest rewards grant eg.class.vanguard, eg.class.gunner or
//   eg.class.arcanist.
// - This script keeps a player in at most one class: gaining a class stage
//   removes the other class stage.
// - It applies each class's attribute bonuses and re-applies them on login,
//   respawn and every class change. The modifiers are transient (not saved),
//   so re-applying is what keeps them.
// - The Gunner arrow-damage bonus lives in eg_gunner_arrows.js.
// - It mirrors each class stage to a vanilla entity tag (see mirrorClassTag)
//   so FTB Quests can lock class-only quests with a gamestage task.
//
// Sources for the syntax used here (kubejs-forge-2001.6.5):
// - player.stages delegates to GameStages (integration/forge/gamestages/GameStagesWrapper).
// - GameStageEvents.stageAdded / stageRemoved, PlayerEvents.loggedIn / respawned,
//   server.scheduleInTicks.
// - player.modifyAttribute(attribute, id, amount, operation) and
//   player.removeAttribute(attribute, id) from core/LivingEntityKJS. KubeJS
//   turns the attribute id string into an Attribute (RegistryInfo.ATTRIBUTE is
//   auto-wrapped in ScriptManager) and derives a stable modifier UUID from id.
//
// History: v1 used the vanilla /attribute command through runCommandSilent;
// in game it applied nothing (no modifiers in the player data), so it was
// replaced with modifyAttribute.

const CLASS_STAGES = ['eg.class.vanguard', 'eg.class.gunner', 'eg.class.arcanist']

// Each entry: { attribute: '<attribute id>', amount: <number>, operation: 'addition' | 'multiply_base' | 'multiply_total' }
// 'addition' adds a flat amount (max_health is in half-hearts: 2 = one heart).
// 'multiply_base' adds amount × base value (0.1 = +10%).
const CLASS_BONUSES = {
  // Vanguard holds the front: Naga's charge knocks players back, so knockback
  // resistance matters as much as raw health. No attack bonus; Simply Swords
  // weapons already carry melee damage.
  'eg.class.vanguard': [
    { attribute: 'minecraft:generic.max_health', amount: 6, operation: 'addition' },
    { attribute: 'minecraft:generic.armor', amount: 4, operation: 'addition' },
    { attribute: 'minecraft:generic.knockback_resistance', amount: 0.3, operation: 'addition' }
  ],
  // Gunner keeps distance: a small speed bonus. Damage comes from the arrow
  // multiplier in eg_gunner_arrows.js.
  'eg.class.gunner': [
    { attribute: 'minecraft:generic.movement_speed', amount: 0.08, operation: 'multiply_base' }
  ],
  // Arcanist casts more often, not harder: more mana and faster mana regen, no
  // spell_power, so stronger spells found later do not get multiplied on top.
  // Iron's Spells base values: max_mana 100, mana_regen 1.0. Attribute ids are
  // registered in io/redspace/ironsspellbooks/api/registry/AttributeRegistry
  // (irons_spellbooks-1.20.1-3.16.4).
  'eg.class.arcanist': [
    { attribute: 'irons_spellbooks:max_mana', amount: 100, operation: 'addition' },
    { attribute: 'irons_spellbooks:mana_regen', amount: 0.25, operation: 'multiply_base' }
  ]
}

function modifierId(stage, attribute) {
  return `eg_class_bonus|${stage}|${attribute}`
}

function syncClassBonuses(player) {
  try {
    applyClassBonuses(player)
  } catch (e) {
    console.error(`[Expedition Guild] Failed to sync class bonuses: ${e}`)
  }
}

// FTB Quests' gamestage task does not read GameStages in this pack: without
// FTB XMod Compat, FTB Library's StageHelper falls back to
// EntityTagStageProvider, which checks the player's vanilla entity tags
// (Player#getTags, the /tag command). So each class stage is mirrored to an
// entity tag of the same name, and class-only quests can use a gamestage task.
// Source: dev/ftb/mods/ftblibrary/integration/stages/EntityTagStageProvider in
// ftb-library-forge-2001.2.12.jar (bytecode). getTags / addTag / removeTag are
// Mojang names, fine in server scripts.
function mirrorClassTag(player, stage, active) {
  const has = player.getTags().contains(stage)
  if (active && !has) player.addTag(stage)
  if (!active && has) player.removeTag(stage)
}

function applyClassBonuses(player) {
  const applied = []
  CLASS_STAGES.forEach(stage => {
    const active = player.stages.has(stage)
    mirrorClassTag(player, stage, active)
    const bonuses = CLASS_BONUSES[stage] || []
    bonuses.forEach(bonus => {
      const id = modifierId(stage, bonus.attribute)
      player.removeAttribute(bonus.attribute, id)
      if (active) {
        player.modifyAttribute(bonus.attribute, id, bonus.amount, bonus.operation)
        applied.push(`${bonus.attribute} ${bonus.amount}`)
      }
    })
  })

  // Removing a max_health bonus can leave health above the new maximum.
  // Mojang names work here: KubeJS remaps them in server scripts.
  const maxHealth = player.getMaxHealth()
  if (player.getHealth() > maxHealth) player.setHealth(maxHealth)

  console.info(`[Expedition Guild] Class bonuses synced for ${player.getProfile().getName()}: ${applied.length ? applied.join(', ') : 'none'}`)
}

GameStageEvents.stageAdded(event => {
  const player = event.player
  const added = event.stage
  if (!CLASS_STAGES.includes(added)) return

  CLASS_STAGES.forEach(stage => {
    if (stage !== added && player.stages.has(stage)) player.stages.remove(stage)
  })
  // Run on the next tick so the stage change is fully stored first.
  player.getServer().scheduleInTicks(1, () => syncClassBonuses(player))
})

GameStageEvents.stageRemoved(event => {
  if (!CLASS_STAGES.includes(event.stage)) return
  const player = event.player
  player.getServer().scheduleInTicks(1, () => syncClassBonuses(player))
})

PlayerEvents.loggedIn(event => syncClassBonuses(event.player))
PlayerEvents.respawned(event => syncClassBonuses(event.player))
