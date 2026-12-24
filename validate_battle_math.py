import json, pathlib
v=json.loads((pathlib.Path(__file__).parent/'battle_math_vectors.json').read_text())
for c in v['cases']:
    if c['name']=='atb_tick':
        got=min(c['max'], c['atb'] + c['speed']*c['dt'])
    elif c['name'].startswith('damage'):
        got=max(1, c['atk']*2 - c['def'])
    elif c['name']=='hit_clamp':
        got=max(5, min(95, c['base']+c['acc']-c['eva']))
    else:
        raise ValueError(c['name'])
    assert got==c['expect'], (c['name'],got,c['expect'])
print('ok',len(v['cases']))
