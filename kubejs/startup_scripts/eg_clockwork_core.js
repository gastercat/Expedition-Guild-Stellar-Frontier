// Expedition Guild: the clockwork core, in the three states it has so far
//
// The heart of a broken orrery, found in Ch1, mended a little in Ch3 and Ch5 by
// the head of engineering (server_scripts/eg_clockwork_core.js). It wakes up on
// the way; its first whole sentence belongs to Ch7 (docs/design/13_EGSF_Story.md
// §5, spoilers), so what it says here stays in pieces. Clockwork, not a computer.
//
// Names from kubejs/assets/egsf/lang; textures drawn for these items (32x32).
//
// Source: as eg_iron_shard.js.

StartupEvents.registry('item', event => {
  const core = (id, rarity, says) => event.create(id).unstackable().rarity(rarity)
    .tooltip(Text.of({ text: says, color: 'gray', italic: true }))
  core('egsf:clockwork_core', 'common', '喀……喀……好冷。')
  core('egsf:clockwork_core_ticking', 'uncommon', '喀、喀。暖。……有人？')
  core('egsf:clockwork_core_glowing', 'rare', '喀噠。好高。……好多光。')
})
