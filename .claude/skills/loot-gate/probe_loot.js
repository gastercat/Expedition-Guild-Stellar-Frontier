// 暫時的探針範本：複製到 kubejs/server_scripts/zz_probe_loot.js，改 STRUCTURES、TABLES、MATCH，
// packwiz refresh 後跑 /kubejs 第 4 步的 smoke test，看 logs/kubejs/server.log 的 [probe] 行。
// 驗完就刪，再 packwiz refresh 一次。
//
// 寫法注意（2026-12-09 踩過）：
// - 一律用 var。ServerEvents.loaded 的 callback 裡用 const 會報 `redeclaration of var`。
// - 不要叫 server、level：KubeJS 已經有同名的全域變數。
// - getRandomItems 會跑 Forge 的 global loot modifier，所以「別的 mod 塞進原版箱子」的東西也算得到。
// - 一定要放一個對照組（一個保證會出目標物品的表），證明探針數得到；全部是 0 不代表擋住了。

var PROBE_STRUCTURES = ['irons_spellbooks:catacombs', 'minecraft:bastion_remnant']
var PROBE_TABLES = ['minecraft:chests/ancient_city', 'minecraft:archaeology/desert_pyramid']
var PROBE_ROLLS = 300
function probeMatch(id) { return id.indexOf('_ink') >= 0 || id == 'irons_spellbooks:scroll' }

ServerEvents.loaded(e => {
  try {
    var pSrv = e.server
    var pLvl = pSrv.overworld()
    var RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
    var Registries = Java.loadClass('net.minecraft.core.registries.Registries')
    var LootParams = Java.loadClass('net.minecraft.world.level.storage.loot.LootParams')
    var P = Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParams')
    var Sets = Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParamSets')
    var Vec3 = Java.loadClass('net.minecraft.world.phys.Vec3')

    // 結構：biomes=0 代表不會生成
    var reg = pSrv.registryAccess().registryOrThrow(Registries.STRUCTURE)
    PROBE_STRUCTURES.forEach(id => {
      var s = reg.get(new RL(id))
      console.info(`[probe] structure ${id} biomes=${s == null ? 'MISSING' : s.biomes().size()}`)
    })

    // 戰利品：每個表抽 PROBE_ROLLS 次，數符合 probeMatch 的物品
    PROBE_TABLES.forEach(id => {
      var table = pSrv.getLootData().getLootTable(new RL(id))
      var set = id.indexOf('archaeology') >= 0 ? Sets.ARCHAEOLOGY : Sets.CHEST
      var counts = {}
      for (var i = 0; i < PROBE_ROLLS; i++) {
        var params = new LootParams.Builder(pLvl).withParameter(P.ORIGIN, new Vec3(0, 64, 0)).create(set)
        table.getRandomItems(params).forEach(st => {
          var k = String(st.getItem().builtInRegistryHolder().key().location())
          if (probeMatch(k)) counts[k] = (counts[k] || 0) + st.getCount()
        })
      }
      console.info(`[probe] loot ${id} x${PROBE_ROLLS} ${JSON.stringify(counts)}`)
    })
  } catch (x) { console.error(`[probe] ${x}`) }
})
