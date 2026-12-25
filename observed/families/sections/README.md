# Sections and corner transitions

Each family passed one of its three frozen samples at 1e-7. The live trial and standalone replay agreed on all nine verdicts and result tiers. No group qualified for expansion. These results stay separate from the combined run.

| Family in the frozen inventory | Working sample | Remaining two |
| --- | --- | --- |
| Lofts (93) | [Equal sections](cases/lofts-equal-sections-0ad2f35f6d0d7a1c) reduce to an extrusion after matching cyclic vertex order. | One build still needs a Boolean with a loft. The other needs smooth interpolation through five sections. |
| Variable or noncircular blends (90) | [Changing radius](cases/fillet-variable-1531d47ad78ffb76) joins two rounded sketches. | No verified control for a conic or curvature-continuous transition. |
| Corner transitions (80) | [Unequal chamfers](cases/chamfer-uneven-corners-138ba9916633d7e3) use separate plane cuts. | Both require a three-way setback patch. |

The [public design evidence](https://github.com/pzfreo/partup/blob/ec626ea/docs/loft-evidence.md) supports the additive list of named sections. UpPart chooses how to interpolate curved sections. One passing example does not establish general interpolation semantics.

Build the [native adapter and compiler](../../../suite/README.md) and set UPPART as there. From the repository root run

```sh
python3 -B observed/families/rims.py observed/families/sections --pilot sections --replay-only
python3 -B observed/families/rims.py /tmp/new-sections --pilot sections
```

The second command needs a fresh directory. It sends additional requests only in this isolated trial. See [all outcomes](outcomes.csv) and [the trial translator](../sections.py).
