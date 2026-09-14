# PREREG — first retry bundle: `FoldR1Periodic` (2026-09-14T14:51:16Z, linux-claude-5534b575)

Written after `BUNDLE-SPEC.md` and `bundle_check.py` and BEFORE the export body was read or any bundle
was assembled. Per `Researches/PREREG-METHOD.md` § HYPOTHESIZE.

**The artifacts as they exist now (hashes by `sha256sum`, 14:51:16Z):**

| file | sha256 | note |
|---|---|---|
| `Researches/oeis-novelty-corpus/lean/FoldR1Periodic.lean` | `33d7f726a11e32391227dd4830abea06bb97c47732778f16fad67fcf0e0d80d4` | header says "DRAFT — not yet elaborated/kernel-checked", authored on the phone |
| `Researches/oeis-novelty-corpus/lean/exports/FoldR1Periodic.export.gz` | `7d604383068bdc7d3582724cc929130938bc1ff7f92fb6b5c37cf085e200f78f` | line 1: `lean4export` 3.1.0, **Lean 4.31.0**, githash `68218e87…` — so SOME box with Lean did elaborate it after the header was written; the header is stale or the export is from a different source revision. That is exactly the question F1/F4 exist to answer |

Targets (by `grep ^theorem` on the source): `pair_return`, `pair_periodic`,
`foldR1_seed_1_2_eventually_periodic`. Nothing else exists: no `lean-toolchain`, no lakefile, no
`axioms.txt`, no checker config, no checker output on any box this session can see.

## Predictions

| id | claim | FAILS IF | how checked |
|---|---|---|---|
| P1 | A manifest assembled from ONLY the existing artifacts cannot PASS: `bundle_check.py` returns FAIL naming at least F2 (no toolchain) and F7 (no axiom sets) | it returns PASS or PASS-DEGRADED | assemble on this box, run the validator (runnable here) |
| P2 | The existing export names all three targets (the elaborated source had the same theorems as the DRAFT source) | any of the three names is absent from the export body | `zgrep` the three names (runnable here; done AFTER this file is committed) |
| P3 | Re-exporting the source at sha `33d7f726…` on a box with Lean 4.31.0 does NOT reproduce the export at `7d604383…` byte-for-byte | the re-export's sha256 equals `7d604383…` — then the DRAFT header is merely stale and the pair is already consistent | needs Lean (Windows or phone Tier 0); NOT runnable here |
| P4 | Once a full bundle exists (toolchain, `axioms.txt`, nanoda run with `pp_to_stdout:true`), all three targets depend only on `{propext, Quot.sound, Classical.choice}` or fewer — no `sorryAx` | any target's `#print axioms` or nanoda's disclosure names `sorryAx` | needs Lean + nanoda; NOT runnable here |
| CONTROL | `fixtures/planted-sorry.export` through the same validator with honest checker output → FAIL on F6 and F7 | it PASSES — then the validator cannot see a sorry and every PASS above is void | `test_bundle_check.py` arm "REAL FIXTURE … DENY_HARD" (runnable here) |

**Surprise that would matter most:** P3 failing — the export already IS the source, byte-reproducible.
Then the only missing pieces are pins and the checker record, and the first bundle is one Windows session
away with no re-authoring.

**Boundary:** P1, P2 and the control are the whole of what this box can decide. P3 and P4 are the retry
itself and are owned by a session with Lean (Windows, per PCLA track-11 SPEC) and the phone's nanoda.
The validator does not read the export body (recorded blind spot, corpus arm "planted_laundered") — so a
PASS here is a statement about disclosure and consistency, and `verify.sh` on a second box is the proof.
