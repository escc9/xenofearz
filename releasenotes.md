# Xenofearz Research Project — Public Playtest Release Notes (`v1.0-beta`)

**Platform:** PlayStation (PS1 / NTSC-U — `SLUS_006.64` Disc 1 & `SLUS_006.69` Disc 2)

**Patch Format:** Standard 60-byte PPF v3.0 (lossless undo supported, zero disc-size growth)

**Distribution:** Clean-room patches & Python stdlib tooling only — **no retail ROMs or BIOS files included**

---

## Overview

The **Xenofearz Research Project** is a dual-disc, dual-edition PlayStation re-authoring suite built on a deterministic Mode 2 Form 1 packing pipeline, 9-section LZSS field container round-tripping, CLUT palette transformation, and clean-room reverse engineering (`WS-A` through `WS-M`).

This first public playtest release ships **two complete dual-disc editions** (4 playable disc builds from your 2 stock NTSC-U discs), the **Void Patcher** (CLI + dark-mode GUI), a **Dual-Emulator Playtest QA Harness**, and verified starter memory cards.

---

## Included Editions

| Edition | Disc 1 (`SLUS_006.64`) | Disc 2 (`SLUS_006.69`) | Identity & Scope |
| --- | --- | --- | --- |
| **Purist Restoration** (*Lost Disc 2 Restoration*) | **12 custom rooms** (`F730–F741`) | **82 custom rooms** + Field 612 Boot Router | Faithful to the 1998 original: preserves vanilla story canon, character names, anime FMVs, Mitsuda SPU soundtrack, battle voices, and combat math. |
| **Experimental Edition** (*Xenofearz*) | **20 custom rooms** (`F730–F749`) + 30-slot Name Table (`#2595`) | **90 custom rooms** + Field 612 Boot Router | Cyber-grime Gnostic horror total-conversion layer with original cast/Vessel names, white-sheeted dialogue, recolored CLUT palettes, and bonus horror vaults. |

### Purist Restoration Highlights

* **Disc 1 Expansion (`F730–F741`):** Playable *Fall of Solaris* escape (`FS-01..04`), carryover Easter egg terminal (`EE-01`), Etrenank/Solaris connectors (`SOL-01..03`), and pre-fall worldbuilding pockets (`PK-ZB-01..02`, `PK-ET-01`, `PK-KS-01`).
* **Disc 2 Rehydration (`F1–F67`, `F76–F87`, `F300`, `F303`, `F612`, `F615`):** Replaces Disc 2's rocking-chair narration dumps with authored arcs across *Shot Down! Ravine* (`SD-01`), *Taura's House* (`TH-01`), *Mass-Driver Facility* (`MD-01..10`), *Surface Soylent System* (`SS-01..09`), *Crisis Nisan & Yggdrasil Hooks* (`CN-01..05`, `YH-01..02`), *Nation Mecha Wars* (`NW-01..05`), *Sunken Eldridge* (`EL-01..12`), *Shevat / Golgoda / Snowfield* (`GD-01..05`), *Point Bethlehem* (`PB-01..08`), *Merkava Siege* (`MK-01..12` → native Field 703 / Deus handoff), and 4 Character-Spotlight Side Dungeons (`SD-RC`, `SD-BL`, `SD-ME`, `SD-CC`).

### Experimental Edition (*Xenofearz*) Highlights

* **Original Cast & Neural Vessels (`#2595`):** Live PS1 RAM initialization of all 30 renamed characters, Vessels, and ships (*Kuro, Maren, Mori, Dante, Silas, Marek, Miri-09, LUMEN-9, Nora, WRAITH, SABLE-IV, SCALPEL-07, IRONJACK, AEON-ZERO, IRON-CRAWL*, etc.).
* **Disc 1 Surplus Horror Rooms (`F742–F749`):** 4 *Dead-Lattice Server Vaults* (`DL-01..04`) and 4 *Black-Frame Memory Bleeds* (`BF-01..04`).
* **Disc 2 Null-Key Archon Vaults (`NK-01..08`):** 8 Experimental-only vault rooms setting the 4 reserved `0x0100` Null-Key bits (`0x3C2`, `0x3C4`, `0x3C8`, `0x3CA`) to unlock the `MAREN_RECLAIMED` endgame branch (`0x3CC & 0x0080`) inside `MK-12`.

---

## Core Engineering & Integrity Guarantees

