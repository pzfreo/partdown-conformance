PartUp CLI 0.2.0 on Linux x86-64 at 20a73caa3a9642e2a360c5671e3bf658e283296c. Three original sibling files, no flags. The intermediate part builds from disk. Importing it in turn gives `tool requires source path` even with all three files present. Please preserve the intermediate source location when resolving its own sibling tool, or identify a nesting restriction in the diagnostic if intentional.

Save as `notch.part`.

```text
partdown 2
part "Slot" {
  sketch plan on xy(0) { cutout = rect(3,2,center:[5.5,0]) }
  tool = extrude(plan,3)
}
```

Save as `window.part`.

```text
partdown 2
part "Window" {
  sketch plan on xy(0) { base = rect(12,12,center:[0,0]) }
  stock = extrude(plan,3)
  use cutter = part("notch.part")
  gap0 = cut(import: cutter, origin: place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]))
}
```

Save as `frame.part`.

```text
partdown 2
part "Retaining ring" {
  sketch blank on xy(0) { base = rect(16,16,center:[0,0]) }
  stock = extrude(blank,3)
  use ports = part("window.part")
  bore = cut(import: ports, origin: place(origin:[0,0,0],z:[0,0,1],x:[1,0,0]))
}
```

```sh
partup build window.part -o window.step
partup build frame.part -o frame.step
```

The first builds. The second exits 1 with `tool requires source path`. Reproduced from the sibling directory and from its parent tree with a fresh destination. Removing the use and cut lines in window.part lets frame.part build.

All three prisms have height 3. The slot intersects the square window over [4,6] × [−1,1], so the window volume is 12² × 3 − 12 = 420 mm³. If nested tools retain their ordinary meaning, the remaining frame volume is 16² × 3 − 420 = 348 mm³. The first build measures 420 mm³. The unnotched control measures 336.00000000000006 mm³, as expected.

The [public Partdown 2 valve](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-p26-igne-valf/kaynak/valve_body.part.txt#L67-L71) at a292d275be81e9630649d639d7385da89f8040e5, 24 December 2026 UTC, no root licence detected, establishes single-level tool usage. This example tests composability. The public example does not establish a permitted depth.
