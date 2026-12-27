"""Replay both frozen input families and budget each computed quantity separately."""
from pathlib import Path
import subprocess
import mpmath as mp
import json

mp.mp.dps = 90
eps = mp.mpf(2)**-52
# The exact original generator includes its deterministic seed and sample count.
prefix = Path('audit/rotated.py').read_text().split('labels = list(')[0]
exec(prefix)
aligned = json.loads(Path('audit.json').read_text())
vectors.extend([[s,0.,0.,x,y,0.,r] for s,r,x,y in aligned['inputs']])
raw = ''.join('0 0 0 '+' '.join(map(str,v))+'\n' for v in vectors)
observations = []
for arch, cmd in [('x86',[]), ('arm',['qemu-aarch64']), ('rv',['qemu-riscv64'])]:
    def replay(variant):
        return subprocess.check_output(cmd+['./'+arch+'-'+variant],input=raw,text=True).splitlines()
    trace = [list(map(float,row.split())) for row in replay('trace')]
    baseline = list(map(float,replay('revised')))
    assert len(trace)==len(vectors)==len(baseline)
    assert all(t[-1]==z for t,z in zip(trace,baseline))
    observations.append(trace)
    print(arch,'output parity',len(trace),flush=True)

for j,arch in enumerate(['x86','arm','rv']):
    maxima=[0.]*4
    counts=[0,0]
    for v,row in zip(vectors,observations[j]):
        if len(row)==1:
            continue
        A,B,C,q,value = map(mp.mpf,row)
        s,p = list(map(mp.mpf,v[:3])), list(map(mp.mpf,v[3:6]))
        ss,pp,sp = dot(s,s),dot(p,p),dot(s,p)
        c = mp.acos(min(1,sp/mp.sqrt(ss*pp)))
        errors = [mp.sin(A)-R/mp.sqrt(ss), v[-1]/mp.sqrt(pp)-mp.sin(B),
                  C-c, q-(C-(B-A))*mp.cos(B)]
        for i,(e,limit) in enumerate(zip(errors,[5,5,10,7])):
            assert e<=limit*eps
            maxima[i]=max(maxima[i],float(e/eps))
        counts[0]+=1
        if q>32*eps and A<B:
            counts[1]+=1
            assert exact_label(v)
    print(arch,'computed, resolved',counts,'one-sided maxima in epsilon',maxima,flush=True)

