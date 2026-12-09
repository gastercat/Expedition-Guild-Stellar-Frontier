# Iron's Spells：結構與箱子

2026-12-09 Project Maintainer 決定：Iron's 的結構和它塞進原版箱子的戰利品，會開出稀有以上的墨水和傳說等級的捲軸，大多在主世界（Ch0 就到得了），奧術師的墨水鎖（`eg_iss_gates.js`）和捲軸階梯會被繞過。

## 不生成的結構

| 結構 | 原本在哪 | 為什麼關 | 怎麼關 |
| --- | --- | --- | --- |
| 地下墓穴 `catacombs` | 主世界丘陵、森林等 | 死者之王（Ch4 討伐令的 Boss）的老巢；金庫有 `reward_ink` ×3（只出稀有以上）、附魔金蘋果 | 清空 `tags/worldgen/biome/has_structure/catacombs.json` |
| 破冰船殘骸 `impaled_icebreaker` | 冰洋 | 船長室固定一瓶史詩墨水 | 清空 `tags/.../impaled_icebreaker.json` |
| 城塞 `citadel` | 下界（Ch3） | 金庫有獄髓錠 ×4、`reward_ink` ×4、高品質捲軸 | `worldgen/structure/citadel.json` 的 `biomes` 改成空清單 |
| 古戰場 `ancient_battleground` | 下界（Ch3） | 獄髓碎片、獄髓劍 | `worldgen/structure/ancient_battleground.json` 同上 |

城塞和古戰場直接用原版的 `#minecraft:has_structure/bastion_remnant`，清空那個 tag 會連原版的堡壘遺跡一起關掉，所以改覆寫結構本身，其他欄位照 jar 原檔。不要用 structure set 的 `frequency: 0`，理由見 `kubejs/data/cataclysm/README.md`。

## 降級的箱子

`loot_tables/chests/` 底下的檔案由 `scripts/build_iss_chest_loot.py` 從 jar 產生，**不要手改**：

- 高級墨水池換成 `egsf:iss/poor_ink`、`egsf:iss/better_ink`（`kubejs/data/egsf/loot_tables/iss/`），只有普通、罕見墨水。
- 捲軸品質上限 0.5。

升級 Iron's Spells 後重跑那支 script。死者之王的掉落另外在 `loot_tables/entities/`，不受影響。

## 法師類怪物的掉落

`loot_tables/entities/` 的 `apothecarist`、`archevoker`、`cryomancer`、`cultist`、`priest`、`pyromancer` 也由同一支 script 產生，規則跟箱子一樣（2026-12-09 決定）。原檔每個 pool 都沒有條件，殺一隻就掉一張捲軸加 1–3 次高級墨水池；祭司住在 Iron's 加進原版村莊的祭司小屋，Ch0 就碰得到。

不動的：`dead_king.json` 是手動覆寫的 Ch4 討伐令獎勵（見同資料夾的 README），`necromancer` 的捲軸本來就 ≤ 0.3，喚魔者與烈焰使者偶爾掉的法術書（`additional_evoker_loot`、`additional_blaze_loot`，約 1%，要掠奪）保留當幸運獎。
