# WS-J ? Audio System

## Status
- Maturity: `discovery`
- Evidence: `Inferred-External` / `Unknown`
- Last updated: 2026-12-14

## Scope
Streaming/voice allocation model (WDS/SEQ/SPU concepts) mapped cleanly to modern C++17/LARIMA-style pipeline. No assets.

## Evidence
- External docs mention WDS/SEQ audio resources and SPU-related behavior. [Inferred-External]
- Local: WDS-like signatures seen in taxonomy; no audio driver ABI verified. [Verified-local signature class / Unknown ABI]

## State model
`LOAD_SOUND_BANK -> PLAY_SEQ -> ALLOC_VOICE -> UPDATE_TICK -> STOP/FADE`.

## Data model
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| voice_slot | fixed array | 0..N-1 | free | Inferred-External | |
| seq_state | struct | - | stopped | Inferred-External | |
| volume/pan | uint8/uint16 | range | 0 | Unknown | |

## Deterministic C++17 handoff
- Fixed voice pool; deterministic voice stealing rule.
- Tick-based sequencer update with integer timing.
- Abstract backend interface (no platform heap in hot path).

## Open questions
- [Unknown] local audio driver entrypoints and voice limits.
- [Unknown] SEQ/WDS exact container mapping on local discs.
