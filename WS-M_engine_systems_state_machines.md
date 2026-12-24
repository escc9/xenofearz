# WS-M - Engine Systems & State Machines (Clean-Room Contracts)

**Status:** review draft, clean-room. Derived only from locally verified artifacts and evidence-tagged
findings listed under each system. No copied code, no game names, dialogue, art or audio.
**Last updated:** 2026-12-18 - Index: `00_XENOGEARS_WHITESHEET_INDEX.md`
**Target style:** deterministic, zero-heap C++17 for runtime/engine; interfaces are sketches, not
compiled code. `[Verified-local]` = proven by local scripts/binaries; `[Heuristic]` = structural
candidate; `[Unknown]` = not proven and deliberately left unimplemented.

---

## 1. System inventory

| System | Evidence | Rewrite status |
|---|---|---|
| Boot/module state machine (7 slots) | `[Verified-local]` table `0x8001808C`, executor `0x80019ACC`, setter `0x8001996C` | interface + contract ready |
| Resident script VM dispatch (123 entries / 17 handlers) | `[Verified-local]` table `0x800186E0`, dispatch `0x80024A64`, stride table `0x8004FC40` | dispatch + span contract ready; identified as the sprite animation-script VM `[Inferred-External]`; semantics `[Unknown]` |
| Field script VM (256 primary + 227 extended) | `[Inferred-External]` port handler bodies; `[Heuristic]` 82.8% sec5 routine-start alignment | width-aware walker only; retail table location `[Unknown]` |
| Hidden directory + LBA 40 index | `[Verified-local]` 7-byte entries, 122-byte index list | parser ready |
| `0x1201` descriptor + `0x340` container + chunk archive | `[Verified-local]` 694 map rows (525 D1-only + 169 shared); 239 shared chunk pairs span LBA40 3381-3916; `0x340` offset slots | structural parser ready; semantics `[Unknown]` |
| Audio families (`wds`/`smds`/`seds`) | `[Verified-local]` magic + size fields | header parser ready |
| LZSS codec | `[Verified-local]` format, 13/13 round-trip | codec ready |
| Mode 2 Form 1 sector codec | `[Verified-local]` 20/20 real sectors | codec ready |
| Persistent game state / save | `[Verified-local]` BASLUS refs and card-directory builder `0x801C65F4`; struct `[Unknown]` | opaque handle only |
| Battle / Gear / World systems | `[Heuristic]` GTE/math density + concrete overlay B clusters; roles `[Unknown]` | not rewritten (`[Unknown]`) |
| PPF v3.0 patch format | `[Verified-local]` independent verifier 15/15 checks | interop contract proven |

---

## 2. Module state machine (7 slots)

**Verified:** descriptor = 16 bytes `{f0 entry, f1, f2, f3 flag}`; 7 valid slots ending at
`0x800180FB`. Executor reads index `0x80018088`, descriptor `base + index*16`, optionally clears
`[f1,f2)` when `f3 != 0`, decompresses through the LZ entry with destination `0x8006FAF0`, flushes
cache, then calls `f0`. Setter writes the index and frees the previous module buffer.

```cpp
// module_state_machine.hpp - clean-room interface sketch (zero heap)
namespace xeno {
struct ModuleSlot { uint32_t entry, bss_begin, bss_end; uint8_t flags; };
enum class ModuleStatus : uint8_t { Ok, BadIndex, BadBounds, Busy, UnknownMode };
constexpr unsigned kModuleSlots = 7;

class ModuleState {
public:
  constexpr explicit ModuleState(ModuleSlot const (&slots)[kModuleSlots]) noexcept
      : slots_(slots) {}
  ModuleStatus select(unsigned index) noexcept;  // setter contract
  ModuleStatus execute(unsigned index) noexcept; // executor contract
  unsigned current() const noexcept { return current_; }
private:
  ModuleSlot const (&slots_)[kModuleSlots];
  unsigned current_ = 6;   // observed main-init target; role Unknown
  bool busy_ = false;
};
} // namespace xeno
```