* **Zero Disc-Size Growth:** Patched images match stock Redump sizes byte-for-byte (`718,738,272 B` Disc 1; `688,700,880 B` Disc 2). All injected content packs strictly inside native padding extents (`#4150` on Disc 1, `#4145` on Disc 2) with shared-texture LBA aliasing.
* **Dual-Table Mirror Parity:** Hidden LBA tables (`LBA 24..39`) and executable mirrors (`SLUS_006.64` / `SLUS_006.69` at logical `0x804`) are byte-identical across all 4 builds, with zero vanilla LBA displacement.
* **Isolated Save State:** Custom progression and carryover flags live inside a collision-free 16-byte register window (`0x3C0..0x3CE` / save `0x15F4..0x1603`), keeping vanilla `STORY_PROGRESS` untouched for native late-game handoffs (Anima Dungeons, Deus, ending FMVs).
* **Byte-Exact Container Verification:** All 204 packed rooms across all 4 builds verified for LZSS round-trip integrity, zero sector overlap, zero CD/ECC warnings on live PS1 emulation (`pcsx-redux` + `openbios.bin`, RetroArch SwanStation / Beetle PSX HW, and DuckStation), and lossless PPF v3.0 undo back to stock Redump hashes.

---

## Included Tools & Tester Resources

* **Void Patcher (`void_patcher.py`):** Zero-dependency Python 3.10+ CLI and dark-mode Tkinter GUI. Validates Mode 2 (2352 B) alignment, ISO9660 PVD, and PPF v3.0 `0x9320` blockcheck; enforces read-only protection on stock ROMs; generates `.cue` sheets automatically; supports SHA-256 verification and lossless undo.
* **Dual-Emulator Playtest QA Harness (`tools/qa_harness.py`):** Optional sidecar logger for RetroArch (UDP `READ_CORE_RAM` on port `55355`) and DuckStation (savestate watcher) that resolves live PS1 RAM into `PLAYTEST_RESTORATION_MAP.md` and writes structured bug reports to `playtest_flags.jsonl`.
* **Starter Memory Cards (`optional_saves/`):** Checksum-verified Disc 2 starter `.mcr` files (`xenofearz_d2_purist_start.mcr` and `xenofearz_d2_exp_start.mcr`, native `BASLUS-006640`/`641` directory headers) ready for DuckStation or RetroArch (`.srm`).
* **Clean-Room Whitesheet Library (`WS-A` – `WS-M`):** Full technical documentation of the PS1 boot kernel, streaming pipeline, field engine, script VM opcodes, rendering, audio, and save structures.

---

## Requirements & Quick Start

1. Provide your own raw **NTSC-U Mode 2/2352 `.bin`/`.cue`** Redump rips:
* Disc 1 (`SLUS_006.64`): `718,738,272` bytes (`305,586` sectors)
* Disc 2 (`SLUS_006.69`): `688,700,880` bytes (`292,815` sectors)


2. Run **Void Patcher** (`Launch_Void_Patcher.bat`, `launch_void_patcher.sh`, or `python void_patcher.py`), choose **Purist Restoration** or **Experimental (Xenofearz)**, select your stock `.bin`, and output to a new folder.
3. Mount the generated `.cue` in **RetroArch** (SwanStation / Beetle PSX HW) or **DuckStation** (or compatible PS1 ODE). Check `SHA256SUMS.txt` in the release archive to verify patched hashes.

---

## Known Issues & Active Playtest Focus

This is an **active playtest build**—the discs compile cleanly, boot reliably, and hand off stably into native Disc 2 gameplay (including Gear combat), with the following tracked items currently in progress:

* **Custom Room Playability Pivot (Top Priority):** Several authored rooms currently run early synthetic `sec5.bin` transition stubs (empty room camera zoom / automatic field advance without a controllable avatar or Triangle menu). We are actively migrating all custom rooms onto preserved walkable donor `sec5.bin` scripts with tail-trampoline flag hooks and physical exit triggers.
* **Disc 1 Experimental Opening Text Sweep:** Status/HUD menus initialize **Kuro** and the opening world narration is white-sheeted, while the intro desert Gear battle and early Lahan/Dan conversations still contain vanilla `"Fei"` dialogue until the full Disc 1 opening `sec7.bin` sweep lands.
* **Disc 1 Custom Room Entry:** Disc 1 custom fields (`F730–F749`) are currently accessed via the tester memory cards rather than an in-game Disc 1 Solaris Gate router.
* **Open Mechanics R&D:** Fair-play checkpoint HP/Fuel restore opcodes, forced party-lock opcodes, and omitted-city World Map radio intercepts remain under active reverse-engineering investigation.
* **Minor Text & Flag Polish:** A small set of residual vanilla geography strings in Experimental (`YH-02`, `NW-01/03/05`, `YH-01`) and restoring Purist's `0x0010` baseline bit alongside `0x0080` in Experimental `MK-12` are queued for the next patch.

---

## How to Report Playtest Bugs

Please report findings in the RetroGameTalk thread or GitHub Issues with:

* **Edition & Disc** (Purist vs. Experimental, Disc 1 vs. Disc 2)
* **Emulator & Core** (e.g., RetroArch SwanStation widescreen, DuckStation)
* **Room / Field ID** (or attach your `playtest_flags.jsonl` lines from `qa_harness.py`)
* **Tag:** `exit_loop`, `collision_hole`, `cam_clip`, `blank_hold`, `npc_silent`, `light_dark`, `widescreen_cull`, or `pacing_ok`
