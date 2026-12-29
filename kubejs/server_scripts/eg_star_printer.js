// Expedition Guild: what the star printer runs on, and the starlight panel. The blocks: startup_scripts/eg_star_printer.js
//
// Create takes gunpowder only when remainingFuel is down to 0, so it is kept above that and
// every block printed is paid for in FE. Without power the printer is put on hold with a
// word of its own (create.schematicannon.status.egsfNoPower), and goes on when there is some.
// Blocks reach their place in SP_FLIGHT ticks, however far: it is a beam.

const SP_COST = 200                 // FE for a block
const SP_LEAST = 5
const SP_RATE = 3                   // times as fast as the config lets a cannon be: a block a tick
const SP_FLIGHT = 6 * SP_RATE        // its ticks go by as fast
const SP_STATE = Java.loadClass('com.simibubi.create.content.schematics.cannon.SchematicannonBlockEntity$State')
const SP_HOLD = 'egsfNoPower'
const SP_KEEP = 'egsfPower'
let spLogged = false

// The bar of fuel on Create's screen shows remainingFuel out of getShotsPerGunpowder: here,
// how full the battery is. Next to a creative crate Create sets it to 0 and printing is free.
// Never below SP_LEAST, or Create would look for gunpowder.
function spPay(one) {
  const used = (one.shown || 0) - one.entity.remainingFuel
  if (used > 0 && !one.entity.hasCreativeCrate) one.cell.setEnergy(Math.max(0, one.cell.getStoredEnergy() - used * SP_COST))
  const bar = one.entity.config().schematicannonShotsPerGunpowder.get()
  one.shown = Math.max(SP_LEAST, Math.round(bar * one.cell.getStoredEnergy() / one.cell.getMaxCapacity()))
  one.entity.remainingFuel = one.shown
}

function spHold(entity, cell) {
  const enough = entity.hasCreativeCrate || cell.getStoredEnergy() >= SP_COST
  const held = String(entity.statusMsg) === SP_HOLD
  if (!enough && entity.state === SP_STATE.RUNNING) {
    entity.state = SP_STATE.PAUSED
    entity.statusMsg = SP_HOLD
    entity.sendUpdate = true
  } else if (enough && held) {
    entity.state = SP_STATE.RUNNING
    entity.statusMsg = 'ready'
    entity.sendUpdate = true
  }
}

function spFlight(entity) {
  entity.flyingBlocks.forEach(one => {
    if (one.totalTicks === SP_FLIGHT) return
    one.totalTicks = SP_FLIGHT
    one.ticksRemaining = SP_FLIGHT
  })
}

// Create waits schematicannonDelay ticks after every block. That is a cannon's pace, so this
// one is ticked again within the tick, until it has put a block on its way.
function spHurry(one) {
  if (one.entity.state !== SP_STATE.RUNNING) return
  for (let k = 1; k < SP_RATE && one.cell.getStoredEnergy() >= SP_COST * 2; k++) {
    one.entity.tick()
    spPay(one)
    spFlight(one.entity)
  }
}

function spTickOne(one) {
  const data = one.entity.getPersistentData()
  if (!one.ready) one.cell.setEnergy(data.getInt(SP_KEEP))
  if (!one.ready) one.shown = one.entity.remainingFuel
  one.ready = true
  spPay(one)
  spHold(one.entity, one.cell)
  spFlight(one.entity)
  spHurry(one)
  if (data.getInt(SP_KEEP) === Number(one.cell.getStoredEnergy())) return
  data.putInt(SP_KEEP, one.cell.getStoredEnergy())
  one.entity.setChanged()
}

// ---- the starlight panel
// Ad Astra's makes the planet's solar_power by day (the moon 24) and nothing by night. This
// one makes SP_MOON times as much on the moon, and a quarter of its day by starlight.
const SP_MOON = 2
const SP_PLANETS = Java.loadClass('earth.terrarium.adastra.api.planets.PlanetApi').API

function spDayPower(level) {
  return Number(SP_PLANETS.getSolarPower(level)) * (String(level.dimension) === 'ad_astra:moon' ? SP_MOON : 1)
}

function spSky(level, entity) { return level.canSeeSky(entity.getBlockPos().above()) }

function spPanel(one, level) {
  const day = level.getDayTime() % 24000 < 12000
  if (!spSky(level, one.entity)) return
  const more = day ? spDayPower(level) - Number(SP_PLANETS.getSolarPower(level)) : spDayPower(level) / 4
  if (more > 0) one.entity.generateEnergy(more)
}

