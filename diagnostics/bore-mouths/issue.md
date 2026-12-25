UpPart 0.2.0 Linux x86-64 at `20a73caa3a9642e2a360c5671e3bf658e283296c`, default settings. Save this original example as `bore.part`.

```text
partdown 2
part "Bore mouths" {
  sketch plan on xy(0) { footprint = rect(28,22,center:[0,0]) }
  deck = extrude(plan,8)
  sketch drill on xy(0) { disk = circle(d:10) }
  bore = cut(drill)
  bevel = chamfer(edges(bore.walls, deck),1)
}
```

Run `uppart build bore.part -o bore.step` with a fresh output path. It exits 1 at 7:35 with `expected cap`. Reproduced twice. Changing only the selector to `edges(bore, deck)` builds successfully. This form combines a through-cut wall group and a whole extrusion, distinct from the blind floor in #9, the side-face filter in #12 and the concave root in #24.

Expected two 1 mm equal chamfers where the radius 5 through wall meets the two outer faces. The resulting void is a length 6 cylinder and two height 1 frusta with radii 5 and 6. The remaining volume is 28·22·8 − π(6·25 + 2·(25+30+36)/3) = 4266.17114764375 mm³. The feature-pair control returns 4266.1711476437495 mm³ via Quiddity 0.7.3.

[Published Partdown 2 tray](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/battery-tray-6in-hull/source/tray.part#L122-L135) and [accompanying STEP](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/battery-tray-6in-hull/step/tray.step#L1135-L1137), 2bd940d352dc0a442acb827d54329cc4afcdb821, 2026-12-25 UTC, MIT. Line 135 selects the slot walls and floor extrusion. Eight rounded rectangles with four corners each yield 32 cones at each face. STEP has 32 outward toward −Z and 32 toward +Z, all at 45°. The radius grows from 2 to 2.8 over 0.8 mm at both mouths. No third-party files are attached.
