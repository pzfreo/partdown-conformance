"""Generate a thin rail from successive unit-length pads."""
import sys
n=int(sys.argv[1])
print('partdown 2\npart "Rail" {')
for i in range(n):
    print(f'  sketch p{i} on xy(0) {{ r{i} = rect(1,2,center:[{i}.5,0]) }}')
    print(f'  pad{i} = extrude(p{i},3)')
print('}')
