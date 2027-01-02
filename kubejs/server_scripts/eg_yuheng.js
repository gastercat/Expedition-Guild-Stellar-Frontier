// Expedition Guild: 玉衡, the three staffs of Ch6 in one
//
// docs/design/12 §3. A spell of a school that one of the three stands for puts that light into the ring, and with it its
// skill: fire 星墜, ice the frostwave, lightning and holy 接力星 (eg_ch6_staff_skills.js, eg_frost_staff.js; they share
// one cooldown, so three skills are not three times as much). Spells of other schools leave the light as it is. One at a
// time; all three together are kept for Ch10 (Project Maintainer, 2027-01-02).
//
// The light is in the staff (EgLight), so others see it too. Called from frostOnCast, which then asks for it.
// Sources: SpellOnCastEventJS#getSchoolType (irons_spells_js 1.20.1-6.5-3.16-r3, javap), SchoolType#getId (Iron's 3.16.4).

const YH_SCHOOLS = { 'irons_spellbooks:fire': 'starfall', 'irons_spellbooks:ice': 'winter', 'irons_spellbooks:lightning': 'moonprayer', 'irons_spellbooks:holy': 'moonprayer' }
const YH_TONE = { starfall: 1.1, winter: 1.5, moonprayer: 1.9 }

function yhTurn(player, event) {
  const staff = player.getMainHandItem()
  if (String(staff.id) !== global.EG_YUHENG || String(event.getCastSource()) !== 'SPELLBOOK') return
  const light = YH_SCHOOLS[String(event.getSchoolType().getId())]
  if (!light || light === global.EG_STAFF_LIGHT(staff)) return
  const tag = staff.getOrCreateTag()
  tag.putString('EgLight', light)
  tag.putInt('CustomModelData', Object.keys(YH_TONE).indexOf(light) + 1)               // its icon: EG_YUHENG_TAG
  stSound(player, 'minecraft:block.amethyst_block.chime', 1, YH_TONE[light])           // eg_star_mark.js
}
