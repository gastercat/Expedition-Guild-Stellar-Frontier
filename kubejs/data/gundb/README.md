# TACZ: Durability 的覆寫

2026-12-18 Project Maintainer 決定（`docs/design/11_EGSF_Guild_Arsenal.md` §10）。原檔在 `gundb-2.2.2-1.20.1.jar` 的 `data/gundb/gundb/`，這裡同路徑的檔案整份取代它。

| 檔案 | 改了什麼 | 為什麼 |
| --- | --- | --- |
| `extended_mag`、`grip`、`laser`、`muzzle`、`scope`、`stock` | 只寫 `"enabled": false` | 配件一次買斷、可以轉手，不磨損 |
| `pistol`、`smg`、`rifle`、`shotgun`、`sniper`、`mg`、`rpg` | `RepairItem` 改成 `minecraft:barrier` | 關掉它自帶的鐵砧修理，槍只送公會維修台（`kubejs/server_scripts/eg_guild_repair.js`）。`RepairItem` 是必填，不能拿掉 |
| 同上，有卡彈的槍 | `JamThreshold` 0.3（原本 0.85）、`JamChance` 減半 | 卡彈只當「該修了」的提示。機率是 `JamChance ×((門檻 − 耐久比例)／門檻)²`，耐久比例在門檻以上不會卡 |
| 同上，全部 `Stats` | `ReductionThreshold` 降到 0.3、`MaxReduction` 減半 | 耐久 30% 以上數值完全不變，跟卡彈同一個門檻 |
| `mg` | `MaxDurability` 2000（原本 1000） | 轟鳴一條彈鏈 200 發 |

其他欄位照原檔。mod 升級時，要拿新版的原檔重做一次。`data/gundb/gundb/tacz/` 底下 7 把單槍的設定沒有覆寫，那些槍任務不發。

## 單槍設定與槍種

- `gundb/<namespace>/<槍>.json` 是單槍設定，蓋過槍種設定。jar 只替 TaCZ 預設槍包的部分槍做了排除卡彈的動畫（`animations/`），任務或戰備箱會發、但沒有這個動畫的 13 把槍（SVD、SCAR Mk 20、AK-12、HCAR、PKM、公會槍、Daffa's 的兩把）都寫了單槍設定，`Jam` 設成 `false`，只磨損不卡彈。新增會發的槍時，先查它在不在 `animations/` 裡。
- `dmr.json` 是我們加的（jar 沒有），照 `rifle.json`。沒有槍種設定的槍不會磨損。
- 槍的 `type` 一定要是 TaCZ `GunTabType` 有的值（`pistol`、`sniper`、`rifle`、`shotgun`、`smg`、`rpg`、`mg`、`dmr`）。這個 mod 用 `GunTabType.valueOf` 查槍種，遇到自訂的槍種會丟例外，而且每次判斷耐久都會查。2026-12-18 本機探針在日冕軍令 · 淬火（原本是自訂的 `egsf_relic`「公會珍藏」）上撞到，已改成 `rifle`。