**Review decisions:** slot-to-subsystem role names are `[Unknown]`; do not label slots
Title/Field/Battle/World/Menu/Minigame/Movie until a runtime trace proves them.

---

## 3. Script VM dispatch

**Verified:** the resident dispatcher at `0x80024A64` loads table base `0x800186E0`, indexes by
opcode, and jumps. 123 entries resolve to only 17 unique handlers, all inside the SLUS image. The
default handler advances the stream pointer `100(s1)` by `D_8004FC40[opcode]`; dedicated handlers
override that span (e.g. `0xBE` consumes 3 bytes where the table says 2). Operand spans are proven;
handler semantics are not.

**Identity correction (`[Inferred-External]`, Phase 18B):** local decomp-port documentation
identifies this interpreter as the **sprite animation-script VM**, not the field script VM. The
field script VM is a separate 483-handler interpreter (256 primary + 227 extended behind `0xFE`)
whose runtime table anchors (`0x800AE2A0` / `0x800AE6A0` per the local symbol map) are not
resolvable in overlay A under the verified load base. See WS-H.

```cpp
namespace xeno {
struct VmOp { uint32_t handler; uint8_t operand_bytes; }; // 0xFF = unknown
enum class VmStatus : uint8_t { Ok, Halt, UnknownOpcodeWidth, BadPc, BadStream };
class VmInterpreter {
public:
  constexpr VmInterpreter(VmOp const* table, unsigned count) noexcept
      : table_(table), count_(count) {}
  // Returns UnknownOpcodeWidth instead of guessing until operand_bytes is proven.
  VmStatus step(uint8_t const*& pc, uint8_t const* end) noexcept;
private:
  VmOp const* table_;
  unsigned count_;
};
}
```

**Review decisions:** command naming (story/map/battle/party) is `[Unknown]`; only equal-length
in-place edits are safe today.

---

## 4. Disc structures

### 4.1 Hidden directory + LBA 40
Entries are 7 bytes `{u24 lba, u32 size}` terminated by `{0xFFFFFF,0}`. Classification:
`empty (0,0)`, `marker (size 0, lba != 0)`, `sentinel (size >= 0xFF000000)`, else file/stream.
LBA 40 holds 61 u16 values; 28 non-`0xFFFF` values form an index list over hidden entries (D1 = D2 + 5
for 26/28 positions).

```cpp
struct DirEntry { uint32_t lba, size; };
enum class DirStatus : uint8_t { Ok, NoTerminator, Capacity };
DirStatus scan_dir(uint8_t const* table, size_t bytes,
                   DirEntry* out, size_t cap, size_t& count) noexcept;
```

### 4.2 `0x1201` / `0x340` / chunk
- `0x1201` descriptors are followed by a sibling at `lba + size/2048` (99.9% D1, 99.8% D2).
- `0x340` containers begin with `[u32 offset][u32 flag]` slots; `u32@0` is always `0x340` and slots
  point to TIM/LZ sub-resources in samples.
- Chunk archives are `[count][count+1 offsets]` (959 per disc), with a 239/720 paired split.

All three parse structurally; their content roles are `[Unknown]`.

### 4.3 Audio
`wds `: `size == u32@8 + u32@20` (153/153). `smds`: `size == u32@8` (106/106).
`seds`: `size == align4(u32@8)` (46/46), u16 offset table at `0x24`.

---

## 5. Codecs

### 5.1 LZSS
`u32 target`, then LSB-first control bits: `0` = literal, `1` = 2-byte backref
(`distance = lo | ((hi & 0xF) << 8)`, `length = (hi >> 4) + 3`, overlap allowed).

```cpp
struct LzResult { size_t written; bool ok; };
LzResult lz_decompress(uint8_t const* src, size_t src_size,
                       uint8_t* dst, size_t dst_capacity) noexcept;
```

