ServerEvents.customCommand('zzshow', event => zzSend(event.server, true))
ServerEvents.customCommand('zzhide', event => zzSend(event.server, false))
ServerEvents.customCommand('zzlaunch', event => {
  event.server.getLevel('minecraft:overworld').getEntities().forEach(e => { if (String(e.type) === 'ad_astra:tier_1_rocket') { e.launch(); console.info('[zr] launching ' + e.hasLaunched()) } })
})
function zzSend(server, on) { server.getPlayers().forEach(p => p.sendData('zz_rocket', { on: on, x: 30.5, y: -59.875, z: 30.5 })) }
