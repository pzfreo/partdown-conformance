Default Linux x86-64 CLI at `ec626ea0733bd74c05dd694f780d33728f906f50` rejects a named feature pair in a Partdown 2 fillet. Save this original example as `post.part`.

```text
partdown 2
part "Pedestal" {
  sketch plinth on xy(0) { pad = rect(24,20) }
  slab = extrude(plinth,4)
  sketch peg on xy(4) { disc = circle(d:8) }
  boss = extrude(peg,8)
  root = fillet(edges(slab, boss, concave),1)
}
```

Run `uppart build post.part -o post.step` with experimental features off. The CLI exits 1 with `post.part:7:29: expected "circular"`. Omitting `, concave` gives the same parser failure. Removing the fillet line builds the pedestal.

Expected the concave edge shared by the slab and boss to receive a 1 mm root fillet. Their only shared boundary edge is the circle of radius 4 at z = 4. The top edge of the boss stays sharp. In a meridian the quarter circle is centred at (radius 5, z 5) and is tangent to both faces. Added height above the base at radius r is 1 − √(1 − (r−5)²) for 4 ≤ r ≤ 5. Its integral weighted by 2πr gives a volume increase of 2π(29/6 − 5π/4) mm³ over 1920 + 128π mm³.

Public Partdown 2 examples for the selector grammar follow.

* The [anchor](https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/cord_anchor.part.txt#L30) and [glass plate](https://github.com/YiannisBourkelis/autoptis/blob/4d02ad98e0f0fb1afeb032112c97254fdfded792/hardware/case/source/glass_plate.part.txt#L63) use two extrusion names and a concavity filter. Both are at `4d02ad98e0f0fb1afeb032112c97254fdfded792`, 2026-12-23 UTC, MIT.
* The [cylinder head](https://github.com/rjbarbour/aprilia-450/blob/41f70276675b1f35692d03712c137ec335c78a0f/model/source/head.part.txt#L126) uses a pair of named cuts without a filter, commit `41f70276675b1f35692d03712c137ec335c78a0f`, 2026-12-24 UTC, no detected root licence.