### 5.2 Mode 2 Form 1 sector
2352 bytes: sync, MSF BCD + mode 2, 8-byte subheader, 2048 user, EDC (poly `0xD8018001` over
`0x10..0x817`), ECC P/Q (GF(2^8), poly `0x11D`, 4-byte header zeroed during ECC).

```cpp
bool verify_mode2_form1(uint8_t const* raw2352, uint32_t expect_lba) noexcept;
void build_mode2_form1(uint8_t* raw2352, uint32_t lba, uint8_t const* user2048,
                       uint8_t file, uint8_t channel, uint8_t submode) noexcept;
```

---

## 6. Persistent state / save

### 6.1 Card block layout `[Verified-local]`

From Lane C's 117 aligned saves plus Phase 20B binary proof
(`laneB_phase20_save_checksum.json`, `laneB_phase20_save_struct_verified.json`):

| Offset | Field | Tag |
|---|---|---|
| `0x0000` | `SC` magic (`0x53 0x43`) | `[Verified-local]` |
| `0x0002` | u8 icon-frame flag: `0x11` on **117/117** = one 128-byte frame | `[Verified-local]` |
| `0x0003` | u8 block count: `1` on 117/117 | `[Verified-local]` |
| `0x0004..0x0043` | 64-byte Shift-JIS title | `[Verified-local]` |
| `0x0060..0x007F` | 16 x u16 icon CLUT | `[Verified-local]` |
| `0x0080..0x00FF` | icon frame (identical across all 117 saves) | `[Verified-local]` |
| `0x0100..0x1FFE` | **game payload**, `0x1EFF` bytes | `[Verified-local]` |
| `0x1FFF` | u8 additive checksum | `[Verified-local]` |

The payload starts at `0x0100`, not `0x0200`: `0x80..0xFF` is a constant icon frame while
`0x100..0x17F` varies per save, and both Overlay C checksum loops use exactly `0x1EFF`
iterations starting at `+0x100`.

### 6.2 Checksum `[Verified-local]`

```text
sum = 0
for i in 0..0x1EFE: sum += block[0x100 + i]
block[0x1FFF] = sum & 0xFF          # generation
verify: (sum & 0xFF) == block[0x1FFF]
```

- Seed 0, no complement, no polynomial, no byte order (8-bit), stored at `0x1FFF`.
- Generation loop `0x801CC424..0x801CC44C` (0x1F00-byte payload buffer, store at `+0x1EFF`).
- Verification loop `0x801CB6F0..0x801CB720` (read `+0x100..`, compare at `+0x1FFF`).
- **Corpus gate: 117/117 exact matches.**

### 6.3 Field map (`[Verified-local]` offsets / `[Heuristic]` meanings)

| Save offset | Candidate | Evidence | Tag |
|---|---|---|---|
| `0x0105..0x010F` | Party-slot cluster (values 0..8 / 0xFF) | 117-save consistency | `[Heuristic]` |
| `0x0106` / `0x010C` | Map-ID candidate (u16, 0..627, equal 117/117) | duplicated pair | `[Heuristic]` |
| `0x0108` / `0x010E` | Second map candidate (u16, 0..632, equal 117/117) | duplicated pair | `[Heuristic]` |
| `0x1234` | Story/progress counter candidate (u16) | monotonic, 0.979 corr | `[Heuristic]` |
| `0x1244` / `0x1246` | Playtime: u32 LE (`== value<<16`) / u16 LE | monotonic 117/117, 28..2615 | `[Verified-local]` offset, `[Heuristic]` minutes |
| `0x12D8` | Disc flag (0 on Disc 1 x98, 1 on Disc 2 x19) | clean split at "Shot Down!" | `[Heuristic]` |
| 35 spans | Event bitflags (272 bytes) | bits only flip 0->1 (1 backward step) | `[Heuristic]` |
| `0x1FFF` | Checksum | binary loop + 117/117 | `[Verified-local]` |