BlockEvents.rightClicked('egsf:starlight_panel', event => {
  if (event.hand !== 'MAIN_HAND' || event.player.isCrouching()) return
  const entity = event.level.getBlockEntity(event.block.pos)
  const power = spDayPower(event.level)
  const now = !spSky(event.level, entity) ? '上面被擋住了，沒有在發電' : event.level.getDayTime() % 24000 < 12000 ? `日光，每 tick ${power} FE` : `星光，每 tick ${power / 4} FE`
  event.player.setStatusMessage(Text.aqua(`${now}｜存了 ${entity.getEnergyStorage().getStoredEnergy()} FE`))
  event.cancel()
})

// ---- gunpowder on the moon
// It cannot be opened there, so no blueprint gets in; one that a hopper puts in is stopped.
const SP_NO_AIR = 'egsfNoAir'

function spInSpace(level) { return String(level.dimension).indexOf('ad_astra:') === 0 }

function spNoAir(event) {
  if (!spInSpace(event.level) || event.player.isCrouching()) return
  event.player.setStatusMessage(Text.gold('沒有空氣，火藥點不著。工程部的列印套件可以把它改成用電的。'))
  event.cancel()
}

function spCannon(one, level) {
  if (!spInSpace(level) || one.entity.state !== SP_STATE.RUNNING) return
  one.entity.state = SP_STATE.STOPPED
  one.entity.statusMsg = SP_NO_AIR
  one.entity.sendUpdate = true
}

// By way of air: both blocks hold the same kind of block entity, and set in one go the
// clients would keep the old one, barrel and all.
function spRefit(level, pos, yaw) {
  level.getBlock(pos).set('minecraft:air')          // what was in the cannon drops
  level.server.scheduleInTicks(2, () => {
    level.getBlock(pos).set('egsf:star_printer')
    const made = level.getBlockEntity(pos)
    if (made) made.defaultYaw = -Math.round(yaw / 90) * 90      // its screen looks at the player; Create does this only when placed by hand
    if (made) made.sendUpdate = true
    level.runCommandSilent(`playsound minecraft:block.beacon.activate block @a ${pos.getX()} ${pos.getY()} ${pos.getZ()} 0.6 1.4`)
  })
}

BlockEvents.rightClicked('create:schematicannon', event => {
  if (event.hand !== 'MAIN_HAND' || String(event.item.id) !== 'egsf:printer_kit') return spNoAir(event)
  spRefit(event.level, event.block.pos, event.player.getYaw())
  if (!event.player.isCreative()) event.item.count--
  event.player.setStatusMessage(Text.aqua('改裝好了。它不吃火藥，接上電就能用。'))
  event.cancel()
})

// Create's screen under a name of ours.
const SP_HOOKS = Java.loadClass('net.minecraftforge.network.NetworkHooks')
// The one with a Consumer, by its signature: Rhino takes the one with a BlockPos otherwise.
const SP_OPEN = 'openScreen(net.minecraft.server.level.ServerPlayer,net.minecraft.world.MenuProvider,java.util.function.Consumer)'
const SP_MENU = Java.loadClass('net.minecraft.world.SimpleMenuProvider')

BlockEvents.rightClicked('egsf:star_printer', event => {
  if (event.hand !== 'MAIN_HAND' || event.player.isCrouching()) return
  const entity = event.level.getBlockEntity(event.block.pos)
  const menu = new SP_MENU((id, bag, player) => entity.createMenu(id, bag, player), Text.translate('block.egsf.star_printer'))
  SP_HOOKS[SP_OPEN](event.player, menu, buffer => entity.sendToMenu(buffer))
  event.cancel()
})

// ---- every tick
function spEach(list, one, action) {
  const level = one.entity.getLevel()
  if (one.entity.isRemoved() || !level && ++one.idle > 200) return list.remove(one)
  if (level && !level.isClientSide()) action(one, level)
}

ServerEvents.tick(event => {
  try {
    global.EG_PRINTERS.forEach(one => { spEach(global.EG_PRINTERS, one, spTickOne) })
    global.EG_PANELS.forEach(one => { spEach(global.EG_PANELS, one, spPanel) })
    global.EG_CANNONS.forEach(one => { spEach(global.EG_CANNONS, one, spCannon) })
  } catch (e) {
    if (!spLogged) console.error(`[eg_star_printer] ${e}`)
    spLogged = true
  }
})

// ---- having them
ServerEvents.blockLootTables(event => {
  event.addSimpleBlock('egsf:star_printer')
  event.addSimpleBlock('egsf:starlight_panel')
})
ServerEvents.tags('block', event => { event.add('minecraft:mineable/pickaxe', ['egsf:star_printer', 'egsf:starlight_panel']) })
ServerEvents.recipes(event => {
  event.shaped('egsf:starlight_panel', ['GGG', 'SAS', 'SRS'], {
    G: 'minecraft:blue_stained_glass', S: '#ad_astra:steel_plates', A: 'irons_spellbooks:arcane_essence', R: 'minecraft:redstone_block'
  }).id('egsf:starlight_panel')
})
