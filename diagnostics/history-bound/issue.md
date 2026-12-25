UpPart CLI 0.2.0, commit 20a73caa3a9642e2a360c5671e3bf658e283296c, Linux x86-64 with default options. This is a capacity and diagnostics request. A guard on feature count may be intentional. Please document what counts against it and include the observed count and limit in the error. Consider supporting larger histories where resource budgets permit.

Save this original minimal generator as rail.py.

```python
"""Generate a thin rail from successive unit-length pads."""
import sys
n=int(sys.argv[1])
print('partdown 2\npart "Rail" {')
for i in range(n):
    print(f'  sketch p{i} on xy(0) {{ r{i} = rect(1,2,center:[{i}.5,0]) }}')
    print(f'  pad{i} = extrude(p{i},3)')
print('}')
```

```sh
python3 rail.py 512 > rail512.part
python3 rail.py 513 > rail513.part
uppart build rail512.part -o rail512.step
uppart build rail513.part -o rail513.step
```

The first builds. The second exits 1 at line 1027 with `feature history limit`, reproduced twice. In both designs the intervals [i,i+1] meet along full faces and partition [0,n]. With width 2 and height 3 the resulting single rectangular rail should have volume 6n and area 10n + 12 mm². A separate reader measures 3072.0000000000005 mm³ and 5132.000000000001 mm² at 512. The corresponding geometric values at 513 are 3078 mm³ and 5142 mm².

This boundary also matters for generated designs that restore hundreds of individual elliptic segments to a toothed extrusion in differently oriented sketch frames. A repeated cutter can shorten some such designs.
