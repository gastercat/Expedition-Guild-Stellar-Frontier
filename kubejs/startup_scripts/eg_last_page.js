// Expedition Guild: the last page of the first expedition's journal (egsf:last_page)
//
// Found where the Harbinger fell, read with a right click, and brought to the reception:
// server_scripts/eg_harbinger_story.js. Picture: scripts/art/build_last_page.py.
//
// Source: as eg_iron_shard.js.

StartupEvents.registry('item', event => {
  event.create('egsf:last_page')
    .unstackable()
    .rarity('rare')
    .tooltip(Text.of({ text: '摺得很小的一張紙。背面寫著「給櫃台」。', color: 'gray', italic: true }))
    .tooltip(Text.of({ text: '按右鍵讀。', color: 'dark_gray' }))
})
