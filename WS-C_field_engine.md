# WS-C - Field Engine Core

## Status
- Maturity: `partial`
- Evidence: `Verified-local` + `Inferred-External` + `Heuristic` + `Unknown`
- Last updated: 2026-12-18
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
Field map container format, script (sec5) layout, field VM behavioral model (clean-room),
walkmesh/collision/actor-slot architecture handoff. No original names, dialogue or assets.

## Evidence
- `[Verified-local]` 9-section field containers are `0x340` payloads satisfying
  `section_sizes[9] @ 0x10C` + `section_offsets[9] @ 0x130`, with `offsets[0] >= 0x154` and
  strictly increasing offsets. Sections are individually LZSS streams with a `u32 target` head.
- `[Verified-local]` sec5 script layout: `+0x00..0x7F` type/bitmap area, `u32 row_count @ 0x80`,
  `row_count * 0x40` bytes of 32 u16 routine rows at `0x84`, then
  `bytecode_base = 0x84 + row_count * 0x40`.
- `[Verified-local]` Sample idx614 (Disc 1): sec5 decoded to 7,511 B; `row_count = 14`;
  `bytecode_base = 0x404`; sec6 decodes to a ~0x210 payload.
- `[Verified-local]` Field container pairing in the Phase 15A registry: **694**
  `0x1201+0x340` map rows (525 Disc1-only + **169 shared** with Disc 2). The 169 shared rows are
  the Disc 2 side; all three overlays are also hash-shared D1/D2.
- `[Verified-local]` The resident interpreter at `0x80024A64` (123-way table `0x800186E0`,
  stride table `0x8004FC40`) is the **sprite animation-script VM**, not the field script VM
  (local decomp-port docs; see WS-H). The field script VM is a separate 483-handler interpreter
  (256 primary + 227 extended behind `0xFE`).
- `[Inferred-External]` Field VM handler-table runtime anchors from the local decomp-port symbol
  map: `g_FieldScriptVMHandlers = 0x800AE2A0` (0x400 B), `g_FieldScriptVMHandlers2 = 0x800AE6A0`
  (0x38C B). `[Unknown]` These do not resolve to pointer tables in overlay A under the verified
  load base `0x8006FAF0` (the bytes there are MIPS code), so the retail table location is not
  locally proven.
- `[Heuristic]` Overlay A pointer pools: 23 contiguous in-overlay pointer runs (largest 479,
  174, 159, 133, 108 entries) and 54 `jr`-reg dispatch sites with resolved tables and `sltiu`
  bounds (17/24/24/116/28/101/8/...).
- `[Unknown]` Walkmesh, collision, actor-slot and camera ABIs are not proven.

## Map container (clean-room structural model)
| Field | Type | Evidence | Notes |
|---|---|---:|---|
| section_sizes[9] | u32[9] @ 0x10C | `[Verified-local]` | 9-section field container invariant |
| section_offsets[9] | u32[9] @ 0x130 | `[Verified-local]` | increasing, first >= 0x154 |
| section 5 = scripts | LZSS stream | `[Verified-local]` | decoded to row_count header |
| section 6 = encounters | LZSS stream | `[Verified-local]` | ~0x210 payload samples |
| section 7 = dialogue | LZSS stream | `[Heuristic]` | not fully decoded here |
| section 8 = triggers | LZSS stream | `[Heuristic]` | not fully decoded here |

## Script section layout (`[Verified-local]`)
- `+0x00..0x7F`: type/bitmap area (128 bytes).
- `+0x80`: `u32 row_count`.
- `+0x84`: `row_count * 0x40` bytes = 32 `u16` routine entries per row.
- `bytecode_base = 0x84 + row_count * 0x40`.
- `[Inferred-External]` Routine entry = u16 offset relative to `bytecode_base`.

## Field VM model (clean-room, evidence-tagged)
- `[Inferred-External]` Two-level opcode space: primary 0-255, `0xFE` prefixes the 227-entry
  extended table (483 handlers total).
- `[Inferred-External]` Encoding: opcode byte then u16 LE arguments at odd offsets
  (`ip+1, ip+3, ...`); handlers advance the instruction pointer by their own width.
- `[Heuristic]` Width model derived from the local decomp-port handler bodies aligns 82.8% of
  on-disc routine starts (Disc 1, 20 sections), versus 0.78% for the animation-VM stride table -
  strong evidence that sec5 is the field VM, not the animation VM.
- `[Unknown]` Handler semantics, branch/stack behavior and exact operand widths per opcode.
- `[Inferred-External]` Execution is cooperative: each actor/entity gets script slots/routines.
- `[Unknown]` The field-id -> container mapping table in the binaries.

## Deterministic C++17 handoff
```cpp
struct VmSlot { uint16_t pc; uint8_t routine; uint8_t priority; uint16_t wait; uint16_t flags; };
struct ActorRuntime { std::array<VmSlot,8> slots; int16_t x,y,z; uint16_t state; };
struct FieldVmState { std::array<ActorRuntime, 64> actors; std::array<uint8_t, 65536> script; uint16_t bytecode_base; };
```
- No heap in tick: fixed arrays/ring buffers only.
- Pure step function: `StepFieldVm(FieldVmState&, const InputSnapshot&, uint32_t rng_seed)`.
- Bounds-check every operand fetch; refuse unknown opcode widths instead of guessing.

## Validation plan
- Synthetic VM vectors: `test_vectors/vm_opcode_vectors.json` (clean-room control-flow model).
- Still required: retail handler-table location proof and a runtime trace.
- Note: `validate_vm_opcodes.py` is synthetic; it cannot confirm these spans.

## Phase 20B save <-> field VM bridge (2026-12-18)

- `[Verified-local]` Save blocks start their payload at `0x0100` with an additive checksum at
  `0x1FFF` (WS-M section 6).
- `[Verified-local]` The live save block is staged at `[[0x800625A0]+0x32C]+0x4B94`, so a save
  offset `O` is readable in RAM at `staging + 0x4B94 + O`.
- `[Inferred-External]` The field VM addresses script variables through a u16-indexed memory
  array (port model: `FieldScriptVMGetVariableValue(index)` -> `g_FieldScriptMemory[index]`).
- `[Hypothesis]` If that array is serialized in the save payload at offset `X`, script variable
  `N` maps to save byte `X + 2N`.
- `[Unknown]` Retail `g_FieldScriptMemory` address and `X` are not proven. Lane C's duplicated
  `[v,v]` u16 word pairs are consistent with a u16 memory image but are not proof.
- Next: a DuckStation RAM dump taken while a script variable changes with the save menu open.

Phase 21B additions (`laneB_phase21_ram_xrefs.json`):
- `[Verified-local]` Overlay A code directly references the persistent save tables:
  `0x8009B22C` writes `0x8006ECF4`, `0x8009BE24` materializes `0x8006D8A0`, and `0x8009BE28`
  derives `0x8006DFAC` (= `0x8006D8A0 + 0x70C`). These sites sit in the `0x8009Bxxx` field-code
  region, i.e. the same address range as the documented field VM handlers.
- `[Heuristic]` This is the concrete save-state -> field-engine bridge: field code reads/writes
  the very RAM tables that Overlay C serializes into save payload `0x290` and `0x99C`.
- `[Unknown]` Which field VM variable indices map to which table entries remains open.

## Open questions
- `[Unknown]` Retail field VM table location and 0xFE dispatcher address.
- `[Unknown]` Exact operand widths for every opcode (only a heuristic model exists).
- `[Unknown]` Walkmesh/collision/actor-slot/camera ABI.
- `[Unknown]` Field-id -> container mapping table.
