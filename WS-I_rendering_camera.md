# WS-I - Rendering / Camera (Clean-room)

## Status
- Maturity: `discovery`
- Evidence: `Verified-local` (GTE/math anchors) + `Inferred-External` + `Unknown`
- Last updated: 2026-12-18
- Cross-reference: `WS-D_onfoot_battle.md`, `WS-M_engine_systems_state_machines.md`
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
Field/battle/world rendering model: camera, 2D sprites in a 3D world, depth sorting, projection
handoff to modern C++17/UDHX concepts.

## Evidence
- `[Verified-local]` GTE (`cop2`) density: overlay A 76, overlay B **252**, overlay C 0.
- `[Verified-local]` Overlay B GTE clusters: `0x80086BC4-0x800871AC` (65),
  `0x80099910-0x80099E04` (50), `0x80074B50-0x80074D80` (42), `0x80084A84-0x80084C38` (33).
  The named Phase 13A anchor `0x80086AF0` is `addu a0, a0, v0` inside the `0x800867A0`
  GTE-heavy function.
- `[Verified-local]` Backward GTE loops with fixed-point decrements (e.g. `0x800867A0`:
  77 GTE, -8192/-14328/-384/-96; `0x8008492C`: 33 GTE, -14328) are consistent with
  matrix/vector projection math.
- `[Inferred-External]` Local docs describe PSX-style field/battle rendering, sprite/model
  animation and camera interpolation globals (`g_Scene.worldToScreenMatrix`, `sceneScrZ`).
- `[Unknown]` No rendering routine ABI, camera interpolation state or ordering rule is proven
  from MIPS.

## State model
`LOAD_SCENE_ASSETS -> BUILD_DRAW_LIST -> TRANSFORM/PROJECT -> SORT -> SUBMIT`

## Data model
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| camera_pos/rot | fixed-point vec | world units | 0 | `[Inferred-External]` | |
| projection params | fixed/int | - | - | `[Unknown]` | |
| draw_item | struct | fixed array | - | design | no heap |

## Deterministic C++17 handoff
- Deterministic transform order; fixed-point math option for parity tests.
- Fixed-capacity draw list/ring; stable sort with explicit tie-breaker.
- Map PSX ordering-table behavior to a deterministic command buffer for UDHX.

## Validation plan
- Use the GTE cluster addresses as ROM-anchored anchors for a future disassembly of
  `RTPT/RTPS/MVMVA` sequences.
- Keep camera field names `[Unknown]` until a consumer proves them.

## Open questions
- `[Unknown]` Local camera/projection routine addresses and constants.
- `[Unknown]` Sprite ordering rules in field/battle binaries.
- `[Unknown]` Which GTE cluster is projection vs model transform.
