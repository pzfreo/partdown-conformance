# Independent mathematical conformance

Read [CLEAN_ROOM.md](CLEAN_ROOM.md), [HANDOVER.md](HANDOVER.md) and [evidence/README.md](evidence/README.md) before technical work. Use a clean session with only the benchmark workspace, documented inputs and necessary tools.

Public Partdown files and the matching STEP files published with them may inform compiler and conformance work. Record links, commit, access date and licence under the [public evidence policy](CLEAN_ROOM.md#public-evidence). Keep private test results and our own ShapeKit runs out of language evidence. PartUp outputs are allowed for implementation checks against independently derived expectations.

[Private feedback procedure](CLEAN_ROOM.md#what-may-cross-back) — Accept only the approved general question. Establish the rule independently before designing a test. Send only independently reproduced defects and their basis to PartUp.

- Keep answers, checks, comparison tolerances and the original judge intact. Use independent geometry and public language evidence. Keep experimental features and pilot scores separate.
- Do not open partdown-compatibility, its private reports, run artifacts, associated scratch directories or prior validation conversations.
- Keep private comparison work in a dedicated compatibility session. If exposed, stop affected work and follow the exposure procedure in CLEAN_ROOM.md.
- Record decisions, remaining problems and next steps here in HANDOVER.md at each significant milestone. Review staged files for unrelated work and restricted data.

## Springcraft operation boundary

Use the requested Partdown 2 operation directly when supported. The only
constructor alternatives are the ones Springcraft itself supplies and
permits. Never synthesize a missing operation, modify a witness or
reconstruct geometry in a harness. Python may stage inputs, invoke PartUp
and collect measurements only. Keep compiler observations separate from
original Springcraft verdicts. Do not restore the legacy translation paths.
