// Expedition Guild: PROBE, how far a weapon is into its change of form
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. Returns 0 for the finished form, or 0-1 during the change, for
// the model overrides (startup_scripts/eg_vanguard_forms_model.js).
//
// server_scripts/eg_vanguard_forms.js writes the world time of the switch on
// the weapon (EgMorph). From there this counts real time, so the steps do not
// depend on ticks. In first person the hand first drops and comes back up with
// the attack cooldown (vanilla ItemInHandRenderer#tick: the cube of the attack
// strength), so there the change waits until the hand is in view.
//
// Sources: ItemInHandRenderer#renderItem passes entity id + display context
// ordinal as the seed; ItemDisplayContext FIRST_PERSON_LEFT_HAND is 3 and
// FIRST_PERSON_RIGHT_HAND 4 (vanilla 1.20.1). Mojang names in client scripts:
// eg_chinese_bridge_enable.js.

const VM_MILLIS = 750          // MILLIS in scripts/art/build_triform.py
const VM_FRESH_TICKS = 60       // an older switch is history, do not replay it
const VM_HAND_UP = 0.35
// First person plays only this part of each change. In the rest the shield
// flies past the middle of the screen: it covered up to 47% of it, for about a
// second with the wait for the hand (Project Maintainer, 2026-12-19). With these
// it is 10% at most. [first, last] share of the change, 'from>to' by number in
// EG_FORM_SETS; the rest plays whole. From the models' own view transforms.
const VM_WHOLE = [0.07, 1]
const VM_FIRST = { '0>1': [0.52, 1], '0>2': [0.32, 1], '0>3': [0.26, 1], '0>4': [0.26, 1], '0>5': [0.26, 1], '0>6': [0.26, 1], '1>0': [0.07, 0.5], '2>0': [0.07, 0.7], '3>0': [0.07, 0.7], '4>0': [0.07, 0.7], '5>0': [0.07, 0.7], '6>0': [0.07, 0.7] }
const vmStart = {}
let vmErrorLogged = false

function vmNumber(stack) {
  const id = String(stack.getId())
  let number = 0
  global.EG_FORM_SETS.forEach(set => set.forEach((form, index) => {
    if (form.id === id) number = index
  }))
  return number
}

function vmProgress(stack, entity, seed) {
  const nbt = stack.nbt
  if (!nbt || !entity || !nbt.contains('EgMorph')) return 0
  const at = Number(nbt.getLong('EgMorph'))
  const age = Number(entity.level.getTime()) - at
  if (age > VM_FRESH_TICKS || age < -VM_FRESH_TICKS) return 0
  const id = entity.getId()
  const context = seed - id
  const firstPerson = context === 3 || context === 4
  const key = id + (firstPerson ? ':first' : ':other')
  const part = firstPerson ? VM_FIRST[`${global.EG_FORM_FROM(stack)}>${vmNumber(stack)}`] || VM_WHOLE : VM_WHOLE
  const now = Date.now()
  let state = vmStart[key]
  if (!state || state.at !== at) {
    state = { at: at, from: 0 }
    vmStart[key] = state
  }
  if (state.from === 0) {
    if (firstPerson && Math.pow(entity.getAttackStrengthScale(0), 3) < VM_HAND_UP) return part[0]
    state.from = now
  }
  const done = (firstPerson ? part[0] : 0) + (now - state.from) / VM_MILLIS
  return done >= part[1] ? 0 : Math.max(part[0], done)
}

// The shield is not in the off hand until it has flown back there.
function vmTarget(stack, entity) {
  return entity && String(stack.getId()) === 'egsf:triform_shield' ? entity.getMainHandItem() : stack
}

// EgTier:"E" and so on, on the weapon, not the player's own tier: a weapon that
// was not upgraded keeps its colours. The shield follows the weapon.
const VM_TIERS = { F: 0, E: 0.1, D: 0.2, C: 0.3 }
const VM_TIER = /EgTier:"([FEDC])"/

function vmTier(stack, entity) {
  const weapon = vmTarget(stack, entity)
  const match = weapon.nbt ? VM_TIER.exec(String(weapon.nbt)) : null
  return match ? VM_TIERS[match[1]] : 0
}

global.EG_FORM_TIER = (stack, entity) => {
  try {
    return vmTier(stack, entity)
  } catch (e) {
    return 0
  }
}

global.EG_FORM_MORPH = (stack, level, entity, seed) => {
  try {
    return vmProgress(vmTarget(stack, entity), entity, seed)
  } catch (e) {
    if (!vmErrorLogged) {
      vmErrorLogged = true
      console.error(`[eg_vanguard_forms_morph] ${e}`)
    }
    return 0
  }
}

// The number of the form the weapon came from.
global.EG_FORM_FROM = stack => {
  try {
    return stack.nbt ? stack.nbt.getByte('EgFrom') : 0
  } catch (e) {
    return 0
  }
}

// 1 while the bound shield is up.
global.EG_FORM_BLOCK = entity => {
  try {
    return entity && entity.isUsingItem() && String(entity.getUseItem().getId()) === 'egsf:triform_shield' ? 1 : 0
  } catch (e) {
    return 0
  }
}

// The chain blade's head runs out while it strikes. Set by
// eg_vanguard_forms_pose.js, in real time like the change.
const VM_WHIP_OUT = 110
const VM_WHIP_IN = 170
const vmWhips = {}
global.EG_FORM_WHIP_SET = (id, start, stop) => {
  vmWhips[id] = { start: Date.now() + start, stop: Date.now() + stop }
}
global.EG_FORM_WHIP = entity => {
  const whip = entity ? vmWhips[entity.getId()] : null
  if (!whip) return 0
  const now = Date.now()
  return Math.max(0, Math.min(1, (now - whip.start) / VM_WHIP_OUT, (whip.stop + VM_WHIP_IN - now) / VM_WHIP_IN))
}

// The crossbow shows no bolt after a shot, until a bit before the next one. Set
// by eg_vanguard_forms_pose.js for every player in view. Like the banner's
// cloth it must not hide a change.
const vmShots = {}             // player id -> [from, until]
global.EG_FORM_SHOT_SET = (id, millis) => {
  global.EG_FORM_SHOT_SET_LATER(id, 0, millis)
}
global.EG_FORM_SHOT_SET_LATER = (id, start, stop) => {
  vmShots[id] = [Date.now() + start, Date.now() + stop]
}
global.EG_FORM_EMPTY = (stack, level, entity, seed) => {
  const shot = entity ? vmShots[entity.getId()] : null
  const now = Date.now()
  if (!shot || now < shot[0] || now > shot[1]) return 0
  return global.EG_FORM_MORPH(stack, level, entity, seed) > 0 ? 0 : 1
}

// The banner's cloth: six steps, about a second a wave. Its models come after
// those of a change in the list of overrides and would hide them, so it hangs
// still until the change is over.
const VM_WAVE_MILLIS = 170
global.EG_FORM_WAVE = (stack, level, entity, seed) => global.EG_FORM_MORPH(stack, level, entity, seed) > 0 ? 0 : Math.floor(Date.now() / VM_WAVE_MILLIS) % 6 / 6
