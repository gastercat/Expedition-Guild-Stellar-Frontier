# TACZ: Durability 的覆寫

2026-12-18 Project Maintainer 決定（`docs/design/11_EGSF_Guild_Arsenal.md` §10）。原檔在 `gundb-2.2.2-1.20.1.jar` 的 `data/gundb/gundb/`，這裡同路徑的檔案整份取代它。

| 檔案 | 改了什麼 | 為什麼 |
| --- | --- | --- |
| `extended_mag`、`grip`、`laser`、`muzzle`、`scope`、`stock` | 只寫 `"enabled": false` | 配件一次買斷、可以轉手，不磨損 |
| `pistol`、`smg`、`rifle`、`shotgun`、`sniper`、`mg`、`rpg` | `RepairItem` 改成 `minecraft:barrier` | 關掉它自帶的鐵砧修理，槍只送公會維修台（`kubejs/server_scripts/eg_guild_repair.js`）。`RepairItem` 是必填，不能拿掉 |
| 同上，有卡彈的槍 | `JamThreshold` 0.3（原本 0.85）、`JamChance` 減半 | 卡彈只當「該修了」的提示。機率是 `JamChance ×((門檻 − 耐久比例)／門檻)²`，耐久比例在門檻以上不會卡 |
| `mg` | `MaxDurability` 2000（原本 1000） | 轟鳴一條彈鏈 200 發 |

其他欄位照原檔。mod 升級時，要拿新版的原檔重做一次。`data/gundb/gundb/tacz/` 底下 7 把單槍的設定沒有覆寫，那些槍任務不發。
