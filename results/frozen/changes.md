# Changes from the mixed-build history

All 33 changes came from prior passes. None of the other 5,184 IDs
changed outcome or result. The comparison spans different compiler
builds and enabled checks. These are observed causes of the new marks.
They do not establish 33 new compiler defects.

## 16 refusals on contact unions

PartUp declined the union export with a retraced planar inner wire at a non-manifold contact. The judge recorded refused. This affected ten line contacts, four touching cones and two cone apex cuts. No final union STEP exists to measure.

* [`cone-apex-cuts-31bf853175b66109`](../../suite/cases/cone-apex-cuts-31bf853175b66109/index.json)
* [`cone-apex-cuts-c4c29686b3550722`](../../suite/cases/cone-apex-cuts-c4c29686b3550722/index.json)
* [`cones-touching-19c5ce9b274b6809`](../../suite/cases/cones-touching-19c5ce9b274b6809/index.json)
* [`cones-touching-a9e6fb7eab97f182`](../../suite/cases/cones-touching-a9e6fb7eab97f182/index.json)
* [`cones-touching-c244c4c0cabe9ea0`](../../suite/cases/cones-touching-c244c4c0cabe9ea0/index.json)
* [`cones-touching-f38821a07e07effe`](../../suite/cases/cones-touching-f38821a07e07effe/index.json)
* [`line-contact-003746842a0aa0d4`](../../suite/cases/line-contact-003746842a0aa0d4/index.json)
* [`line-contact-0c0d9ea83e160f10`](../../suite/cases/line-contact-0c0d9ea83e160f10/index.json)
* [`line-contact-4db798fe2fe4c3e4`](../../suite/cases/line-contact-4db798fe2fe4c3e4/index.json)
* [`line-contact-4e15ae025da88ff3`](../../suite/cases/line-contact-4e15ae025da88ff3/index.json)
* [`line-contact-68330414a392a77a`](../../suite/cases/line-contact-68330414a392a77a/index.json)
* [`line-contact-9f4cb052ef154586`](../../suite/cases/line-contact-9f4cb052ef154586/index.json)
* [`line-contact-a115e2e2b3f3c72e`](../../suite/cases/line-contact-a115e2e2b3f3c72e/index.json)
* [`line-contact-c39b9ce8a3adf07f`](../../suite/cases/line-contact-c39b9ce8a3adf07f/index.json)
* [`line-contact-d1d2c35905dff137`](../../suite/cases/line-contact-d1d2c35905dff137/index.json)
* [`line-contact-f2a4578a54d25edb`](../../suite/cases/line-contact-f2a4578a54d25edb/index.json)

## 6 refusals on clearance queries

The historical runner did not advertise interference. The full configuration asked for it. The [worker](../../worker/main.rs#L875) could neither certify a positive gap nor measure a positive intersection. The result is a harness refusal.

* [`clear-inside-the-box-1e7c61ca8c0374a4`](../../suite/cases/clear-inside-the-box-1e7c61ca8c0374a4/index.json)
* [`clear-inside-the-box-26f7d87f86bd5e7a`](../../suite/cases/clear-inside-the-box-26f7d87f86bd5e7a/index.json)
* [`clear-inside-the-box-51b3eb29da5f4f4e`](../../suite/cases/clear-inside-the-box-51b3eb29da5f4f4e/index.json)
* [`clear-inside-the-box-6a8702aefe792c57`](../../suite/cases/clear-inside-the-box-6a8702aefe792c57/index.json)
* [`clear-inside-the-box-b78e16f494c65f9c`](../../suite/cases/clear-inside-the-box-b78e16f494c65f9c/index.json)
* [`clear-inside-the-box-ce0637099ba2b41b`](../../suite/cases/clear-inside-the-box-ce0637099ba2b41b/index.json)

## 8 unsupported plate fillets

Springcraft B18 requires rejection. Each diameter exceeds the thickness. PartUp reported `fillet consumes support`. The worker could not establish an invalid-input rejection from this message, so the judge awarded no refusal credit. The [earlier tests](../../pilots/v027/fillet-limits/README.md) recorded different diagnostics.

* [`fillet-plate-past-half-thickness-289ff31afff52579`](../../suite/cases/fillet-plate-past-half-thickness-289ff31afff52579/index.json)
* [`fillet-plate-past-half-thickness-2d9bd9ef7beee096`](../../suite/cases/fillet-plate-past-half-thickness-2d9bd9ef7beee096/index.json)
* [`fillet-plate-past-half-thickness-41789496be7e3702`](../../suite/cases/fillet-plate-past-half-thickness-41789496be7e3702/index.json)
* [`fillet-plate-past-half-thickness-41aabafc2a197002`](../../suite/cases/fillet-plate-past-half-thickness-41aabafc2a197002/index.json)
* [`fillet-plate-past-half-thickness-47141c8f7295d80d`](../../suite/cases/fillet-plate-past-half-thickness-47141c8f7295d80d/index.json)
* [`fillet-plate-past-half-thickness-6f8f6c0dd30ab821`](../../suite/cases/fillet-plate-past-half-thickness-6f8f6c0dd30ab821/index.json)
* [`fillet-plate-past-half-thickness-a2d92f567030b8bd`](../../suite/cases/fillet-plate-past-half-thickness-a2d92f567030b8bd/index.json)
* [`fillet-plate-past-half-thickness-bf3666c262509180`](../../suite/cases/fillet-plate-past-half-thickness-bf3666c262509180/index.json)

## 3 failed loft round trips

Springcraft B17 checked STEP reimport of the loft and box union. The previous records lacked this check. Only surface area exceeded its bound in each case. The judge assigned tier 1e-3 and outcome fail. [Both readers](lofts/README.md) confirm the area change on identical exports. PartUp [#149](https://github.com/pzfreo/partup/issues/149) tracks it.

* [`lofts-equal-sections-5a3bf7e80e85682e`](../../suite/cases/lofts-equal-sections-5a3bf7e80e85682e/index.json) — area error 6.576153 mm², allowance 0.003615 mm²
* [`lofts-equal-sections-5f55cd6c4d23b189`](../../suite/cases/lofts-equal-sections-5f55cd6c4d23b189/index.json) — area error 7.412062 mm², allowance 0.003603 mm²
* [`lofts-equal-sections-c761635ac9dd1d75`](../../suite/cases/lofts-equal-sections-c761635ac9dd1d75/index.json) — area error 2.956118 mm², allowance 0.003588 mm²
