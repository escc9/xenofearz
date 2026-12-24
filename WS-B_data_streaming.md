# WS-B - Data Streaming / Disc Directory / Container Access

## Status
- Maturity: `partial`
- Evidence: mixed (`Verified-local` / `Inferred-External` / `Heuristic` / `Unknown` per claim)
- Last updated: 2026-12-18
- Index: `00_XENOGEARS_WHITESHEET_INDEX.md`

## Scope
Covers: the PSX disc data-access contract evidenced by ROM structure and EXE code - SYSTEM.CNF
boot reference, hidden directory table (sectors 23-39), 7-byte directory entry layout,
sentinel/slot classes, LBA 40 group index, LZSS decompressor, sector codec, and a deterministic
C++17 streaming handoff (asset index + ring buffer + handle table).
Excludes: per-entry semantic filename map, container content roles, and emulator-specific CD
plugin behavior.

## Evidence
- `[Verified-local]` Disc sizes (locked baselines): Disc 1 BIN 718,738,272 B / 305,586 sectors;
  Disc 2 BIN 688,700,880 B / 292,815 sectors; both MODE2/2352.
- `[Verified-local]` Hidden directory: LBA 23 begins `DS01_XENOGEARS` / `DS02_XENOGEARS`;
  LBA 24-39 hold 32,768 bytes of 7-byte entries; LBA 40 holds 122 metadata bytes and 61 u16 of
  group index. Parsed counts Disc 1 4,152 / Disc 2 4,147 entries.
- `[Verified-local]` Hidden-directory loader `0x80028230` with `a2 = 0xFFFFFFFF`; it reads the
  embedded EXE snapshot `0x807..0x887D` (32,768 B table + 122 B metadata) rather than re-reading
  sectors 23-40 at runtime. The snapshot region is the only D1/D2 executable difference (WS-A).
- `[Verified-local]` LBA 40 index: 61 u16 in **9 `0xFFFF`-delimited groups**. Routing formula
  (Phase 13A/14B): `table_index = api + meta[sel] - 2`, `sel = 1` for group 0 else group.
  Disc 2 group base 18 vs Disc 1 23: a **+5 shift**, matching the 5 extra XA partitions on D1.
- `[Verified-local]` Inline LZSS decompressor `0x80032E88..0x80032F50`, with a second entry
  `0x80032EB4` (caller-supplied destination) used by the module executor `0x80019ACC`. There is no
  separate raw decompressor function, but the dual entry is real.
- `[Verified-local]` Audio size invariants (whole corpus): `wds` `size == u32@8 + u32@20`;
  `smds` `size == u32@8`; `seds` `size == align4(u32@8)` with a non-decreasing u16 table at 0x24.
- `[Verified-local]` Mode 2 Form 1 sector codec: EDC CRC-32 (poly `0xD8018001`) and ECC P/Q
  (GF(2^8), poly `0x11D`) reproduce real sectors byte-for-byte (20/20 gate, both discs).
- `[Verified-local]` Both discs end in zeroed expansion tails: Disc 1 LBA 291936-305585 and
  Disc 2 LBA 279165-292814 = **13,650 sectors each** (27,955,200 B payload headroom).
- `[Verified-local]` ISO9660 exposes only SYSTEM.CNF and the SLUS EXE; game payload lives in the
  hidden directory.

## Player-facing behavior
- `[Verified-local]` The game boots from SYSTEM.CNF to the SLUS EXE, then streams from the disc
  through its internal directory rather than visible ISO filenames.
- `[Inferred-External]` Content is loaded in chunks (field/battle/world/menu/movie) via CD reads
  into fixed buffers; overlays switch by mode.
- `[Heuristic]` Streaming is asynchronous-capable at the PSX level (`CdInit`/`CdRead` symbols),
  but ring-buffer scheduling needs a runtime trace.

