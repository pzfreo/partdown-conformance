# Batch Booleans and direct spheres

The first, middle and last sorted IDs from each family include both
batch operations. The [review](../../evidence/discovery/syntax-audit/constructors-and-batches.md)
distinguishes a single batch operation from successive binary calls,
and a sphere constructor from a sculpt field.

| Family | One union | One difference | Direct sphere |
|---|---:|---:|---:|
| Patterns | 21 | 9 | 0 |
| Dense holes | 0 | 24 | 0 |
| Spheres | 0 | 0 | 12 |

All nine pilots and the other 57 requests returned unsupported before
any modelling operation. All 66 remain B. The [repeated-hole plates](../pilot84/README.md)
use successive cuts by design and retain their own results.

Replay both selections on PartUp 0.2.5 with the same worker flags.

~~~sh
target/release/partdown-corpus run results/pilot88/selection.ids target/p88 --normals --closest --screw --sweep --sweep-path
target/release/partdown-corpus run results/round88/selection.ids target/r88 --normals --closest --screw --sweep --sweep-path
~~~

## Later translated-box results

On 26 December 2026 UTC the [six box patterns](../../pilots/v027/translated/README.md)
passed on 0.2.7. The earlier unsupported records above remain intact.
The other 60 cases in this group remain B.

## Later cylinder pattern results

[All 15 ring unions](../../pilots/v027/tube-repeat/README.md) subsequently
passed on 0.2.7. The 33 differences and 12 sphere requests remain B.
