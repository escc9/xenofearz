# WS-XX ? <System Name>

## Status
- Maturity: `not-started|evidence-gathering|draft|verified`
- Evidence: `Verified|Inferred|Hypothesis|Unknown` (per subsection)
- Last updated: YYYY-MM-DD

## Scope
What this system covers / excludes.

## Evidence
- ROM/disc: (LBA, entry index, size)
- EXE: (offset/RAM address, function)
- Trace: (emulator, breakpoint/watchpoint, observed behavior)
- Scripts/tools: (path)

## Player-facing behavior
Describe observable behavior only. No original game text/assets.

## State model
States, transitions, timers, ownership. (Diagram optional.)

## Data model
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---|---|---|---|

## Algorithms / formulas
Pseudocode or equations. Use integer/fixed-point where relevant.

## Events / inputs / outputs
Triggers, commands, messages, side effects.

## Edge cases / quirks
Only evidenced quirks.

## Deterministic C++17 implementation notes
- No heap allocation in tick/frame hot path.
- Fixed-width types, explicit bounds, deterministic ordering.
- Suggested interfaces/structs (original names).

## Validation plan
- Test vectors:
- Trace points:
- Pass criteria:

## Open questions
- 
