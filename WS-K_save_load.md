# WS-K ? Save / Load State

## Status
- Maturity: `discovery`
- Evidence: `Inferred-External` / `Unknown`
- Last updated: 2026-12-14

## Scope
Persistent game state snapshot schema, save slots/checksum model (clean-room).

## Evidence
- External docs indicate persistent flags/counters and save-state handling; local save format not verified. [Inferred-External/Unknown]

## Data model (proposed clean-room snapshot)
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| story_flags | bitset/array | fixed | 0 | Inferred-External | |
| party_stats | fixed array | - | - | Inferred-External | |
| inventory | fixed array | - | - | Inferred-External | |
| world_state | struct | - | - | Inferred-External | |
| checksum | uint16/32 | - | - | Unknown | |

## Deterministic C++17 handoff
- Versioned binary snapshot (`struct SaveBlobV1`) with explicit endianness and fixed sizes.
- No pointers; all IDs/indexes.

## Open questions
- [Unknown] actual save slot layout/checksum algorithm in local binary.
