# WS-L ? UI / Menu Flows

## Status
- Maturity: `discovery`
- Evidence: `Inferred-External` / `Unknown`
- Last updated: 2026-12-14

## Scope
Menu state graph, input routing, textbox/menu flow (mechanics only).

## Evidence
- External docs reference menu systems and field menu transitions; local menu state machine not verified. [Inferred-External/Unknown]

## State model
`IDLE -> MENU_OPEN -> SUBMENU_NAV -> CONFIRM/CANCEL -> APPLY -> CLOSE`.

## Deterministic C++17 handoff
- Explicit menu stack (fixed capacity), deterministic cursor movement.
- UI reads sim state via immutable snapshot; commands applied on confirm tick.

## Open questions
- [Unknown] local menu dispatch/state addresses and data tables.
