# Unequal chamfers on two surfaces

[Input screen](contacts.csv) · [Section solver](contacts.py)

All 14 remaining two-surface treatments specify a first setback twice
the second. This screen reads the operation parameters and geometry
only. It calls neither a compiler nor a judge.

For an edge point q on two regular supports, the cross product of the
outward normals gives the edge tangent. For each face intersect its
support with a circle about q in the normal plane. The radius is its
specified setback. Start along the projection of the other normal onto
the face, pointing outside the other solid for a union. For A minus B
the retained part of B is inside A, so reverse that direction on B.
Find the contact by bisecting the signed distance on the circle.
Check that each point lies on its finite support, on the retained
side and at the requested distance.

Join those two contacts. Step along the tangent by 10%, 20% and 30%
of the smaller setback, projecting each predictor back onto both
surfaces. For lines p + t u and q + s v the distance is
| (q − p) · (u × v) | / |u × v|. The last column reports the largest
of the three distances to the witness ruling. All exceed 0.00087 mm,
with numerical residuals below 1e-11 mm in the section solve.
These are numerical diagnostics, not formal interval bounds.

The sampled rulings are skew. A translation of one section produces
parallel rulings. Homothetic sections with changing scale give
concurrent rulings. Neither construction fits these contacts. A
general ruled patch would still require both contact curves and their
point correspondence. No exact spelling for those patches or two
independent setbacks was found in the [round 60 survey](../../observed/families/coverage/README.md#other-geometry-reviewed-alongside-round-60).
Keep the independent distances and specified face.

From the repository root with the pinned Springcraft checkout available, run

```sh
cargo run --locked --release --manifest-path original/Cargo.toml --features observed --example unequal_inputs >target/unequal.txt
python3 -B diagnostics/unequal/contacts.py <target/unequal.txt >target/contacts.csv
cmp target/contacts.csv diagnostics/unequal/contacts.csv
```
