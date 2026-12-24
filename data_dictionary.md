# Data Dictionary (Xenogears Whitesheets Evidence)

Date: 2026-12-14
Scope: verified/observed binary structures and constants from offline ROM/EXE analysis. No copyrighted names/text/assets.

## Constants / fields
| Name | Type | Value / Range | Evidence | Status |
|---|---|---|---|---|
| disc.sector_size_raw | u32 | 2352 | 00_staging_and_checksum_log.json | Verified |
| disc.user_data_offset | u32 | 24 | PSX MODE2 Form1 | Verified |
| disc.user_data_size | u32 | 2048 | PSX MODE2 Form1 | Verified |
| disc1.disc_id | ASCII | DS01_XENOGEARS | sector 23 | Verified |
| disc2.disc_id | ASCII | DS02_XENOGEARS | sector 23 | Verified |
| dir_table.start_lba | u32 | 24 | 40_lba_table_decode.py | Verified |
| dir_table.sector_count | u32 | 16 (24..39) | 40_lba_table_decode.py | Verified |
| dir_entry.size_bytes | u32 | 7 | 40_lba_table_decode.py | Verified |
| dir_entry.lba | u24_le | bytes 0-2 | lba_table_disc*.json | Verified |
| dir_entry.size_or_sentinel | u32_le | bytes 3-6 | lba_table_disc*.json | Verified |
| dir_entry.kind.empty | enum | lba==0 && size==0 | decode script | Verified |
| dir_entry.kind.dir_or_marker | enum | lba!=0 && size==0 | decode script | Inferred |
| dir_entry.kind.sentinel_or_flag | enum | size>=0xFF000000 | decode script | Inferred |
| dir_entry.kind.file_or_stream | enum | else | decode script | Inferred |
| sentinel.FFFFFFF6 | u32 | observed 17/disc | lba_table_disc*.json | Verified observed / semantics Unknown |
| sentinel.FFFFFFFA | u32 | observed 2/disc | lba_table_disc*.json | Verified observed / semantics Unknown |
| disc1.entry_count | u32 | 4152 | lba_table_disc1.json | Verified |
| disc2.entry_count | u32 | 4147 | lba_table_disc2.json | Verified |
| exe.load_address | u32 | 0x80010000 | PS-X header | Verified |
| exe.size | u32 | 0x4A000 | PS-X header | Verified |
| d1.system_cnf_lba | u24 | 108605 | anchor dump | Verified |
| d1.slus_lba | u24 | 108606 | anchor dump | Verified |
| d2.system_cnf_lba | u24 | 172917 | anchor dump | Verified |
| d2.slus_lba | u24 | 172918 | anchor dump | Verified |
| cdinit.string_va | ptr | 0x800194CC (both) | mips xref report | Verified |
| cdread.string_va | ptr | 0x80019744/5C/74 (both) | mips xref report | Verified |
| cdinit.callsite_va | ptr | 0x80031A40 (both) | disasm | Verified instruction |
| dir_loader.candidate_va | ptr | 0x8004C6F8/0x8004C708/0x8004CD8C | disasm | Hypothesis |
| container_toc.count | u32_le | 2..512 observed | container candidates | Inferred |
| container_toc.offset[i] | u32_le | monotonic offsets | samples | Inferred |

## Structs (evidence-backed)

### DirEntry7 (Verified)
```c
#pragma pack(push,1)
struct DirEntry7 {
  uint8_t  lba_le24[3];   // little-endian 24-bit LBA
  uint32_t size_u32_le;   // bytes or sentinel/flag
};
#pragma pack(pop)
```

### ContainerTocCandidate (Inferred)
```c
struct ContainerTocCandidate {
  uint32_t count;
  uint32_t offsets[count]; // monotonic, within payload
  // followed by subchunks
};
```

## VM opcode fields
Unknown (no verified VM jump table/opcode handlers recovered in this run).


## Phase 3 additions (2026-12-14)

