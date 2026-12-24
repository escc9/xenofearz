import json, pathlib
# Clean-room synthetic VM (not retail). Deterministic.
def run(prog):
    pc=0; stack=[]; steps=0
    while pc < len(prog) and steps < 1000:
        ins=prog[pc]; op=ins[0]; steps+=1
        if op=='PUSH': stack.append(int(ins[1])); pc+=1
        elif op=='ADD': b=stack.pop(); a=stack.pop(); stack.append(a+b); pc+=1
        elif op=='JMP': pc=int(ins[1])
        elif op=='CJMP':
            cond=stack.pop(); pc=int(ins[1]) if cond!=0 else pc+1
        elif op=='HALT': pc+=1; break
        else: raise ValueError(op)
    return stack, pc
v=json.loads((pathlib.Path(__file__).parent/'vm_opcode_vectors.json').read_text())
for c in v['cases']:
    st,pc=run(c['program'])
    assert st==c['expect_stack'], (c['name'],st,c['expect_stack'])
    assert pc==c['expect_pc'], (c['name'],pc,c['expect_pc'])
print('ok',len(v['cases']))
