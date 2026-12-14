`dead_king.json` 覆寫 Iron's Spells 3.16.4 死者之王的掉落表，只拿掉猩紅神杖（`irons_spellbooks:blood_staff`）。奧術師的法杖改由公會任務一章一根發放（2026-12-08 決定），Ch4 死者之王掉一根法杖會跳過階梯。

原本最後一個 pool 是猩紅神杖和死靈之書二選一，拿掉之後那個 pool 只剩死靈之書，機率和條件不變（玩家擊殺、50%，掠奪每級 +5%）。其他 pool 照原檔。Iron's Spells 升級時，要拿新版的原檔重新比對。

`fire_boss.json`、`fire_boss_per_player.json`、`citadel_keeper.json`（2026-12-14）清空提洛斯和牠召喚的遠古騎士的掉落。提洛斯現在是「失竊軍械」Ch5 的頭目（`04` §13.13），獎勵由門發。原本會掉破敗戰鐮、背叛者徽記、兩份 28–45 個奧術源質和城堡寶庫的鑰匙；騎士每隻掉灰燼源質，另有 25% 掉獄髓碎片，而提洛斯會一直召喚，可以拿來刷。城堡本身不生成（`worldgen/structure/citadel.json`），所以不影響其他地方。
