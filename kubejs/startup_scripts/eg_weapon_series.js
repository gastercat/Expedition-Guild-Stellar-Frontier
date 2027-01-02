// Expedition Guild: what the guild's weapons are called
//
// One name for a whole series, and the guild tier says how far it has come (Project Maintainer, 2027-01-03): 星律 · 炎 C★.
// The name a weapon of its own used to have is the title of that step, a line below: 「星殞」. The rules are in
// docs/design/ART_STYLE.md §4. Drawn by client_scripts/eg_weapon_names.js; the tier comes from the chapter in
// eg_weapon_penalty.js (global.EG_GEAR), never from here.
//
// key: an item, gun:<GunId>, or gear:<EgGear>. name; title (or null); colours from one end of the name to the other.
// The same names are in kubejs/assets/egsf/lang, kubejs/assets/celestisynth/lang and tacz/egsf_armory/.../lang, with
// the tier, for everything that is not a tooltip. Weapons of rank S keep their long names and are not here.

const SE_CORONA = [[255, 213, 74], [232, 58, 30]]
const SE_THUNDER = [[140, 84, 250], [250, 240, 255]]
const SE_ISSUE = [[255, 214, 130], [236, 240, 248]]
const SE_LAW = [[255, 255, 255], [150, 170, 255]]
const SE_FIRE = [[255, 226, 160], [255, 120, 50]]
const SE_ICE = [[214, 246, 255], [84, 170, 250]]
const SE_BOLT = [[222, 214, 255], [158, 110, 255]]
const SE_STAR = [[255, 255, 255], [92, 225, 230]]

function seOne(name, title, tint) { return { name: name, title: title, from: tint[0], to: tint[1] } }

global.EG_SERIES = {
  'egsf:first_light_staff': seOne('星律', '初光', SE_LAW),
  'egsf:daystar_staff': seOne('星律', '啟明', SE_LAW),
  'egsf:star_law_staff': seOne('星律', null, SE_LAW),
  'egsf:fire_law_staff': seOne('星律 · 炎', '炎律', SE_FIRE),
  'egsf:ice_law_staff': seOne('星律 · 霜', '霜律', SE_ICE),
  'egsf:thunder_law_staff': seOne('星律 · 雷', '雷律', SE_BOLT),
  'egsf:corona_judgment': seOne('星律 · 炎', '焚天', [[255, 213, 74], [232, 58, 30]]),
  'egsf:corona_ice_staff': seOne('星律 · 霜', '凝天', [[170, 240, 255], [64, 160, 240]]),
  'egsf:corona_thunder_staff': seOne('星律 · 雷', '裂天', [[150, 214, 255], [156, 84, 255]]),
  'egsf:starfall_staff': seOne('星律 · 炎', '星殞', [[226, 190, 255], [150, 60, 240]]),
  'egsf:ice_dragonsteel_staff': seOne('星律 · 霜', '凜冬', [[95, 211, 255], [242, 251, 255]]),
  'egsf:moonprayer_staff': seOne('星律 · 雷', '月祈', [[255, 255, 255], [156, 186, 232]]),
  'egsf:yuheng_staff': seOne('玉衡', null, SE_STAR),
  'egsf:soul_lantern': seOne('長夜守燈', '歸魂', [[63, 120, 201], [242, 251, 255]]),
  'egsf:prowler_turret': seOne('獸鳴哨衛', '齊鳴', [[217, 162, 74], [166, 107, 255]]),

  'egsf:wangshu': seOne('星界太刀', '望舒', SE_STAR),
  'egsf:wangshu_forerunner': seOne('星界太刀 · 先驅', '望舒', SE_STAR),
  'egsf:yinghuo': seOne('星界太刀', '熒惑', [[255, 226, 216], [255, 84, 70]]),
  'egsf:xinghan': seOne('星界太刀', '星漢', [[236, 240, 255], [110, 130, 255]]),

  'gun:egsf:setting_out': seOne('公會制式 · 手槍', '啟程', SE_ISSUE),
  'gun:egsf:gale': seOne('公會制式 · 衝鋒槍', '疾風', SE_ISSUE),
  'gun:egsf:resound': seOne('公會制式 · 霰彈槍', '震鳴', SE_ISSUE),
  'gun:egsf:vigil': seOne('公會制式 · 步槍', '守望', SE_ISSUE),
  'gun:egsf:equipoise': seOne('公會制式 · 狙擊槍', '天衡', SE_ISSUE),
  'gun:egsf:corona_decree': seOne('貫日', '日冕軍令', SE_CORONA),
  'gun:egsf:corona_decree_tempered': seOne('貫日 · 淬火', '日冕軍令', [[226, 203, 132], [110, 150, 235]]),
  'gun:egsf:thunder_assault': seOne('紫電 · 步槍', '霆鳴', SE_THUNDER),
  'gun:egsf:thunder_marksman': seOne('紫電 · 狙擊槍', '天罰', SE_THUNDER),
  'gear:thunder_bow': seOne('紫電 · 弓', '雷弦', SE_THUNDER),
  'gun:egsf:dual_mac10': seOne('叛焰', '燼魂雙誓', [[139, 138, 150], [150, 245, 255]]),
  'gun:egsf:mg3': seOne('熔獄', '轟鳴', [[255, 190, 90], [255, 84, 40]]),
  'gun:egsf:hushi': seOne('弧矢 · 雷射槍', null, SE_STAR),
  'celestisynth:rainfall_serenity': seOne('弧矢 · 弓', '謐靜星落', [[236, 240, 255], [140, 150, 255]])
}

// The entry of a stack, or undefined.
const SE_GUN = /GunId:"([^"]+)"/
const SE_GEAR = /EgGear:"([^"]+)"/
global.EG_SERIES_OF = stack => {
  const id = String(stack.getId())
  const nbt = stack.nbt ? String(stack.nbt) : ''
  const gun = id === 'tacz:modern_kinetic_gun' ? SE_GUN.exec(nbt) : null
  const gear = gun ? null : SE_GEAR.exec(nbt)
  return global.EG_SERIES[gun ? 'gun:' + gun[1] : gear && global.EG_SERIES['gear:' + gear[1]] ? 'gear:' + gear[1] : id]
}
