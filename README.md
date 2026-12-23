# Xenofearz Research Project: 32bit Deterministic Tick-Engine Mapping and Disc Re-Authoring Suite
<img width="1344" height="756" alt="image" src="https://github.com/user-attachments/assets/d6ac3b92-0079-4fe7-8c91-25a1df70f1b2" />

### Xenogears (NTSC-U Disc 1 & Disc 2) — Clean-Room Binary Deconstruction, Whitesheets & Reauthoring Suite Status Report

Following up on the recent discussion around clean-room preservation and Disc 2 tooling, this is a full technical status update on my **Xenogears NTSC-U (`SLUS_006.64` / `SLUS_006.69`)** binary research and non-destructive reauthoring suite. Everything here is strictly clean-room specification, static disassembly, and Python stdlib tooling—no copyrighted game assets, no redistributed ROMs, and every finding is tracked against hard local verification rather than guesswork.

Xenogears Disc 2 Restoration & Xenofearz — Holiday Progress Update

Purist Edition (Disc 2 Restoration)   [███████████████░░░░░] 75%

Experimental Edition (Xenofearz)      [████████████░░░░░░░░] 60%

Quick year-end update on where both editions stand heading into the holidays.

This project is being built as a dual-edition PlayStation 1 patch suite—designed to apply cleanly to original retail discs while respecting real PS1 hardware limits, keeping the original soundtrack intact, and maintaining the stock disc footprint.

Purist Edition — 75% Complete
The Purist Edition focuses on turning major summarized and narrated stretches into playable, explorable chapters while respecting the original story, pacing, and tone.

What's done: The Disc 1 lead-in and the bulk of the planned Disc 2 playable arcs are now built, linked together, and passing automated stability, loading, and visual checks. Save-point and progression continuity across the new stretches is working cleanly.

What's left: Finishing a quick polish pass on a handful of transitions and party-lock moments, building out the final endgame stretch, and running full start-to-finish human playtesting.

Experimental Edition (Xenofearz) — 60% Complete
Xenofearz is a darker, alternate-tone companion edition built alongside the Purist release for veteran players who want a fresh, uncanny take on the world after a classic run.

What's done: The shared edition-picker framework, custom mood palettes, and structural staging across the main playable arcs are wired up and building alongside the Purist branch.

What's left: Locking down the remaining edition-specific dialogue/event overrides, wrapping up the endgame chapters, and tuning atmosphere and pacing during playtesting.

Next Up: Holiday Playtest Pass
We are holding off on public media and screenshots until after a full hands-on playtest pass over the holiday break. The focus over the next several days is playing straight through the current builds like a regular player—checking pacing, visual feel, save/resume reliability, and transitions—before moving into the final endgame push.

VRAM Snapshot Gallery: 
<img width="320" height="216" alt="frame_3650" src="https://github.com/user-attachments/assets/95db8e1a-e168-4ecd-a89d-45522eacd2fd" />
<img width="320" height="216" alt="frame_3470" src="https://github.com/user-attachments/assets/f13a058a-f145-4873-aeb5-287c1f3ce6d8" />
<img width="320" height="216" alt="frame_3650" src="https://github.com/user-attachments/assets/c8148df0-8c2f-4503-ab2e-f0432965ec88" />
<img width="320" height="216" alt="frame_3470" src="https://github.com/user-attachments/assets/28eb08c1-ab41-4451-a3a0-1fada37aaf06" />


## 1. Core Executable, Boot & Engine Architecture (Verified)

The biggest early hurdle was auditing PS-X EXE virtual-to-file offset mapping (`file_offset = (vaddr - 0x80010000) + 0x800`) and proving exact executable parity across both discs:

* **Locked Baselines:** Disc 1 (`SLUS_006.64`, 305,586 `MODE2/2352` sectors, `/SYSTEM.CNF` LBA `108605`, EXE LBA `108606`) and Disc 2 (`SLUS_006.69`, 292,815 sectors, `/SYSTEM.CNF` LBA `172917`, EXE LBA `172918`). Both EXEs are `303,104` bytes (`t_addr = 0x80010000`, `pc0 = 0x80019524`, `t_size = 0x49800`).
* **100% Byte-Identical Executable Code Across Discs:** Diffing `SLUS_006.64` against `SLUS_006.69` shows `18,576` differing bytes confined exclusively to file offsets `0x807..0x887D` (the embedded hidden-directory snapshot). Every single instruction of executable code is byte-identical between Disc 1 and Disc 2, meaning engine hooks, overlay edits, and Disc 1 field packages are natively compatible across both discs.
* **The Embedded-Snapshot Trap:** Main init invokes the hidden-directory loader (`0x80028230`) with `a2 = 0xFFFFFFFF`, bypassing on-disc LBA 24–40 reads and pulling the directory straight out of the EXE (`0x804..0x887D`). Any disc patcher that moves or resizes entries without atomically synchronizing both LBA 23–40 and the EXE snapshot silently breaks—our rebuilder enforces 1:1 parity automatically.
* **Inline LZSS Codec (`0x80032E88..0x80032F50`):** Disassembled end-to-end (including dual-entry `0x80032EB4` for caller-supplied destinations). Stream format is `u32_le` target size followed by LSB-first control bytes (`0` = literal, `1` = 2-byte backref with `distance = lo | ((hi & 0x0F) << 8)` and `length = (hi >> 4) + 3`, overlap-safe).
* **7-Slot Dynamic Overlay Loader (`0x8001808C`):** Exact `7 × 16`-byte descriptor table (`{f0 entry, f1 bss_begin, f2 bss_end, f3 flags}`). Setter `0x8001996C` updates active index `0x80018088`; executor `0x80019ACC` optionally clears `[f1, f2)`, decompresses into `0x8006FAF0` via `0x80032EB4`, invokes `FlushCache` (`A0:0x44`), and branches via `jalr f0`. Three unique compressed MIPS R3000A overlays (`0x8006FAF0` × 2, `0x801C5000` × 1), 20 unique raw MIPS sub-modules, and 35 shared resident kernel imports have been cataloged.
* **Resident Switch Tables:** Resolved the 154-entry resident jump-table block into three distinct dispatchers: a 16-way switch at `0x80018664` (`0x80023468`), a 15-way switch at `0x800186A4` (`0x80024730`), and a 123-way bytecode-style dispatcher at `0x800186E0` (`0x80024A64`, 17 unique handlers).

---

## 2. Full Disc 1 & Disc 2 Directory Accounting (8,299 Entries)

Both discs hide all game data behind a 7-byte-per-entry directory at **LBA 23–39** (`{u24 lba, u32 size}`, terminated by `{0xFFFFFF, 0}`) paired with a 122-byte index list at **LBA 40** (`61 × u16`, 28 non-`0xFFFF` anchors across 9 groups). Resident API lookups follow `table_index = api + meta[sel] - 2`, and the consistent `+5` index shift between Disc 1 and Disc 2 is caused by Disc 1 having 5 additional XA video streams (`17` vs. `12`).

| Structural Family | Disc 1 | Disc 2 | Verified Notes |
| :--- | ---: | ---: | :--- |
| **Total Hidden-Dir Entries** | 4,152 | 4,147 | 100% indexed (`8,299` total coordinates) in a unified registry |
| **`0x1201` + `0x340` Field Pairs** | 694 | 169 | All 169 Disc 2 pairs are shared subsets of Disc 1 (**525 Disc 1-only pairs**) |
| **`0x1201` + Chunk Pairs** | 239 | 239 | 100% byte-identical across both discs (LBA 40 span `3381–3916`) |
| **Unpaired Chunk Archives** | 720 | 720 | `[count][count+1 offsets]` container layout |
| **Audio Banks (`wds` / `smds` / `seds`)** | 153 / 106 / 46 | 153 / 106 / 46 | Exact size formulas proven: `wds = u32@8 + u32@20`, `smds = u32@8`, `seds = align4(u32@8)` |
| **XA Media Streams** | 17 | 12 | Accounts for the exact `+5` cross-disc directory index shift |
| **`CDMAKE Dummy` Slots** | 11 | **1,061** | Byte-identical 24-byte padding records — directly reclaimable on Disc 2 |
| **Zeroed Expansion Tail** | 13,650 sectors | 13,650 sectors | `291936–305585` (D1) / `279165–292814` (D2) = **26.66 MiB** Form 1 headroom per disc |

