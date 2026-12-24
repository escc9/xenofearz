# Xenogears Whitesheet Index (Authoritative)

Last updated: **2026-12-18** (Phase 18B refresh)

This index is the single source of truth for the **Xenogears** whitesheets under
`study/whitesheets/`. Other console/title whitesheets (`01_*.md` ... `22_*.md`, `deep/`) are
catalogued separately in `00_WHITESHEET_INDEX.md` and are not part of this list.

## Status model
- `not-started` - no evidence captured
- `discovery` - primary evidence collected, structure not complete
- `partial` - core sections populated with mixed confidence
- `verified` - claims checked against primary evidence and test vectors
- `blocked` - requires missing evidence (runtime trace, etc.)

## Evidence tags
- `[Verified-local]` - confirmed by local scripts against the read-only Disc1/Disc2 images.
- `[Inferred-External/Hypothesis]` - from local clone docs or external specs; not promoted.
- `[Heuristic]` - structural candidate with indirect support.
- `[Unknown]` - not proven; deliberately left unimplemented.

## Xenogears whitesheets

| ID | File | Scope | Maturity | Last updated | Verified evidence links |
|---|---|---|---|---|---|
| WS-A | `WS-A_boot_kernel.md` | Boot, EXE mapping, 7-slot module table, kernel ABI | `partial` | 2026-12-18 | `../xenogears/laneA_phase13_module_slots.json`, `../xenogears/laneA_exe_headers.json`, `../xenogears/PHASE15_LANEA_HANDOFF_2026-12-18.md` |
| WS-B | `WS-B_data_streaming.md` | Directory, LBA40 routing, LZSS, sector codec | `partial` | 2026-12-18 | `../xenogears/laneB_phase15_verification.json`, `../xenogears/PHASE13_LANEB_HANDOFF_2026-12-17.md` |
| WS-C | `WS-C_field_engine.md` | Field containers, sec5 script layout, field VM handoff | `partial` | 2026-12-18 | `../xenogears/laneB_phase18_static_disasm.json`, `../xenogears/laneA_phase18_field_9sec.json`, `../xenogears/laneB_phase20_save_struct_verified.json` |
| WS-D | `WS-D_onfoot_battle.md` | On-foot battle loop, commands, ATB model | `discovery` | 2026-12-18 | `../xenogears/laneB_phase18_static_disasm.json`, `../xenogears/PHASE14_LANEB_HANDOFF_2026-12-18.md` |
| WS-E | `WS-E_gear_battle.md` | Gear battle rules, fuel, charge, parts | `discovery` | 2026-12-18 | `../xenogears/laneB_phase18_static_disasm.json` |
| WS-F | `WS-F_progression_economy.md` | XP, leveling, equipment, shops, currency, playtime | `discovery` | 2026-12-18 | `../xenogears/laneB_phase13_remainder_catalog.json`, `../xenogears/laneB_phase18_static_disasm.json`, `../xenogears/laneB_phase20_save_struct_verified.json` |
| WS-G | `WS-G_world_navigation.md` | World map/nav, encounters, transitions | `discovery` | 2026-12-18 | `../xenogears/laneB_phase18_static_disasm.json` |
| WS-H | `WS-H_script_vm_opcodes.md` | Script VM tables, opcode encoding, operand widths, variable/save bridge | `partial` | 2026-12-18 | `../xenogears/laneB_phase18_static_disasm.json`, `../xenogears/laneB_phase19_field_vm_audit.json`, `../xenogears/laneB_phase20_save_struct_verified.json` |
| WS-I | `WS-I_rendering_camera.md` | 2D-in-3D composition, camera, animation | `discovery` | 2026-12-18 | `../xenogears/laneB_phase18_static_disasm.json` |
| WS-M | `WS-M_engine_systems_state_machines.md` | Engine systems, state machines, PPF3, save format, runtime capture, clean-room contracts | `partial` | 2026-12-18 | `../xenogears/laneB_phase18_ppf3_interop.json`, `../xenogears/laneB_phase18_static_disasm.json`, `../xenogears/laneB_phase19_save_state_trace.json`, `../xenogears/laneB_phase20_save_checksum.json`, `../xenogears/laneB_phase20_save_struct_verified.json`, `../xenogears/laneB_phase21_save_serializer.json`, `../xenogears/laneB_phase21_ram_xrefs.json`, `../xenogears/reauthoring_suite/playtest_pack/README_PLAYTEST_NOW.md` |

## Other Xenogears whitesheets (present, not part of the A-I/M refresh)
| ID | File | Scope | Maturity |
|---|---|---|---|
| WS-J | `WS-J_audio_system.md` | Streamed music/voice SFX, WDS/SEQ mapping | `discovery` |
| WS-K | `WS-K_save_load.md` | Save slots/state serialization/migration | `discovery` |
| WS-L | `WS-L_ui_flows.md` | Menus, party/gear management, battle UI | `discovery` |

## Notes
- `WS-M_engine_systems_state_machines.md` supersedes the old duplicated filename
  `WS-C_engine_systems_state_machines.md`; `WS-C` is now only the field engine sheet
  (`WS-C_field_engine.md`).
- No non-Xenogears whitesheet was modified or deleted in this refresh.
