# Partdown 2 syntax checks

## [Unary rounding](https://github.com/pzfreo/partup/issues/75)

Linux x86-64 PartUp 0.2.3 at a4ad44b6d6618b089539006d73cc3136ea0f8f26. Public source at giovo90/ramie-robotyczne d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2, accessed 2026-12-25, no licence found. Links only.

[Published Partdown 2 expression](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/pas.part.txt#L12) uses a single-argument round function in a length calculation for the designation. This is syntax evidence. It does not specify midpoint behaviour.

Original test for a non-tie input. Use [count.part](count.part) and run `partup build count.part -o count.step`.

~~~text
partdown 2
part "Spacers" {
  let n = round(17 / 3)
  sketch base on xy { disc = circle(r:2) }
  stock = extrude(base,n)
}
~~~

The parser/evaluator returns `unknown function or wrong argument count: round`. With ordinary nearest-integer rounding, 17/3 is closer to 6 than to 5. A radius 2 cylinder at that length has volume 24π mm³ and area 32π mm². The literal 6 control builds and gives 75.39822368615508 mm³ and 100.53096491487342 mm². Please support the unary form and keep tie handling separate until established.

## [Indexed extrusion sides](https://github.com/pzfreo/partup/issues/32#issuecomment-8071235229)

Related indexed form in a hole target. Linux x86-64 PartUp 0.2.3 at a4ad44b6d6618b089539006d73cc3136ea0f8f26. Public source at giovo90/ramie-robotyczne d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2, accessed 2026-12-25, no licence found. Links only.

[Rail source](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/szyna_x.part.txt#L13) uses a side reference with edge[6] in a hole call. The [assembly](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/main.asm.txt) sets lengths 3000 and 2000. The [published assembly STEP](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/00_zlozenie.step) has 50 counterbored stations for the 3000 mm rail, with axes parallel to Y at z = 0. The axes do not support inferring a top-facing hole from the sixth listed polygon segment. Index ordering and frame orientation need further evidence.

Original parser control. Use [flank.part](flank.part) and run `partup build flank.part -o flank.step`.

~~~text
partdown 2
part "Plate" {
  sketch shape on yz {
    outline = polygon([[-8,0],[8,0],[8,6],[6,8],[6,12],[4,14],[-4,14],[-8,10]])
  }
  stock = extrude(shape,30)
  port = hole(stock.side(edge[6]), at: [15,0], d: 2)
}
~~~

The parser returns `7:25: expected ","` at the indexed side call. Replacing the target with stock.top and the point with [0,5] builds. The test concerns parsing the indexed target only. I have no independent rule yet for mapping arbitrary indices to faces.
