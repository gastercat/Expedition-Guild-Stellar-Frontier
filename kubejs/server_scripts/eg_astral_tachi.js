// Expedition Guild: the astral tachi on the server (startup_scripts/eg_astral_tachi.js, docs/design/11 §2)
//
// - Epic Fight is asleep for everybody until a tachi is in the main hand, and asleep again when it is put away.
//   Vanilla mobs stay vanilla through data/minecraft/epicfight_mobpatch/*.json ({"disabled": true}).
// - The guard (Project Maintainer, 2027-01-01): a blow within 15 ticks of raising the blade (parry_window in
//   data/efn/skill_parameters/murasama_parry.json, the verdict is Nightfall's) does nothing and gives 1 charge. Later ones
//   let AG_LEAK through and cost stamina; with too little stamina the whole blow lands. Nightfall's own guard is free.
// - The cuts sweep wide, so other players, villagers, maids and owned animals are let off. That holds in a duel too.
// - After a login, a death or a change of world the blade is taken up anew (agRenew). The client has then forgotten both
//   the mode and the moves, while the server's record is unchanged and Epic Fight sees nothing to tell: a tachi carried in
//   the hand from the moon to the Earth cut like a plain sword (found 2027-01-02).
// - Glint & Glamour's shine, laid on once when the blade is first held.
//
// Sources: EpicFightCapabilities#getServerPlayerPatch, ServerPlayerPatch#toEpicFightMode/toVanillaMode, PlayerPatch stamina,
// PlayerEventListener TAKE_DAMAGE_EVENT_ATTACK, Skill#isGuardActive (epic-fight-20.15.5, javap); the glint format is in
// VERIFIED_FORMATS.md. getSkill has overloads, so it is called by its full signature.
// Numbers measured on the local server and in singleplayer 2027-01-02. Not tried: several players, real bosses.
const AG_PATCHES = Java.loadClass('yesman.epicfight.world.capabilities.EpicFightCapabilities')
const AG_SLOTS = Java.loadClass('yesman.epicfight.skill.SkillSlots')
const AG_ATTACKED = Java.loadClass('yesman.epicfight.world.entity.eventlistener.PlayerEventListener$EventType').TAKE_DAMAGE_EVENT_ATTACK
const AG_ID = Java.loadClass('java.util.UUID').fromString('5b0f6c3e-7f0a-4d4e-9a55-0d5f2a7c1e01')
const AG_SOURCE = Java.loadClass('net.minecraft.world.damagesource.DamageSource')
const AG_TAGS = Java.loadClass('net.minecraft.nbt.TagParser')

// Defaults of Epic Fight that do not suit a pack where it sleeps most of the time. Set at every start, so old worlds get
// them as well.
const AG_RULES = ['disableEntityUI true', 'canSwitchPlayerMode false', 'initialMode 0', 'hasFallAnimation false', 'noMobsInBossfight false']

const AG_LEAK = 0.4           // what a late guard lets through
const AG_COST = 0.25          // stamina for each point of damage; a full bar is 15
const AG_LEAST = 1.5
const AG_MOST = 6
const AG_RENEW = 10           // ticks after it: the client has to be there first
const AG_TIRED = 30           // ticks before stamina comes back after a guard
// Raised again within this many ticks of a guard that met nothing: no perfect one, or tapping the button would always be one
const AG_AGAIN = 20

// the tide for 望舒, the channels of Mars for 熒惑, stars and a far glow for 星漢
const AG_TIDE = '{glowing:1b,layers:[{design:"customglint:textures/glint/tide.png",colors:[I;-10690074,-2099457],speed:0.3f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"customglint:textures/glint/sheen.png",colors:[I;-6309688],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}'
const AG_GLINT = {
  1: AG_TIDE,
  2: AG_TIDE,
  3: '{glowing:1b,layers:[{design:"customglint:textures/glint/vein.png",colors:[I;-50373,-30116],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}',
  4: '{glowing:1b,layers:[{design:"customglint:textures/glint/sparkle.png",colors:[I;-2300161,-7362305],speed:0.3f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"customglint:textures/glint/aurora.png",colors:[I;-12959792,-8768040],speed:0.3f,interpolate:1b,scale:1.0f,simultaneous:0b}]}'
}

const agStates = {}
let agRuled = false

function agStateOf(player) {
  const id = player.getStringUuid()
  if (!agStates[id]) agStates[id] = { parried: -1, listens: null, up: false, down: -1000, met: false, sharp: true, leaking: false, move: '', body: null, world: '', renewAt: 0 }
  return agStates[id]
}

function agShine(stack) {
  const nbt = stack.getNbt()
  if (nbt && nbt.contains('customglint')) return
  stack.getOrCreateTag().merge(AG_TAGS.parseTag('{customglint:' + AG_GLINT[global.EG_ASTRAL_TIER(stack)] + '}'))
}

function agGuards(patch) {
  const innate = patch['getSkill(yesman.epicfight.skill.SkillSlot)'](AG_SLOTS.WEAPON_INNATE)
  return !!innate && !!innate.getSkill() && innate.getSkill().isGuardActive(innate)
}

