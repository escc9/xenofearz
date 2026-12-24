import json, struct, pathlib
root=pathlib.Path(__file__).resolve().parents[3]
v=json.loads((pathlib.Path(__file__).parent/'dir_entry_decode_vectors.json').read_text())
for case in v['dir_entry_decode']:
    b=bytes.fromhex(case['bytes_hex'])
    lba=b[0] | (b[1]<<8) | (b[2]<<16)
    size=struct.unpack_from('<I',b,3)[0]
    if lba==0 and size==0: kind='empty_slot'
    elif size==0: kind='dir_or_container_marker'
    elif size>=0xFF000000: kind='sentinel_or_flag'
    else: kind='file_or_stream'
    got={'lba':lba,'size_u32':size,'kind':kind}
    assert got==case['expected'], (case, got)
print('ok', len(v['dir_entry_decode']))
