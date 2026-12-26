# Outward side offsets · 26 December 2026 UTC

[PartUp #176](https://github.com/pzfreo/partup/issues/176) tracks a misleading
diagnostic. These nine original Partdown 2 controls use the [57c7ebded
CLI](../../fix160/README.md#reproduction) and Quiddity 0.7.3. They have no
Springcraft IDs or marks. The [PartUp drilling guide](https://github.com/pzfreo/partup/blob/eae07193d950b8868ce1119e7965829ed9295e7c/docs/guide/partdown-2/reference/drilling.md#raise-or-recess-part-of-a-side)
at eae07193d950b8868ce1119e7965829ed9295e7c, Apache-2.0, committed and
accessed 2026-12-26 UTC, requires a projected mask crossing the side layer.

## Findings

Each extrusion has depth 4 mm. The 3 mm additions extend the right wall,
raise a shelf to the neighbouring height or close a slot. The smaller
1 mm controls leave the shelf and slot open. Both positive distances use
the same covering rectangle. The third program per shape repeats the
3 mm addition with only the stock outline.

| Side | Covering mask, 1 mm | Covering mask, 3 mm | Stock mask, 3 mm |
|---|---|---|---|
| Right wall | [264 mm³](wall-partial.part) | [312 mm³](wall-full.part) | [Declined](wall-stock.part) |
| Low shelf | [192 mm³](shelf-partial.part) | [240 mm³](shelf-full.part) | [Declined](shelf-stock.part) |
| Left slot wall | [208 mm³](slot-partial.part) | [240 mm³](slot-full.part) | [Declined](slot-stock.part) |

For section area A and perimeter P, volume is 4A and surface area is
2A + 4P. The open slot has 8 mm more perimeter than the enclosing
rectangle. A corner recess preserves perimeter. All six [measurements](measurements.json)
agree within 1e−10 in mm³ and mm² respectively, with one geometrically
valid solid per export. The remaining three produced no STEP. Each
reported `7:3: boolean removed all material`. Only the intersection
of the added layer with the mask has zero volume. This cannot be
interpreted as an empty final solid.

The [22 outstanding edits](../audit.md) include nine low shelves,
ten slot closures and three outward walls. Their original masks miss
the added material. Springcraft supplies no separate covering rectangle.
Keep these B pending evidence of an equivalent whole-side selection.
These controls do not authorize adding profiles to the scored requests.

## Reproduce

Run the first command for the offline source and measurement check.
The remaining commands reproduce just the controls with the pinned CLI.
The new STEP hashes may differ because of timestamps.

~~~bash
set -eu
d=pilots/offset/outward
node "$d/check.mjs"
out=$(mktemp -d)
for src in "$d"/*.part; do
  name=$(basename "$src" .part)
  if "$PARTUP" build "$src" -o "$out/$name.step" > "$out/$name.log" 2>&1; then
    case "$name" in *-stock) exit 1;; esac
  else
    case "$name" in *-stock) grep -F '7:3: boolean removed all material' "$out/$name.log";; *) exit 1;; esac
  fi
done
node "$d/check.mjs" "$out"
~~~
