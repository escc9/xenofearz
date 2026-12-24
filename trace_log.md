# Trace / Evidence Log (Xenogears US Disc1/2)

Date: 2026-12-14
Scope: offline static evidence from staged ROMs and extracted EXEs (no emulator trace this run).

## Sources (Verified)
- Staging/checksums: `study/xenogears_deconstruction/00_staging_and_checksum_log.json`
- EXE extracts: `study/xenogears_deconstruction/disc1_SLUS_006_64.exe.bin`, `disc2_SLUS_006_69.exe.bin` (303104 bytes each, load 0x80010000)
- Directory decode: `lba_table_disc1.json` (4152 entries), `lba_table_disc2.json` (4147 entries)
- Xref probe: `52_mips_xref_probe.py` -> `_mips_xref_report_disc1.json` / `_mips_xref_report_disc2.json`

## Verified anchors
| Item | Disc | EXE off | RAM VA | Evidence | Confidence |
|---|---|---:|---:|---|---|
| SYSTEM.CNF LBA const (108605) | D1 | 0x890 | 0x80010890 | bytes in EXE match `3D A8 01 00`; anchor dump | Verified |
| SLUS LBA const (108606) | D1 | 0x89E | 0x8001089E | bytes `3E A8 01 00` | Verified |
| Hidden table size/stride const (6/7/0x2A4) | D1 | 0x860-0x87F | 0x80010860+ | disasm window shows `addiu v1,zero,6/7`, `addiu a0,zero,0x2a4` | Verified (constants present) |
| SYSTEM.CNF LBA const (172917) | D2 | 0x86D | 0x8001086D | anchor dump | Verified |
| SLUS LBA const (172918) | D2 | 0x87B | 0x8001087B | anchor dump | Verified |
| CdInit string | D1/D2 | 0x94CC | 0x800194CC | ASCII string in EXE | Verified |
| CdRead strings | D1/D2 | 0x9744/0x975C/0x9774 | 0x80019744/0x8001975C/0x80019774 | ASCII strings in EXE | Verified |
| CdInit call (jal) | D1/D2 | 0x21A40 | 0x80031A40 | `jal 0x8001bfd8` in disasm window near CdInit ref context | Verified (call instruction) |
| Hidden-dir sector-23/24 immediates | D1 | 0x3C6F8/0x3C708 | 0x8004C6F8/0x8004C708 | `addiu t1,zero,23` then `addiu t1,zero,24` | Hypothesis (loader region) |
| Hidden-dir sector-23 immediate | D1 | 0x3CD8C | 0x8004CD8C | `addiu v1,zero,23` | Hypothesis |
| LBA table access pattern | D1 | 0x31338/0x31344 | 0x80041338/0x80041344 | `addi v1,v0,2180/2196` (0x884/0x894) | Hypothesis |

## Disassembly proofs (excerpt)
- `0x80031A40 [0x21A40] 0c006f7e  jal 0x8001bfd8` (CdInit-related init path; both discs) [Verified call instruction]
- `0x8004C6F8 [0x3C6F8] 24090017  addiu t1,zero,23` [Verified instruction; semantic Hypothesis]
- `0x8004C708 [0x3C708] 24090018  addiu t1,zero,24` [Verified instruction; semantic Hypothesis]
- `0x8004CD8C [0x3CD8C] 24030017  addiu v1,zero,23` [Verified instruction; semantic Hypothesis]

## Heuristic findings
- LZSS candidate immediates (0x0FEE/0x1000/0xFFF etc.): D1 80 candidates, D2 80 candidates. No verified decompression routine entrypoint confirmed. [Hypothesis]
- JR sites: D1 1317, D2 1290 (raw). Switch-like jr (non-ra with lw+sll/addu/lui context): 36 sampled in D1, many false positives/noise; no verified field VM jump table located. [Unknown]
- Mode strings present: `Field`, `Battle`, `Worldmap`, `Menu`, `Movie` in both EXEs; no verified dispatcher xref resolved by simple string xref. [Inferred presence / Unknown dispatch]

## Blockers / next evidence needed
- Emulator trace (PCSX-Redux) or deeper static disasm pass to confirm actual CdRead wrapper, hidden-table loader function bounds, decompression routine entry/ABI, field VM interpreter/jump table.
- Confirm sentinel bit semantics by tracing code that tests `0xFFxxxxxx` entry sizes.