`[Unknown]`: character/roster/Gear arrays, gold, inventory, spawn point, the primary story
counter and the disc-flag consumer. No field is named without evidence.

### 6.4 RAM staging map `[Verified-local]`

- Block base = `[[0x800625A0]+0x32C] + 0x4B94`; save offset `O` maps to `staging + 0x4B94 + O`.
- Builder `0x801C65F4`, sole caller `0x801C6AA8` (call `0x801C6D28`).
- `0x800625A0` is a resident kernel global (32 EXE refs, 1,683 overlay-C refs, 0 in A/B).
- `[Unknown]` No `B0:32/34/35` card open/read/write sequence was statically proven; the only
  `0xB0` immediates are kernel/syscall plumbing around `0x800404xx`.

### 6.4b Payload builder copy segments `[Verified-local]`

Overlay C `0x801E4A28(payload)` assembles the `0x1F00`-byte payload from the persistent
RAM image. Eight segments cover **0x1E84 bytes (7,812)**:

| Source RAM | Save payload | Size | Mechanism |
|---|---:|---:|---|
| `0x8006D634` | `+0x0024` | `0xD0` | loop |
| `0x8006D710` | `+0x0100` | `0x190` | loop |
| `0x8006D8A0` | `+0x0290` | `0xB0C` | indexed loop, stride `0xA4`, 11 records |
| `0x8006DFAC` | `+0x099C` | `0x410` | indexed loop, stride `0x34`, 20 records |
| `0x8006EC7C` | `+0x0E4C` | `0x70` | loop |
| `0x8006ECF4` | `+0x0EC4` | `0x160` | loop |
| `0x8006EE54` | `+0x1024` | `0x100` | loop |
| `0x8006EF54` | `+0x1124` | `0xA38` | memcpy (`jal 0x8003F968`) |

Party-preview fields are written by `0x801CBA4C` into payload `+0x04/+0x0A/+0x10/+0x13/+0x16/
+0x19/+0x1C` from tables `0x8006D8EC` (stride `0x4C`, actor-id indexed) and `0x8006D8F0/
0x8006D8F2/0x8006D902/0x8006D903`.

Concrete save -> RAM provenance: Map ID `0x0106` <- `0x8006D716`, Playtime `0x1246` <-
`0x8006F076`, Disc flag `0x12D8` <- `0x8006F12C`. `[Heuristic]` the 11-record `0xA4` table is a
character roster (299 monotonic u16 fields across the corpus) and the 20-record `0x34` table a
second roster (79 monotonic fields); identities are not proven.

`[Verified-local]` cross-module references to these tables: Overlay A `0x8009B22C`
(writes `0x8006ECF4`), `0x8009BE24` (`0x8006D8A0`), `0x8009BE28` (`0x8006DFAC`); Overlay B
`0x80070E60`, `0x800733DC`, `0x8008A4F0`, `0x8008A634`, `0x8008B250`, `0x8008B364`,
`0x8008B5C8`, `0x8008BBE8`, `0x8008BE4C` (`0x8006EE54`) and `0x8007200C/0x80072054/0x80075B84`
(`0x8005945C`); resident EXE `0x8001AD54` (`0x8006D634`).

### 6.5 Clean-room model

```cpp
struct SaveBlockHeader {       // 0x100 bytes, verified offsets only
  uint8_t sc[2];               // "SC"
  uint8_t iconFrames;          // 0x11 = one frame
  uint8_t blockCount;
  uint8_t titleSjis[64];
  // 0x44..0xFF: icon CLUT + frame (opaque)
};

class SaveState {
public:
  bool parse(uint8_t const* block, size_t n) noexcept;   // 8 KiB block
  bool checksumValid() const noexcept;                    // sum(0x100..0x1FFE) & 0xFF == [0x1FFF]
  bool serialize(uint8_t* dst, size_t cap) const noexcept;
  uint16_t playtimeMinutes() const noexcept;              // 0x1246 (heuristic units)
  uint16_t mapIdCandidate() const noexcept;               // 0x0106 (heuristic)
private:
  static constexpr size_t kBlock = 0x2000;
  uint8_t storage_[kBlock];
};
```