## State model
`[Heuristic]` states:
- `BOOT` -> read SYSTEM.CNF / load EXE (verified boot path).
- `INIT_CD` -> `CdInit` called during init at `0x80031A40`.
- `LOAD_DIR` -> embedded snapshot `0x807..0x887D` parsed by `0x80028230`.
- `IDLE` -> no pending read.
- `READ_REQUEST` -> issue a sector read for entry LBA/size.
- `READ_WAIT` -> wait for CD completion/IRQ (`[Unknown]` exact protocol).
- `DECOMPRESS_COPY` -> optional LZSS into the target buffer (`0x80032E88` / `0x80032EB4`).
- `READY/ERROR` -> buffer ready or retry/error.

## Data model

### Disc / directory (`[Verified-local]`)
| Field | Type | Unit/Range | Default | Evidence | Notes |
|---|---|---:|---:|---|---|
| disc_id | ASCII[16] | sector 23 user[0..] | `DS01_XENOGEARS`/`DS02_XENOGEARS` | LBA 23 | verified |
| dir_table_sector_start | u32 | LBA | 24 | sector 23-39 layout | verified |
| dir_table_sector_count | u32 | sectors | 16 (24..39) | table parse | verified |
| entry_size | u32 | bytes | 7 | table parse | verified |
| entry.lba | u24_le | sectors | - | bytes 0-2 | verified |
| entry.size_or_sentinel | u32_le | bytes/flag | - | bytes 3-6 | verified |
| entry.type=file_or_stream | enum | size>0 and <0xFF000000 | - | decoded tables | inferred from values |
| entry.type=dir_or_container_marker | enum | size==0 && lba!=0 | - | marker rows | inferred |
| entry.type=sentinel_or_flag | enum | size>=0xFF000000 | - | 43 entries/disc | inferred |
| entry.type=empty_slot | enum | lba==0,size==0 | - | 378 entries/disc | verified |

### LBA 40 group index (`[Verified-local]` values / `[Heuristic]` group meaning)
- Disc 2 u16 head: `17 19 FFFF FFFF 419 FFFF FFFF FFFF FFFF FFFF FFFF FFFF 2608 2613 3376
  2766 2589 2601 2602 FFFF ... 15 1 14 ... 112 ... 3083 3087 3088 3092 3917 ... 3911 2921 3144
  4146 3076 2984 ... 41 47 ... 2`.
- 9 groups separated by `0xFFFF`; `0xFFFF` positions are invalid.
- `table_index = api + meta[sel] - 2`; group semantics remain `[Unknown]`.

### Audio size formulas (`[Verified-local]`)
| Family | Magic | Invariant |
|---|---|---|
| `wds` | `wds ` | `size == u32@8 + u32@20` |
| `smds` | `smds` | `size == u32@8` |
| `seds` | `seds` | `size == align4(u32@8)`, u16 prefix table @0x24 non-decreasing |

### Container TOC (`[Heuristic]`)
| Field | Type | Unit/Range | Evidence | Notes |
|---|---|---|---|---|
| toc.count | u32_le | 2..512 observed | container probes | inferred |
| toc.offset[i] | u32_le | byte offset in payload | probes | monotonically increasing |
| subchunk | bytes | offset[i]..offset[i+1] | samples | mixed types |

### Structural taxonomy (`[Heuristic]`, first-sector signature)
| Class | Disc1 | Disc2 | Notes |
|---|---:|---:|---|
| unknown | 3146 | 3146 | needs deeper decode |
| container_toc | 201 | 201 | u32 count + monotonic offsets |
| tim | 181 | 181 | `10 00 00 00` |
| wds | 153 | 153 | `wds ` signature |
| psx_module_header | 17 | 12 | XA false-positive class, superseded |
| zero | 27 | 27 | zero-filled |
| script_or_struct_table | 1 | 1 | small table-like header |
| system_cnf / psx_exe | 2 | 2 | anchors |

## Algorithms / formulas

### Directory entry decode (`[Verified-local]`)
```text
entry_offset = i * 7
lba  = b[0] | (b[1]<<8) | (b[2]<<16)            // u24_le
size = b[3] | (b[4]<<8) | (b[5]<<16) | (b[6]<<24) // u32_le
if lba==0 and size==0: empty_slot
else if size==0: dir_or_container_marker
else if size >= 0xFF000000: sentinel_or_flag
else: file_or_stream, sectors = ceil(size/2048)
```

### Hidden-dir routing (`[Verified-local]` formula / `[Heuristic]` group ownership)
```text
sel = 1 if group == 0 else group
table_index = api + meta[sel] - 2
```

