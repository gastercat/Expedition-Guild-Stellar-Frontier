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

const VM_MILLIS = 600
const VM_FRESH_TICKS = 60       // an older switch is history, do not replay it
const VM_HAND_UP = 0.35
const vmStart = {}
let vmErrorLogged = false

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
  const now = Date.now()
  let state = vmStart[key]
  if (!state || state.at !== at) {
    state = { at: at, from: 0 }
    vmStart[key] = state
  }
  if (state.from === 0) {
    if (firstPerson && Math.pow(entity.getAttackStrengthScale(0), 3) < VM_HAND_UP) return 0.07
    state.from = now
  }
  const done = (now - state.from) / VM_MILLIS
  return done >= 1 ? 0 : Math.max(0.07, done)
}

global.EG_FORM_MORPH = (stack, level, entity, seed) => {
  try {
    return vmProgress(stack, entity, seed)
  } catch (e) {
    if (!vmErrorLogged) {
      vmErrorLogged = true
      console.error(`[eg_vanguard_forms_morph] ${e}`)
    }
    return 0
  }
}
