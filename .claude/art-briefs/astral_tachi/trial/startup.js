// Trial of the tachi 斷潮 on Epic Fight, test instance only (Epic Fight is not in the pack).
global.EG_TACHI_EF = function (stack) { return ['egsf:undertow_1', 'egsf:undertow_2', 'egsf:undertow_3'].indexOf(String(stack.getId())) >= 0 }
StartupEvents.registry('item', event => {
  ['一階・鋼', '二階・半透明', '三階・能量刃'].forEach((name, i) => event.create('egsf:undertow_' + (i + 1), 'sword').displayName('星界太刀 · 斷潮（' + name + '）').tier('netherite').attackDamageBaseline(14).speedBaseline(-2.2))
  event.create('egsf:undertow_case').displayName('斷潮的刀鞘')
})
// Nightfall's guard swallows every blow and costs nothing: the server script judges the swallowed ones again (canceled events too, last of all).
function tuAttack(event) { if (global.EG_TACHI_GUARD) global.EG_TACHI_GUARD(event) }
Java.loadClass('net.minecraftforge.common.MinecraftForge').EVENT_BUS.addListener(Java.loadClass('net.minecraftforge.eventbus.api.EventPriority').LOWEST, true, Java.loadClass('net.minecraftforge.event.entity.living.LivingAttackEvent'), e => { try { tuAttack(e) } catch (x) { console.error('[TACHI] guard ' + x) } })
