# [Holes starting at recessed frames](https://github.com/pzfreo/partup/issues/73)

PartUp 0.2.3, Linux x86-64, a4ad44b6d6618b089539006d73cc3136ea0f8f26. This is a Partdown 2 hole on a placed frame. An external drill must reach a recessed datum through the material in front of it.

### Original test

Use [rails.part](rails.part) and run `partup build rails.part -o rails.step`.

~~~text
partdown 2
part "Bored channel" {
  sketch channel on xy {
    outline = polygon([[-8,0],[8,0],[8,6],[-5,6],[-5,18],[8,18],[8,22],[-8,22]])
  }
  stock = extrude(channel,12)
  frame ledge = place(origin:[0,6,6],z:[0,1,0],x:[-1,0,0])
  drilling = hole(ledge, at: [0,0], d: 4, depth: 6)
}
~~~

The channel section has area 16 × (6 + 4) + 3 × 12 = 196 mm². The axis points toward +Y. The datum and depth put the drill floor at y = 6 − 6 = 0. A radius 2 drill from outside reaches the near rail at y = 22, exits at 18, re-enters at 6 and exits at 0. The bore misses the connecting web. Expected volume is 2352 − 40π = 2226.336293856408 mm³. The STEP from PartUp measures 2276.601776313847 mm³ = 2352 − 24π. Only the lower rail was drilled.

For a control put the datum at [0,22,6] and use depth 22, keeping the same floor. Volume becomes 2226.336293856410 mm³. Moving the original datum to y = 5.99 with depth 6 leaves a 0.01 mm skin as well as the intact upper rail in 0.2.3.

### Public evidence for the entry rule

giovo90/ramie-robotyczne, d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2, accessed 2026-12-25. No licence found. Links only.

- [Saddle source](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/siodlo.part.txt#L26-L27) and [published STEP 06](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/06_siodlo_kolumny.step). The four axes at x = −120 or −140 and z = 18 or 72 have datum y = −67 and depth 18. Every axis has radius 2.75 rings at y = 56, 44, −66.99 and −84.99. Both separated walls are drilled to the outside, including the 0.01 mm above the datum.
- [Housing source](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/korpus_j1.part.txt#L38-L39) and [published STEP 22](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/22_korpus_j1.step). At y = −16 and z = −10 the datum is x = −55 and depth 12. Radius 2.75 circles occur at x = 41 and −67. This checks only the identified feature at the pinned revision.

Please test recessed datums with and without intervening gaps. Keep the inward depth measured from the frame. These examples do not establish counterbore or countersink rules.

The [solid web](web.part) checks a connected block under the same
interpretation. The drill floor is at z = 3. The expected volume is
2880 − 48π mm³. PartUp returns 2880 − 12π mm³, leaving an enclosed
cavity between z = 3 and 6.