### LZSS stream (`[Verified-local]` local decode, doc-corroborated)
- `u32_le decompressed_size` at +0, token stream at +4.
- Control byte: 8 tokens, LSB-first.
- bit=0: literal byte.
- bit=1: 2-byte back-reference `lo, hi`; `distance = lo | ((hi & 0x0F) << 8)`;
  `length = (hi >> 4) + 3`; bytewise overlapping copy.
- Entry points `0x80032E88` (allocates) and `0x80032EB4` (caller destination).

### LBA -> byte offset (`[Verified-local]`)
```text
byte_offset = lba * 2352
user_offset = byte_offset + 24
user_size   = 2048  (Form 1)
```

### Sector codec (`[Verified-local]`)
- EDC: CRC-32 poly `0xD8018001` over bytes `0x10..0x817`.
- ECC P/Q: GF(2^8) poly `0x11D`; the 4-byte MSF/mode header is zeroed during ECC and restored.
- Form 1 user data `0x18..0x817`, EDC `0x818`, ECC P `0x81C`, ECC Q `0x8C8`.

## Events / inputs / outputs
- Input: directory entry index, requested size/mode `[Inferred-External]`.
- Output: loaded buffer handle, bytes read, status `[Inferred-External]`.
- Side effects: CD seek/read, DMA copy, decompression `[Heuristic]`.

## Edge cases / quirks
- `[Verified-local]` Sectors 24-41 are a coverage "gap" because they hold the directory/system metadata itself; the tail is zero padding.
- `[Verified-local]` 13,650 zeroed tail sectors per disc (headroom, not content).
- `[Inferred]` Some entries have `size==0` with non-zero LBA (marker semantics).
- `[Unknown]` Exact sentinel bit meanings (`0xFFFFFFF6/FA/EF/...`).
- `[Superseded]` Earlier loader notes around `0x8004C6F8` and the `0x80033690` LZSS candidate are replaced by the `0x80028230` snapshot loader and the `0x80032E88`/`0x80032EB4` codec above.

## Deterministic C++17 implementation notes
```cpp
struct DiscDirEntry { uint32_t lba; uint32_t size_or_sentinel; uint8_t kind; };
struct AssetHandle { uint16_t id; uint16_t generation; };
struct ReadRequest { uint32_t entry_index; uint32_t dst_offset; uint32_t size_bytes; AssetHandle out; };
class FixedAssetIndex {
public:
  static constexpr uint32_t kMaxEntries = 4200;
  bool Init(const uint8_t* dirBytes, uint32_t byteCount);
  const DiscDirEntry* Get(uint32_t index) const;
private:
  DiscDirEntry entries_[kMaxEntries];
  uint32_t count_ = 0;
};
class StreamingRingBuffer {
public:
  bool Init(uint8_t* backing, uint32_t capacityBytes); // caller-owned
  bool PushSectors(const uint8_t* src, uint32_t bytes);
  uint32_t Pop(uint8_t* dst, uint32_t bytes);
private:
  uint8_t* buf_ = nullptr; uint32_t cap_ = 0; uint32_t head_ = 0; uint32_t tail_ = 0;
};
```
- No heap in the request/dispatch path; fixed arrays and caller-owned buffers.
- Reproduce the streaming contract, not the CD hardware: resolve `entry_index -> (lba,size)` and
  feed a deterministic queue processed in fixed time slices.
- Offline Python tools generate manifests; runtime only consumes derived indices.

## Validation plan
- Test vectors: decode known entries, sentinel classification, gap ranges.
- Trace points (future): `0x80031A40` CdInit; `0x80028230` hidden-dir loader;
  `0x80032E88`/`0x80032EB4` LZSS; `0x80019ACC` module executor.
- Pass criteria: decoded fields match the on-disc table byte-for-byte; no heap in the pipeline.

## Open questions
- `[Unknown]` Exact CdRead/CdControl call sites and async completion protocol.
- `[Unknown]` Sentinel bit meanings.
- `[Unknown]` Container content roles and semantic owners.
- `[Unknown]` Whether entry indices are globally addressed by script IDs.
