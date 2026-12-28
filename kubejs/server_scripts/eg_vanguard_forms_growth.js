// Expedition Guild: stronger weapons and new forms
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 變形神兵的解鎖與成長.
// The steps are in startup_scripts/eg_vanguard_forms_growth.js.
//
// - What counts is who holds the weapon: the wheel, sneak + F and the bench only
//   offer forms this player has learned. Somebody holding a form they do not
//   know gets the greatsword, the one form everybody can hold. Nobody but a
//   Vanguard can change it at all.
// - vgRaise makes the weapon in the player's hands stronger without replacing
//   it, so enchantments, affixes, gems and durability stay. vgLearn teaches a
//   form. The quests will call the same two.
// - /egsf_vanguard is for testing (operators): step <1-8> puts the player at
//   that point of the story, learn and forget <form> do one form, show tells.
//
// The list of known forms goes to the player's own client for the wheel, when it
// changes and at login.
//
// Sources: player.stages (GameStages, eg_classes.js), commandRegistry and
// Arguments.WORD (eg_gateways.js), sendData as in eg_vanguard_forms_skills.js.

const VG_CLASS = 'eg.class.vanguard'
const VG_PREFIX = 'eg.form.'
const VG_COMMON = 1                // the greatsword, number in EG_FORM_SETS
const VG_EVERY = 10                // ticks between checks
const VG_SIDE_FORMS = { scythe: 7, crossbow: 8 }     // from the stolen arms, not before this step
// GameStages keeps nothing for fake players, so a server probe replaces these.
const vgStages = {
  has: (player, stage) => player.stages.has(stage),
  add: (player, stage) => player.stages.add(stage),
  remove: (player, stage) => player.stages.remove(stage)
}
const vgSent = {}                  // player uuid -> the list the client has

function vgKey(form) {
  return String(form.id).substring('egsf:triform_'.length)
}

function vgFormOf(key) {
  return VF_SETS[0].filter(form => vgKey(form) === key)[0] || null
}

// Numbers of the forms this player can use.
function vgKnown(player) {
  const known = []
  if (!vgStages.has(player, VG_CLASS)) return known
  VF_SETS[0].forEach((form, index) => {
    if (vgStages.has(player, VG_PREFIX + vgKey(form))) known.push(index)
  })
  return known
}

// ---- learning
// Returns false if the player knew it already.
// wait: ticks until it is said, for the show on the upgrade altar.
function vgLearn(player, key, wait) {
  const form = vgFormOf(key)
  if (!form || vgStages.has(player, VG_PREFIX + key)) return false
  vgStages.add(player, VG_PREFIX + key)
  if (wait) bospLater(player, wait, () => vgTell(player, form))      // eg_boss_spells.js
  else vgTell(player, form)
  return true
}

function vgTell(player, form) {
  const who = `execute as ${player.getStringUuid()} at @s run`
  player.getServer().runCommandSilent(`${who} title @s subtitle {"text":"${form.note}","color":"gray"}`)
  player.getServer().runCommandSilent(`${who} title @s title {"text":"學會新型態：${form.name}","color":"gold"}`)
  player.getServer().runCommandSilent(`${who} playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.7 1.2`)
}

function vgForget(player, key) {
  if (vgStages.has(player, VG_PREFIX + key)) vgStages.remove(player, VG_PREFIX + key)
}

// ---- the weapon
function vgStep(stack) {
  return stack.nbt && stack.nbt.contains('EgStage') ? stack.nbt.getInt('EgStage') : 0
}

// The main hand first, then the bag: { stack, slot }, slot -1 is the hand.
function vgWeapon(player) {
  if (vfFind(player.getMainHandItem())) return player.getMainHandItem()
  const inventory = player.getInventory()
  for (let i = 0; i < 36; i++) {
    if (vfFind(inventory.getItem(i))) return inventory.getItem(i)
  }
  return null
}

function vgWrite(stack, step) {
  const found = vfFind(stack)
  const tag = stack.nbt ? stack.nbt.copy() : VF_TAG_PARSER.parseTag('{}')
  tag.put('EgStage', VF_TAG_PARSER.parseTag(`{n:${step}}`).get('n'))
  tag.putString('EgTier', global.EG_FORM_STEPS[step].tier)
  stack.nbt = tag
  // a gun's damage is not on the item: sbHit and sbHurt read the step
  if (String(stack.getId()) !== global.EG_FORM_GUN.holder) stack.nbt = vfTagFor(stack, found.set[found.index], 0, 0)
}

