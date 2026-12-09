@AGENTS.md

## Claude Code 補充

- Repo 專用的 skills 放在 `.claude/skills/<name>/SKILL.md`，只寫操作步驟，規則以 `AGENTS.md` 為準。目前有 [`/release`](.claude/skills/release/SKILL.md)，只在 Yoi 手動呼叫時執行；[`/kubejs`](.claude/skills/kubejs/SKILL.md)，撰寫或修改 KubeJS script 時使用；[`/quest`](.claude/skills/quest/SKILL.md)，新增或修改 FTB Quests 任務時使用；[`/add-mod`](.claude/skills/add-mod/SKILL.md)，新增、移除或升級 mod 時使用；[`/smoke`](.claude/skills/smoke/SKILL.md)，和 Yoi 一起做遊戲內 smoke test，只在 Yoi 手動呼叫時執行；[`/offline`](.claude/skills/offline/SKILL.md)，把測試用的 `.mrpack` 做成不用下載 mod 的離線版。[`/server-pack`](.claude/skills/server-pack/SKILL.md)，把 pack 打包成可以直接開服的 dedicated server zip；[`/gateway`](.claude/skills/gateway/SKILL.md)，新增或修改公會討伐令（Gateways to Eternity 的門）時使用；[`/irons-spell`](.claude/skills/irons-spell/SKILL.md)，發法術捲軸、註冊自訂法術或在 script 裡施放 Iron's 法術時使用；[`/guild-gear`](.claude/skills/guild-gear/SKILL.md)，新增或修改公會自製的裝備（公會神裝、自訂武器、法杖或槍）時使用；[`/loot-gate`](.claude/skills/loot-gate/SKILL.md)，盤點並擋住會讓玩家跳章的結構與戰利品時使用。
- `.claude/` 已列在 `.packwizignore`。在根目錄新增其他檔案前，先確認它已被 `.packwizignore` 排除，否則 CI 的 index 檢查會失敗。
