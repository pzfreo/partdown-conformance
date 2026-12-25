# [Thread-only bores](https://github.com/pzfreo/partup/issues/44#issuecomment-8071163880)

PartUp 0.2.3 still requires d. The published Partdown 2 files below now establish the bore sizes for two specific thread designations. All five pairs are from giovo90/ramie-robotyczne at d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2, accessed 2026-12-25. No licence found. Links only.

| Partdown 2 | Published STEP | Geometry |
|---|---|---|
| [plyta_x](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/plyta_x.part.txt#L16) | [05](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/05_plyta_wozkow_x.step) | Two M4 through holes on the top, 10 mm deep |
| [plyta_z](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/plyta_z.part.txt#L13-L15) | [21](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/21_plyta_osi_z.step) | Six M5 through holes on the right and two on the left, 10 mm deep |
| [nasada](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/nasada.part.txt#L18) | [32](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/32_nasada_ramienia.step) | Four blind M4 holes on a 56 mm bolt circle, 14 mm deep |
| [blacha_kolumny](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/blacha_kolumny.part.txt#L18) | [37](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/37_blacha_kolumny.step) | Sixteen M4 holes on a 60 mm pitch, 5 mm deep |
| [zab_tacy](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/zab_tacy.part.txt#L13) | [51](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/step/51_zab_tacy_z_hakiem.step) | Two M4 holes through a 5 mm plate at x = 7 and 21 |

I checked the axes, centres, cylinder radii and circular end boundaries at the design depths in millimetres. The STEP files contain 24 M4 bores of diameter 3.3 mm and eight M5 bores of diameter 4.2 mm. Each carries the corresponding nominal bore dimension and M4 THREAD or M5 THREAD PMI. The blind M4 example has circles at 0 and 14 mm. These files do not establish a general tap table or an explicit thread helix.

Original reproducer, saved as plate.part

~~~text
partdown 2
part "Anchor" {
  sketch plan on xy { plate = rect(24,16,center:[0,0]) }
  stock = extrude(plan,8)
  tap = hole(stock.top, at: [0,0], thread: "M4")
}
~~~

Run `partup build plate.part -o plate.step` using the Linux 0.2.3 wheel at a4ad44b6d6618b089539006d73cc3136ea0f8f26. Line 5 gives `expected "d"`. The M5 and blind M4 variants give the same error. For the through M4 test expect volume 3072 − 8π(1.65)² mm³. For M5 use radius 2.1 mm. For M4 with depth 5 use 3072 − 5π(1.65)² mm³. All three explicit-diameter controls build and match the formulas. Please retain the designation separately from the bore diameter.

[Through M4](plate.part) · [Through M5](plate5.part) · [Blind M4](blind.part)

Save the five linked public exports to a temporary directory as
05.step, 21.step, 32.step, 37.step and 51.step. Run the check from
the repository root with that directory as the argument.

~~~sh
python3 -B diagnostics/thread-hole/published.py "$work"
~~~

The [checker](published.py) reads the specific AP242 layout in this
snapshot. It verifies the nominal value and thread label counts,
cylindrical supports, their directions and the two end rings per bore.
It does not associate individual PMI records with topology.