## Phase 2B (2026-12-14) — loader/LZSS/overlay crack attempt (static-only)

### Milestone 1 extension
- Extended xref evidence review around CdInit call chain (`0x80031A40` -> `jal 0x8001bfd8`) and hidden-dir candidate immediates (`0x8004C6F8/0x8004C708/0x8004CD8C`).
- **Result:** callsite instruction verified; callee bodies/ABIs for hidden-table loader and CdRead wrapper not fully recovered by lightweight static scan. Candidate 23/24 region contains BIOS/Syscall-style dispatcher stubs (`jr t2` with small immediates) — semantic role unverified. [Hypothesis/Unknown]

### Milestone 2 (LZ probe)
- `53_lz_probe_and_verify.py` bounded peek (4096B read / 512B decode) over all entries.
- Disc1: unknown 1936, container_toc 955, non_file 424, compressed_candidate:lzss_12_4_lsb_fef0:structured_bytes 348, tim 181, wds 153, other small counts.
- Disc2: unknown 2101, container_toc 955, non_file 424, compressed_candidate:lzss_12_4_lsb_fef0:structured_bytes 230, tim 181, wds 153, other small counts.
- **No ROM-verified decompression routine/ABI found.** Decoder candidates are synthetic-sanity-tested only; structured-byte hits are heuristic and not promoted to Verified. [Hypothesis]

### Milestone 3 (overlay catalog)
- `54_overlay_catalog.py` (implemented as inline run) cataloged PSX module-signature entries (`60 01 01 80`): Disc1 17, Disc2 12. Bounded 64KB fingerprints recorded; header load/entry/text fields not confidently decoded (guesses null). `_overlay_catalog.json`.

### Milestone 4 (VM/battle xref)
- No verified field VM interpreter jump table or battle dispatcher/state machine recovered by static scan. WS-H remains discovery stub; WS-D/E created as evidence-gated stubs. [Unknown]


## Phase 3 (2026-12-14) ? doc-guided binary verification & whitesheet population

### LZSS format (Verified-local decode / Inferred-External doc)
- External doc (xenogears-recomp field format) described output-history LZSS: u32 target + control bits LSB-first (bit0 literal, bit1 backref), distance `lo|((hi&0xF)<<8)`, length `(hi>>4)+3`, overlapping copy. [Inferred-External]
- Local bounded decode verified this exact format on real Disc1 data:
  - idx28 (LBA 108884, size 2660, target 6594) -> OK (used 2655). [Verified-local]
  - idx47 (LBA 109174, size 4544, target 9058) -> OK. [Verified-local]
  - Field container idx614 sec5: decl 7508 tgt 7511 OK; sec6: tgt 530 OK (0x210 payload). [Verified-local]
  - Additional samples idx606/806/906/1004 all decoded section 0/5/6 OK. [Verified-local]
- Synthetic clean-room vectors added/validated (`lz_decode_vectors.json` / `validate_lz_decode.py`). 

### Overlay/module header
- 29 PSX module-signature entries (`60 01 01 80`) confirmed. Common words: +0x00 0x80010160, +0x04 0x00090000, +0x08 0x00000001, +0x10 0x00E00140 constant across observed entries. [Verified-local]
- No load/entry/BSS/text field mapping verified. [Unknown]

### Field VM
- Script section layout verified-local in sampled field-like containers: row_count @ +0x80, bytecode_base = 0x84 + row_count*0x40. [Verified-local]
- Opcode jump table / handler addresses / operand widths NOT verified locally (no disasm mapping/emulator trace). [Unknown]

### Battle
- No battle dispatcher/state machine/ATB/damage routine addresses verified locally. Heuristic token scan only. [Unknown]

### Sanitation
- Heuristic scan: 51 files scanned, 31 warnings (C pseudocode fences in our own docs / marker mentions in logs), 0 binary dump errors. [Verified-local scan result]


