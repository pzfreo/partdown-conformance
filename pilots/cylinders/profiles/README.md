# Extruded profiles and cylindrical tools

The [nine pilots](record.json) took the first, middle and last eligible
ID per family. Each existing profile extrusion is unchanged from
562702bfe. Each cylinder uses the same base O, endpoint O + hZ and
diameter 2r as the original request. The profile is itself part of the
Springcraft request, including the ordering in restarted extrusions.

All 36 cases passed at 1e-7, including the nine repeated pilots. The
selection covers 21 extrusions, nine restarted extrusions and six
shaft-off-bore requests. All [288 files](sources.csv) matched the inputs
sent to PartUp. The original profile programs are byte-identical.

## Independent measurements

For each straight edge from a to b, the signed triangle area with the
origin is w = (aₓbᵧ − aᵧbₓ)/2. Its first moment vector is w(a + b)/3.
For an arc, use that chord triangle plus a circular segment. Subtracting
the triangle from the sector gives signed area S = r²(d − sin d)/2 for
sweep d. The first moment relative to the circle centre is along the
mid-angle with signed magnitude 2r³ sin³(d/2)/3. Add S times the centre
to refer that moment to the profile origin. Clockwise holes subtract
area and moments while contributing positive boundary length.

For area A, first moment M and perimeter P the extrusion has volume Ah,
surface area 2A + Ph and local centre (Mₓ/A, Mᵧ/A, h/2). Transform that
point using the original frame to check the measured centre. For the
other operand check πr²h, 2πr(r+h) and O + hZ/2. These extra tests use
the recorded requests and measurements. The original judge evaluates
the Boolean operations.

## Reproduction

Set PARTUP to the [2e65acf4 executable](../../../results/main2e65.md#binary).
Run from the repository root with Quiddity 0.7.3.

~~~bash
set -eu
cargo build --locked --release --bins
r=$(mktemp -d)
bash pilots/cylinders/run.sh "$r" profiles
groups=(profiles-{pilot,round}{4,33,84})
bash pilots/cylinders/run.sh "$r" "${groups[@]}"
bash pilots/cylinders/audit.sh "$r" "${groups[@]}" | cmp - pilots/cylinders/profiles/sources.csv
cargo test --locked --release --test results extruded_profiles_with_native_cylinders
~~~