function vgNew(step) {
  const stack = Item.of(VF_SETS[0][0].id)
  vgWrite(stack, step)
  return stack
}

// Never makes a weapon weaker. Returns the weapon, or null if there is none.
function vgRaise(player, step) {
  const stack = vgWeapon(player)
  if (!stack) return null
  if (vgStep(stack) < step) vgWrite(stack, step)
  return stack
}

// ---- who may hold what
function vgSend(player) {
  const key = String(player.getStringUuid())
  const list = vgKnown(player).join(',')
  if (vgSent[key] === list) return
  vgSent[key] = list
  player.sendData('egsf_triform_known', { forms: list })
}

function vgCheck(player) {
  vgSend(player)
  const found = vfFind(player.getMainHandItem())
  if (!found || found.index === VG_COMMON || vgKnown(player).indexOf(found.index) >= 0) return
  const name = found.set[found.index].name
  vfChange(player, VG_COMMON)
  if (vfFind(player.getMainHandItem()).index !== VG_COMMON) return     // in the middle of a skill
  player.setStatusMessage(Text.red(vgStages.has(player, VG_CLASS) ? `[鍛造部] 你還沒學會「${name}」，先變回碎星` : '[鍛造部] 變形神兵只認前鋒，變回碎星了'))
}

// ---- for testing
function vgGoTo(player, step) {
  if (!global.EG_FORM_STEPS[step]) return vgSay(player, `階段是 1 到 ${global.EG_FORM_STEPS.length - 1}`)
  const forms = global.EG_FORM_STEPS[step].forms
  if (!vgStages.has(player, VG_CLASS)) vgStages.add(player, VG_CLASS)
  VF_SETS[0].forEach(form => vgSettle(player, vgKey(form), forms, step))
  const stack = vgWeapon(player)
  if (stack) vgWrite(stack, step)      // also back down, unlike vgRaise
  else player.give(vgNew(step))
  return vgShow(player)
}

function vgSettle(player, key, forms, step) {
  if (forms.indexOf(key) >= 0) {
    if (!vgStages.has(player, VG_PREFIX + key)) vgStages.add(player, VG_PREFIX + key)
  } else if (!VG_SIDE_FORMS[key] || step < VG_SIDE_FORMS[key]) {
    vgForget(player, key)
  }
}

function vgShow(player) {
  const stack = vgWeapon(player)
  const step = stack ? global.EG_FORM_STEPS[vgStep(stack)] : null
  const names = vgKnown(player).map(index => VF_SETS[0][index].name).join('、')
  return vgSay(player, `${stack ? step ? `${vgStep(stack)} ${step.name}，面板 DPS ${step.dps}` : '武器沒有階段' : '身上沒有變形神兵'}；會的型態：${names || '沒有'}`)
}

function vgSay(player, text) {
  player.tell(Text.gold(`[變形神兵] ${text}`))
  return 1
}

function vgCommand(player, what, value) {
  if (what === 'step') return vgGoTo(player, parseInt(value, 10))
  if (!vgFormOf(value)) return vgSay(player, `型態：${VF_SETS[0].map(form => `${vgKey(form)}（${form.name}）`).join('、')}`)
  if (what === 'learn') vgLearn(player, value)
  else vgForget(player, value)
  return vgShow(player)
}

function vgRun(ctx, what, value) {
  try {
    return vgCommand(ctx.source.getPlayerOrException(), what, value)
  } catch (e) {
    console.error(`[eg_vanguard_forms_growth] ${what}: ${e}`)
    return 0
  }
}

ServerEvents.commandRegistry(event => {
  const { commands: Commands, arguments: Arguments } = event
  const root = Commands.literal('egsf_vanguard').requires(source => source.hasPermission(2))
  const value = ctx => String(Arguments.WORD.getResult(ctx, 'value'))
  ;['step', 'learn', 'forget'].forEach(what => {
    root.then(Commands.literal(what).then(Commands.argument('value', Arguments.WORD.create(event)).executes(ctx => vgRun(ctx, what, value(ctx)))))
  })
  root.then(Commands.literal('show').executes(ctx => vgShow(ctx.source.getPlayerOrException())))
  event.register(root)
})

PlayerEvents.tick(event => {
  if (event.player.getServer() && event.player.getServer().getTickCount() % VG_EVERY === 0) skGuard('growth', () => vgCheck(event.player))
})
PlayerEvents.loggedIn(event => { delete vgSent[String(event.player.getStringUuid())] })
