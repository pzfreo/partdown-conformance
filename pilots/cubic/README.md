# Periodic cubic profiles in Partdown 2

26 December 2026 UTC. Same PartUp 1ce74656, Quiddity 0.7.3 and Springcraft
3.1.1 as the frozen run. [141 IDs](all.ids) received 633 standalone files
under suite/cases. Of those, 23 still need unequal chamfers and were not
run. The remaining 118 returned 5 pass, 69 fail and 44 refused.

**Update on 0.2.8**. [Periodic plots](../v028/README.md) replace the
five literal closed lists in the current suite. The two earlier dips
are no longer counted as verified passes. The following results describe
the original 1ce74656 run at commit 365026576.

## Translating the supplied curves

A periodic uniform cubic is polynomial on each knot interval. For each
span, use its start and three more stations in a Partdown path segment.
Under the [four-point interpretation](../../evidence/discovery/dec26/knob/README.md),
the increments in parameter are proportional to square roots of consecutive
chord lengths. Starting at thirds, evaluate Springcraft's own spline at
these sites and renormalize the increments until stationary to roundoff.
Reject coincident or unordered sites and nonconvergence. Four distinct
sites uniquely determine each cubic coordinate. This changes basis only.
The interpretation remains an inference from a public pair.

For five equal-chord revolutions we used the knot positions once each in
a closed list. A periodic interpolant would recover the uniform cubic.
The [plotted example](../../evidence/discovery/dec26/lamp/README.md)
has a curved seam. Equivalent closure for literal lists remains unconfirmed.
See [PartUp #137](https://github.com/pzfreo/partup/issues/137#issuecomment-8096954003)
and original controls [closed.part](closed.part) and [stations.part](stations.part).
Treat the three positive tangent-to-axis results as provisional.
The two profiles dipping across the axis triggered the required rejection.

## Records and independent checks

* [Nine pilots](pilot.ids) covered three self-crossings, three tangent
  revolutions and three prism pairs. The [initial report](pilot.json.gz)
  predates recognition of explicit invalid-loop diagnostics. [Five invalid
  cases](invalid.ids) include those three initially unsupported requests.
  All five passed B18 in [the corrected run](invalid.json.gz).
* Split [remaining.ids](remaining.ids) by one-based line number modulo four
  for expand-0 through expand-3. Only [17 initially unsupported edits](selection.ids)
  were repeated after matching missing edges to any requested point on
  the final binding. All 17 were [refused](selection.json.gz). All 44
  refusals report missing edges. Preserve the original witnesses.
* For the 69 failures, files ending in -report.json.gz contain OCCT
  second opinions and -comparison.json.gz contains paired diagnostics.
  The readers differed on clauses in 20 cases. Only tangent-to-axis-edcc571e8dfd1548
  differed in overall outcome, an OCCT timeout. No marks were replaced.
* [PartUp #160](https://github.com/pzfreo/partup/issues/160#issuecomment-8097064601)
  tracks 60 prism pairs failing B0 on both operands and the same base volume
  discrepancy in five B7 rim checks. Three tangent revolutions and one
  machined plate are analysed below. No Boolean or blend defect is
  inferred from an already incorrect operand.

Run `node pilots/cubic/check.mjs` offline from the repository root.
It evaluates the original uniform basis at the implied parameters for
1,065 emitted loops. Maximum residual was below 4e-14 mm. Integrating
x dy span by span gives the area up to orientation. Three Gauss nodes
integrate this degree-five polynomial exactly in real arithmetic.
Multiplying by height agrees with all 120 prism references to within
2.1e-12 mm³. Readers agree within 2.3e-13 mm³ on those volumes and both
miss by over 15 times the allowed bound even in the closest case.

To reproduce a failing subset use its IDs, the frozen environment and
`target/release/partdown-corpus run IDS OUT --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference`
then `target/release/partdown-corpus second-opinion OUT SECONDARY` on
that recording. Use fresh directories. The [six positive pilots](valid-pilot.ids)
exclude the already verified refusal passes.

## Accounting for the remaining misses

[44 edge measurements](edges.csv) isolate the problem before the failed
fillet or chamfer. Match the failing edit and its preceding stock program
byte for byte against the archive. Keep the exact point in PartUp's diagnostic.
[Check the supplied cubic](edges.mjs) directly at the loft cap, both walls
of a spline intersection, the turned meridian at (hypot(x,y),z), the
sloped plane z = 7.5 − x/4, or the active wall at the lens rim.
Maximum residual was 2.67e-15 mm. The same points lie 0.000161794 to
0.063862753 mm from the closest measured edge of the exported stock.
Springcraft addresses edges at 10ε = 0.000001 mm.

Quiddity uses two numerical searches on each trimmed edge with 64 and
256 starting intervals and local refinement. OCCT projects on every
trimmed edge and checks the endpoints. The finer search and OCCT agree
within 4e-15 mm on these exports. This evidence implicates stock geometry.
It does not establish a selector defect or guarantee that the blend will
work after interpolation is fixed. See [the issue update](https://github.com/pzfreo/partup/issues/160#issuecomment-8097216768).

The [cam](../../upstream/suite/src/generate/parts.rs#L2348) has volume
5380.668982718888 mm³ before edits. Both readers give 5380.660723781048
on export 0001 in expand-2, checked by SHA-256 in check.mjs.
The final volume is the stock plus a cylindrical hub minus a keyed bore.
Integrate the circular sector and straight sides by Green's theorem to
get 5660.255761354492 mm³. The initial error explains the entire B14 miss.
For the three turned profiles, central symmetry fixes the centroid radius
at 2.4 mm. Area times this radius times the angle reproduces all three B0
references. This confirms the discrepancies while literal closure stays open.

Offline verification uses `node pilots/cubic/edges.mjs` and
`node pilots/cubic/check.mjs`. To reproduce the measurements with local
archives cubic-expansion-{0,1,2,3,selection}.tgz, set ARCHIVES to their
directory and OCCT_INCLUDE to the OCCT 7.8 header directory. The Python
harness only matches archived files and invokes the two measurement tools.

~~~bash
cargo build --locked --release --example edge_gap
libs=()
for lib in TKDESTEP TKXSBase TKTopAlgo TKGeomAlgo TKBRep TKGeomBase TKG3d TKG2d TKMath TKernel
do
  libs+=("-l:lib${lib}.so.7.8")
done
c++ -std=c++17 -O2 -isystem "$OCCT_INCLUDE" pilots/cubic/edge_gap.cpp "${libs[@]}" -o target/release/edge-gap-occt
python3 pilots/cubic/edges.py "$(mktemp -d)" "$ARCHIVES" > /tmp/edge-gaps.csv
diff -u pilots/cubic/edges.csv /tmp/edge-gaps.csv
~~~
