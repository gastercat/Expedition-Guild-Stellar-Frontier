// Expedition Guild: refining RP-1, bottling liquid oxygen, and the launch check
//
// docs/design/12_EGSF_Chapter_Content.md §3 "燃料". Diesel or biodiesel goes through a
// distillation tower a second time; oxygen from Ad Astra's Oxygen Loader is chilled
// with packed ice in a basin, in a gas tank that leaves with the rocket.
//
// The launch check: Rocket#initiateLaunchSequence takes the fuel, then counts down 200
// ticks. The pilot's next tick finds the countdown running and takes one canister. With
// none, the countdown stops and the fuel comes back RF_REFUND_TICKS later, not at once:
// while the jump key is held, a rocket with fuel in it starts again on the next tick.
// The same moment asks for the licence. Landing is too late for that: Ad Astra takes the
// rocket away before it teleports, so a player whom eg_dimension_gates.js stops there
// falls from 600 blocks up without a rocket (seen 2026-12-29). A rocket needs the stamps
// of its tier (RF_TIER_STAMPS), even for a nearer place, because the choice comes later.
// Only fuels in RF_NEEDS_LOX ask for it, so a later self-igniting fuel can do without.
//
// Sources (javap):
// - ad_astra-forge-1.20.1-1.15.20.jar, entities/vehicles/Rocket: isLaunching,
//   IS_LAUNCHING, FUEL, FUEL_TYPE, fluidContainer(). Leave LAUNCH_TICKS alone: a script
//   number goes into the synched data as a Double and the client is thrown out with a
//   ClassCastException (2026-12-29). The next countdown sets it to 200 by itself.
// - createdieselgenerators-1.20.1-1.3.12.jar, recipes/distillation/crude_oil.json: the
//   results go into the levels from the bottom up.
// - create:mixing with fluids: recipes/mixing/biodiesel.json in the same jar.
// - PlayerEvents.tick: eg_gear_durability_warning.js.

const RF_FUEL = 'egsf:rp1'
const RF_LOX = 'egsf:lox_canister'
const RF_NEEDS_LOX = [RF_FUEL]
const RF_REFUND_TICKS = 40
// The names in global.EG_ASTRAL_STAMPS (startup_scripts/eg_dimension_gates.js) that each
// tier is the first to reach: tier 3 lists Venus and Mercury together.
const RF_TIER_STAMPS = { 1: ['月球'], 2: ['火星'], 3: ['金星', '水星'], 4: ['霜原星'] }
const RF_ROCKET = Java.loadClass('earth.terrarium.adastra.common.entities.vehicles.Rocket')
const RF_HOLDER = Java.loadClass('earth.terrarium.botarium.common.fluid.base.FluidHolder')
const RF_FLUIDS = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries').FLUID
const RF_ID = Java.loadClass('net.minecraft.resources.ResourceLocation')
const rfTanks = {}      // player id -> what the rocket under them held before the countdown

ServerEvents.recipes(event => {
  ['diesel', 'biodiesel'].forEach(kind => rfRefine(event, kind))
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'ad_astra:gas_tank' }, { item: 'minecraft:packed_ice' }, { item: 'minecraft:packed_ice' },
      { fluid: 'ad_astra:oxygen', amount: 1000 }
    ],
    results: [{ item: RF_LOX }]
  }).id('egsf:rocket_fuel/lox_canister')
})

function rfRefine(event, kind) {
  event.custom({
    type: 'createdieselgenerators:distillation',
    ingredients: [{ fluidTag: 'forge:' + kind, amount: 100 }],
    heatRequirement: 'heated',
    processingTime: 100,
    results: [{ fluid: RF_FUEL, amount: 75 }, { fluid: 'createdieselgenerators:gasoline', amount: 25 }]
  }).id('egsf:rocket_fuel/rp1_from_' + kind)
}

function rfPilot(player) {
  const id = String(player.getStringUuid())
  const rocket = player.getVehicle()
  if (!rocket || !(rocket instanceof RF_ROCKET)) {
    delete rfTanks[id]
    return
  }
  const data = rocket.getEntityData()
  if (!rocket.isLaunching()) {
    rfTanks[id] = { fuel: String(data.get(RF_ROCKET.FUEL_TYPE)), amount: Number(data.get(RF_ROCKET.FUEL)), paid: false }
    return
  }
  const tank = rfTanks[id]
  if (!tank || tank.paid) return
  tank.paid = true
  const missing = rfMissingStamp(player, rocket)
  if (missing) {
    rfAbort(player, rocket, data, tank, '這艘火箭飛得到' + missing + '，你的星界執照還沒蓋' + missing + '的章。')
    return
  }
  if (RF_NEEDS_LOX.indexOf(tank.fuel) < 0 || player.isCreative()) return voLaunch(player)      // eg_guild_radio.js
  if (rfTakeCanister(player)) {
    player.tell('§b[工程部] 液氧接上了。倒數開始，坐好。')
    return voLaunch(player)
  }
  rfAbort(player, rocket, data, tank, '身上沒有液氧瓶，煤油沒有氧氣燒不起來。')
}

function rfMissingStamp(player, rocket) {
  const names = RF_TIER_STAMPS[Number(rocket.tier())] || RF_TIER_STAMPS[4]
  const stamp = global.EG_ASTRAL_STAMPS.filter(one => names.indexOf(one.name) >= 0 && !player.stages.has(one.stage))[0]
  return stamp ? stamp.name : null
}

function rfTakeCanister(player) {
  const bag = player.getInventory()
  for (let slot = 0; slot < bag.getContainerSize(); slot++) {
    if (String(bag.getItem(slot).getId()) !== RF_LOX) continue
    bag.getItem(slot).shrink(1)
    return true
  }
  return false
}

function rfAbort(player, rocket, data, tank, why) {
  const left = tank.amount - Number(rocket.fluid().getFluidAmount())
  data.set(RF_ROCKET.IS_LAUNCHING, false)
  player.getServer().runCommandSilent('stopsound @a ambient ad_astra:rocket_launch')
  player.tell('§e[工程部] 倒數中止：' + why + '燃料先幫你抽回油箱了。')
  player.getServer().scheduleInTicks(RF_REFUND_TICKS, () => rfRefund(rocket, tank.fuel, left))
}

function rfRefund(rocket, fuel, amount) {
  if (rocket.isRemoved() || amount <= 0) return
  rocket.fluidContainer().internalInsert(RF_HOLDER.ofMillibuckets(RF_FLUIDS.get(new RF_ID(fuel)), amount), false)
}

PlayerEvents.tick(event => {
  try {
    rfPilot(event.player)
  } catch (e) {
    console.error('[eg_rocket_fuel] ' + e)
  }
})
