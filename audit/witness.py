"""Replay recorded spacecraft messages on each target and compare to disk geometry."""
import subprocess
from oracle import reference

# In order from metalogiclabs/demos jobs 160678656476 and 160678656919, t = 2776 s.
sun = [113918284811.67384,90562951650.79524,39259978931.42046]  # [m]
states = [  # [m]
    [1928566.7825196423,-5764278.313921765,-3468224.1103501394],
    [1928566.7825196446,-5764278.3139217645,-3468224.11035014],
    [1928566.7825196483,-5764278.313921763,-3468224.1103501404],
    [1928566.7825196413,-5764278.313921765,-3468224.110350141],
]
earth = [0, 0, 0]
inputs = ''.join(' '.join(map(str, sc + sun + earth + [6378136.6]))+'\n' for sc in states)
expected = [reference(dict(sc=sc, sun=sun, earth=earth))[1] for sc in states]
print('oracle', expected)
for name, runner in [('x86', []), ('arm', ['qemu-aarch64']), ('rv', ['qemu-riscv64'])]:
    for version in ('stock', 'revised'):
        data = subprocess.check_output(runner + ['./'+name+'-'+version], input=inputs, text=True)
        values = list(map(float, data.splitlines()))
        print(name, version, values)
        if version == 'revised':
            assert len(values) == len(expected)
            assert all(abs(x/y - 1) < .01 for x,y in zip(values, expected))
