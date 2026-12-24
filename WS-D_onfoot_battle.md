# WS-D - On-foot Battle Core

## Status
- Maturity: `discovery`
- Evidence: `Inferred-External` + `Heuristic` + `Unknown` (no on-foot routine semantics proven)
- Last updated: 2026-12-18
- Cross-reference: `WS-M_engine_systems_state_machines.md`, `WS-H_script_vm_opcodes.md`
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
On-foot battle state machine, ATB/turn timing, command resolution, damage/status model,
deterministic C++17 handoff. Clean-room; no names/assets.

## Evidence
- `[Inferred-External]` Local decomp/recomp battle docs describe the encounter lifecycle,
  formations, combatant slots, turn/ATB flow, action resolution and status/damage phases.
- `[Verified-local]` `Battle` mode string exists in both EXEs (WS-A).
- `[Verified-local]` Overlay B (`4c15fd32`, base `0x8006FAF0`) holds **252 GTE (`cop2`) ops**
  and **177 `mult`/`multu`/`div`/`divu`** ops. Top GTE clusters: `0x80086BC4-0x800871AC` (65),
  `0x80099910-0x80099E04` (50), `0x80074B50-0x80074D80` (42), `0x80084A84-0x80084C38` (33).
- `[Verified-local]` Top GTE/math functions: `0x800867A0` (77 GTE), `0x800747E4` (42 GTE),
  `0x8008492C` (33 GTE), `0x80099BFC` (32 GTE, 13 mult, 5 div, 23 `jalr`).
- `[Heuristic]` These clusters are matrix/vector transform math (GTE + fixed-point
  scaling), consistent with 3D combatant/model rendering, **not** proven ATB or damage code.
- `[Unknown]` No on-foot vs Gear mode branch flag, ATB accumulator increment, or damage formula
  has been identified in MIPS.

## State model (`[Inferred-External]`, clean-room)
`INIT -> LOAD_FORMATION -> INTRO -> ATB_WAIT -> COMMAND_SELECT -> ACTION_RESOLVE ->
DAMAGE_APPLY -> STATUS_TICK -> CHECK_END -> RESULT/EXIT`

## Data model (proposed deterministic)
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| actor_hp | uint16 | >=0 | 0 | `[Inferred-External]` | clamped |
| actor_atb | uint16 | 0..MAX | 0 | `[Inferred-External]` | fixed-point tick |
| speed | uint16 | >0 | 1 | `[Inferred-External]` | scales ATB delta |
| command_id | uint8 | enum | 0 | `[Inferred-External]` | validated |
| status_mask | uint32 | bitmask | 0 | `[Inferred-External]` | deterministic tick order |

## Core formulas (clean-room placeholders; not ROM-verified)
- `ATB_next = min(MAX, ATB + speed * dt_tick)` `[Inferred-External]`
- `Damage = max(1, atk*atk_scale - def*def_scale)` (integer/fixed-point) `[Inferred-External]`
- `Hit = clamp(base_hit + acc - eva, min_hit, max_hit)` `[Inferred-External]`
- All numeric constants `[Unknown]` pending local verification.

## Deterministic C++17 handoff
- Fixed arrays for combatant slots; no heap.
- Fixed-point arithmetic (e.g., Q16) for ATB/damage; stable iteration order.
- `ResolveAction(state, cmd, rng)` is pure/deterministic given an RNG stream.

## Validation plan
- Synthetic math/ATB vectors in `test_vectors/battle_math_vectors.json` (synthetic only).
- Still required: identify the real ATB/damage routines from overlay B function clusters.

## Phase 21B xref bridge (2026-12-18)

- `[Verified-local]` Overlay B code references the persistent save tables:
  `0x8006EE54` at `0x80070E60`, `0x800733DC`, `0x8008A4F0`, `0x8008A634`, `0x8008B250`,
  `0x8008B364`, `0x8008B5C8`, `0x8008BBE8`, `0x8008BE4C`; and the save descriptor
  `0x8005945C` at `0x8007200C`, `0x80072054`, `0x80075B84`.
- `[Heuristic]` Battle code therefore consumes the same RAM image that is serialized to the
  save block (WS-M section 6), which is the concrete battle <-> save link.
- `[Unknown]` ATB, turn order, damage and mode-flag semantics are still unproven.

## Open questions
- `[Unknown]` Local battle dispatcher VA, state enum and ATB constants.
- `[Unknown]` On-foot combo/AP/deathblow state machine addresses.
- `[Unknown]` Real damage/hit/crit formulas.
- `[Unknown]` On-foot vs Gear mode flag.
