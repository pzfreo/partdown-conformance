# RAVEN-AMPS evidence hold

**Unconfirmed. Stop use pending Paul’s decision.** 26 December 2026 UTC.

Earlier research read restricted hardware source and STEP files despite
the licence exclusion. It also used their measurements in reports.
This hold applies to all revisions, cached copies, derivatives, screenshots,
tables and downstream summaries. It overrides previous instructions to
download, inspect or replay these examples. Do not use them for language
rules, code, tests, scores or publication. Do not implement flange from them.
Preserve everything. Do not clean up, rewrite history or remove files pending
Paul’s decision. See [CLEAN_ROOM.md](../../CLEAN_ROOM.md#exposure-and-review).

The earlier guide and issue reports were also used in this conversation.
I mistakenly treated the guide as independent support for the scope of
PartUp #133. It cites the affected reports. No enclosure geometry, source
fragments or measurements are needed for this inventory.

## Issue and test register

PartUp paths below refer to public revision
[163100002893197291dd0518ca213271d81568a8](https://github.com/pzfreo/partup/tree/163100002893197291dd0518ca213271d81568a8)
of 26 December 2026, reviewed that day, Apache-2.0. A guide's licence
does not clear its underlying evidence. Hold comments were added and
verified. No issue was closed, reopened or deleted.

| Record | Status and scope |
|---|---|
| [#84 and its original follow-up comment 8075248631](https://github.com/pzfreo/partup/issues/84#issuecomment-8089203843) | Closed. **Unconfirmed** repeated flute geometry, cutter sizes and angular placements. Includes the report and follow-up. |
| [#85](https://github.com/pzfreo/partup/issues/85#issuecomment-8089204695) | Closed. **Unconfirmed** flange dimensions and behaviour, grid positioning, stroke width, arc and slot measurements. |
| [#133](https://github.com/pzfreo/partup/issues/133#issuecomment-8089202651) | Open. **On hold**. Inherits #85 via the guide. Do not implement. The mathematical identities alone establish no Partdown operation. |
| [PartUp preview guide, lines 54–76](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/docs/guide/partdown-3/index.md#L54-L76) | **Unconfirmed** dimension reports, including all three subsections. The statement about current compiler limitations is a statement about PartUp only. |
| [PartUp PROVENANCE.md, lines 939–941](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/PROVENANCE.md#L939-L941) and [HANDOVER.md, lines 149–151](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/HANDOVER.md#L149-L151) | Record how the issue reports reached the tests. The authors describe independently chosen dimensions. The choice of language constraints still depends on the reports. |
| [tests/evidence_controls.rs, v3_flutes](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/tests/evidence_controls.rs#L77) | **Unconfirmed** control from #84. |
| [v3_grid_and_strokes](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/tests/evidence_controls.rs#L88) and [v3_straight_wall_dimensions](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/tests/evidence_controls.rs#L130) | **Unconfirmed** controls from #85. Explicitly constructing a wall cannot validate a flange operation. |
| PartUp docs/language-audit.md line 207 and docs/compatibility.md | Search index references to the shared test file. No dependency established merely by filename. The latter was not opened. Review any aggregate relying on the three controls before reuse. |

Other tests in the shared file and the adjacent Partdown 2 issue #83
are not implicated just because of the shared location. Public PartUp
records have hold notices via the issues. The external files themselves
have not been edited or disabled. An unexposed PartUp reviewer must trace
any further dependencies before using these tests as acceptance criteria.

## Conformance repository inventory

Paths and line numbers refer to the snapshot **before** the new notices,
`1a2f2873ea12ee6cf6191713c44a949a3b13f46b`. Each listed scope is
**unconfirmed and excluded** unless a narrower scope is identified.
All row numbers are one-based including the header. No archived checker
was executed. Preserve older revisions as historical records only.

| Path or artifact | Scope |
|---|---|
| evidence/partdown3/README.md | Entire comparison, date and writer inferences, claims of changes or novelty, geometry interpretations, proposals based on them, and replay instructions. |
| evidence/partdown3/raven.csv and observations.txt | All 30 manifest entries and the complete derived audit output. |
| evidence/partdown3/flanges.md | Source-based Partdown 3 claims and issue scope. Separate engineering formulas and the Partdown 2 filename check do not establish flange support. |
| evidence/partdown3/baseline.csv | Partdown 2 comparator only. No matching RAVEN hash found. The comparison to the excluded sample is unconfirmed. No blanket clearance of other licences. |
| evidence/partdown3/coverage-at-review.csv and leads.csv | Historical benchmark counts have a separate ledger. Hold the conclusions and prioritisation attributed to the comparison. All 21 IDs, including the nine proposed, are listed below. |
| evidence/discovery/README.md | Mixed survey totals at lines 14–28, encoder note 77–80, dating section 85–95, #84 reference 140–141 and entire Partdown 3 follow-up 144–165. Do not use the group totals as a clean sample. |
| evidence/discovery/additions.csv | Lines 2–18 and 500–512, 30 entries. |
| evidence/discovery/pairs.csv | Lines 6–7 only. The two earlier Partdown 2 pairs use other publishers. |
| evidence/discovery/version3-pairs.csv | All six entries. Overlaps other registers. |
| evidence/discovery/snapshots.csv line 5, discovery/dec25/snapshots.csv line 6 and discovery/syntax-audit/survey.csv line 6 under evidence/ | Snapshot or unchanged-tree records. Exclude from future sampling and comparisons. The other repository from that owner is separate. |
| evidence/README.md lines 8–10 and HANDOVER.md lines 5–9, 28–32 | Index, issue follow-up and later guide summary. Hold only the affected references. |
| Historical HANDOVER.md at 842f41482 | Lines 63, 65, 1059–1066 and 1090–1092 cover the checker, issues, review, proposed cases and dating. The unrelated NIST result in the same paragraph is separate. |
| Historical scripts at 842f41482 | evidence/partdown3/audit.py (syntax and geometry) and evidence/discovery/check_version3.py (three paired controls) are excluded. evidence/partdown3/gaps.py checks historical ledger totals only. These scripts were removed by the earlier rewrite 0bcfd7809, before this hold. Do not restore or run affected checks. |
| Conversation and downstream material | Earlier release-date answer, version comparison, JPEG prepared for social posting, flange answers, and any copies or summaries of the above. Do not share or rely on these as evidence. No copy of that JPEG was identified in the tracked tree. Distribution outside this workspace is unknown. |

### Springcraft overlap

[All 21 IDs and their current record paths](lead-overlap.csv) are a join of
the original lead list to results/cases.csv by exact ID. None of the original
nine was run as part of that review. The later results are distinct runs.

| Later pilot and expansion | Overlap | Current record |
|---|---:|---|
| 35, chamfer-top-loop-rounded | 4 | Pass |
| 53, offset-tori-past-the-hole | 6 | B, unresolved |
| 79, shell-round-an-inside-corner | 3 | Pass after main30aa retest |
| 96, fillet-pocket-floor-loop-tight | 4 | Pass |
| 99, fillet-top-loop-with-tight-corners | 4 | Pass |

[Archived overlap](archived-overlap.csv) lists 166 distinct ID and outcomes-file
pairs across 26 paths at 842f41482, including repeated reports. The nine
proposed IDs exactly match observed/families/coverage/round6/outcomes.csv
in the later commit 4b1ca2dc0. Treat that selection rationale and the
associated coverage README, selection.csv and historical handover as
possible downstream use. The old edge-ambiguous, edge-boolean and
edge-followup lists under original/ already existed before the review.
Do not count these historical appearances as additional cases.

This flags the origin of the lead list, not a finding that these marks
depend on RAVEN. The benchmark supplies the inputs and judge. Preserve
all marks and review the translation rationale independently before
publishing any claim based on the lead list. The [separate Partdown 3
pilots](../../pilots/v3/README.md) cite other sources for chamfers, shells
and drafts. No RAVEN-based flange test was found in the active suite.
No independent clearance of all other evidence is implied.

## Independent evidence and limits

These are pointers to separately recorded public evidence, not new
language findings or permission to implement. All exact RAVEN observations
remain **unconfirmed**. Call names in a lexical index establish candidates
only. A second citation to the same report, a compiler run, an invented
control or a different Partdown version cannot independently verify semantics.
A fresh unexposed reviewer must establish the precise rule before use.

| Topic | Other public evidence | Still unconfirmed |
|---|---|---|
| Version and timing | The [MIT LPG scale register](../discovery/dec25/README.md#lpg-scale-follow-up) independently records Partdown 3 parts and assemblies by 25 December 2026. | First use, formal release date, earlier STEP timestamps, writer identity and release-wide differences. |
| Parameters, units and materials | The [preview introduction](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/docs/guide/partdown-3/index.md#L5-L47) illustrates parameters and mm literals outside the dimension reports. The [26 December register](../discovery/dec26/files.csv#L4-L7) records material and manufacturing-related calls in Hemiize designs. | Provenance of the introduction's particular conventions needs independent review. No claim about universal defaults, type inference, stiffness units, version exclusivity or the original comparison counts. |
| Assemblies and structure | The [LPG scale](../discovery/dec25/README.md#lpg-scale-follow-up) has separately registered assembly sources and a public export. | The restricted assembly’s part counts, transforms, export correspondence and joint behaviour. No change to the existing placement hold. |
| Sheet-metal flanges | **No independent support identified** for the reported Partdown 3 feature. The [Partdown 2 flange example](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/examples/flange.part) is a patterned extrusion. Sector volume and neutral-axis calculations are mathematics only. | The operation itself, syntax, flush and inset semantics, bend dimensions, default radius, angle behaviour, allowance and unfolding. |
| Circular cuts and repetition | The [MIT LPG hub and lid register](../discovery/dec26/files.csv#L91-L92) indexes spin. [Partdown 2 circular stations](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/docs/guide/partdown-2/reference/paths.md#L158-L174) documents a different version. | #84 dimensions, angular origin, order, actual cutter placement and resulting geometry in Partdown 3. |
| Rectangular patterns and stagger | [Nrico board](../discovery/dec26/files.csv#L20) indexes grid at its earlier MIT snapshot. [Partdown 2 grids](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/docs/guide/partdown-2/reference/paths.md#L141-L157) describe counts and pitches. | Centring, parity, stagger, offsets, extent and measured hole positions in the affected Partdown 3 reports. |
| Stroke, arc and slot | The [MIT pantry base](../discovery/dec26/files.csv#L101) indexes stroke and slot. [Hemiize lid and screw](../discovery/dec26/files.csv#L7-L8) index slot and arc. Partdown 2 has separate [path](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/docs/guide/partdown-2/reference/paths.md#L23-L70) and [slot](https://github.com/pzfreo/partup/blob/163100002893197291dd0518ca213271d81568a8/docs/guide/partdown-2/reference/profiles.md#L100) references. | #85 width, offsets, endpoint convention, cap and join rules, and all fitted or rounded-centre claims. |
| Fillets, end faces and edge selection | [LPG lid](../discovery/dec25/README.md#lpg-scale-follow-up) records ordinary Partdown 3 edge treatments. [Independent Partdown 2 corner](../discovery/pairs.csv#L4-L5) and [robot designs](../discovery/dec25/README.md#readme-search-and-verified-through-cut-chamfers) cover selected rim setbacks. | Reversed extrusion orientation, exact panel selections, support radii, trimming and transfer to shells, offsets or spindle blends. |
| Threads and annotations | [Robot arm review](../discovery/dec25/README.md#public-robot-designs) records separate Partdown 2 M4/M5 bore and thread-label evidence. | Partdown 3 thread sizes, counts, annotations, pilot defaults and any inferred physical thread geometry. |

The linked local registers include source links, revisions, dates and
licence notes. The Hemiize, Nrico and boodskap lexical entries refer to
the specific MIT snapshots recorded on 26 December 2026. The LPG follow-up
is MIT on 25 December. The Partdown 2 corner is CC0-1.0 at a6f334b3.
The robot arm had no detected licence and remains read-only. No source
or STEP was retrieved from RAVEN for this audit.

## Scope and next decision

Reviewed tracked conformance references, archive history and SHA-256
cross-references, public PartUp documentation, issue metadata and comment
links, and names of public test controls. The 30 archived file hash strings
occurred only in the four historical manifests listed above. Direct
name, revision and register searches found no consumption in src, worker,
tests, examples, pilots, suite, results or verify.sh at the pinned snapshot.
Negative searches cannot rule out unattributed influence. No compiler
implementation, private comparison material or ignored caches were
examined. No audit of other people's copies or external publications was
possible. No test, score, tolerance or judge change was made.

Pending Paul’s decision, leave these records in place with the hold.
Do not ask an exposed session to resolve the underlying language questions.
Any future review must start with an unexposed reviewer and separate
permitted sources. Keep provenance, tests and publication clearance
separate. Only reconsider individual claims after documented review.