### LZ decompressor candidate (Phase 3 continuation)
- Disc1 SLUS EXE: candidate LZ routine at RAM 0x80033690-0x80033750 (EXE 0x23690-0x23750). [Verified-local disasm]
- Confirmed behavior: reads u32 decompressed size from source header, then LZ loop with 8-bit control (LSB-first), literal when bit==0, backref when bit==1; backref copies bytewise from `dst-distance` for `length` bytes (overlap-safe); returns original dst. [Verified-local control flow]
- ABI/entry semantics partially ambiguous (indirect pointer load at entry; no direct JAL caller found in EXE). Exact 2-byte distance/length register mapping needs emulator trace for full confidence. [Hypothesis]
- This supports WS-B format: u32 target size + LZ token stream. [Corroborates Verified-local decode]
- Disc2 SLUS has identical byte sequence for candidate routine at same address (0x80033690, 196 bytes). [Verified-local]
- No direct pointer/JAL xrefs found in EXE to 0x80033690; caller remains unknown (possible indirect). [Unknown]


## Phase 4 (2026-12-16) ? sector/content mapping + ISO index

### ISO9660 (Verified-local)
- Disc1: `/SYSTEM.CNF` LBA 108605 size 67; `/SLUS_006.64` LBA 108606 size 303104.
- Disc2: `/SYSTEM.CNF` LBA 172917 size 67; `/SLUS_006.69` LBA 172918 size 303104.
- Only 2 visible ISO files per disc; hidden Xenogears directory remains at LBA 23-39 (outside ISO descriptors).

### Sector map (Verified-local counts, heuristic classes)
- Disc1 total 305586 sectors: mode2 form1 292020/form2 13566; zero tail start 291936 (13650 sectors). Submode-class counts: xa_data 182761, xa_video_bit_set 94281, xa_adpcm_audio 13562, zero 14758, tim_header_candidate 223, psx_exe 1.
- Disc2 total 292815: form1 271207/form2 21608; zero tail start 279165 (13650). xa_video_bit_set 150486, xa_data 105777, xa_adpcm_audio 21604, zero 14739, tim_header_candidate 208, psx_exe 1.
- Caveat: `xa_video_bit_set` is submode-bit classification only (not proof of STR/MDEC/FMVs). TIM/module signatures are heuristic header candidates.

### XA/STR run scan (Heuristic)
- Disc1 27034 runs (video-bit 27018, audio 16), total 107843 sectors. Disc2 43107 runs (video-bit 43091, audio 16), total 172090 sectors.

### Hidden-entry probe (Heuristic)
- Disc1: u32_size_header_candidate 1978, other 1524, non_file 424, tim_candidate 181, zero 27, psx_module_sig 17, psx_exe 1.
- Disc2: other 2571, u32_size_header_candidate 931, non_file 424, tim_candidate 181, zero 27, psx_module_sig 12, psx_exe 1.

### Pointer table 0x80018E64 follow-up (Unverified / partially classified)
- 154-entry/29-unique-target table at 0x80018E64 remains unverified as VM opcode table. First entries point to small routines/epilogues near 0x80023490/0x80023498/0x800234A0/0x800234A4 (prologue/epilogue-like code observed; purpose unknown).
- No direct pointer ref to 0x80018E64 found in EXE by simple word/lui+imm scan. Nearby code at 0x80041FE4 references 0x80018E60 (adjacent) in a call context (jal 0x80019964) ? not a jump-table dispatch.
- Separate verified dispatch: 0x80042010 uses `jr v0` with jump table base 0x80018E9C (5 entries observed: 0x80023490,0x800234A0,0x800248AC,0x800248AC,0x800248AC,...) indexed by `(state-1)` when `state-1 < 5`; this is a state/switch dispatch (Unknown subsystem), not proven VM opcode dispatch.
- Needs emulator trace / deeper disasm for semantic labeling.


## Phase 5 (2026-12-16) - CyberGrime hybrid probe + static blockers

### CyberGrime harness probe (Verified-local, tooling limitation)
- Tool: `cybergrime/extracted_production_v1.1a_gammalanguage/cybergrime/psx_agent_runner.exe` (DQ4/DW7-oriented harness).
- Disc1 HLE/no-preload run: PASS_STATUS=CRASH, 530000 instr, VBlank 1, PC=0x8004B9AC (`jr ra` epilogue), $sp=0x800588D4, reason "STACK OVERFLOW". JSON: `study/xenogears/cybergrime_nopreload_d1.json` (same signature for default smoke and --bp-halt 0x80033690).
- BP probe: `--bp-halt 0x80033690` not hit before same crash (LZ routine not reached on this boot path).
- Real BIOS probe (`--no-preload --bios openbios.bin`): CRASH/DIVERGENCE at PC=0x000000A4 after 299741 instr, `DIVERGENCE: Branch to unmapped 0xFFFFFFD0`. JSON: `study/xenogears/cybergrime_bios_d1.json`.
- Disc2 no-preload: same early crash signature (`cybergrime_nopreload_d2.json`).
- Interpretation: current CyberGrime profile is not a valid Xenogears generic boot; not evidence about Xenogears game behavior.

