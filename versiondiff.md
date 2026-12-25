# Xenofearz vs. Vanilla Xenogears — Complete Version Diff

> **Scope:** Vanilla (`SLUS_006.64` / `SLUS_006.69`) vs. **Purist Edition** vs. **Experimental Edition** across **Disc 1** and **Disc 2**.

---

## 1. Disc 1 Diff (Vanilla vs. Purist vs. Experimental)

All Disc 1 builds are produced by `xenofears_m1a_build.py`, allocate exclusively inside Disc 1 padding entry `#4150` (stock LBA `291,936`, `13,500` sectors / `27,648,000 B`), and mirror every hidden-table change into `SLUS_006.64` at file offset `0x804` (EXE LBA `108,606`).

### A. Script & Dialogue Changes (Progression Order)

* **Opening Narration, Lahan, Dan/Alice/Timothy, Citan's House, Blackmoon Forest, Lahan Raid, Desert/Dazil (`F000..F084`):**
  * **Purist:** `0` changes (`F000..F515` are 100% byte-identical to Vanilla; `leakage_v11_d1_purist.json` logs `STOCK_VANILLA_INTENDED`).
  * **Experimental (`dist/v11_stage/xenofearz_d1_exp.bin`):** `61` stock fields (`F000..F017`, `F019`, `F021..F027`, `F030..F032`, `F035..F036`, `F038..F040`, `F045`, `F049..F050`, `F053..F057`, `F059..F061`, `F063..F065`, `F069`, `F071..F081`, `F084` — `59` from `content/experimental/opening/manifest.json` + Track 3 `F016`/`F080`) have their `sec7.bin` replaced with exact stock string-count parity while keeping stock `sec5.bin` 100% untouched.

  **Verified text diffs from the patched image:**
  | Field / String | Vanilla | Experimental |
  | :--- | :--- | :--- |
  | `F004 str[0]` (Opening Narration) | *"The remote village of Lahan- in the outskirts of Aveh- near the border with Kislev."* | *"The remote village of Cinder-Dock 4- in the outskirts of Iron-Crawl- near the border with Rust-Foundry."* |
  | `F002 str[0..2]` (Lahan Village / Dan) | `Fei` / `Citan: Dan!?` | `Kuro` / `Mori: Jin!?` |
  | `F013 str[1..2]` (Alice/Timothy) | `Fei` / `Alice` / `Timothy` | `Kuro` / `Sora` / `Kai` |
  | `F026 str[0..1]` (Citan's House) | `Citan` | `Mori` |

* **Late Disc 1 — Solaris Gate (`F516`) & Reclaimed Disc 1 Expansion Slots (`F730..F749`):**
  * **Both Purist & Experimental:** `F516` (hidden entry `#1638`) is hooked to branch into `F730..F733` (`FS-01..FS-04` Fall of Solaris / Spire Quarantine Breach) and return cleanly to `F516`. Both editions also populate `F734` (`EE-01`), `F735..F737` (`SOL-01..03`), and `F738..F741` (`PK-ZB-01/02`, `PK-ET-01`, `PK-KS-01`).
  * **Experimental Only (`F742..F749`):** Adds 8 extra Disc 1 rooms:
    * `DL-01..04` (`F742..F745`): Dead-Lattice Vaults setting `VAR_FS_STATE` bits `0x0100..0x0800`.
    * `BF-01..04` (`F746..F749`): Black-Frame Memory Bleeds setting bits `0x1000..0x8000` (`PLAYTEST_RESTORATION_MAP.md`).

### B. Name Table & Terminology Changes *(Experimental Only; Purist = 100% Vanilla)*

* **Hidden Entry `#2595`** (stock LBA `239,317` → patched LBA `294,391`, `9,048 B`, `u16_XG` stride `0x14`, `xeno_exp_nametable.py`):

  | Category | Slot Mapping (`Vanilla → Experimental`) |
  | :--- | :--- |
  | **Party (slots 0..10)** | `Fei→Kuro`, `Elly→Maren`, `Citan→Mori`, `Bart→Dante`, `Billy→Silas`, `Rico→Marek`, `Emeralda→Miri-09`, `Chu-Chu→LUMEN-9`, `Maria→Nora`, `Citan(sword)→Mori`, `Emeralda(adult)→Miri-09` |
  | **Gears / Vessels / Ships (slots 11..29)** | `Weltall→WRAITH`, `Weltall-2→REVENANT`, `Vierge→SABLE-IV`, `Heimdal→SCALPEL-07`, `Brigandier→IRONJACK`, `Renmazuo→CONFESSOR`, `Stier→MASTODON`, `Chu-chu→LUMEN-9`, `Seibzehn→ATLAS`, `Crescens→QUICKSILVR`, `Regurus→ARCHSERAPH`, `Fenrir→MORGUEKING`, `Andvari→LEVIATHAN`, `Renmazuo(El)→INQUISITOR`, `Stier(El)→JUGGERNAUT`, `Xenogears→AEON-ZERO`, `Heimdal(alt)→SCALPEL-07`, `BARTHOS→IRON-CRAWL`, `Yggdra→IRON-CRAWL` |

* **Hidden Entry `#3088`** (stock LBA `257,161` → patched LBA `294,396`, `38,368` → `38,444 B` / `19` sectors, 96-subfile Square-LZSS battle dialogue archive, `xeno_exp_u8_strings.py`):
  * `261` `u8_XG` replacements across `30` text sub-files:
    * `Fei→Kuro`: 121 | `Elly→Maren`: 73 | `Bart→Dante`: 24 | `Maria→Nora`: 13 | `Citan→Mori`: 9 | `Billy→Silas`: 8 | `Rico→Marek`: 7 | `Seibzehn→ATLAS`: 6
  * `0` residual forbidden hits in `41` audited battle-text sub-files per `leakage_v11_d1_exp.json`.

* **Opening Field Lore Swaps (`content/experimental/opening/manifest.json`):**
  * `Lahan→Cinder-Dock 4`, `Aveh→Iron-Crawl`, `Kislev→Rust-Foundry`, `Solaris/Gebler→Spire`, `Dan→Jin`, `Alice→Sora`, `Timothy→Kai`, `Grahf→THE GHOST` *(vs. `THE HOLLOW` in the bible)*, `Gear(s)→Vessel(s)`.

> **Minor Internal Naming Divergence Found On Disk:** `content/experimental/opening/manifest.json` maps `Rico→Slab` and `Chu-Chu→LUMEN`, whereas `#2595`/`#3088` map `Rico→Marek` and `Chu-Chu→LUMEN-9`.

### C. Field / Map / Event / Cutscene Changes

* **Opening `F000..F084` (Experimental Only):** Zero `sec5.bin` (script/trigger/walkmesh/camera) edits. Visual palettes in the opening `26` fields (`F001..F027` + `F080`) apply the Experimental `sd_scorched_ash` CLUT swap on `0x1201`/`0x1200` VRAM packets (preserving non-CLUT pixel SHA-256 and STP transparency bits).
* **Reclaimed `F730..F741` (Purist) / `F730..F749` (Experimental):** Built from walkable Disc 1 donor `sec5.bin` containers (`F520`, `F525`, `F526`, `F516`, `F552`, `F543`, `F195`, `F64`, `F340`, `F104`, plus `F518` for Exp `DL-01`/`02`) using zero-displacement tail-trampolines to set `VAR_FS_STATE` (`0x800C3E28`) and re-target physical exit doors, with shared-texture LBA aliasing (`196` sectors saved on Purist).

### D. Gameplay / Balance / Encounter Changes

* **ZERO in both Purist and Experimental.** Hidden-table diff + `save_write_path_audit.json` confirm `0` bytes changed in `SLUS_006.64` code (outside the `0x804` LBA mirror), `0x8006FAF0`, monster stats, EXP/gold/drop tables, shop lists, or battle overlays.

### E. Known Vanilla Leakages & Regression Risks (Disc 1)

* **Stale Locked `dist/xenofearz_d1_exp.bin`:** If you boot `dist/xenofearz_d1_exp.bin` instead of `dist/v11_stage/xenofearz_d1_exp.bin` (or re-applying `dist/xenofearz_d1_exp.ppf`), `#3088` is unpatched (battle text says `"Fei"`) and only `26` opening fields (`F001..F027+F080`) are patched instead of `61` (`F000..F084`).
* **Mid-to-Late Disc 1 Experimental (`F085..F515`):** Fields beyond `F084` (e.g., Aveh/Bledavik/Kislev/Thames/Shevat) are still stock vanilla `sec7.bin`, so NPC dialogue will revert to vanilla names/places once you pass `F084`, even though your party menu (`#2595`) and in-battle captions (`#3088`) remain Experimental (`Kuro`/`Maren`/`WRAITH`).
* **Transition / Freeze Hotspots (e.g., Lahan Raid Gear Battle → Level-Up Handoff):** Stock `sec5.bin` and battle overlays are 100% byte-identical in `F000..F084`, so no script/battle hook alters the Lahan Raid battle or Level-Up handoff. However, `5` Disc 1 expansion rooms (`FS-04`, `EE-01`, `SOL-01`, `PK-ZB-01`, `DL-01`) are flagged `OFF_ORIGIN_CAM` and `FS-01`/`BF-01` are flagged `DARK_3D` in `PLAYTEST_RESTORATION_MAP.md`.

---

## 2. Disc 2 Diff (Vanilla vs. Purist vs. Experimental)

All Disc 2 builds are produced by `xenofears_m4_build.py`, allocate strictly inside Disc 2 padding entry `#4145` (stock LBA `279,165`, `13,500` sectors), and mirror every hidden-table edit into `SLUS_006.69` at `0x804` (EXE LBA `172,918`).

### A. Chair-Narration vs. Reauthored / Restored Content (Disc 2 Progression Order)

* **Entry Hook — `F612` (*Shot Down!*, entry `#1825`):**
  * **Vanilla:** Entity 0 Slot 1 immediately runs `CHANGE_FIELD(617)` into the famous opening chair-narration scene (`F617`).
  * **Purist & Experimental:** Preserves `F612` intact and installs a 40-byte Zero-Displacement Tail-Trampoline (`sec5` offset `0x86`: `55 00 -> 20 14`, `xeno_sec5_router.py`): if `story == 249` AND `(VAR_FS_STATE & 0x0020) == 0`, it diverts straight into `SD-01` (`F1`) with zero flash of `F617`. Once cleared, stock routing resumes.

* **What Stays 100% Vanilla Disc 2 (Untouched Byte-Exact in Both Editions):**
  * **Chair-Narration & Stock Cutscene Fields:** `F617` (`71,360 B`), `F618` (`71,412 B`), `F619..F621`, `F622` (Golgoda/Anima), `F640`, `F650`, `F687` (Merkava), and `F703` (final Deus / bio-computer / endgame handoff). Neither edition deletes or rewrites the stock Disc 2 chair fields or Deus finale (`MK-12` exits cleanly into vanilla `F703`).
  * **Crystal-Rescue / Dark Void / Bio-Computer Beats:** Stock Disc 2's dark void, bio-computer, and Deus crystal-rescue scenes remain vanilla in `F617+` / `F703+`. Our reauthored rooms add walkable lead-up arcs before those beats: `SS-04` (`F15`, bio-lab beat in Purist), `PB-06` (`F48`, "void" beat in both editions), `EL-07`/`EL-12` (`F32`/`F37`, Purist Deus foreshadowing), `SD-CC-03` (Experimental bio beat), and `MK-12` (`F67`, Purist Miang/Xenogears confrontation vs. Experimental `MARA.EXE` / `YALDABAOTH-OS` severance & conditional `MAREN_RECLAIMED` bit `0x0080`).

* **What Is Newly Authored / Re-Staged (Walkable Donor-`sec5` Rooms):**

  | Milestone | Rooms | Field IDs | Donor / State Variable |
  | :--- | :--- | :--- | :--- |
  | **M1B — Opening Crash & Taura** | `SD-01`, `TH-01` (2) | `F1`, `F615` | Donor `D2:F22`; `F615` promoted in-place |
  | **M2 — Mass-Driver / Orbital Rail-Spire** | `MD-01..10` (10) | `F2..F11` | Donor `D1:F64`, `VAR_MD_STATE` (`0x800C3E2A`) |
  | **M2 — Surface Soylent / Harvest Vats** | `SS-01..09` (9) | `F12..F20` | Donor `D1:F552`, `VAR_SS_STATE` (`0x800C3E2C`) |
  | **M2 — Crisis Nisan & Yggdrasil Hooks** | `CN-01..05`, `YH-01`, `YH-02` (7) | `F21..F25`, `F300`, `F303` | Donor `D1:F93`, `VAR_CN_WM_STATE` (`0x800C3E2E`) |
  | **M2.5 — Nation Mecha Wars / Salvage Coalition** | `NW-01..05` (5) | `F51..F55` | Donors `D1:F35` & `D1:F315` |
  | **M3 — Eldridge / Sunken Ark-Hulk** | `EL-01..12` (12) | `F26..F37` | `VAR_EL_STATE` (`0x800C3E30`) |
  | **M3 — Golgoda / Broadcast Tower** | `GD-01..05` (5) | `F38..F42` | `VAR_GD_STATE` (`0x800C3E36`) |
  | **M3 — Path of Sephirot / Cold-Sector** | `PB-01..08` (8) | `F43..F50` | `VAR_PB_STATE` (`0x800C3E32`) |
  | **M4 — Merkava / Zenith Monolith** | `MK-01..12` (12) | `F56..F67` | `VAR_MK_STATE` (`0x800C3E34`), hands off to `F703` |
  | **Character Side Dungeons** *(Both Editions)* | `SD-CH` (12) | `F76..F87` | — |
  | **Null-Key Archon Vaults** *(Experimental Only)* | `NK-01..08` (8) | `F68..F75` | Grants 4 `0x0100` vault bits for `MAREN_RECLAIMED` (`0x800C3E34 & 0x0080`) in `MK-12` |

### B. Dungeon & Overmap Status (Vanilla vs. Reclaimed Dummies vs. Overwritten Real Slots)

* **Vanilla Disc 2 Dungeons & Overmap (100% Untouched):** The Disc 2 World Map, Anima Relic 1 (Sufal Mass / Mahanon), Anima Relic 2 (Duneman Isle / Hammer / Emeralda lab), Merkava interior stock scenes, and Deus (`F703+`) are completely untouched stock Disc 2 data.
* **Reclaimed 24-Byte `It's CDMAKE Dummy !` Slots:** `63` slots in Purist (`F1..F14`, `F16`, `F25..F40`, `F43..F45`, `F49..F50`, `F53..F67`, `F76..F87`) and `71` slots in Experimental (adding `F68..F75`).
* **20 Overwritten Real Stock Disc 2 Fields (Exact Base `601 + 2F` Audit):**
  * `F612` (`#1825`, Shot Down!) & `F615` (`#1831`, Taura's House): Intentionally hooked/promoted in-place.
  * `F300` (`#1201`) & `F303` (`#1207`): Stock Yggdrasil IV Hangar/Quarters, intentionally promoted in-place (`YH-01`/`YH-02`).
  * `F015`, `F017..F024` (`#631..#649`, 9 fields): Stock Disc 2 holdover copies of early Disc 1 Citan's House / Blackmoon Forest scenes (unused on Disc 2), repurposed for `SS-04`, `SS-06..09`, `CN-01..04`.
  * `F041..F042`, `F046..F048`, `F051..F052` (`#683..#705`, 7 fields): Stock Disc 2 holdover copies of Disc 1 Desert / Mountain Path fields (including `F052` *"Received 'Yamato Sword'"*), repurposed for `GD-04..05`, `PB-04..06`, `NW-01..02`.

### C. Disc 2 Name Table & Script Changes (Purist vs. Experimental)

* **Authored Rooms (`sec7.bin`):**
  * **Purist (`82` rooms):** Canonical *Xenogears* cast & lore (`Fei`, `Elly`, `Taura`, `Miang`, `Weltall`, `Xenogears`, `Anima`, `Deus`, `Merkava`).
  * **Experimental (`90` rooms):** 100% Experimental IP rewrite (`Kuro`, `Maren`, `Carver`, `SISTER PALE`, `VEX-404`, `MARA.EXE`, `YALDABAOTH-OS`, `WRAITH`, `Null-Key`, `Zenith Monolith`). `leakage_v11_d2_exp.json` verifies `0` forbidden protagonist hits and `0` vanilla geography warnings across all `90/90` rooms.
* **CRITICAL GAP — Disc 2 Experimental System Name Tables:**
  * Hidden entries `#2590` (LBA `226,546`, `9,048 B`, D2 mirror of `#2595`) and `#3083` (LBA `244,390`, `38,368 B`, D2 mirror of `#3088`) are **UNPATCHED** in `dist/xenofearz_d2_exp.bin` (`slot0_name: "Fei"`, `leakage_v11_d2_exp.json`).
  * Menus/HUD show `Kuro`/`Maren`/`WRAITH` on Disc 2 only because the save block (`0x124..0x37B`) carries them from Disc 1 or our baked Experimental `.mcr` cards; in-battle dialogue read from `#3083` on Disc 2 will still display vanilla names.

### D. Room Gates & Memory Card / Save Compatibility

* **Static & Live Room Gates:**
  * **Static `0x02` Branch & Flag Audit:** `94/94` Purist PASS (`logic_audit_purist.json`); `110/110` Experimental PASS (`logic_audit_experimental.json`); `0` vault-bit collisions (`expansion_collision_audit.json`).
  * **Progression Graph Audit (`progression_graph_audit.json`):** Audited `74` Purist golden-path room hops → `73/74` PASS; the `1` unlinked hop is `F55` (`NW-05`) → `F56` (`MK-01`) because `NW-05` routes back to `CN-01` (`F21`) before M3 (`EL`/`GD`/`PB`). Experimental's extra `16` rooms (`DL-01..04`, `BF-01..04`, `NK-01..08`) are standalone/hub-return vaults not part of that 74-hop linear audit.
  * **Live Silicon Playability Gate (`v11_ship_playability.json`):** `7/7` tested rooms (`TH-01`, `SS-01`, `SD-01`, `MD-01`, `EL-01`, `MK-12` Purist, `MK-12` Exp) held `180` idle frames with zero auto-warp, flipped canonical RAM bits, and streamed with `0` CD/ECC errors.
    * **Known defect:** `MK-12` (`F67`, donor `D2:F687`) stays solid black (`lum=0.0`) at `story=249` on both editions; `MD-01`/`EL-01` (donor `D1:F64`) have a `~4`-second white intro fade before revealing full 3D geometry.
* **Memory Card (`.mcr` / `.srm`) Compatibility Across Editions:**
  * All `5` hardware-spec cards in `dist/baked_saves/` pass `xeno_mcr_validator.py` (`0` errors, `0` warnings, Block 0 `"MC"` + XOR `0x0E`, native `BASLUS-006640..E`, valid `0x1FFF` block checksums, `13–15` free `0xA0` slots).
  * **Cross-Edition Save Rules:** Custom flags live in the unused 16-byte register block `0x15F4..0x1603` (RAM `0x800C3E28..0x800C3E37`). Loading a Vanilla/Purist save in Experimental works structurally, but character names in menus will show `"Fei"` until renamed/synced and Experimental `0x0100` vault bits will be `0`. Conversely, loading an Experimental save in Purist carries `"Kuro"` in menus and sets `0x0100` vault bits (harmless to Purist scripts).
* **Emulator Gotchas (`V11_FINAL_SHIP_REPORT.md`):**
  * **RetroArch:** Currently has `block_sram_overwrite = "false"` and `autosave_interval = "10"` — loading an old savestate overwrites your `.srm` card.
  * **DuckStation:** `Card1Type = PerGameTitle` shares one card across Vanilla, Purist, and Experimental unless set to `PerGameFileTitle`.

---

## 3. "What's Actually Original vs. What's Ours" Cheat Sheet

### Purist Edition
| Content | Origin |
| :--- | :--- |
| Disc 1 New Game through Solaris (`F000..F515`), menus (`Fei`/`Weltall`), battles, stats, EXP, Anima Relic 1 & 2 dungeons | **100% Vanilla Xenogears** |
| Playable Fall of Solaris escape (`FS-01..04` at `F730..F733`) and pocket rooms (`EE-01`, `SOL-01..03`, `PK-` at `F734..F741`) | **Ours** (*Xenofearz Purist*) |
| Waking up directly in playable Elru Crash Ravine (`SD-01`, `F1`) instead of jumping straight from *Shot Down!* into chair monologue (`F617`) | **Ours** (`F612` boot router) |
| Playable Mass-Driver (`MD-01..10`), Surface Soylent (`SS-01..09`), Crisis Nisan (`CN-01..05`), Nation Mecha Wars (`NW-01..05`), Eldridge (`EL-01..12`), Golgoda (`GD-01..05`), Path of Sephirot (`PB-01..08`), Merkava lead-up (`MK-01..12`), and 12 side dungeons (`F76..F87`) | **Ours** (reauthored walkable rooms using stock donor geometry + custom Purist scripts/CLUTs) |
| Chair monologues (`F617`/`F618`), World Map, Anima Relics 1 & 2, and final Deus / bio-computer / crystal finale (`F703+`) | **100% Vanilla Xenogears** |

### Experimental Edition
| Content | Origin |
| :--- | :--- |
| `Kuro` / `Maren` / `Mori` / `WRAITH` / `Cinder-Dock 4` / `Iron-Crawl` / `Rust-Foundry` in Disc 1 opening (`F000..F084`), menus (`#2595`), Disc 1 battle captions (`#3088`), and scorched-ash opening palettes | **Ours** (*Xenofearz Experimental*) on untouched vanilla Disc 1 movement/event `sec5.bin` |
| `SISTER PALE`, `VEX-404`, `Carver's Bunker`, `MARA.EXE`, `YALDABAOTH-OS`, Dead-Lattice Vaults (`DL-01..04`), Black-Frames (`BF-01..04`), and Null-Key Archon Vaults (`NK-01..08`) | **Ours** (*Experimental-only*) |
| Vanilla names/places (`Lahan`/`Aveh`/`Fei`) reappearing in Disc 1 NPC dialogue past `F084` OR in Disc 2 battle captions (`#3083`) | **Vanilla Xenogears** (not yet rewritten/patched in v1.1) |
| Combat math, Gear stats, random encounters, and Deus (`F703+`) finale | **100% Vanilla Xenogears** |

### Intentional Divergences Easy to Mistake for Bugs
* **Disc 1 Opening Looks 100% Vanilla in Purist vs. Rewritten in Experimental:** *Intentional.* Purist preserves stock Disc 1 until Solaris (`F516`), while Experimental re-skins `F000..F084` + `#2595` + `#3088`.
* **8 Extra Disc 1 Rooms (`F742..F749`) & 8 Extra Disc 2 Vaults (`F68..F75`) Missing in Purist:** *Intentional.* `DL-01..04`, `BF-01..04`, and `NK-01..08` (and the `MAREN_RECLAIMED` ending bit `0x0080` in `MK-12`) are Experimental-only by design.
* **4-Second White Fade-In on `MD-01` & `EL-01` (Both Editions):** *Not a crash.* Inherited from walkable donor `D1:F64`'s stock camera/fade script; full 3D renders cleanly after ~4 seconds.
* **Menu Says `Kuro` on Disc 2 Experimental, but a Disc 2 Boss Battle Says `Fei`:** *Known v1.1 gap* (D2 `#2590`/`#3083` unpatched), not save corruption.
* **Disc 1 Experimental Opening Still Shows `"Fei"` in Battles:** Check that you booted `dist/v11_stage/xenofearz_d1_exp.cue` (or patched fresh from `dist/xenofearz_d1_exp.ppf`), **NOT** the stale DAEMON-Tools-locked `dist/xenofearz_d1_exp.bin`.
