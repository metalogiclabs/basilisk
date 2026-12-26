import json
import numpy as np

rows = json.load(open('records.json'))
assert len(rows) == 180
wrong = [r for r in rows if (r['oracle']>0) != (r['light']>0)]
print('visibility mismatches', len(wrong))
assert not wrong
for n in ('-3','-2','-1','0','1','4','-base'):
    for version in ('stock','fixed'):
        left,right = (np.load(f'runs/ubuntu-24.04{host}/{version}{n}.npz') for host in ('','-arm'))
        different = np.flatnonzero(np.any(left['error'],axis=1)!=np.any(right['error'],axis=1))
        print(version,n,'different decisions',different)
        assert list(different) == ([2777] if version=='stock' and n in ('-2','-1','0','4') else [])