// The guard needs Epic Fight's parrying skill in the guard slot. Given with the first blade held, so a lent one works too.
function agLearn(player, patch) {
  const guard = patch['getSkill(yesman.epicfight.skill.SkillSlot)'](AG_SLOTS.GUARD)
  if (!guard || guard.getSkill()) return
  player.getServer().runCommandSilent(`epicfight skill add ${player.getUsername()} guard epicfight:parrying`)
}

function agRenew(player, patch, state) {
  const now = player.getServer().getTickCount()
  const world = String(player.level.dimension)
  if (state.body !== patch || state.world !== world) { state.body = patch; state.world = world; state.renewAt = now + AG_RENEW }
  if (state.renewAt === 0 || now < state.renewAt) return
  state.renewAt = 0
  patch.toVanillaMode(true)
  ;[AG_SLOTS.WEAPON_INNATE, AG_SLOTS.WEAPON_PASSIVE].forEach(slot => { patch['getSkill(yesman.epicfight.skill.SkillSlot)'](slot).setSkill(null) })
  patch.getHoldingItemCapability('MAIN_HAND').changeWeaponInnateSkill(patch, player.getMainHandItem())
}

// Hear Nightfall's verdict on a blow. The listener list is new after a death or a change of world.
function agListen(player, patch, state) {
  const list = patch.getEventListener()
  if (state.listens === list) return
  state.listens = list
  amListen(player, list, state)               // eg_astral_tachi_moves.js
  list.removeListener(AG_ATTACKED, AG_ID)
  list.addEventListener(AG_ATTACKED, AG_ID, hit => { if (hit.isParried()) state.parried = player.getServer().getTickCount() }, -1000)
}

function agWatch(player, patch, state) {
  const now = player.getServer().getTickCount()
  const up = agGuards(patch)
  if (up === state.up) return
  state.up = up
  if (up) { state.sharp = now - state.down >= AG_AGAIN; state.met = false }
  else if (!state.met) state.down = now
}

function agPlayer(player) {
  const patch = AG_PATCHES.getServerPlayerPatch(player)
  if (!patch) return
  const held = player.getMainHandItem()
  const awake = global.EG_ASTRAL_TIER(held) > 0
  if (awake) {
    const state = agStateOf(player)
    agShine(held)
    agRenew(player, patch, state)               // leaves it asleep, and it wakes below
    agListen(player, patch, state)
    agWatch(player, patch, state)
  }
  if (awake === patch.isEpicFightMode()) return
  if (awake) { agLearn(player, patch); patch.toEpicFightMode(true) }
  else patch.toVanillaMode(true)
}

function agTick(server) {
  if (!agRuled) {
    agRuled = true
    AG_RULES.forEach(rule => server.runCommandSilent('gamerule ' + rule))
  }
  server.getPlayerList().getPlayers().forEach(player => agPlayer(player))
}

// The swallowed blow stays swallowed (Epic Fight never lets go of it): its part comes a tick later as one of the same kind
// without an attacker, which no guard stops. state.leaking keeps that one from being judged again.
function agHurt(player, state, source, amount) {
  player.getServer().scheduleInTicks(1, () => {
    player.invulnerableTime = 0
    state.leaking = true
    try { player.attack(source, amount) } finally { state.leaking = false }
  })
}

global.EG_ASTRAL_GUARD = function (event) {
  const player = event.getEntity()
  if (!event.isCanceled() || !player.isPlayer() || !player.getServer() || player.isCreative()) return
  if (!global.EG_ASTRAL_TIER(player.getMainHandItem())) return
  const patch = AG_PATCHES.getServerPlayerPatch(player)
  const state = agStateOf(player)
  if (!patch || state.leaking || !agGuards(patch)) return
  state.met = true
  hgGuard('met', () => hgMet(player, event.getSource()))      // eg_harbinger.js
  const hard = event.getAmount()
  if (state.parried === player.getServer().getTickCount() && state.sharp) {
    skSetCharge(player, skCharge(player) + 1)         // eg_vanguard_forms_skills.js: the charge every Vanguard weapon shares
    player.setStatusMessage('§b完美格擋')
    return
  }
  const cost = Math.max(AG_LEAST, Math.min(AG_MOST, hard * AG_COST))
  const broken = patch.getStamina() < cost
  patch.setStamina(Math.max(0, patch.getStamina() - cost))
  patch.setStaminaRegenAwaitTicks(AG_TIRED)
  agHurt(player, state, new AG_SOURCE(event.getSource().typeHolder()), hard * (broken ? 1 : AG_LEAK))
  player.setStatusMessage(broken ? '§c架勢被打破' : '§7格擋')
}

const AG_SPARED = ['minecraft:villager', 'minecraft:wandering_trader', 'touhou_little_maid:maid', 'minecraft:armor_stand']
function agSpares(event) {
  const by = event.getSource().getActual()
  if (!by || !by.isPlayer() || !global.EG_ASTRAL_TIER(by.getMainHandItem())) return false
  const hit = event.getEntity()
  return hit.isPlayer() || AG_SPARED.indexOf(String(hit.getType())) >= 0 || /Tame:1b|Owner:\[I;/.test(String(hit.getNbt()))
}

ServerEvents.tick(event => { try { agTick(event.server) } catch (e) { console.error('[eg_astral_tachi] ' + e) } })
// cancel() ends the handler by throwing, so it stays outside any try
EntityEvents.hurt(event => { if (agSpares(event)) event.cancel() })
