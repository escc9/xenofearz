# WS-H - Script VM / Opcode Tables

## Status
- Maturity: `partial`
- Evidence: `Verified-local` (resident VM mechanics) + `Inferred-External` (field VM widths) +
  `Heuristic` (data corroboration) + `Unknown` (semantics)
- Last updated: 2026-12-18
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
Two distinct script interpreters, their dispatch tables, opcode encoding and operand widths.
No original opcode names are treated as authoritative ABI; semantics stay `[Unknown]` unless
proven. Clean-room.

## Evidence
- `[Verified-local]` Resident dispatcher at `0x80024A64`:
  `lui v0,0x8002; addiu v0,-31008` (= `0x800186E0`); `sll v1,v1,2; addu; lw v0; jr v0`.
- `[Verified-local]` `0x800186E0` has **123 entries** mapping to **17 unique handlers**, all
  inside the SLUS image.
- `[Verified-local]` Opcode stride table `D_8004FC40` (256 bytes, SHA-256
  `f329de9c682e328cd9ca4718972691f3bb716046f2f57803c3a24e9b19326c0a`) is read by the default
  handler (`lui 0x8005; addiu -0x3C0`) and added to the stream pointer `100(s1)`.
- `[Verified-local]` The dispatcher main loop `0x8002490C` fetches `op = [100(s1)]`,
  sets `s0 = pc+1`, and for `0x80 <= op <= 0xFA` dispatches through the 123-way table
  (`(op-0x80) < 123`); `0xFB..0xFF` fall to the default handler.
- `[Inferred-External]` Local decomp-port documentation identifies this as the **sprite
  animation-script VM** (`func_800248D4` stride table `D_8004FC40`), a different interpreter
  from the field script VM. The field VM is 483 handlers (256 primary + 227 extended, `0xFE`).
- `[Inferred-External]` Field VM handler-table runtime anchors from the decomp-port symbol map:
  `g_FieldScriptVMHandlers = 0x800AE2A0` (0x400 B), `g_FieldScriptVMHandlers2 = 0x800AE6A0`
  (0x38C B).
- `[Unknown]` Those anchors do not resolve to pointer tables in overlay A at the verified
  load base `0x8006FAF0` (the bytes are MIPS code), so the retail field VM table is not
  locally located.
- `[Inferred-External]` Field VM encoding: opcode byte then u16 LE arguments at odd offsets
  (`ip+1`, `ip+3`, ...). Example from local port docs: `07 12 24` = opcode 7, actor 0x12,
  routine 0x24.
- `[Heuristic]` sec5 routine-start alignment on Disc 1 (20 sections, 2,506 routine starts):
  **82.8%** with the field-VM width model vs **0.78%** with the resident animation-VM stride
  table. This strongly indicates sec5 is field-VM bytecode, not animation bytecode.
- `[Verified-local]` Full handler disassemblies and per-opcode rows:
  `study/xenogears/laneB_phase18_static_disasm.json`.

## Interpreter A - resident animation-script VM (`[Verified-local]` mechanics)
- Dispatch: `0x80024A64`; table `0x800186E0` (123 entries); stride table `0x8004FC40`.
- Stream pointer: working PC in `s0`, committed through `100(s1)`.
- 17 unique handlers. Width classes (opcode ranges, table width -> effective span):

| Range | Table width | Span | Class |
|---|---:|---:|---|
| `0x80-0x82` | 1 | 1 | yield (no direct PC advance) |
| `0x83-0x84` | 1 | 1 | table |
| `0x85` | 1 | - | computed jump (`[Unknown]` span) |
| `0x86-0x87` | 1 | 1 | conditional |
| `0x88-0x8D` | 1 | 1 | table |
| `0x8E` | 1 | 1 | yield |
| `0x8F-0x97` | 1 | 1 | table |
| `0x98` | 1 | 1 | conditional |
| `0x99-0x9F` | 1 | 1 | table |
| `0xA0-0xA6` | 2 | 2 | table |
| `0xA7` | 2 | 2 | conditional |
| `0xA8-0xBD` | 2 | 2 | table |
| `0xBE` | 2 | **3** | fixed override (handler consumes 3 bytes) |
| `0xBF-0xC7` | 2 | 2 | table |
| `0xC8-0xD3` | 3 | 3 | table |
| `0xD4` | 3 | 3 | relative jump (`pc + s16@pc+1`) |
| `0xD5-0xE0` | 3 | 3 | table |
| `0xE1` | 3 | 3 | relative jump |
| `0xE2` | 3 | 3 | relative call (return `pc+3`) |
| `0xE3` | 3 | 3 | table |
| `0xE4` | 3 | 3 | conditional |
| `0xE5-0xF0` | 3 | 3 | table |
| `0xF1-0xF9` | 4 | 4 | table |
| `0xFA` | 4 | 4 | conditional |
| `0xFB-0xFF` | 4 | 4 | table (default handler) |

- `[Unknown]` Handler side effects (flags, actor state, camera, audio) are not named.
- `[Verified-local]` `0xBE` is the one opcode whose dedicated handler provably consumes more
  bytes than `D_8004FC40[0xBE]` (= 2) - a naive stride walk desynchronizes there.

## Interpreter B - field script VM (`[Inferred-External]` + `[Heuristic]`)
- Primary 256 handlers + 227 extended (`0xFE` prefix); sub-opcode read as an unsigned byte.
- Arguments are u16 LE at odd offsets; widths are handler-specific (3, 5, 8, 13, ... bytes).
- Width model source: local decomp-port handler bodies (read-only), embedded in
  `reauthoring_suite/state_engine/xeno_story_script_compiler.py`.