---

## 7. Battle / Gear / World

`[Verified-local]` overlay B (`4c15fd32` @ `0x8006FAF0`) has 252 GTE (`cop2`) and 177
`mult`/`div` ops. Top GTE clusters: `0x80086BC4-0x800871AC` (65), `0x80099910-0x80099E04` (50),
`0x80074B50-0x80074D80` (42), `0x80084A84-0x80084C38` (33). Top functions: `0x800867A0`
(77 GTE), `0x800747E4` (42), `0x8008492C` (33), `0x80099BFC` (32 GTE / 13 mult / 5 div / 23
`jalr`). Module setter transitions: `set(1)` @ `0x80071110`, `set(2)` @ `0x800711B8`,
`set(0)` @ `0x80071264`. `[Heuristic]` these are transform/math clusters, not proven ATB,
fuel or damage code. No state machine is rewritten: `[Unknown]`. ATB, combo, Gear and enemy AI
names are out of scope until runtime evidence exists. World-map routines remain `[Unknown]`.

---

## 8. Non-destructive reauthoring pipeline

```
project_manifest.json
   -> apply mutations (entry injection, EXE state patch, table patch)
   -> hidden table + LBA 40 snapshot sync into SLUS at 0x804..0x887D
   -> re-frame changed sectors (Mode2 Form1)
   -> .xpatch (sparse) + PPF v3.0
   -> VirtualPatchedDisc: 8 invariants (codec, headers, parity, overlaps,
      LZ payloads, container structure, directory validity, master hash)
```

Verified end-to-end on a Disc 2 three-mutation PoC: 91 changed sectors, 214,032-byte xpatch,
8/8 invariants, zero full-ISO clone.

**PPF v3.0 interop proof (Phase 18B, `[Verified-local]`):** the emitted PoC patch now follows the
validated profile - magic `PPF30`, method `0x02`, 50-byte ASCII description, image type `0x01`
(BIN/RAW), blockcheck flag `0x01` with the 1,024-byte validation block read from the master at
byte offset `0x9320` (LBA 16 PVD), undo flag `0x00`, records `{u64_le offset, u8 length 1..255,
payload}`, EOF marker `0x1E` with zero trailing garbage. An independent stdlib-only verifier
(`ppf3_independent_verify.py`, zero shared code with the rebuilder) reports **15/15 checks**:
910 records / 214,032 patched bytes / 91 patched sectors, PPF-applied sectors byte-identical to
the `.xpatch` 91/91, Mode 2 Form 1 sync/MSF/EDC/ECC 91/91, EXE snapshot parity, master SHA
unchanged. Audit: `laneB_phase18_ppf3_interop.json`.

---

## 9. Review checklist

1. Confirm slot-role naming stays `[Unknown]` until a runtime trace.
2. Confirm VM operand widths before enabling branch insertion.
3. Confirm `0x340` flag semantics and `0x1201` descriptor fields.
4. Confirm save-state field map via the BASLUS serializer trace.
5. PPF v3.0 interoperability: **confirmed** by the independent spec verifier (15/15, Phase 18B).

---

## 10. Phase 18B static disassembly results (2026-12-18)

Artifact: `study/xenogears/laneB_phase18_static_disasm.json`; script
`study/scripts/37_laneB_static_vm_save_battle.py` (Python stdlib, `python -B`, all decodes in RAM).

### 10.1 Resident VM width table `[Verified-local]`
- Dispatcher `0x80024A64`, table `0x800186E0` (123 entries / 17 handlers), stride table
  `0x8004FC40` (SHA-256 `f329de9c...9326c0a`).
