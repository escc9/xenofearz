import json, pathlib
# Clean-room decoder for documented Xenogears output-history LZSS (synthetic-validated).
# Control bits LSB-first (bit0..bit7): bit=0 => literal byte, bit=1 => backref (2 bytes)
# backref: distance = lo | ((hi & 0xF) << 8); length = (hi >> 4) + 3; copy bytewise from out-distance (overlap allowed)
# Format source: [Inferred-External] xenogears-recomp docs/field/02-resource-and-script-formats.md
# Local corroboration: [Verified-local decode] Disc1 idx28/idx47 decode to declared target sizes with this format.
def lzss_xeno_output_history(src, target_size):
    out=bytearray(); si=0; control=0; bits_left=0; n=len(src)
    while len(out) < target_size and si < n:
        if bits_left == 0:
            if si >= n: break
            control = src[si]; si += 1; bits_left = 8
        bit = control & 1; control >>= 1; bits_left -= 1
        if bit == 0:
            # literal
            if si >= n: break
            out.append(src[si]); si += 1
        else:
            # back-reference
            if si + 1 > n: break
            lo = src[si]; hi = src[si+1]; si += 2
            distance = lo | ((hi & 0x0F) << 8)
            length = (hi >> 4) + 3
            if distance == 0: raise ValueError('bad distance 0')
            for _ in range(length):
                if len(out) >= target_size: break
                src_pos = len(out) - distance
                if src_pos < 0: raise ValueError('oob backref')
                out.append(out[src_pos])
    return bytes(out)

v=json.loads((pathlib.Path(__file__).parent/'lz_decode_vectors.json').read_text())
for c in v['cases']:
    got=lzss_xeno_output_history(bytes.fromhex(c['encoded_hex']), c['target_size'])
    assert got.hex()==c['expected_hex'], (c['name'], got.hex(), c['expected_hex'])
print('ok', len(v['cases']))
