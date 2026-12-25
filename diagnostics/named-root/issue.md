Default Linux x86-64 CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e`. Save the original design below as `root.part` and run `uppart build root.part -o root.step`.

```text
partdown 2
part "Raised pad" {
  sketch plate on xy(0) { profile = rect(84,50) }
  base = extrude(plate,10)
  sketch round on base.top { disk = circle(d:36) }
  boss = extrude(round,18)
  toe = fillet(edges(base.top,boss.sides,concave),3)
}
```

It exits 1 at 7:36 with `expected bottom cap`. Omitting the toe builds. Changing only the selector to `edges(base,boss,concave)` also builds and exports a toroidal support with radii 21 and 3. This is the feature-name form from #8. The failing selector names the particular faces.

The unique concave intersection of the upper plane and boss wall is the radius 18 circle at height 10. The root fillet should have a quarter-circle meridian of radius 3 centred at (radius 21, height 13), tangent at (21,10) and (18,13). It clears the nearest outer edge at radius 25.

[Public Partdown 2 design, line 27](https://github.com/yuechen-li-dev/Aetheris/blob/561a8be893f2f2ab2d06df32d7c726bacc28d845/fixtures/Canonical/DeclaredParts/parts/pedestal.part#L27) and [published STEP](https://github.com/yuechen-li-dev/Aetheris/blob/561a8be893f2f2ab2d06df32d7c726bacc28d845/fixtures/Canonical/DeclaredParts/parts/pedestal.step#L124-L126), 561a8be893f2f2ab2d06df32d7c726bacc28d845, 2026-12-25 UTC, repository licence GNU AGPL v3. The design uses the named top and sides selector. STEP #120 has radii 26 and 4 at height 16, consistent with the design’s radius 22 boss on a 12 mm plate. No third-party source or STEP file is attached.
