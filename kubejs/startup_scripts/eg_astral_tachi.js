// Expedition Guild: the Vanguard's astral tachi, 望舒 (Ch7), 熒惑 (Ch8) and 星漢 (Ch9)
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 「後期：星界太刀與 Epic Fight」. Epic Fight moves the player, Nightfall brings
// the moves, the models are ours (scripts/art/build_astral_tachi.py). Epic Fight only wakes while one of these is in the
// main hand; everything else keeps Better Combat, TaCZ and Iron's Spells (Project Maintainer, 2027-01-01/02).
// The rest: server_scripts/eg_astral_tachi.js (waking, guard), eg_astral_tachi_moves.js (moves by blade),
// client_scripts/eg_astral_tachi.js (camera, circles).
//
// The damage is a first value, the same for all four (19 a hit with a netherite tier): not balanced yet, and no quest
// hands them out. Commands: egsf:creative/astral_tachi.
//
// Sources: ItemEvents/StartupEvents as in eg_vanguard_forms_model.js; LivingAttackEvent with canceled events through
// IEventBus#addListener(EventPriority, boolean, Class, Consumer) (forge 1.20.1-47.4.10, javap). Seen in game 2027-01-01.

// Which step of the line a stack is; 0: none of them. The blade decides the moves, not the player.
const AT_TIERS = { 'egsf:wangshu': 1, 'egsf:wangshu_forerunner': 2, 'egsf:yinghuo': 3, 'egsf:xinghan': 4 }
global.EG_ASTRAL_TIER = function (stack) { return AT_TIERS[String(stack.getId())] || 0 }

StartupEvents.registry('item', event => {
  Object.keys(AT_TIERS).forEach(id => {
    event.create(id, 'sword').tier('netherite').attackDamageBaseline(14).speedBaseline(-2.2)
    event.create(id + '_sheath').maxStackSize(1)          // only drawn at the hip, nobody holds one
  })
})

// Nightfall's guard swallows every blow and costs nothing. The server script judges the swallowed ones again, last of all.
function atAttack(event) { if (global.EG_ASTRAL_GUARD) global.EG_ASTRAL_GUARD(event) }
Java.loadClass('net.minecraftforge.common.MinecraftForge').EVENT_BUS.addListener(
  Java.loadClass('net.minecraftforge.eventbus.api.EventPriority').LOWEST, true, Java.loadClass('net.minecraftforge.event.entity.living.LivingAttackEvent'),
  event => { try { atAttack(event) } catch (e) { console.error('[eg_astral_tachi] guard: ' + e) } })

// 星漢: three circles light up on the blade while its owner is in the middle of a move. Epic Fight draws a weapon without
// saying whose it is, so the client script notes the stacks. A plain array: Rhino takes map.containsKey for a key of the
// map, and that crashed the game.
global.EG_ASTRAL_LIT = []
if (Platform.isClientEnvironment()) ItemEvents.modelProperties(event => {
  event.register('egsf:xinghan', 'egsf:lit', (stack, level, entity, seed) => { try { return global.EG_ASTRAL_LIT.indexOf(stack) >= 0 ? 1 : 0 } catch (e) { return 0 } })
})
