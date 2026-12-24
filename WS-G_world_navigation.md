# WS-G - World / Navigation

## Status
- Maturity: `discovery`
- Evidence: `Inferred-External` + `Heuristic` + `Unknown`
- Last updated: 2026-12-18
- Cross-reference: `WS-E_gear_battle.md`, `WS-M_engine_systems_state_machines.md`
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
World map traversal, encounter stepping, transitions to field/battle, vehicle states
(clean-room).

## Evidence
- `[Inferred-External]` Local docs describe world-map encounter scheduling/formation selection
  and return-to-field behavior.
- `[Verified-local]` Mode string `Worldmap` exists in both EXEs (WS-A).
- `[Verified-local]` Module setter calls in overlay B switch the active module to index
  `0`, `1`, `2` at `0x80071264`, `0x80071110`, `0x800711B8` respectively. These are concrete
  transition sites, but no site is proven to be a world-map enter/exit.
- `[Verified-local]` No world-map coordinate table, step counter or encounter routine is
  identified in MIPS. Overlay B is battle/mech-like by GTE density, not world-like.
- `[Unknown]` World-map actor/vehicle states and encounter constants.

## State model
`WORLD_TRAVEL -> STEP_COUNTER_TICK -> ENCOUNTER_ROLL -> BATTLE_TRANSITION -> RETURN_WORLD/FIELD`

## Data model
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| step_counter | uint16 | >=0 | 0 | `[Inferred-External]` | countdown |
| encounter_rate | uint16 | configurable | 0 | `[Unknown]` | |
| vehicle_mode | uint8 | enum | 0 | `[Unknown]` | |

## Deterministic C++17 handoff
- Fixed timestep movement/encounter counters; deterministic RNG injection.
- No heap; fixed transition queue.

## Validation plan
- Trace the three `set(0/1/2)` transition sites to determine which module each selects.
- Promote world-map fields only after a consumer proves them.

## Phase 21B status (2026-12-18)

- `[Verified-local]` The cross-module sweep of persistent save tables found **no** world-map
  specific consumer beyond the shared Overlay B battle/math code; the `set(0/1/2)` module
  transitions remain the only transition anchors.
- `[Unknown]` World coordinates, step counter and encounter selection are still unproven.

## Open questions
- `[Unknown]` Local world-map state addresses and encounter constants.
- `[Unknown]` Vehicle transition table.
- `[Unknown]` Which module index is the world map.
