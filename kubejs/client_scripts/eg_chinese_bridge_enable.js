// Expedition Guild: turn on ChineseBridge's generated resource pack
//
// ChineseBridge (tchineseb 260731) writes the zh_tw it converts from the mods'
// zh_cn into resourcepacks/ChineseBridge-1.20.x.zip. On the first launch it
// selects the pack in memory and asks for a reload, but it never saves the
// choice to options.txt, and the reload lands while the game is still loading.
// From the second launch on it sees nothing changed and skips both steps
// ("模組與資源包內容未變，略過翻譯與資源重新載入"), so the pack stays off and
// every mod it converted shows English (Project Maintainer, 2026-12-12: turned
// on by hand in the Resource Packs screen, Apotheosis became Chinese).
//
// So on joining a world, if the pack exists but is not selected, select it and
// let Options#updateResourcePacks save options.txt and reload once. After that
// options.txt keeps it and this does nothing.
//
// Sources:
// - ClientEvents.loggedIn (kubejs-forge-2001.6.5, bindings/event/ClientEvents).
// - Mojang mappings for 1.20.1 (client-1.20.1-20230612.114412-mappings.txt):
//   Minecraft#getInstance, #getResourcePackRepository; PackRepository#reload,
//   #getAvailableIds, #getSelectedIds, #setSelected; Options#updateResourcePacks,
//   which rebuilds options.resourcePacks from the selected packs, saves
//   options.txt and calls Minecraft#reloadResourcePacks when the list changed
//   (javap of the 1.20.1 client jar, class enr method a(aki)).
// - The pack id: ChineseBridge's ForgeEntrypoint#reload filters on
//   "file/ChineseBridge-"; the selected list is lowest priority first.
// First use of PackRepository from KubeJS: confirm in game.

const CB_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const CB_ARRAY_LIST = Java.loadClass('java.util.ArrayList')
const CB_PREFIX = 'file/ChineseBridge-'

// Returns the new selected list (lowest priority first) with packId in it.
// selected: java.util.ArrayList of the ids selected now, e.g.
//   ["vanilla", "tacz_resources", "mod_resources", "Moonlight Mods Dynamic Assets"]
// Last = top, the same place the Project Maintainer put it by hand. It sits
// above mod_resources, so a kubejs/assets lang override for a namespace that
// ChineseBridge converts would lose to it; move it down if that ever matters.
function cbNewSelection(selected, packId) {
  selected.add(packId)
  return selected
}

function cbEnable() {
  const mc = CB_MINECRAFT.getInstance()
  const repo = mc.getResourcePackRepository()
  repo.reload()
  let packId = null
  repo.getAvailableIds().forEach(id => {
    if (String(id).startsWith(CB_PREFIX)) packId = String(id)
  })
  if (packId === null) return
  let already = false
  repo.getSelectedIds().forEach(id => {
    if (String(id) === packId) already = true
  })
  if (already) return
  const next = cbNewSelection(new CB_ARRAY_LIST(repo.getSelectedIds()), packId)
  repo.setSelected(next)
  mc.options.updateResourcePacks(repo)
  console.info(`[EGSF] Turned on ${packId} and reloaded resources`)
}

ClientEvents.loggedIn(event => {
  try {
    cbEnable()
  } catch (e) {
    console.error(`[EGSF] Could not turn on the ChineseBridge pack: ${e}`)
  }
})
