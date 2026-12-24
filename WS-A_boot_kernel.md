# WS-A - Boot / Kernel / Mode Dispatch

## Status
- Maturity: `partial`
- Evidence: mixed (`Verified-local` / `Inferred-External` / `Heuristic` / `Unknown` per claim)
- Last updated: 2026-12-18
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
Covers: PSX boot handoff (SYSTEM.CNF -> SLUS), EXE mapping, early kernel/init evidence, CD init
evidence, the 7-slot module state machine, the resident kernel import ABI, mode-string presence
and a deterministic C++17 mode/kernel handoff model.
Excludes: fully recovered dispatcher state machine, exact main loop, and all runtime function
boundaries that are not proven by static scan alone.

## Evidence
- `[Verified-local]` Disc (baseline): SYSTEM.CNF holds `BOOT = cdrom:\SLUS_006.64;1` (Disc 1) /
  `SLUS_006.69;1` (Disc 2). SLUS anchors: Disc 1 LBA 108606, Disc 2 LBA 172918.
- `[Verified-local]` EXE mapping: `file_offset = (vaddr - 0x80010000) + 0x800`; the PS-X EXE
  header occupies the first 0x800 bytes of the executable file.
- `[Verified-local]` PS-X EXE header on both discs: magic `PS-X EXE`, `pc0 = 0x80019524`,
  `t_size = 0x49800`, load address `0x80010000` (payload read 0x4A000 bytes incl. header).
- `[Verified-local]` Disc 1 and Disc 2 executable code is byte-identical except for the embedded
  hidden-directory snapshot: the first differing byte is at EXE offset 0x807, matching the
  snapshot window `0x807..0x887D` (see WS-B).
- `[Verified-local]` 7-slot module descriptor table at `0x8001808C`: exactly 7 valid 16-byte
  descriptors `{f0 entry, f1, f2, f3 flag}`, ending at `0x800180FB`; `0x800180FC` starts ASCII
  allocator strings (`c:\core...`) - an exact terminator proof. The table is byte-identical on
  Disc 1 and Disc 2.
- `[Verified-local]` Setter `0x8001996C(a0)` writes the index to `0x80018088` and frees the
  previous module buffer (`0x800320E8`) on change.
- `[Verified-local]` Executor `0x80019ACC`: descriptor = `0x8001808C + index*16`; when `f3 != 0`
  it clears `[f1,f2)`; it decompresses through the LZ entry with destination
  `0x8006FAF0`; calls `FlushCache` (`A0:44`, `0x80040454`); then `jalr f0` and recurses.
- `[Verified-local]` 35 shared resident kernel ABI imports are called by all 3 unique overlays
  (Phase 13A/15A). Only a few roles are proven (`0x80031BDC` allocator, `0x800320E8`
  free/buffer, `0x800295D8` archive read, `0x800404D4/D4` critical-section enter/exit); the rest
  stay `[Unknown]`.
- `[Verified-local]` Mode strings `Field`, `Battle`, `Worldmap`, `Menu`, `Movie` are present in
  both EXEs; `CdInit` (`0x800194CC`) and `CdRead` (`0x80019744`+) symbols exist.
- `[Verified-local]` `CdInit` is referenced by `jal 0x8001BFD8` at `0x80031A40` in both discs.
- `[Superseded / Verified-local XA video false positives]` The old 29-entry module-signature
  table at `0x80010160` is **not** an overlay table. The 29 hits (`60 01 01 80`, Disc 1 17 /
  Disc 2 12) are XA video-submode sectors. The real MIPS inventory is **3 compressed overlays**
  (A `1830b4ef`, B `4c15fd32`, C `82f84a24`) plus **20 raw MIPS sub-modules**.
- `[Unknown]` No runtime trace exists: the SCPH1001 boot stalls at `0x1010 (jr k0)` in the
  local runner (WS-M, Phase 13B) and OpenBIOS diverges at `0xA4`.

## Player-facing behavior
- `[Verified-local]` The disc boots into the PSX executable named by SYSTEM.CNF.
- `[Inferred-External]` The game switches among field, battle, world map, menu and movie modes.
- `[Unknown]` Mode transition triggers, mode enum values and the main dispatch address.

