# UpPart 0.2.0 black-box controls

The [Linux binary wheel](https://raw.githubusercontent.com/pzfreo/uppart/02381d3ee640f7f53c2fac61a813be43a8e2ab4d/wheels/uppart_cli-0.2.0+g20a73caa3a9642e2a360c5671e3bf658e283296c-py3-none-manylinux_2_35_x86_64.whl)
was frozen on the binary-artifacts branch on 2026-12-25 UTC, commit
02381d3ee640f7f53c2fac61a813be43a8e2ab4d, for compiler revision
20a73caa3a9642e2a360c5671e3bf658e283296c. Verified the supplied
SHA-256 digests before black-box use.

* Wheel `ceeb81d7d67c531ea4a1f23a69a4734172e7cab36045947285b7717cc8b25138`
* Executable `4037c2229aa746630f6d72c14d67afca7d38f979140df84e2497c1d65fb8335c`

Run `"$UPPART" build diagnostics/v020/placed.part -o target/placed.step`.
The half-ellipse control from [#14](../ellipse-band/README.md) and
this displaced copy each give one geometrically valid solid. Quiddity
0.7.3 solid_mass returns None for the XZ version and a volume of
603.1857894892402 mm³ for the tilted copy, consistent with 192π.
The washer gives 125.66370614359177 mm³ against 40π. Retain the exact
input frame in every scored case. The reader discrepancy is unresolved.

Both #15 horn placements, #16 edge additions, #17 skin grid, #18
tilted cut and #19 saddle chamfer still fail to build. The standard
#18 sketch builds. These issue numbers were closed upstream by the
time of the check. Only this specific artifact was tested. The #20
frustum, #21 chamfer, #22 positive and #24 named root still fail.
No control contributes to the Springcraft ledger.
