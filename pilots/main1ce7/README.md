# Crowned bars on PartUp main 1ce74656

On 26 December 2026 UTC all eight members of the crowned-bar family
passed at 1e-7 with the normal PartUp CLI and Quiddity 0.7.3.
[PartUp #135](https://github.com/pzfreo/partup/issues/135) closed that day.
The two formerly declined programs with suffixes 450b1fb26d63a211 and
f6ed108961be0866 now both reach the third fillet. Each measures
338.3148481644 mm³ and 364.1709122477 mm². The [earlier native-cylinder
results](../cylinders/junctions/README.md) remain available, including
the [release retest](../v027/confirm/README.md) with the original refusals.

## Judge and reader results

The [nine pilots](pilot.json) included the two former refusals, one
passing member of the same family, three line-contact cases and three
smooth lofts. The [other five crowned bars](remaining.json) all passed.
The family name mentions two calls. The actual sequence contains three
fillet edits. Every crowned bar passed B1, B14 and both B15 checks.
The [call table](calls.csv) links each native hub and each of the four
standalone inputs per ID to the exported STEP hash, volume and area.
The [audit](check.mjs) compares all 32 checked-in sources to the recorded
CLI inputs and to the earlier source hashes. All 38 earlier available
measurements agree within 1e-7 relative. The eight final measurements
also agree with the original judge's B14 reports.

The line-contact unions still report refused, with no final STEP.
The three lofts failed Q7 again. The [OCCT second opinion](occt.json)
and [same-file comparison](comparison.json) confirm the Q7 misses.
No changes to those six controls' ledger entries or expansion of these
unsuccessful families. The judge, witnesses and tolerances are unchanged.

## Binary provenance

The [existing Linux artifact](https://github.com/pzfreo/partup/actions/runs/51948423779/artifacts/17912252515)
was built from main commit 1ce7465686495f40186c64ca3e4d331ef01c74fd.
The CLI prints partup 0.2.7. The ledger appends +1ce74656 to distinguish
it from release bfd49f5e. The raw reports retain their original versions.
GitHub Actions artifacts can expire. Reproduction requires the same CLI.

| Input | SHA-256 |
|---|---|
| ZIP | 909e10a48142dec9ffdda0ec42ff11b4cf1b695b21856ceced84d25aae8eb773 |
| partup-0.2.7-py3-none-linux_x86_64.whl | 885b8a0aa2c3af901d2cdca06dc69e1a436e430dab0e4fb3ecd431c9b382e594 |
| Installed partup | b3bc084a53d772f301a624726a04931e99ab3a4b01e6e5d6baa957657dfebaba |

## Reproduction

From the root run the offline check first. For new recordings use the
CLI above, the OCCT helper described in the repository README and a fresh
directory. Compare STEP hashes inside a recording as timestamps can vary.

~~~bash
set -euo pipefail
d=pilots/main1ce7
node "$d/check.mjs"
echo "b3bc084a53d772f301a624726a04931e99ab3a4b01e6e5d6baa957657dfebaba  $PARTUP" | sha256sum -c -
w=$(mktemp -d)
cargo build --locked --release --bins --example inspect_export
cli=target/release/partdown-corpus
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
"$cli" run "$d/selection.ids" "$w/pilot" "${flags[@]}"
"$cli" second-opinion "$w/pilot" "$w/reader"
"$cli" run "$d/remaining.ids" "$w/remaining" "${flags[@]}"
target/release/examples/inspect_export "$w"/pilot/session-1/*/0000[012]/000[23456]/output.step "$w"/remaining/session-1/*/*/000[23456]/output.step > "$w/masses.txt"
node "$d/check.mjs" "$w"
~~~