Earlier field-container checks also confirmed the 9-section layout (`section_sizes[9]` at `+0x10C`, `section_offsets[9]` at `+0x130`, with Section 5 LZSS scripts using `u32 row_count` at `+0x80` and `bytecode_base = 0x84 + row_count * 0x40`). Combined with Disc 2's **1,061 reclaimable `CDMAKE Dummy` slots** and **26.66 MiB** zeroed tail, Disc 2 has massive native room for transplanted or newly authored stages without touching existing Disc 2 data.

---

## 3. Working Non-Destructive Reauthoring Suite & Disc 2 PoC

All tooling is written in zero-dependency Python stdlib with strict round-trip SHA-256 verification gates:

* **Master ID / LBA Registry:** Indexes all 8,299 directory entries alongside maps, TIM textures, audio banks, XA streams, module slots, and reclaimable Disc 2 dummy/tail allocations (`11,755` cross-referenced rows).
* **Bit-Exact Codecs:**
  * **LZSS Encoder/Decoder:** Verified `decode(encode(raw)) == raw` (**13/13** real ROM entries).
  * **PS1 Mode 2 Form 1 Sector Framer:** Full 2,352-byte framing with EDC (`0xD8018001`) and ECC P/Q (`GF(2^8)`, poly `0x11D`), verified byte-for-byte against **20/20** real disc sectors.
* **Asset Authoring Round-Trip Gates:**
  * **TIM ↔ PNG Re-Injector:** Supports 4-bpp, 8-bpp, and 16-bpp (preserving the PS1 semi-transparency STP bit) — **6/6** bit-exact.
  * **Portable Map Bundles (Disc 1 → Disc 2 Transplant):** Packages and rebuilds `0x1201` + `0x340` pairs cleanly — **5/5** bit-exact.
  * **Audio (`wds`/`smds`/`seds`) Repacker:** **9/9** SHA-exact.
  * **Dialogue Byte-Token Codec:** **5/5** bit-exact on real `0x340` payloads.
* **Non-Destructive Disc 2 Rebuilder Proof-of-Concept:** Built and verified a 3-mutation Disc 2 patch (injecting a Disc 1-only map into reclaimed Disc 2 dummy slots + zeroed tail, state/table edits, and atomic LBA 23–40 ↔ EXE snapshot synchronization). It outputs a compact **214 KB sparse patch + PPF v3.0** (`91` changed sectors) and passed **8/8** virtual-disc integrity checks (Mode 2 EDC/ECC, ISO9660/EXE headers, snapshot parity, zero LBA overlap, LZ decode, container structure, directory validation, and untouched master hashes).

---

## 4. Honest Open Unknowns & Current Active Work

To avoid overclaiming what static analysis alone can prove, several subsystems are deliberately held as `[Unknown]` or `[Heuristic]` until fully verified:

* **Live Emulator/Hardware Boot Test & Independent PPF 3.0 Check:** The Disc 2 PoC PPF has passed internal virtual-disc verification, and the immediate next milestone is independent PPF 3.0 spec verification and a live boot test on DuckStation / real hardware.
* **Field Script VM Operand Widths:** The resident 123-way dispatcher and in-overlay jump tables are located, and unifying the `0x10C`/`0x130` 9-section container parser with `sec5` bytecode is underway. Until every opcode's exact operand width is statically/dynamically proven, only equal-length in-place script edits are considered safe.
* **Complete English Text Glyph Table:** Lossless byte-token round-tripping works today; mapping the full human-readable UTF-8 glyph and control-code table for `sec7` dialogue is actively in progress.
* **Save-State RAM Struct & Battle/Gear/World Internals:** Overlay C contains the `BASLUS-00664`/`01160` memory-card serializer strings, and overlay B exhibits heavy GTE/math density, but exact persistent story-flag RAM offsets, ATB/damage formulas, Gear fuel/charge routines, and World Map state machines remain unverified pending disassembly and live debugger traces.
* **Clean-Room Whitesheets (`WS-A` through `WS-M`):** Consolidating and refreshing the full clean-room technical documentation set so the community has durable, reproducible specs covering every verified offset, struct, and codec.

---

Once the live Disc 2 PPF boot test clears and the VM operand widths + text glyph table are locked down, I plan to publish the clean-room whitesheets and deterministic tooling specs for anyone in the community who wants to experiment with Disc 1 / Disc 2 reauthoring or preservation. Happy to answer technical questions or compare notes with anyone else digging into `SLUS_006.64` / `.69`.