- Per-opcode width classes: **113 table-driven, 4 yield, 6 conditional, 1 fixed override
  (`0xBE = 3`), 2 relative jumps (`0xE1`,`0xD4`), 1 relative call (`0xE2`), 1 computed jump
  (`0x85`)**.
- `[Inferred-External]` identity: sprite animation-script VM; the field script VM is separate.

### 10.2 Field VM anchors
- `[Inferred-External]` primary/extended table runtime anchors `0x800AE2A0` / `0x800AE6A0`
  (local decomp-port symbol map). `[Unknown]` They do not resolve to pointer tables in
  overlay A under the internally verified load base `0x8006FAF0` (MIPS code there).
- `[Verified-local]` Overlay A: 23 contiguous pointer runs (largest 479/174/159/133/108) and
  54 `jr`-reg dispatch sites with resolved tables and `sltiu` bounds.
- `[Inferred-External]` + `[Heuristic]` Width model (256 primary + 227 extended) from handler
  bodies: sec5 routine-start alignment **82.8%** (Disc 1) / **84.9%** (Disc 2), versus
  **0.78%** / **0.62%** for the animation stride table.

### 10.3 sec5 script walk `[Verified-local]` layout
- 40 real 9-section field containers walked (20 per disc): `row_count @ 0x80`,
  `bytecode_base = 0x84 + row_count*0x40`, routine u16 rows at `0x84`.
- 2,506 routine starts (Disc 1) / 3,310 (Disc 2).
- `[Unknown]` Remaining misalignment is attributed to unproven per-opcode widths and branch
  semantics, not to the container layout.

### 10.4 Save-state anchors `[Verified-local]` addresses / `[Heuristic]` buffers
- `BASLUS-00664 @ 0x801C5028`, `BASLUS-01160 @ 0x801C5038`; refs at `0x801C6670`,
  `0x801C66C4` in the card-directory builder `0x801C65F4`.
- Directory/icon staging at `[[0x800625A0]+0x32C] + 0x4B94/0x4BF4/0x4C14/0x501C`.
- `[Unknown]` Persistent game-state struct base/size and all field names.

### 10.5 Battle / Gear / World `[Verified-local]` anchors
- Overlay B: 252 GTE, 177 mult/div; clusters `0x80086BC4` (65), `0x80099910` (50),
  `0x80074B50` (42), `0x80084A84` (33); `set(1)` @ `0x80071110`, `set(2)` @ `0x800711B8`,
  `set(0)` @ `0x80071264`.
- `[Heuristic]` Transform/math clusters only. `[Unknown]` ATB, fuel/charge, damage and
  world-map semantics.

---

## 11. Runtime capture toolkit (Phase 19B)

`reauthoring_suite/runtime_capture/` turns live DuckStation playthroughs into verified facts:
- `duckstation_ram_analyzer.py` (stdlib only):
  - `--inspect <ram.bin>` reads the module index, 7-slot table, the
    `0x800625A0 -> +0x32C -> +0x4B94` chain, SHA-256 fingerprints of the resident overlays vs
    the known 3 overlays + 20 raw sub-modules, the `0x80062580..0x80062620` window and the
    `0x800564B8/BC/C9` state flags.
  - `--diff <before> <after> [--range] [--delta N] [--changed-bits|--u16|--u32]` emits exact
    changed regions with VA/offset/before/after and a structured report.
  - `--selftest` proves both modes deterministically in RAM: **pass** (inspect, diff, delta).
  - Accepts raw 2 MiB RAM or a `.sav` with stdlib-decodable compression; zstd `.sav` files are
    refused with an export instruction (no fabricated parse).
- `DUCKSTATION_PLAYTEST_GUIDE.md`: scratch-copy PPF test procedure, the 6-point watchlist and
  the four 30-second RAM-dump pairs (title->field, map door, Memory Cube save, battle/Gear).
- `[Unknown]` until dumps arrive: Story-Arc window, Map ID, Save struct fields, Battle/Gear
  state offsets.

