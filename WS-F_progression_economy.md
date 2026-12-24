# WS-F - Progression & Economy

## Status
- Maturity: `discovery`
- Evidence: `Inferred-External` + `Heuristic` + `Unknown`
- Last updated: 2026-12-18
- Cross-reference: `WS-M_engine_systems_state_machines.md` (save-state anchors)
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
XP/level curves, stat growth, equipment/slots, shop/inventory model. Clean-room.

## Evidence
- `[Inferred-External]` Local decomp/recomp docs indicate RPG progression systems exist.
- `[Heuristic]` Fixed-stride table candidates in the remainder catalog: **267 / 249** candidate
  entries (Disc 1 / Disc 2) and **126 per disc** in the Phase 14B scan, with stride histogram
  `4:28, 96:46, 40:15, 128:10, 64:9, 20:7, 32:4, 80:3, 12:2, 8:1, 24:1`. Strides are structural,
  not semantic proof.
- `[Verified-local]` Save/load code in overlay C builds a memory-card directory frame with the
  `BASLUS-00664` / `BASLUS-01160` filenames and the `"SC"` header magic (WS-M section 6), so
  progression data is serialized somewhere behind that path.
- `[Unknown]` No XP curve, stat-growth table, shop table or inventory cap is identified.

## State model
`EARN_XP -> LEVEL_CHECK -> APPLY_STAT_GROWTH -> UNLOCKS -> INVENTORY/EQUIP UPDATE`

## Data model
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| xp | uint32 | >=0 | 0 | `[Inferred-External]` | |
| level | uint8 | 1..99? | 1 | `[Unknown]` | range unverified |
| gold | uint32 | >=0 | 0 | `[Inferred-External]` | |
| equip_slots | fixed array | ids | empty | `[Unknown]` | |

## Formulas
No verified curves/constants. `[Unknown]`.

## Deterministic C++17 handoff
- Fixed-point or integer XP curves in data tables (no heap).
- `ApplyLevelUp(State&, rng)` deterministic; table-driven curves.

## Validation plan
- Correlate fixed-stride table candidates with runtime accesses in the menu/save code.
- Do not name a table (character, item, shop) until a consumer proves it.

## Phase 20B save-corpus progression evidence (2026-12-18)

Artifacts: `laneB_phase20_save_struct_verified.json`, `laneB_phase20_save_checksum.json`.

- `[Verified-local]` Playtime: u16 LE at save offset `0x1246` (the enclosing u32 LE at `0x1244`
  equals `value << 16` on 117/117). Values 28..2615, monotonic non-decreasing across the
  playthrough, median adjacent delta 17, max 128.
- `[Heuristic]` Units are minutes (2615 min ~= 43.6 h); seconds/frames are excluded by the
  delta magnitudes. No runtime confirmation yet.
- `[Heuristic]` Progress proxy: the 35 event-bitflag spans hold 15 set bits at the first save,
  763 at the Disc 2 start and 1148 at the endgame save; the count is non-decreasing except one
  backward step.
- `[Unknown]` XP, level, gold, inventory, character roster and Gear roster: no field is proven.
  Lane C's fixed-stride candidates are structural only.
- `[Unknown]` Primary story counter: no single u8/u16 equals a per-chapter index.

## Phase 21B serializer linkage (2026-12-18)

Artifacts: `laneB_phase21_save_serializer.json`, `laneB_phase21_ram_xrefs.json`.

- `[Verified-local]` Overlay C builder `0x801E4A28` copies the persistent image into the save
  payload. Two indexed record tables are part of it:
  - `0x8006D8A0` -> payload `0x290`, 11 records x `0xA4` bytes (loop `0x801E4A44..0x801E4AAC`);
  - `0x8006DFAC` -> payload `0x99C`, 20 records x `0x34` bytes (loop `0x801E4AC4..0x801E4B90`).
- `[Heuristic]` 299 (respectively 79) u16 fields of those tables increase monotonically across
  the 117-save corpus, which is the expected shape for character/stat rosters. Record
  identities (character, Gear, enemy, item) are **not** proven.
- `[Verified-local]` Playtime source is `0x8006F076` (save `0x1246`); Map ID source is
  `0x8006D716` (save `0x0106`); Disc flag source is `0x8006F12C` (save `0x12D8`).
- `[Unknown]` Gold, inventory and XP curves are still not identified.

## Open questions
- `[Unknown]` XP curve/table location.
- `[Unknown]` Stat growth formula/constants.
- `[Unknown]` Equipment slot layout and inventory caps.
- `[Unknown]` Which fixed-stride candidate (if any) is a progression table.
