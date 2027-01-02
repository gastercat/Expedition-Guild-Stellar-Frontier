// Expedition Guild: 弧矢 (egsf:hushi), the gun that is a rifle and a marksman's rifle
//
// docs/design/12_EGSF_Chapter_Content.md §3. The fire select key changes the form: auto is the rifle, semi the
// marksman's. Here is what both sides need; the client moves the pieces (client_scripts/eg_hushi.js), the shot itself is
// tacz/egsf_armory/data/egsf/scripts/hushi_logic.lua.
// - No shot while it changes: GunShootEvent is cancelled on both sides, the client's before sound and recoil.
// - The power of its scope goes with the form. TaCZ keeps the step in the scope's own tag (ZoomNumber).
// - TaCZ 1.2.0 draws the gun of other players as one baked mesh, which cannot move. Inside DisplayItemRenderContext it
//   draws the real model, so whoever holds this gun is drawn once more in there. Only them: the rest stays fast.
//
// It needs no powder: EG_NO_POWDER in eg_lost_power.js. Not added from here, as no file may count on another being
// loaded before it: the order is another on Linux than on a Mac.
//
// Sources: GunFireSelectEvent, GunShootEvent, IGun, AttachmentItemDataAccessor, DisplayItemRenderContext,
// ExternalGunItemVboRenderer#tryRender (tacz-forge-1.20.1-1.2.0-hotfix, javap), RenderLivingEvent.Pre (forge
// 1.20.1-47.4.10). Probed on the local server with one player 2027-01-02; two players were not tried.

const HU_ID = 'egsf:hushi'
global.EG_HUSHI = { id: HU_ID, lock: 800, hot: 50, at: {} }       // at: 'CLIENT12' -> when that entity changed the form of its gun
const HU_GUN = Java.loadClass('com.tacz.guns.api.item.IGun')

function huIs(stack) { return !!stack.nbt && String(stack.nbt.getString('GunId')) === HU_ID }

function huSelect(event) {
  const stack = event.getGunItemStack()
  if (!huIs(stack)) return
  const side = String(event.getLogicalSide()), who = event.getShooter()
  global.EG_HUSHI.at[side + who.getId()] = { when: Date.now(), who: who }
  if (side !== 'SERVER' || !stack.nbt.contains('AttachmentSCOPE')) return
  const was = String(HU_GUN.getIGunOrNull(stack).getFireMode(stack))            // the event comes before the change
  stack.nbt.getCompound('AttachmentSCOPE').getCompound('tag').putInt('ZoomNumber', was === 'AUTO' ? 1 : 0)
}

function huChanging(event) {
  if (!huIs(event.getGunItemStack())) return false
  const one = global.EG_HUSHI.at[String(event.getLogicalSide()) + event.getShooter().getId()]
  return !!one && Date.now() - one.when < global.EG_HUSHI.lock
}

let huSaid = 0
function huTry(what, run) {
  try {
    return run()
  } catch (e) {
    if (huSaid++ < 5) console.error(`[eg_hushi] ${what}: ${e}`)
    return false
  }
}
ForgeEvents.onEvent('com.tacz.guns.api.event.common.GunFireSelectEvent', event => { huTry('select', () => huSelect(event)) })
ForgeEvents.onEvent('com.tacz.guns.api.event.common.GunShootEvent', event => { if (huTry('shot', () => huChanging(event))) event.setCanceled(true) })

// The marksman's shot has a voice of its own on top of the rifle's (scripts/art/hushi_sounds.py).
function huFired(event) {
  const stack = event.getGunItemStack()
  if (!huIs(stack) || String(event.getLogicalSide()) !== 'SERVER') return
  if (String(HU_GUN.getIGunOrNull(stack).getFireMode(stack)) !== 'SEMI') return
  const who = event.getShooter()
  who.getServer().runCommandSilent(`execute in ${who.level.dimension} positioned ${who.getX().toFixed(1)} ${who.getEyeY().toFixed(1)} ${who.getZ().toFixed(1)} run playsound egsf:hushi.heavy player @a[distance=..64] ~ ~ ~ 3 1`)
}
ForgeEvents.onEvent('com.tacz.guns.api.event.common.GunFireEvent', event => { huTry('fired', () => huFired(event)) })

// ---- on other players
const HU_CONTEXT = Platform.isClientEnvironment() ? Java.loadClass('com.tacz.guns.client.renderer.item.DisplayItemRenderContext') : null
let huInside = false

function huDraw(event) {
  if (huInside) return false
  const who = event.getEntity()
  if (!huIs(who.getMainHandItem())) return false
  const part = event.getPartialTick()
  huInside = true
  try {
    HU_CONTEXT.render(() => event.getRenderer().render(who, who.getViewYRot(part), part, event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight()))
  } finally {
    huInside = false
  }
  return true
}
if (Platform.isClientEnvironment()) ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLivingEvent$Pre', event => { if (huTry('draw', () => huDraw(event))) event.setCanceled(true) })
