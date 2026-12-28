# Independent mathematical conformance

> **Evidence hold pending Paul’s decision.** RAVEN-AMPS hardware is excluded.
> Do not use its source, STEP, notes, derived claims or controls, including
> PartUp #84, #85 and #133. Do not implement flange from them. Preserve all
> records. See the [hold register](evidence/holds/RAVEN.md) before any reuse.

## Paul’s approved workflow (supersedes older process notes)

Pin PartUp 0.2.20 until Paul names a successor. Record commit and executable
SHA-256. On each release run every complete non-pass and a fixed sample
of 200 passes across families. Expand any broken sample to its full family.
Prefer v2, count v3 where v2 lacks a form. Combinations of individually
public constructs are allowed. Mark them inferred and cite each source.
Report disjoint v2, v3 and inferred passes and a deduplicated provisional
total with build per ID. Never publish a mixed total. Run all 5,217 once
on one release only when unblocked work finishes or Paul requests a score.

Group misses by missing operation, largest first. Translate five evidenced
groups together, starting with two-distance chamfers, existing-face drafts,
closed shells, scaling and mirroring. After 15 minutes without public syntax
block a group until new public evidence appears. Never invent keywords or
arguments, use directEdit, precisionSweep or readStep, or decompose an operation.
For every scored command require a pinned public source in evidence/operations.csv.
Treat union(a,b), difference(a,b) and intersection(a,b) as PartUp extensions.
Use & for sketch intersection. Exclude shape products with * from scoring. Numeric multiplication is unaffected.
Use a sibling import for addition or a sibling cut with outside for intersection.
Stage combined stock as a named import before a face pick. Audit every sibling
and the actual judge requests before carrying forward an older pass.
Exclude all 33 sequential drill batches and separate per-edge finish edits.
Paul lifted the closed-shell placement and phone (#180) holds. Count
closed-shell passes as inferred. Apply evidence exclusions to their sources
and derived claims only. Shared case IDs never block independent work.
Do not read HANDOVER-history.md.

Smoke-test three per group within ten minutes total. Compare generated files
and run only changed cases, or all users of changed worker/measurement code.
Carry other results forward. Use the second reader once per loop on failures
only. Rule out translator, worker and reader faults and reproduce on the
pinned release. Search pzfreo/partup issues first. Update matching issues or
file one per cause for wrong geometry, valid refusals, crashes, timeouts,
bad STEP or misleading errors. Include minimal .part, command, version,
affected IDs, actual and mathematical expectation, and inference with links.
Do not fix PartUp or wait for fixes.

One commit per loop, one results CSV, one evidence table by operation,
short handover. No new pilots, per-case notes or other Markdown files.
Report gains, regressions, issues and provisional counts each loop. Continue
until only blocked or PartUp-dependent groups remain. List their counts
and open issues ranked by affected IDs.

## Purpose and publication

Build a reproducible benchmark we can publish with Springcraft to show
what Partdown can express and how accurately PartUp compiles it. Report
these two questions separately. Keep failures and unsupported cases visible.

Springcraft supplies the inputs, mathematical checks, tolerances and judge.
Each modelling request must go through a readable standalone Partdown
file that another compiler could run. Prefer Partdown 2. Use Partdown 3
only for an operation without a faithful Partdown 2 expression after
reviewing the public evidence. Record the missing semantics and evidence
for each fallback. Track both versions separately and count each ID only
once in combined coverage. Invoke the existing PartUp build CLI.
Quiddity independently reads and measures only the exported STEP. Never
bypass the language with a CAD session or call a kernel to create, repair
or edit geometry in the harness. Keep STEP input fixtures opaque.

Distinguish missing evidence, language limits, compiler gaps or defects,
and harness or measurement problems. Name affected cases and explain why
they cannot run. A compiled file is not a passed case. Preserve exact
inputs, versions and results for reproduction. Label compiler-plus-reader
results explicitly. Confirm the methodology with Springcraft before making
any official kernel-comparison claim. Publication is a goal and requires
separate authorization.

Read [CLEAN_ROOM.md](CLEAN_ROOM.md), [HANDOVER.md](HANDOVER.md) and [evidence/README.md](evidence/README.md) before technical work. Use a clean session with only the benchmark workspace, documented inputs and necessary tools.

Public Partdown files and the matching STEP files published with them may inform compiler and conformance work. Record links, commit, access date and licence under the [public evidence policy](CLEAN_ROOM.md#public-evidence). Keep private test results and our own ShapeKit runs out of language evidence. PartUp outputs are allowed for implementation checks against independently derived expectations.
Read unlicensed public designs only for evidence. Never copy them. Skip restrictively licensed files and follow the licence terms on any copying.

[Private feedback procedure](CLEAN_ROOM.md#what-may-cross-back) — Accept only the approved general question. Establish the rule independently before designing a test. Send only independently reproduced defects and their basis to PartUp.

- Keep answers, checks, comparison tolerances and the original judge intact. Use independent geometry and public language evidence. Keep experimental features and pilot scores separate.
- Do not open partdown-compatibility, its private reports, run artifacts, associated scratch directories or prior validation conversations.
- Keep private comparison work in a dedicated compatibility session. If exposed, stop affected work and follow the exposure procedure in CLEAN_ROOM.md.
- Maintain HANDOVER.md under 40 lines. Review staged files for unrelated work and restricted data.

## Independent second opinions

Quiddity remains the primary reader. Use Open CASCADE (OCCT) only for
diagnosing misses on the same saved PartUp exports and for analytic reader
controls. Neither reader may construct, repair or edit the test geometry.
Keep both original judge marks, the reason for each and the exact STEP
hashes. Report disagreement even when only the failure reasons differ.
Never pick the more favourable mark. OCCT volume alone cannot settle a
1e-7 result, particularly on curved boundaries. A measuring fault needs
evidence such as an exact formula or paired readings on identical bytes
that isolate the fault. Keep unresolved cases under review. A measuring
fault is a diagnosis, never an automatic pass or a fourth final outcome.

## Springcraft operation boundary

Use the requested Partdown operation directly when supported. The only
constructor alternatives are the ones Springcraft itself supplies and
permits. Never synthesize a missing operation, modify a witness or
reconstruct geometry in a harness. Python may stage inputs, invoke PartUp
and collect measurements only. Keep compiler observations separate from
original Springcraft verdicts. Do not restore the legacy translation paths.

## Case outcomes

Report the original judge verdict and a separate review for each ID.
Use the following labels when an operation lacks a faithful mapping.

* **A - Documented language limit** requires affirmative public evidence
  that Partdown 2 excludes the operation. Cite the rule and its scope.
* **B - No public evidence either way** means the reviewed material
  establishes neither a faithful expression nor a prohibition. Name the
  missing semantics. Reopen when evidence changes.
* **C - Translator gap** means public syntax exists and our translator
  does not yet handle it. Cite the form and prioritise implementation.
  Keep this open until a faithful translation is available.
* Never present B or C as a language limitation. An unsupported judge
  verdict, a missing manual entry or one compiler rejection proves no
  such limit. Keep unreviewed inputs separate from all three labels.
* **Harness measurement pending** is an open infrastructure diagnosis.
  Use it when all requested solids build and the harness still owes a reviewed
  measurement. Keep the original verdict and track the outstanding query.
  This includes sections, projections, assembly interference and display
  queries on supplied solids. Track conflicting reader marks under review.
* **PartUp issue** means a faithful program is rejected or produces an
  independently verified incorrect result. Save a reproducer, the expected
  behaviour and compiler version. Link the issue where available.
* **Pass** requires the original Springcraft checks to pass for the complete
  request with the intended operation.

Keep raw verdicts unchanged alongside these outcomes. Investigate translation,
harness and reader problems before assigning a cause. Cases awaiting review
have no outcome yet. Never infer language limits from gaps in the serializer
or compiler defects from a judge verdict alone.
