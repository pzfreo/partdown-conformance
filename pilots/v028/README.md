# PartUp 0.2.8 follow-up · 26 December 2026 UTC

The [three turns](turns.json.gz) pass at 1e-7 on the unchanged Springcraft
3.1.1 judge with Quiddity 0.7.3. All 87 checks passed. These replace the
three provisional misses under #137 in the follow-up ledger only.
The [initial nine](nine.json.gz) were the three failed turns and six
previously unsupported inscribed cuts. The latter still fail to export
the retraced planar inner wire (#113). The 0.2.8 exterior contact change
does not cover the inner contact. No full run or passing-case rerun.

## Inputs and independent expectations

The [published lamp](../../evidence/discovery/dec26/lamp/README.md)
supports periodic centripetal interpolation of plotted points.
[PartUp's release documentation](https://github.com/pzfreo/partup/blob/934e5487766db58b8f83c3d2675fc8169aa2e5fd/docs/compatibility.md#closed-splineplot-sections)
distinguishes periodic plots from literal sample lists with a straight
closing segment. See also [plot](https://github.com/pzfreo/partup/blob/934e5487766db58b8f83c3d2675fc8169aa2e5fd/docs/guide/partdown-2/reference/paths.md#plotted-points)
and [expressions](https://github.com/pzfreo/partup/blob/934e5487766db58b8f83c3d2675fc8169aa2e5fd/docs/guide/partdown-2/reference/expressions.md)
at the same Apache-2.0 release, published and checked 26 December 2026 UTC.

The eight successive knot chords are equal to input roundoff. Centripetal
spacing is therefore uniform. A periodic C² cubic interpolating the
original knot values on this partition is unique. The cyclic system
has diagonal 4 and two neighbours of weight 1 after normalization.
Strict diagonal dominance gives uniqueness. The original uniform
cubic satisfies that system. There is no approximation by a circle.

A [literal list lookup](periodic/indexed.part) using the plot variable
was rejected with “expected unsigned decimal”. Keep that control out of
standard tests. On a plot spanning integer indices 0 through n−1 inclusive
with n stations, max(0,1−abs(i−j)) is 1 at j and 0 at all other sample
indices. This selects each original knot coordinate once, retaining the
small floating components. [Four points](periodic/weights.part) gave
54.9 mm³ and a centred extrusion. The [angle control](periodic/angle.part)
uses a dimensionless plot variable and supplies degrees to sine and cosine.

[Independent integration](../cubic/check.mjs) gives area times centroid
radius 2.4 times the positive turn angle. Expected volumes are
60.200315832875624, 120.40063166575125 and 180.60094749862688 mm³.
The initial run obtained those volumes but did not recognize
`solid2: boolean removed all material` at line 28 column 3.
The worker now verifies the exact input filename, location, binding and
final operation before accepting this version of the empty signal.
No geometric test or expected value participates in recognition.

The [two invalid turns](invalid-unrun.ids) previously received B18 credit
on literal lists. Those marks remain archived and are excluded from
current-source passes. The corrected plots have not been rerun under
the instruction to skip previous passes. The [open spline control](../parabolic/tips/control.part)
still produces 126.93147250594147 mm³ against 128. The 116 cases
associated with #160 have not been rerun as a group.

## Binary and verification

[Tagged Linux artifact](https://github.com/pzfreo/partup/actions/runs/51974514647/artifacts/17922328457),
release commit 934e5487766db58b8f83c3d2675fc8169aa2e5fd.
The CLI reported partup 0.2.8. No compiler source was accessed.

* ZIP SHA-256 `71fd315ad48c76868e178bf39d45f0eef7e2bd7d76f1e20aa0eccf834d61f0b9`
* partup-0.2.8-py3-none-linux_x86_64.whl SHA-256 `3c090afa42456cd2b57164b1997dfff28b411b0b114a2e3e83d1f9b87826dc5d`

Run `node results/frozen/unsupported/progress.mjs` and
`node pilots/cubic/check.mjs` offline. For reproduction on the pinned
binary with PARTUP set, use the following command in a fresh directory.

~~~bash
target/release/partdown-corpus run pilots/v028/turns.ids "$OUT" \
  --cylinder --normals --closest --curvature --step-input --screw \
  --sweep --sweep-path --drawings --interference
~~~
