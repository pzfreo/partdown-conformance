# Partdown evidence

> **Unconfirmed and excluded.** The [RAVEN hold](holds/RAVEN.md) overrides the
> historical review, its replay instructions and any downstream citations.
> Keep the records pending Paul’s decision.

The [latest syntax audit](discovery/syntax-audit/README.md) separates documented
limits, missing public evidence and translator gaps. It includes the
updated PartUp language guide and a per-ID historical crosswalk.

The [public evidence policy](../CLEAN_ROOM.md) applies to all sources.
The [discovery archive](discovery/README.md) and [Partdown 3 review](partdown3/README.md)
are research records. Some historical links refer to the pre-rewrite tree at
842f4148287f0a25fa99931ab70264f980f0509d. Only Partdown 2 is used in the corpus.

## Direct input forms

The PartUp 0.2.4 [reference review](discovery/partup-reference.md) pins
commit e6ebf4b71843872f512358eb67f0a4e665521980, 25 December 2026,
Apache 2.0. Rechecked 25 December 2026 UTC.

* [Solid features](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/features.md)
  document frames, extrusion, revolution and named two-operand Booleans.
* [Profiles](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/profiles.md)
  and [finishing](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/finishes.md)
  cover region expressions, circles and edge selection by supplied points.
* [Public profile and loft observations](discovery/README.md#loft-sweep-and-edge-selection-follow-up)
  and [direct STEP input](discovery/edits/README.md#direct-step-import)
  supply further independent evidence. [Shell selection](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/spinner/models/parts/e_shroud.part.txt#L11)
  by proximity was observed on 24 December 2026 UTC, with no root licence
  identified. No design files are copied from this source.

None of these observations supplies a benchmark answer or establishes
that a particular compiler implements the form correctly.

Read an archive citation with `git show 842f41482:path/to/file`.
Archived code and measurements are outside the active suite.

## Signed partial turns about local y

Reviewed 2026-12-25 UTC. [Pool corner source](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/source/hip.part#L25-L33)
and its [published outside corner](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/step/outside-corner.step)
at a6f334b390e0fb6f7af46fa6918b45239ee2be49, CC0-1.0, are documented in
[the public audit](https://github.com/pzfreo/partup/issues/36). The audit
reports a positive XZ quarter turn from +X into −Y. See the
[rotary notes](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/rotary.md)
and [signed angles](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/features.md)
at e6ebf4b71843872f512358eb67f0a4e665521980, Apache-2.0.

Springcraft's [revolution](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs#L182-L187)
turns from +X into +Y about +Z. For a sketch with local axes X and Z
we therefore negate the signed angle. The extension to rigid placements
is inferred from frame covariance. Applying a rigid rotation to the
meridian and its local axis must rotate the result by that rotation.
The choice is independent of the compiler's response. No other local
axis convention is inferred. Full turns are unchanged.
