// Expedition Guild: Gunner stealth armor
//
// A player wearing a full LesRaisins scout or sniper set is harder for mobs to
// notice: mobs have to come closer before they pick that player as a target.
// Decided 2026-12-04 by the Project Maintainer: scout x0.6, sniper x0.5. Any
// player wearing the set gets it; the sets are Gunner gear, but nothing stops a
// Vanguard from wearing them and pulling less aggro on purpose.
//
// How it works: mob targeting multiplies its search range by the target's
// visibility (LivingEntity#getVisibilityPercent). Sneaking, invisibility and
// wearing a matching mob head use the same multiplier. Forge posts
// LivingVisibilityEvent from ForgeHooks.getEntityVisibilityMultiplier inside
// that method, and modifyVisibility(x) multiplies it.
//
// Limit: this only affects noticing. A mob that is hit switches to its
// attacker through HurtByTargetGoal, which does not check visibility. The
// Vanguard hand-off for that case is kubejs/server_scripts/eg_gunner_threat.js.
//
// Why a startup script: KubeJS has no event for visibility, so it needs
// ForgeEvents.onEvent. Changes need a game restart. The handler is wrapped in
// try/catch because an uncaught error in a Forge event handler crashes the
// server. It runs for every targeting check, so it only reads four items.
//
// Sources:
// - net.minecraftforge.event.entity.living.LivingEvent$LivingVisibilityEvent
//   (forge 1.20.1-47.x, javap): getEntity() is the entity being looked at,
//   getLookingEntity() the mob, modifyVisibility(double).
// - getHeadArmorItem / getChestArmorItem / getLegsArmorItem / getFeetArmorItem
//   and ItemStack getId() are KubeJS methods (core/LivingEntityKJS,
//   core/ItemStackKJS in kubejs-forge-2001.6.5), not vanilla ones, so they
//   work in a startup script (VERIFIED_FORMATS.md: vanilla names may not).
// - Item ids: assets/lrarmor/lang/en_us.json in lrarmor-1.20.1-0.1.4.4.jar.
// Measured 2027-01-02 on a local server with getVisibilityPercent: scout 0.6, sniper 0.5,
// a set that is not whole 1.

const STEALTH_SETS = [
  { prefix: 'lrarmor:scout_', visibility: 0.6 },
  { prefix: 'lrarmor:sniper_', visibility: 0.5 }
]
const STEALTH_SLOTS = ['helmet', 'chestplate', 'leggings', 'boots']
let stealthLogged = false
let stealthErrorLogged = false

function wornArmorIds(player) {
  return [
    player.getHeadArmorItem(),
    player.getChestArmorItem(),
    player.getLegsArmorItem(),
    player.getFeetArmorItem()
  ].map(stack => String(stack.getId()))
}

function stealthVisibility(player) {
  const worn = wornArmorIds(player)
  for (let i = 0; i < STEALTH_SETS.length; i++) {
    let set = STEALTH_SETS[i]                // not const: in a loop that keeps its first value, so only the first set worked until 2027-01-02
    let full = true
    for (let j = 0; j < STEALTH_SLOTS.length; j++) {
      if (worn[j] !== set.prefix + STEALTH_SLOTS[j]) full = false
    }
    if (full) return set.visibility
  }
  return 1
}

function applyStealth(event) {
  const entity = event.getEntity()
  if (!entity || !entity.isPlayer()) return
  const visibility = stealthVisibility(entity)
  if (visibility >= 1) return
  event.modifyVisibility(visibility)
  if (!stealthLogged) {
    stealthLogged = true
    console.info('[eg_gunner_stealth] stealth armor applied, visibility x' + visibility)
  }
}

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingEvent$LivingVisibilityEvent', event => {
  try {
    applyStealth(event)
  } catch (e) {
    // Fires many times per tick: log the first failure only.
    if (!stealthErrorLogged) {
      stealthErrorLogged = true
      console.error('[eg_gunner_stealth] ' + e)
    }
  }
})
