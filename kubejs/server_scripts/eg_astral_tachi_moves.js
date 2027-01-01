// Expedition Guild: every astral tachi knows more moves than the one before (docs/design/11 §2)
//
// The moves belong to the blade, not to the player (Project Maintainer, 2027-01-02): lent to a friend they go along, and a
// lower blade does not have them. Nightfall keeps its moves in a tree of ComboNodes; every move a lower blade has not learnt
// gets one more condition here, asked on the server. Where it fails Nightfall goes on to the next move that fits, so 望舒
// answers a long press with the plain draw.
//   1 望舒: four cuts, the draw, guard.  2 after the Forerunner: the finishers out of a cut.
//   3 熒惑: charged cuts and the rush.   4 星漢: the counter after a perfect guard (forward + R).
//
// Nightfall gives every move the damage of a plain cut, so the slow ones were worth less than holding the left button.
// AM_WEIGHT is what each counts instead, first rule that fits (proposed 2027-01-02). Measured on the local server: who
// ends the cuts with R does a quarter more than who only cuts, who only draws a little less (docs/design/11 §2). amListen hears which move begins. Some moves also take a share of the target's whole health, 1% a
// hit: 200 a charge from our dragon. So a hit is never more than the blade itself is worth (AM_MOST times its attack,
// room for enchantments), and the flying slashes are a fixed part of it (AM_SLASH).
//
// Sources: PlayerEventListener ANIMATION_BEGIN_EVENT (epic-fight-20.15.5, javap); LivingHurtEvent comes from
// startup_scripts/eg_astral_tachi.js. HfBlade / Murasama and their public ComboNodes (EpicFight Nightfall 3.4.2), ComboNode#addCondition (server side),
// getConditionNodes, getChildren (Invincible 20.14.8.2), CustomCondition(Function) (epic-fight-20.15.5), all by javap.
// Logged move by move on the local server 2027-01-02; the counter reads the real keyboard and was not tried by a script.
const AM_LEARNT = [
  [/_(y_charge|xy_charge|xxy_charge|xxxy_charge|air_y_charge|y_charge_through|dash_x|dash_y|dash_y_sp)$/, 3],
  [/_(xy|xxy|xxxy|air_y|kick_y)$/, 2],
  [/_counter$/, 4]
]
const AM_WEIGHT = [
  [/_counter$/, 3],                                        // not measured, nor the rush
  [/_(xy|xxy|xxxy)_charge$/, 4.5], [/_(y_charge|y_charge_through|air_y_charge)$/, 0.85],       // the second hits four times
  [/_dash_(x|y|y_sp)$/, 2],
  [/_xxxy$/, 1.5], [/_xxy$/, 2.3], [/_(xy|kick_y)$/, 2.3],
  [/_(y|air_y)$/, 1.6]
]
const AM_BEGIN = Java.loadClass('yesman.epicfight.world.entity.eventlistener.PlayerEventListener$EventType').ANIMATION_BEGIN_EVENT
const AM_ID = Java.loadClass('java.util.UUID').fromString('5b0f6c3e-7f0a-4d4e-9a55-0d5f2a7c1e02')
const AM_MOST = 1.3
const AM_SLASH = 0.5
const AM_TREES = [['HfBlade', 'HfBlade_root'], ['Murasama', 'Murasama_root']]
// these start out of another move, not from the tree
const AM_LOOSE = ['XY_CHARGE', 'XXY_CHARGE', 'XXXY_CHARGE', 'Y_CHARGE_AIR', 'Y_CHARGE_SET', 'DodgeCounter', 'Air_Dodge']

global.EG_ASTRAL_MAY = function (patch, tier) {
  const has = global.EG_ASTRAL_TIER(patch.getOriginal().getMainHandItem())
  return has === 0 || has >= tier
}

function amTier(name) {
  const hit = AM_LEARNT.find(rule => rule[0].test(name))
  return hit ? hit[1] : 1
}

function amWeight(name) {
  const hit = AM_WEIGHT.find(rule => rule[0].test(name))
  return hit ? hit[1] : 1
}

// Called with every new listener list of a player (eg_astral_tachi.js); state is kept there.
function amListen(player, list, state) {
  list.removeListener(AM_BEGIN, AM_ID)
  list.addEventListener(AM_BEGIN, AM_ID, begin => { state.move = String(begin.getAnimation().getAccessor().registryName()) })
}

global.EG_ASTRAL_HURT = function (event) {
  const source = event.getSource()
  const player = source.getActual()
  if (!player || !player.isPlayer() || !global.EG_ASTRAL_TIER(player.getMainHandItem())) return
  const blade = player.getAttributeValue('minecraft:generic.attack_damage')
  const own = source.getImmediate() === player
  const plain = Math.min(event.getAmount(), blade * (own ? AM_MOST : AM_SLASH))
  event.setAmount(own ? plain * amWeight(agStateOf(player).move) : plain)
}

function amWalk(node, seen, out) {
  if (!node || seen.indexOf(node) >= 0) return
  seen.push(node)
  const move = node.getAnimationAccessor()
  const name = move ? String(move.registryName()) : ''
  const tier = amTier(name)
  if (tier > 1) {
    node.addCondition(new (Java.loadClass('yesman.epicfight.data.conditions.entity.CustomCondition'))(patch => global.EG_ASTRAL_MAY(patch, tier)))
    out.push(tier)
  }
  node.getConditionNodes().forEach(next => amWalk(next, seen, out))
  node.getChildren().forEach(next => amWalk(next, seen, out))
}

// Once a game: the trees live as long as the game does, over worlds and /reload
function amOnce() {
  if (global.EG_ASTRAL_TREES) return
  global.EG_ASTRAL_TREES = true
  const seen = [], out = []
  AM_TREES.forEach(tree => {
    const moves = Java.loadClass('com.hm.efn.gameasset.combos.' + tree[0])
    amWalk(moves[tree[1]], seen, out)
    AM_LOOSE.forEach(name => amWalk(moves[name], seen, out))
  })
  console.info(`[eg_astral_tachi] ${out.length} of ${seen.length} moves wait for a higher blade`)
}

ServerEvents.loaded(event => { try { amOnce() } catch (e) { console.error('[eg_astral_tachi] moves: ' + e) } })