| Symbol/Field | Type | Value/Layout | Evidence | Confidence |
|---|---|---|---|---|
| LZSS control bit order | bitfield | LSB-first bit0..bit7 | local decode + external doc | Verified-local |
| LZSS token bit0 | token | literal byte | local decode | Verified-local |
| LZSS token bit1 | token | backref: distance=`lo|((hi&0xF)<<8)`, length=`(hi>>4)+3` | local decode | Verified-local |
| LZSS stream header | struct | `u32_le target_size` then token stream | local decode idx28/47/field secs | Verified-local |
| PSX module sig | u32 | `0x80010160` (bytes 60 01 01 80) | local header read 29 entries | Verified-local |
| PSX module +0x04 | u32 | `0x00090000` constant (observed) | local header read | Verified-local |
| PSX module +0x10 | u32 | `0x00E00140` constant (observed) | local header read | Verified-local |
| Field container sizes table | u32[9] | at 0x10C | local container candidates | Verified-local |
| Field container offsets table | u32[9] | at 0x130 | local container candidates | Verified-local |
| Script row_count | u32 | at script+0x80 | local decode samples | Verified-local |
| Script bytecode_base | formula | `0x84 + row_count*0x40` | local decode samples | Verified-local |
| Encounter section | section idx | 6, decoded payload ~0x210 | local decode samples | Verified-local |
| VM opcode jump table | ptr/table | - | - | Unknown |
| Battle dispatcher/ATB/damage | routines | - | - | Unknown |
| LZ decompressor candidate | routine | RAM 0x80033690-0x80033750 (Disc1 EXE) | local disasm | Hypothesis/partial-Verified |


## Phase 4 additions (2026-12-16)

| Symbol/Field | Type | Value/Layout | Evidence | Confidence |
|---|---|---|---|---|
| Disc1 ISO files | metadata | /SYSTEM.CNF LBA 108605 size 67; /SLUS_006.64 LBA 108606 size 303104 | 14_xenogears_iso9660_index.py | Verified-local |
| Disc2 ISO files | metadata | /SYSTEM.CNF LBA 172917 size 67; /SLUS_006.69 LBA 172918 size 303104 | 14_xenogears_iso9660_index.py | Verified-local |
| XA submode bits | bitfield | DATA=0x08 AUDIO=0x04 VIDEO=0x02 EOF=0x80 RT=0x40 EOR=0x01 | sector scan | Verified-local/standard |
| Disc1 zero tail | sectors | start 291936, len 13650 | 15_xenogears_sector_map.py | Verified-local |
| Disc2 zero tail | sectors | start 279165, len 13650 | 15_xenogears_sector_map.py | Verified-local |
| Video-bit run count | count | D1 27018, D2 43091 (heuristic) | 16_xenogears_xa_str_scan.py | Heuristic |


## Phase 5 additions (2026-12-16)

| Symbol/Field | Type | Value/Layout | Evidence | Confidence |
|---|---|---|---|---|
| Disc1 ISO files (reconciled) | metadata | /SYSTEM.CNF LBA 108605 size 67; /SLUS_006.64 LBA 108606 size 303104 | disc1_disc_index.json / 18_xenogears_lba_extent_index.py | Verified-local |
| Disc2 ISO files (reconciled) | metadata | /SYSTEM.CNF LBA 172917 size 67; /SLUS_006.69 LBA 172918 size 303104 | disc2_disc_index.json / 18_xenogears_lba_extent_index.py | Verified-local |
| Hidden dir range | sectors | LBA 23 header + 24-39 table (7-byte entries) | lba_table_disc*.json / extent index | Verified-local |
| Disc1 zero tail | sectors | 291936-305585 (13650) | disc1_sector_summary.json | Verified-local |
| Disc2 zero tail | sectors | 279165-292814 (13650) | disc2_sector_summary.json | Verified-local |
| LZ routine candidate | code | RAM 0x80033690 EXE+0x23690; no direct EXE JAL/word/lui+lo ref found | _static_blockers_disc*.json | Verified-local (code), Unknown (caller/ABI) |
| jr-switch table | code/data | 0x80018E9C used at 0x80042010, index (state-1)<5 | trace_log + disasm | Verified-local |
| 0x80018E64 table | data | 154 entries / 29 unique targets; no direct ref found | _static_blockers_disc*.json | Heuristic/Unverified |
| CyberGrime Xenogears boot | tooling | HLE/no-preload stack overflow PC 0x8004B9AC @530000 instr; BIOS diverges 0x000000A4 | cybergrime_*_d1/d2.json | Verified-local (tooling) |


