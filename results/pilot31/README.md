# Distinguishing invalid dimensions from unsupported syntax

PartUp 0.2.4 reports `invalid edge finish solid1` for the three nonpositive
chamfer sizes. The [first report](before-correction/record.json) labelled
those cases unsupported. Springcraft requires a refusal for the two
negative distances and permits one at zero. Neither case supplies a STEP
to measure for the rejected call.

To isolate the diagnostic, run the original edit and a separate positive
control from the repository root. The checked-in test stays unchanged.

~~~sh
work=$(mktemp -d)
grep '^invalid-blend-sizes-' results/pilot31/selection.ids | while read -r id
do
  for file in suite/cases/"$id"/*.part
  do
    grep -q 'chamfer(' "$file" || continue
    "$PARTUP" build "$file" -o "$work/$id.step" && exit 1
    sed -E 's/\]\), [-.0-9]+\)$/]), 0.25)/' "$file" >"$work/$id.part"
    "$PARTUP" build "$work/$id.part" -o "$work/$id-positive.step" || exit 1
  done
done
~~~

The positive controls all build. A positive distance cuts material from
the selected box corner. A negative distance would extend the bevel
past the original faces. At zero the bevel degenerates. The worker now
reports invalid input only when the compiler names the final edge finish,
the operation is a chamfer or fillet and its size is nonpositive.
The [repeat](record.json) uses the same selection and sources, including
the original signed sizes. The judge and B18 rules are unchanged.
