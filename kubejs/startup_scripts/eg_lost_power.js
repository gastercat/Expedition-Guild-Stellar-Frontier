// Expedition Guild: what does not work out there, and what helps until it does again
//
// docs/design/12_EGSF_Chapter_Content.md §3 "三職業". The rules: server_scripts/eg_lost_power.js.
//
// - No powder burns where it is too cold: GunShootEvent is cancelled on both sides. The client's
//   comes before sound and recoil, but the client does not know how warm it is indoors, so the
//   server tells it (global.EG_COLD_HERE). EG_NO_POWDER are guns that need none.
// - egsf:lunar_bow, a bow like any other here; how hard its arrows hit is the server's.
// - egsf:mana_battery, how much is in it is in its NBT (EgMana).
// - egsf:mana_beacon stands in the hall of the outpost (scripts/build_moon_outpost.py).
//
// Models: scripts/art/build_lost_power.py. The battery's own model shows how full it is (egsf:mana), and
// egsf:star whether it was joined at the altar of the Stellar Rites.
//
// Sources: GunShootEvent (tacz-forge-1.20.1-1.2.0-hotfix, javap; probed 2026-12-30), BowItem
// (Minecraft 1.20.1) through createCustom as in eg_star_printer.js, modelProperties as in
// eg_vanguard_forms_model.js, barWidth and barColor: ItemBuilder (kubejs-forge-2001.6.5, javap).

const LQ_BOW = Java.loadClass('net.minecraft.world.item.BowItem')
const LQ_PROPS = Java.loadClass('net.minecraft.world.item.Item$Properties')
const LQ_STATES = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties')
global.EG_BATTERY = { id: 'egsf:mana_battery', holds: 1000 }
global.EG_LUNAR_BOW = 'egsf:lunar_bow'
global.EG_NO_POWDER = ['egsf:setting_sun', 'egsf:falling_star', 'egsf:hushi']
global.EG_COLD_HERE = false
const LQ_GUN = /GunId:"([^"]+)"/

function lqMana(stack) { return stack.nbt ? Number(stack.nbt.getInt('EgMana')) : 0 }
global.EG_BATTERY_MANA = lqMana

StartupEvents.registry('item', event => {
  event.createCustom(global.EG_LUNAR_BOW, () => new LQ_BOW(new LQ_PROPS().durability(900)))
  event.create(global.EG_BATTERY.id).unstackable()
    .barWidth(stack => Math.round(13 * lqMana(stack) / global.EG_BATTERY.holds))
    .barColor(stack => Color.of(0x5CE1E6))
})

StartupEvents.registry('block', event => {
  const beacon = event.create('egsf:mana_beacon').soundType('metal').unbreakable().noDrops().model('egsf:item/mana_beacon').renderType('solid').box(1.5, 0, 1.5, 14.5, 24, 14.5).notSolid().lightLevel(0.6)
    .property(LQ_STATES.LIT).defaultState(state => state.set(LQ_STATES.LIT, false))
  beacon.blockstateJson = { variants: { 'lit=false': { model: 'egsf:block/mana_beacon_off' }, 'lit=true': { model: 'egsf:block/mana_beacon_on' } } }
})

function lqPull(stack, entity) {
  if (!entity || entity.getUseItem() !== stack) return 0
  return (stack.getUseDuration() - entity.getUseItemRemainingTicks()) / 20
}

ItemEvents.modelProperties(event => {
  event.register(global.EG_LUNAR_BOW, 'minecraft:pull', (stack, level, entity, seed) => lqPull(stack, entity))
  event.register(global.EG_LUNAR_BOW, 'minecraft:pulling', (stack, level, entity, seed) => entity && entity.isUsingItem() && entity.getUseItem() === stack ? 1 : 0)
  ;[global.EG_LUNAR_BOW, global.EG_BATTERY.id].forEach(id => event.register(id, 'egsf:star', (stack, level, entity, seed) => stack.nbt && stack.nbt.getBoolean('EgStar') ? 1 : 0))
  event.register(global.EG_BATTERY.id, 'egsf:mana', (stack, level, entity, seed) => lqMana(stack) / global.EG_BATTERY.holds)
})

let lqLogged = false
function lqShot(event) {
  const client = String(event.getLogicalSide()) === 'CLIENT'
  if (client ? !global.EG_COLD_HERE : !global.EG_COLD_FOR || !global.EG_COLD_FOR(event.getShooter())) return false
  const gun = LQ_GUN.exec(String(event.getGunItemStack().nbt))
  if (gun && global.EG_NO_POWDER.indexOf(gun[1]) >= 0) return false
  if (client && global.EG_COLD_CLICK) global.EG_COLD_CLICK()
  return true
}

function lqMayShoot(event) {
  try {
    return !lqShot(event)
  } catch (e) {
    if (!lqLogged) console.error('[eg_lost_power] ' + e)
    lqLogged = true
    return true
  }
}
ForgeEvents.onEvent('com.tacz.guns.api.event.common.GunShootEvent', event => { if (!lqMayShoot(event)) event.setCanceled(true) })

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_BEACON_DRAW) global.EG_BEACON_DRAW(event) })
}