- `[Unknown]` Every opcode's semantics; only the *data layout* is corroborated.
- `[Unknown]` 0xFE extended-prefix dispatcher address in the retail image.
- Refusal policy: an opcode with no proven width is represented as `0xFF` and the walker stops
  rather than guessing (`WIDTH_UNKNOWN`).

## Opcode table (locally verified rows only)
| Opcode | Evidence | Finding |
|---:|---|---|
| anim `0xBE` | `[Verified-local]` | dedicated handler consumes 3 bytes; stride table says 2 |
| anim `0xE1`,`0xD4` | `[Verified-local]` | 2-byte signed relative jump |
| anim `0xE2` | `[Verified-local]` | 2-byte relative call, return `pc+3` |
| anim `0x80-0x82`,`0x8E` | `[Verified-local]` | yield-style handlers (no direct PC advance) |
| field all | `[Unknown]` | semantics not proven; widths only `[Inferred-External]` |

## Test vectors
- `test_vectors/vm_opcode_vectors.json` / `validate_vm_opcodes.py` validate a clean-room mini-VM
  control-flow model (synthetic), not retail bytecode.
- Phase 18B round-trip: `xeno_story_script_compiler.py selftest` walks real sec5 with exact
  reassembly (SHA-256 equal) and reports coverage/stop reasons.

## Phase 19B retail field-VM hunt and sec5 boundary audit (2026-12-18)

Artifacts: `laneB_phase19_field_vm_audit.json` (script `39_laneB_field_vm_and_save_trace.py`).

### Field-VM dispatcher hunt
- `[Verified-local]` Overlay A: 54 `jr`-reg dispatchers; **25** have a nearby `0xFE`/`0xFF`/`0x100`
  prefix-style check and **34** read bytes at small offsets (`0x00..0x40`, VM-slot-like).
- `[Unknown]` No 256-entry or 227-entry handler table exists at `0x800AE2A0` / `0x800AE6A0` under
  any tested base (`0x8006FAEC`, `0x8006FAF0`, `0x80070000`, `0x800B0000`); the bytes there are
  MIPS code and never fall inside a pointer run.
- `[Unknown]` A register-tracked scan of the resident EXE and overlays A/B/C found **zero**
  references to either anchor address.
- `[Unknown]` Across the 20 raw MIPS sub-modules (candidate V_base from the registry) the
  longest self-pointer run is 154 (the SLUS EXE itself); no module contains a 483-entry table.
- Verdict: the retail field-VM table is **not present as a static pointer array** in the
  extracted images. It is likely built at runtime in BSS or lives in an unextracted module.

### sec5 routine-boundary audit (40 real containers, 5,776 routine pairs)
- `[Heuristic]` Baseline field-VM width model: **90.0%** of routine pairs land exactly on the
  next start or terminate cleanly (5,196 exact + 5 terminated, 575 overshoots).
- `[Heuristic]` Strict one-pass boundary cap (>= 10 agreeing boundaries, >= 80% mode):
  **94.6%**.
- `[Heuristic]` Iterative boundary cap converges to **98.7%** after 5 passes (152 corrections),
  reaching the > 98% target. Because the corrections cascade, they are recorded in the audit
  JSON but are **not** promoted into the compiler's default width table.
- Top baseline offenders (overshoots / model width / observed boundary gaps):
  `0xA7` (194 / 7 / 2 x157), `0x10` (95 / 13 / 12 x60), `0x0C` (66 / 7 / 1 x41),
  `0x80` (56 / 5 / 2 x48), `0x02` (32 / 8 / 3 x19), `0x03` (26 / 4 / 3 x24).
- `[Unknown]` Whether an offender is a genuinely shorter opcode or a routine-table entry that is
  a mid-routine label; no single width was promoted without independent proof.

## Phase 20B variable/save bridge (2026-12-18)

- `[Inferred-External]` Field VM variable handlers read/write a u16-indexed memory array
  (`g_FieldScriptMemory`) and can set/clear bits (`FieldScriptVMHandlerVariableSetBit`,
  `...UnsetBit`), which is the same mechanism as the 35 event-bitflag spans found in the save
  corpus `[Heuristic]`.
- `[Unknown]` The retail array address and its save-payload offset are unproven; see WS-C
  "Phase 20B save <-> field VM bridge".
- `[Verified-local]` The save block is a 0x2000-byte PS1 card block with payload `0x100..0x1FFE`
  and an 8-bit additive checksum at `0x1FFF` (117/117).

## Phase 21B save/VM bridge update (2026-12-18)

- `[Verified-local]` Overlay A field code at `0x8009B22C`, `0x8009BE24` and `0x8009BE28`
  references the persistent save tables `0x8006ECF4`, `0x8006D8A0` and `0x8006DFAC` that
  Overlay C serializes into save payload `0x290` / `0x99C` (WS-C, WS-M section 6.4b).
- `[Unknown]` The retail field VM handler table still does not resolve at `0x800AE2A0` /
  `0x800AE6A0`; the save-table xrefs are the first concrete link between field code and
  serialized state.

## Open questions
- `[Unknown]` Retail field VM table/0xFE dispatcher locations.
- `[Unknown]` Operand width and semantics for most field opcodes.
- `[Unknown]` Exact wait/yield frame unit and stack depth.
- `[Unknown]` Animation-VM semantics beyond the verified stride/span mechanics.