## State model
Evidence-tagged high-level kernel states:
- `BOOT` `[Verified-local]`: load/enter SLUS.
- `INIT_SUBSYSTEMS` `[Heuristic]`: CD init (`CdInit` call site), memory setup.
- `LOAD_DIR_TABLE` `[Heuristic]`: read hidden directory sectors 23-39 (loader anchor WS-B).
- `MODE_DISPATCH` `[Heuristic]`: select the active mode by game state.
- `MODE_FIELD` / `MODE_BATTLE` / `MODE_WORLDMAP` / `MODE_MENU` / `MODE_MOVIE`
  `[Inferred-External]` from strings only.
- `MODE_TRANSITION_LOAD` `[Heuristic]`: stream/decompress the requested module.

The 7-slot module table is the only verified state machine (WS-M section 2); no slot is proven
to be a particular subsystem.

## Data model
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| boot_exe_name | ASCII | path | `cdrom:\SLUS_006.64;1` / `.69;1` | SYSTEM.CNF | `[Verified-local]` |
| exe_load_addr | u32 | RAM | 0x80010000 | PS-X header | `[Verified-local]` |
| exe_entry_pc | u32 | RAM | 0x80019524 | PS-X header `pc0` | `[Verified-local]` |
| exe_text_size | u32 | bytes | 0x49800 | PS-X header `t_size` | `[Verified-local]` |
| module_slot_count | u8 | 7 | 7 | table `0x8001808C` | `[Verified-local]` |
| module_current_index | u32 | 0..6 | 6 at main init | `0x80018088` | `[Verified-local value / Unknown role]` |
| mode_id | u16/u32 | enum | Unknown | mode strings only | `[Unknown]` |
| kernel_frame_counter | u32 | frames | Unknown | not recovered | `[Unknown]` |

## Algorithms / formulas
- `[Verified-local]` Boot handoff: SYSTEM.CNF BOOT -> PSX loads the SLUS EXE at `0x80010000`
  and transfers control to `pc0 = 0x80019524`.
- `[Verified-local]` Module execute: `desc = table + idx*16`; if `f3` then memset `[f1,f2)`;
  LZ-decompress into `0x8006FAF0`; `FlushCache(A0:44)`; `jalr f0`.
- `[Heuristic]` Dispatch loop: `while(running){ poll_input(); tick_active_mode(); if(mode_change)
  { unload/load; active = next; } }` - structure not verified.
- `[Verified-local]` VA translation: `file_offset = (vaddr - 0x80010000) + 0x800`.

## Events / inputs / outputs
- Inputs: controller input, CD read completion, script/event triggers, battle outcomes `[Inferred-External]`.
- Outputs: active mode switch, resource load requests, audio/video playback requests `[Inferred-External]`.
- Side effects: buffer ownership changes, overlay/module loads `[Heuristic]`.

## Edge cases / quirks
- `[Verified-local]` Disc-specific SLUS/dir anchors differ (D1 108605/108606, D2 172917/172918)
  but the 7-byte hidden-directory format is identical.
- `[Verified-local]` The EXE snapshot at `0x807..0x887D` is the only D1/D2 code difference.
- `[Unknown]` No direct static xref to the `CdRead` string was found by immediate-pair scan; the
  wrapper may be indirect.

## Deterministic C++17 implementation notes
- No heap allocation in the tick/frame hot path.
- Use `enum class ModeId : uint16_t` plus a fixed `std::array<ModeOps, N>` dispatch.
- Kernel owns a POD `KernelState` (current/next mode, transition phase, request handles).
- Module table as `constexpr std::array<ModuleDescriptor, 7>`; validate the index and invoke
  through a checked function-pointer type, never raw `jalr`.
- Suggested interface:
```cpp
enum class ModeId : uint16_t { Boot, Field, Battle, World, Menu, Movie, Count };
struct ModeOps { void (*enter)(KernelState&); void (*tick)(KernelState&, uint32_t dt_ticks); void (*exit)(KernelState&); };
struct KernelState { ModeId cur; ModeId next; uint32_t frame; uint32_t flags; };
```

## Validation plan
- Test vectors: boot selects the correct mode entry; request -> loading -> ready -> enter.
- Trace points (future): `0x80031A40` CdInit path; module executor `0x80019ACC`; setter `0x8001996C`.
- Pass criteria: deterministic mode transition sequence for scripted inputs; no heap in kernel tick.

## Open questions
- `[Unknown]` Exact main dispatch function address and mode enum values.
- `[Unknown]` Slot-to-subsystem roles and slot-to-disc-source mapping.
- `[Unknown]` How the script VM triggers mode changes (field -> battle/menu/world).
- `[Unknown]` Exact CdRead wrapper and async completion protocol.
- `[Unknown]` Runtime module order; needs a working SCPH handoff trace.