### Deterministic LBA/extent reconciliation (Verified-local / Heuristic labels preserved)
- Added `study/scripts/18_xenogears_lba_extent_index.py` and outputs `study/xenogears/disc{1,2}_lba_extent_index.jsonl` + summaries.
- Reconciles hidden-dir entries (Verified-local), ISO extents (Verified-local), archive first-sector probe sigs (Heuristic), and sector tails.
- Extents for hidden file entries are recorded as form1/form2/2352 sector-count possibilities (Heuristic) to avoid conflating with actual XA/Form2 ownership.

### Static blocker scan (Verified-local code refs / Unknown semantics)
- Added `study/scripts/19_xenogears_static_blockers.py` and `study/xenogears_deconstruction/_static_blockers_disc{1,2}.json`.
- 0x80033690: no direct JAL/word/lui+lo refs found in SLUS EXE (same for D1/D2); caller likely indirect (jalr/register/table/overlay) or outside scanned EXE range. ABI/caller remains Unknown.
- 0x80018E9C: confirmed used by jr-switch dispatch at 0x80042010 (state-1 < 5) per prior disasm; table entries point to 0x80023490/0x800234A0/0x800248AC...
- 0x80018E64/0x80018E60: no direct refs found by same scan; semantics remain Unverified/Unknown.


## Phase 6 (2026-12-16) - form reconcile + CyberGrime profile patch

### CyberGrime Xenogears profile (source patch; not rebuilt)
- [Verified-local edit] `iso_toolkit.py`: fixed PVD detection (`\x01CD001` at sector start) and cmd_info to use `read_pvd()`; now reports Disc1 `PVD mode: mode2_2352`, Volume ID `XENOGEARS`, System ID `PLAYSTATION`.
- [Verified-local edit, not compiled] `psx_agent_runner.cpp`: added `--generic-psx` / `--profile-xenogears` flag which sets `generic_psx=true` and `no_preload=true`; TXRT HLE block gated behind `!generic_psx`. DQ4/DW7 HBD/thread-blob/CD-flag preloads already gated by `no_preload`; generic flag now forces that path. Build not run (MSVC not invoked per constraints).

### Per-hidden-entry sector-form reconciliation (Deterministic sampled; Heuristic ownership)
- Script: `study/scripts/20_xenogears_entry_form_reconcile.py` (samples sector headers/submode/kind at entry start/mid/end; no payload extraction).
- Disc1 (4152 hidden entries, 3728 file_or_stream): form1 3712, mixed 11, mixed_or_form2 5, n/a 424. Ownership: xa_data 3471, xa_data_mixed 213, zero 27, xa_video_bit_set_stream 5, mixed audio/video 11. Mismatch candidates 17.
- Disc2 (4147, 3723 file_or_stream): form1 3712, mixed_or_form2 9, mixed 2, n/a 424. Ownership: xa_data 3473, xa_data_mixed 211, zero 27, xa_video_bit_set_stream 9, mixed 2. Mismatch candidates 12.
- Key finding [Heuristic]: `psx_module_sig` first-sector probe hits (17 D1 / 12 D2) are mostly observed as video-bit/XA-stream sectors on sampled layout (mismatch candidates) ? first-sector signature alone was misleading; do not treat as verified module headers without deeper per-entry inspection.
- `u32_size_header_candidate` and `other` buckets are overwhelmingly form1 data-mode in sampled sectors (D1: 1978/1978 form1; D2: 931/931 form1; other also form1). This narrows form but not semantic type.

### Still blocked
- No SCPH BIOS image found in workspace (only openbios.bin and VHB zips). Real SCPH BIOS needed for deterministic runtime trace avoiding OpenBIOS divergence.
- 0x80033690 caller ABI unresolved (no direct EXE ref; no runtime trace). 0x80018E64/0x80018E9C semantics unresolved.

## Phase 7 (2026-12-16) - static v2 xref + Zark/VW Nexus inspection + hidden-bucket triage (single lane)

