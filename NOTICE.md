# 授權範圍

這個 repo 分三種授權。**由上往下看，先符合哪一節就算哪一節。**

1. 別人的作品，或改自別人的作品：照原本的條件，我們沒有權利改。
2. 公會自製的內容：[CC BY-NC-SA 4.0](LICENSE-ASSETS)，不能商用。
3. 其他全部：[MIT](LICENSE)。

## 1. 別人的作品，不在我們的授權範圍

| 檔案 | 來源 | 條件 |
| --- | --- | --- |
| `kubejs/assets/egsf/` 的 `models/item/npc/cook_*`、`textures/item/npc/cook*`，以及 `scripts/art/build_npc_cook.py` | 角色「溟月」：上善无形；女僕裝設計：ZipZipPipe | CC BY-NC-SA 4.0，要標示這兩位作者 |
| 同上兩個資料夾的 `keeper*`、`dean*`、`hunt*`、`appraiser*`，以及對應的 `scripts/art/build_npc_*.py` | 參考 ZipZipPipe 的角色設計 | **沒有授權，請不要取用** |
| `kubejs/assets/egsf/textures/gui/daily/` 的「公會日常」漫畫 | 公會自製，但畫到上面兩列的角色（深雪、燈花、朔夜、眠雲、紫晶） | 照上面兩列：深雪要標示作者，其他幾位**沒有授權，請不要取用** |
| `tacz/egsf_armory/` 裡的 `corona_decree*`、`thunder_*`、`mg3*`、`dual_mac10*` | Daffa's Arsenal（DaffaTheOne） | CC BY-NC 4.0 |
| `tacz/egsf_armory/` 裡的 `setting_out*`、`gale*`、`vigil*`、`equipoise*`、`hushi*`，以及 `resound_state_machine.lua` 與 `resound/silence*.ogg` | Daffa's Arsenal（DaffaTheOne） | CC BY-NC 4.0 |
| `tacz/egsf_armory/` 裡的 `resound*`（狀態機與滅音槍聲除外） | Helldivers: Escalation of freedom（zeta1918） | CC BY-NC-SA 4.0 |
| `tacz/egsf_armory/` 裡的 `setting_sun*` | Helldivers: Escalation of freedom（zeta1918） | CC BY-NC-SA 4.0 |
| `kubejs/assets/lightmanscurrency/textures/gui/` | Lightman's Currency 的介面材質，由 `scripts/art/build_lc_gui.py` 改色 | Apache-2.0，[全文](kubejs/assets/lightmanscurrency/license_apache_2.0.txt) |
| `kubejs/assets/egsf/textures/gui/` 的 `storage_terminal.png`、`crafting_terminal.png` | Tom's Simple Storage（tom5454）的介面材質，由 `scripts/art/build_toms_gui.py` 改色 | MIT，[全文](https://github.com/tom5454/Toms-Storage/blob/master/LICENSE) |
| `kubejs/assets/twilightforest/shaders/` | The Twilight Forest，只改 `grad()` | LGPL-2.1，[全文](kubejs/assets/twilightforest/license_lgpl_2.1.txt) |
| `kubejs/assets/minecraft/shaders/` | Minecraft 1.20.1 的文字 shader，加了一個顏色判斷 | Minecraft EULA |
| `kubejs/assets/` 與 `kubejs/data/` 裡，`egsf` 以外的其他資料夾 | 覆寫各個 mod 的翻譯、模型、掉落表與數值 | 原本的部分照各 mod 的授權 |
| `mods/*.pw.toml`、`tacz/*.pw.toml`、`resourcepacks/*.pw.toml` 指到的 mod、槍包與材質包，以及匯出檔裡的 jar | 各自的作者 | 各自的授權，見 [`COMPATIBILITY.md`](docs/operations/COMPATIBILITY.md) |

「`egsf` 以外的其他資料夾」有三個例外，是公會自製的，屬於第 2 節：

- `kubejs/assets/lrarmor/` 裡的 `dragon_soul*`
- `kubejs/assets/create/textures/block/display_link_side_powered.png`
- `kubejs/assets/lightmanscurrency/` 的 `models/`、`textures/block/`、`textures/item/`

NPC 與槍的作者、網址、改了什麼，寫在 [`kubejs/assets/egsf/credits.txt`](kubejs/assets/egsf/credits.txt) 與 [`tacz/egsf_armory/credits.txt`](tacz/egsf_armory/credits.txt)。

## 2. 公會自製的內容：CC BY-NC-SA 4.0

- **模型、材質、動作、音效**：`kubejs/assets/egsf/`、`tacz/egsf_armory/`、`config/fancymenu/assets/`。
- **建築藍圖**：`schematics/`。
- **文字**：`config/ftbquests/` 的任務、`patchouli_books/` 的書、`docs/`、`CHANGELOG.md`，還有寫在 script 裡的 NPC 台詞、物品說明與故事。script 其他部分仍然是 MIT。
- **設計圖**：`.claude/art-briefs/`。
- **產生上面這些內容的 script**：`scripts/` 底下所有 `build_*.py`，因為造型、建築和文字就寫在裡面。共用工具（例如 `obj_model.py`、`weapon_model.py`、`schematic_lib.py`）仍然是 MIT。

有些圖用 AI 工具畫草稿或成品。授權只涵蓋我們依法擁有的權利。

## 3. 其他全部：MIT

KubeJS script、`scripts/` 的檢查與共用工具、CI、設定檔、`.claude/skills/`，以及沒有列在上面的檔案。

## 聲明

這不是 Minecraft 官方產品，沒有經過 Mojang 或 Microsoft 核准，也和他們沒有關聯。這裡提到的作者與公司都沒有為這個模組包背書。