## Phase 6 additions (2026-12-16)

| Symbol/Field | Type | Value/Layout | Evidence | Confidence |
|---|---|---|---|---|
| D1 hidden file_or_stream form reconcile | summary | form1 3712, mixed 11, mixed_or_form2 5, n/a 424 | 20_xenogears_entry_form_reconcile.py | Heuristic |
| D2 hidden file_or_stream form reconcile | summary | form1 3712, mixed_or_form2 9, mixed 2, n/a 424 | 20_xenogears_entry_form_reconcile.py | Heuristic |
| psx_module_sig probe vs observed | caveat | D1 17 / D2 12 first-sector sigs mostly sampled as XA video/mixed streams | disc*_entry_form_reconcile.jsonl | Heuristic |
| CyberGrime generic flag | source patch | `--generic-psx`/`--profile-xenogears` forces no_preload + disables TXRT | psx_agent_runner.cpp (not rebuilt) | Verified-local (source edit) |


## Phase 8 additions (2026-12-16)

| Symbol/Field | Type | Value/Layout | Evidence | Confidence |
|---|---|---|---|---|
| 0x80041FA4 dispatch context | code | reads 0x800564B4/B8/BC/C9/D0; calls 0x80019964(a0=0x80018E60/0x80018E54); indexes 0x80018E9C by (state-1)<5 | _phase8_static_deep.json / disasm | Verified-local (structure) |
| 0x800564C9 | byte state/index | lbu used as index source; address in 0x8005 segment | _phase8_static_deep.json | Verified-local (use), Unknown (meaning) |
| 0x800564D0 table | ptr/index table | lw via v0 index from 0x800564C9 path | disasm 0x80041FD4.. | Verified-local (access), Unknown (layout) |
| 0x80023490 | handler | stores v1->4(s0), a0->16(s0), returns | disasm | Verified-local |
| 0x800234A0/0x800234AC | handler | mult v0*v1; sra 10 scaling pattern | disasm | Verified-local |
| 0x800248AC | handler | struct copy/bitfield merge (0x18/0x32/0x3C/0x40/0x74) | disasm | Verified-local |
| VHBSUPERBIOS handoff | tooling observation | PC stuck 0xBFC00284; CDROM ReadN 3885 sectors; no EXE handoff | cybergrime_vhb_d1.json | Verified-local (tooling) |


## Phase 9 additions (2026-12-16)

| Symbol/Field | Type | Value/Layout | Evidence | Confidence |
|---|---|---|---|---|
| 0x800564C9 writers | state byte | sb at 0x80042A40 (s0), 0x80042F84 (zero) | _phase8_static_deep.json / static scan | Verified-local (addresses), Unknown (meaning) |
| 0x80019964 | call target | JAL-called 56+ sites; used by dispatch context with a0=0x80018E60/0x80018E54 | disasm scan | Verified-local (callsites), Unknown (body/semantics) |
| u32 header 0x00001201 | container candidate | D1 968 / D2 443; size%2048==0; u32_1 often 0x1E00000/0x1D00000 | u32_size_header_subfamilies.json | Heuristic |
| u32 header 0x00000340 | container candidate | D1 700 / D2 193; non-2048 sizes; u32_2 often 0x380 | u32_size_header_subfamilies.json | Heuristic |
| Disc2 VHB no-handoff | tooling | same BIOS-loop signature as Disc1 | cybergrime_vhb_d2.json | Verified-local |