### Zark / VW Nexus / CyberGrime inspection (read-only)
- `zhark/` contains `zharkV1.1C.zip` (modules: causal_mapper, hypothesis_graph, orchestrator, state, strategy_synthesizer, verify, web_gatherer) plus older zips; extracted code not run. [Verified-local presence]
- `vwnexus/` contains `vw_nexusV1.1C.zip` with MCP/agent registry/session/telemetry DB files and WALs (nexus_state/metrics/telemetry/remote/sessions DBs present in zip; no extracted DBs found on disk). Corpus config inside zip targets `C:/LuxAura/VoidWalkers_Project/*` (DQ4/cybergrime paths), not this Xenogears workspace. [Verified-local presence/config]
- CyberGrime source has `--generic-psx` / `--profile-xenogears` flags and `--no-preload` gating in `psx_agent_runner.cpp` (lines ~156-168/719-801 observed). Not rebuilt (no MSVC). [Verified-local source inspection]

### Static blocker v2 (SLUS_006.64 / SLUS_006.69)
- Script: `study/scripts/21_xenogears_static_blockers_v2.py`; outputs `_static_blockers_v2_disc1.json`, `_static_blockers_v2_disc2.json`.
- `0x80033690` (LZ candidate): no direct JAL/J, no word-ptr, no lui+addiu/ori/addi/mem-offset ref, no lui+addiu+jalr, no nearby lui+addiu within 0x100, no raw word value in either EXE. D1/D2 identical negative result. [Verified-local]
- `0x80018E9C`: confirmed static use at `0x80042008/0x80042010` (`lui at,0x8002; addu at,at,v0; lw v0,-29028(at); jr v0`) in state-dispatch function around `0x80041FA4-0x800422FC`. Table entries: 0x80023490,0x800234A0,0x800248AC,0x800248AC,0x800248AC. [Verified-local structure]
- `0x80018E60`: loaded as arg `a0` at `0x80041FE0/0x80041FE4` before `jal 0x80019964`; adjacent to 0x80018E64 table. [Verified-local]
- `0x80018E64`: no direct static ref found by v2 scan (false-positive hi-window jr-ra hits in bootstrap rejected by context). Role remains Unknown. [Verified-local scan / Unknown semantics]

### PSX "module signature" candidates
- All 29 `psx_module_sig` probe candidates (17 D1 / 12 D2) reconcile as XA video-bit/mixed stream sectors (sampled form reconcile: mismatch_candidate). The `0x80010160` first word appears in XA-stream contexts; not verified PSX module headers. [Heuristic]

### Hidden-entry bucket triage (bounded, read-only)
- Output: `study/xenogears/hidden_entry_bucket_triage.json` (stdlib script inline, no extraction).
- `other`: D1 1524 (size bins <0x100=35, 0x100-0x800=147, 0x800-0x8000=658, 0x8000-0x100000=684; top first4 02000000/03000000/04000000/"wds "/"smds"). D2 2571 includes 1061 small 24-byte records whose first bytes are ASCII "It's CDMAKE Dummy !" (padding/dummy) plus same wds/smds/seds families. [Verified-local observation + Heuristic grouping]
- `u32_size_header_candidate`: D1 1978 dominated by first4 0x00001201 (968) and 0x00000340 (700); target/size ratio mostly <1 (1787) with minority 1.0-4.0+ (191). D2 931 similar (443/193, lt1=740). Structured headers but not proven LZSS/consumer. [Heuristic]
- Both buckets sampled as XA-data/form1 ownership in reconcile; no semantic owner proven. [Heuristic]

### Blockers still requiring real SCPH BIOS runtime trace
- 0x80033690 caller ABI/actual call path (static refs absent). [Unknown]
- 0x80018E64 table consumer/index source and semantics. [Unknown]
- 0x80042010/0x80018E9C state producer/handler semantics (structure only). [Unknown]
- Real module header inventory/loader refs. [Unknown]
- Field VM opcode dispatch/handlers/operand widths. [Unknown]
- Battle dispatcher/state machine/ATB/combo/damage/gear routines. [Unknown]
- Disc2 referenced-vs-orphan semantic graph (no on-disc missing authored content claim). [Unknown]


## Phase 8 (2026-12-16) - VHBSUPERBIOS probe + dispatch/handler static map

