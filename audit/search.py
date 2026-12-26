"""Search both sides of contact using exact binary64 inputs, not nominal angles."""
import collections
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 90
R = 695000000
cases = {}


def add(s, p, x, y, kind):
    if 0 < x < s and y >= 0 and x*x+y*y > p*p:
        cases.setdefault((float(s),float(p),float(x),float(y)), kind)


for s in (150e9, 151087489356.38785, 147e9):
    for p in (1e6, 6378136.6):
        center = s*p/R
        for k in [-4,-1,0,*range(1,41),64,256,4096,65536,2**26,2**36,2**45,2**50]:
            x = center - k*math.ulp(center)
            y = abs(float(Fraction(p)*int(s)-Fraction(x)*R))/math.sqrt(s*s-R*R)
            for j in range(-8,65):
                add(s,p,x,y*1.05**j,'near equal')
            for j in range(-5,6):
                add(s,p,x,y+j*math.ulp(y),'internal')
        for q in [1.0001, 1.01, 1.1, 1.5, 2, 4, 10, 100, 170, 211, 240, 0.5, 0.99]:
            x = center/q
            for sign in [-1,1]:
                y = abs(float(Fraction(p)*int(s)+sign*Fraction(x)*R))/math.sqrt(s*s-R*R)
                for j in [-65536,-512,-32,*range(-8,9),32,512,65536]:
                    add(s,p,x,y+j*math.ulp(y),'limb' if sign<0 else 'external')
                for f in [0,0.001,0.1,0.5,0.9,0.999,1.,1.1]:
                    add(s,p,x,f*y,'interior')
add(150e9,1e6,215827338.12949634,4.0430020052643775e-10,'seed')
# The shifted dot product is positive for these near-side cases.
# Test a fully hidden disk by squared tangent distances, in exact integers.
def visible(row):
    s,p,x,y = row
    u = 1 << 180
    s,p,x,y = [int(v*u) for v in row]
    if p*p*s*s < R**2*u*u*(x*x+y*y):
        return True
    return y*y*(s*s-(R*u)**2) > max(0,p*s-x*R*u)**2


def reference(row):
    s,p,x,y = map(mp.mpf,row)
    a,b,c = mp.asin(R/s), mp.asin(p/mp.hypot(x,y)), mp.atan2(y,x)
    if c<=b-a:
        return 0.
    if c<=a-b:
        return float(1-(b/a)**2)
    if c>=a+b:
        return 1.
    t=(a*a+c*c-b*b)/(2*c)
    area=a*a*mp.acos(t/a)+b*b*mp.acos((c-t)/b)-c*mp.sqrt(a*a-t*t)
    return float(1-area/(mp.pi*a*a))


data = ''.join(f'0 0 0 {s} 0 0 {x} {y} 0 {p}\n' for s,p,x,y in cases)
labels = [visible(row) for row in cases]
positions = list(cases)
results = {}
print('unique inputs',len(cases),collections.Counter(cases.values()))
for arch,cmd in [('x86',[]),('arm',['qemu-aarch64']),('rv',['qemu-riscv64'])]:
    for name in ['stock','first','two','revised']:
        out=subprocess.check_output(cmd+['./'+arch+'-'+name],input=data,text=True)
        vals=list(map(float,out.splitlines()))
        assert len(vals)==len(cases) and all(0<=v<=1 for v in vals)
        if name=='stock':
            stock=vals
        bad=[i for i,(v,l) in enumerate(zip(vals,labels)) if (v>0)!=l]
        new=[i for i in bad if (stock[i]>0)==labels[i]]
        fixed=[i for i,(v,l) in enumerate(zip(vals,labels)) if (v>0)==l and (stock[i]>0)!=l]
        print(arch,name,'wrong',len(bad),'new',len(new),'fixed',len(fixed),'new by family',collections.Counter(cases[positions[i]] for i in new))
        for i in new[:2]+new[-2:]+fixed[:1]:
            ref=reference(positions[i])
            assert (ref>0)==labels[i]
            print(positions[i],stock[i],vals[i],ref)
        if name == 'revised':
            assert not new
        results[arch+name]=vals
Path('audit.json').write_text(json.dumps(dict(inputs=positions,labels=labels,values=results)))
