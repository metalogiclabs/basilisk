"""Independent rotated disk cases after freezing the candidate. No tuning."""
import json
import math
import random
import subprocess

import mpmath as mp

rng = random.Random(17731)
mp.mp.dps = 90
R = 695000000


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def exact_label(v):
    S = 1 << 180
    assert all(x == int(x*S)/S for x in v)
    *coords,p = (int(x*S) for x in v)
    s,t = coords[:3],coords[3:]
    ss,tt,st = dot(s,s),dot(t,t),dot(s,t)
    r = R*S
    assert ss > r*r and tt > p*p
    return (p*p*ss < r*r*tt or st < r*p or
            (st-r*p)**2 < (ss-r*r)*(tt-p*p))


def fraction(v):
    *coords,p = map(mp.mpf,v)
    s,t = coords[:3],coords[3:]
    ss,tt,st = dot(s,s),dot(t,t),dot(s,t)
    a,b = mp.asin(R/mp.sqrt(ss)),mp.asin(p/mp.sqrt(tt))
    c = mp.acos(st/mp.sqrt(ss*tt))
    if c >= a+b:
        return 1.
    if c <= abs(a-b):
        return float(max(0,1-(b/a)**2))
    x = (a*a+c*c-b*b)/(2*c)
    y = mp.sqrt(a*a-x*x)
    return float(1-(a*a*mp.acos(x/a)+b*b*mp.acos((c-x)/b)-c*y)/(mp.pi*a*a))


vectors = []
for i in range(12000):
    s = rng.uniform(1.4e11,1.6e11)
    a = math.asin(R/s)
    p = rng.uniform(1e5,7e6)
    b = [a*(1+10**rng.uniform(-15,-1)),rng.uniform(a,1.25),
         rng.uniform(0.2*a,0.99*a),rng.uniform(1.25,1.55)][i%4]
    d = p/math.sin(b)
    gap = rng.choice([-1,1])*10**rng.uniform(-19,-8)
    c = [max(0,abs(b-a)+gap),a+b+gap,rng.uniform(abs(b-a),a+b)][i%3]
    theta = rng.uniform(-math.pi,math.pi)
    phi = rng.uniform(-math.pi/2,math.pi/2)
    def unit(t):
        return (math.cos(t)*math.cos(phi),math.sin(t),math.cos(t)*math.sin(phi))
    vectors.append([*(s*x for x in unit(theta)),*(d*x for x in unit(theta+c)),p])

labels = list(map(exact_label,vectors))
data = ''.join('0 0 0 '+' '.join(map(str,v))+'\n' for v in vectors)
truth = {}
for target,cmd in [('x86',[]),('arm',['qemu-aarch64']),('rv',['qemu-riscv64'])]:
    for variant in ['stock','revised']:
        values = list(map(float,subprocess.check_output(cmd+['./'+target+'-'+variant],input=data,text=True).splitlines()))
        assert len(values)==len(labels) and all(0<=x<=1 for x in values)
        if variant=='stock':
            baseline=values
        new,repairs,old = [],[],[]
        for i,(x,y,l) in enumerate(zip(baseline,values,labels)):
            if (x>0)!=l:
                (old if (y>0)!=l else repairs).append(i)
            elif (y>0)!=l:
                new.append(i)
        print(target,variant,'still wrong',len(old),'repaired',len(repairs),'new errors',len(new))
        if variant=='revised':
            for i in set(new+repairs+list(range(0,len(labels),11))):
                if i not in truth:
                    truth[i]=fraction(vectors[i])
                assert (truth[i]>0)==labels[i]
            print('sampled worst absolute error, stock and revised',*[max(abs(z[i]-v) for i,v in truth.items()) for z in (baseline,values)])
            print('new examples',[(vectors[i],baseline[i],values[i],truth[i]) for i in new[:2]])
            assert not new
print('90-digit comparisons',len(truth))