### VHBSUPERBIOS runtime probe (Verified-local tooling)
- BIOS: `vhbsuperbios/extracted_v11a/VHB_SUPER_BIOS_V1.1A-GammaLanguage/FRANKENSTEIN.BIOS` (524288 B). Harness: existing CyberGrime `psx_agent_runner.exe` (unmodified build) with `--no-preload --bios ...`.
- Disc1 2M-instr run: PASS_STATUS=COMPLETE, Crashed=false, PC stayed `0xBFC00284` (BIOS loop), VBlank=3, CDROM Init/GetTN/Setmode/Setloc/ReadN observed; `cdrom_sectors_read=3885`, `cdrom_cur_lba=3901`. No EXE handoff, no BIOS-call log entries. (`study/xenogears/cybergrime_vhb_d1.json`)
- Disc1 2M-instr BP run (`--bp-halt 0x80033690`): COMPLETE, BP not hit, same BIOS-loop PC. (`study/xenogears/cybergrime_vhb_bp_lz_d1.json`)
- Interpretation: [Verified-local] VHBSUPERBIOS avoids OpenBIOS divergence and exercises CDROM reads, but does not transfer control to Xenogears SLUS in this harness path. Not a game-behavior proof.

### Static deep scan (Verified-local)
- Script/output: `study/scripts` manual deep scan -> `study/xenogears_deconstruction/_phase8_static_deep.json`.
- 0x80033690: no lui(8003)+addiu/ori(3690) pair, no resolved static jalr target, no direct ref in EXE. Caller ABI remains Unknown.
- Dispatch context (both discs identical): 0x80041FA4 region reads globals `0x800564B4` (lw), `0x800564B8` (lbu/lw), `0x800564BC` (lw/sw), `0x800564C9` (lbu index), `0x800564D0` table (lw via index), calls `jal 0x80019964` with `a0=0x80018E60` / `0x80018E54` in setup paths; then dispatches by `(state-1)<5` through `0x80018E9C`.
- Handler targets (structure only): `0x80023490` stores args to struct (s0+0x04/+0x10) and returns; `0x800234A0`/`0x800234AC` contains scaled multiply/divide-by-1024 pattern (`mult`/`mflo`/`sra 10`); `0x800248AC` performs struct copy/bitfield merge (offsets 0x18/0x32/0x3C/0x40/0x74 etc.). Semantics Unknown.


## Phase 9 (2026-12-16) - rebuild attempt + Disc2 VHB + subfamily/static deepening

### Step 1 rebuild (blocked) [Verified-local]
- Attempted to locate C++ toolchain for `psx_agent_runner.exe` rebuild: no `cl.exe`/`g++`/`clang++` in PATH or common VS locations; only MSBuild 3.5 assembly found. Build not executed. Source patch remains in place (`--generic-psx/--profile-xenogears`, TXRT/no-preload gating; `iso_toolkit.py` PVD fix).

### Step 2 Disc2 VHB probe [Verified-local tooling]
- Disc2 + FRANKENSTEIN.BIOS + `--no-preload`: COMPLETE (2M instr), PC stuck `0xBFC00284`, CDROM Init/GetTN/Setmode/Setloc/ReadN, same no-handoff signature as Disc1. `study/xenogears/cybergrime_vhb_d2.json`.
- No SCPH handoff-capable BIOS found locally; OpenBIOS diverges (prior). 0x80033690 not hit.

### Step 3 static/bucket deepening [Verified-local/Heuristic]
- `0x80019964` is a JAL-called routine (56+ callsites in D1) used by dispatch context (a0=`0x80018E60/0x80018E54`) but bytes at target overlap string/data region in file view; clean function boundary/semantics not proven (Unknown).
- State globals around dispatch: `0x800564B4` written at 0x80041700 and read in setup; `0x800564B8/BC/C9` have small writer sets (e.g. 0x800564C9 sb at 0x80042A40/0x80042F84; reads across 0x80041xxx-0x80043xxx). Full producer/consumer semantics unknown.
- Strict `0x80010160` scan: 17 D1 / 12 D2 sector-start hits, all with XA audio/video/data submode bits set -> false-positive module signature class (Heuristic).
- `u32_size_header_candidate` subfamilies (`study/xenogears/u32_size_header_subfamilies.json`): `0x00001201` (D1 968 / D2 443, sizes 8192-555008, all %2048==0, common u32_1 0x1E00000/0x1D00000), `0x00000340` (D1 700 / D2 193, 5328-194260, mostly non-2048, common u32_2 0x380), remainder (D1 310 / D2 295). Semantics unknown.
