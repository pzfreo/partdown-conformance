PartUp 0.2.1 Linux x86-64, e1b0e31f2ad1c3b05797d3ef97fbb335d80e62bc, default options. The loft-cut example in #59 now works. This independent example uses an imported tool. Spinning its cut succeeds silently and leaves three holes missing.

Save these sibling files as hole.part and ports.part.

```text
partdown 2
part "Slot" {
  sketch plan on xy(0) { cutout = rect(2,2,center:[4,0]) }
  tool = extrude(plan,3)
}
```
```text
partdown 2
part "Slots" {
  sketch plan on xy(0) { base = rect(12,12,center:[0,0]) }
  stock = extrude(plan,3)
  use cutter = part("hole.part")
  gap0 = cut(import: cutter, origin: place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]))
  gaps = spin(gap0, count: 4, about: z)
}
```

Run `partup build ports.part -o ports.step`. Inspect the plate or integrate its STEP solid. Both runs gave 420 mm³ and 448 mm², identical to omitting the final spin. Only the original port is open.

With four rotational copies the square ports have centres (±4,0) and (0,±4). They are disjoint and fully inside the stock. Expected volume is 12 × 12 × 3 − 4 × 2 × 2 × 3 = 384 mm³. The 432 mm² external area loses two 4 mm² squares per port and gains 24 mm² of port walls per port, giving 496 mm². Replacing the spin with three extra imported cuts using x directions [0,-1,0], [-1,0,0] and [0,1,0] gives both predicted quantities.

As a second check, change the tool to rect(3,2,center:[5.5,0]). Each cut should remove 2 × 2 × 3. The measured volume instead increases from 420 to 438 mm³, consistent with three added overhangs of 1 × 2 × 3.

Please preserve subtraction on every instance, or reject unsupported imported-cut patterns explicitly. The public examples in #59 and #61 establish spin on a named cut and imported cuts separately. This test checks their composition.
