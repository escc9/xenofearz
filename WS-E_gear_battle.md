# WS-E - Gear Battle Core

## Status
- Maturity: `discovery`
- Evidence: `Inferred-External` + `Heuristic` + `Unknown`
- Last updated: 2026-12-18
- Cross-reference: `WS-D_onfoot_battle.md`, `WS-M_engine_systems_state_machines.md`
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
Gear/mech battle mode: fuel/charge/action economy, mode dispatch vs on-foot, deterministic
C++17 handoff. Clean-room.

## Evidence
- `[Inferred-External]` Local battle docs indicate Gear-specific combat (fuel, charge levels,
  mech commands) as a separate behavior domain from on-foot combat.
- `[Verified-local]` Overlay B is the most GTE-dense module (252 `cop2`), with a 65-op GTE
  cluster at `0x80086BC4-0x800871AC` and a `mult`-rich function at `0x80099BFC`
  (13 mult / 5 div / 23 `jalr`). Candidate mech transform/scale math `[Heuristic]`.
- `[Verified-local]` Backward loops with GTE work and fixed-point decrements exist, e.g. in
  `0x800867A0` (loop `0x800876D4 -> 0x80086B14`, 753-insn span, 77 GTE, decrements -8192,
  -14328, -384, -96) and `0x800747E4` (42 GTE, -1 counter).
- `[Heuristic]` Fixed-point constants such as 8192 / 14328 are scale factors, not proven fuel or
  charge values.
- `[Unknown]` No fuel decrement/charge loop, Gear command table or Gear-vs-on-foot branch is
  proven.

## State model (`[Inferred-External]`, clean-room)
`INIT_GEAR -> SELECT -> CHARGE/FUEL_CHECK -> ACTION_RESOLVE -> DAMAGE/FUEL_APPLY -> END_CHECK`

## Data model (proposed deterministic)
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| gear_hp | uint16 | >=0 | 0 | `[Inferred-External]` | |
| fuel | uint16 | >=0 | 0 | `[Inferred-External]` | consumed by actions |
| attack_level | uint8 | small enum | 0 | `[Inferred-External]` | charge level |
| part_ids | fixed array | ids | - | `[Inferred-External]` | no heap |

## Core formulas (placeholders; not ROM-verified)
- `Fuel_next = max(0, Fuel - action_cost(level))` `[Inferred-External]`
- `Charge_level = min(max_level, Charge_level + charge_gain)` `[Inferred-External]`
- Damage scaling by attack level/fuel state: constants `[Unknown]`.

## Deterministic C++17 handoff
- Same fixed combat-slot framework as WS-D with a Gear-mode component.
- Fixed-point costs/scaling; no dynamic allocation.

## Validation plan
- Locate the Gear battle overlay path and its command table by cross-referencing the module
  setter transitions `set(0/1/2)` at `0x80071110` / `0x800711B8` / `0x80071264`.
- Only after a runtime trace or stronger static proof, promote fuel/charge formulas.

## Phase 21B xref bridge (2026-12-18)

- `[Verified-local]` Overlay B (shared by on-foot and Gear code) references `0x8006EE54`
  (persistent save table) at 9 sites and the save descriptor `0x8005945C` at 3 sites
  (`laneB_phase21_ram_xrefs.json`).
- `[Heuristic]` Gear/battle stats are therefore backed by the same RAM image the save
  serializer copies; fuel/charge fields remain unidentified.
- `[Unknown]` Gear/on-foot branch flag and fuel semantics.

## Open questions
- `[Unknown]` Gear/on-foot mode dispatch branch in local binaries.
- `[Unknown]` Fuel/charge constants and routines.
- `[Unknown]` Gear deathblow/special command addresses.
