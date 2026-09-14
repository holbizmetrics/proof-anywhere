# FoldR1Periodic bundle — what this box could decide (2026-09-14, linux-claude-5534b575)

Scores `PREREG-foldr1-bundle.md` (sha256 `f3ebeb53b709fe17…`, written 14:51:16Z before any of the
runs below). Recorded here, not by editing the prereg.

| id | claim | result, by ⟨instrument⟩ | verdict |
|---|---|---|---|
| P1 | a manifest from only the existing artifacts cannot PASS; predicted **FAIL naming F2 + F7** | `bundle_check.py` on a scratch dir holding source + export.gz + a manifest naming the absent files → **UNRUNNABLE**, exit 2: "files named by the manifest are missing: toolchain, axioms, config, output, verify"; `RECORD: checks=0` | **HOLDS on its FAILS-IF** (not PASS) — but the predicted verdict *word* was wrong: the bundle is not judgeable at all, which is stronger than FAIL. Recorded, not corrected |
| P2 | the existing export names all three targets | `zcat … \| grep -c '"str":"<name>"'` → `pair_return` 1, `pair_periodic` 1, `foldR1_seed_1_2_eventually_periodic` 1; control `no_such_decl_xyz` 0 | **HOLDS** |
| P3 | re-export at source sha `33d7f726…` ≠ export sha `7d604383…` | needs Lean 4.31.0 | **PARKED** — not runnable here |
| P4 | no target depends on `sorryAx` | needs Lean + nanoda with `pp_to_stdout:true` | **PARKED** — not runnable here |
| CONTROL | planted-sorry export + honest DENY_HARD output → FAIL on F6 and F7 | `test_bundle_check.py` arm "REAL FIXTURE … DENY_HARD": PASS (i.e. the validator said FAIL by name) | **passes** — the validator can see a sorry when the record discloses one |

**One observation outside the predictions, stated without a cause:** `"str":"sorryAx"` occurs **once** in
the export body (same grep). `Init` declares `sorryAx`, so a full-env export carries the name whether
or not any target depends on it. This line is *not* evidence for or against P4; it is why P4 needs
nanoda's per-target disclosure and not a grep.

**What the corpus says about the validator itself:** 16 checks, 0 failed, by `test_bundle_check.py`.
Negatives outnumber the one positive 13:1; the recorded blind spot (the validator does not read the
export body — a laundered `axioms.txt` with green output PASSES) is an arm, so a future reader finds it
in the corpus and not by surprise. One arm was born broken (the F4 fixture mutated the *exporter*
version instead of the *format* version, so the validator never saw a 3.0.0 export); caught on the
first run, fixed with an `assert` that the fixture actually mutates. That is the corpus doing its job
on its own fixtures, and it is recorded rather than tidied away.

## What closes the loop (not this box)

1. **Windows session (Lean):** `elan` pin → `lean-toolchain`; elaborate `FoldR1Periodic.lean` at sha
   `33d7f726…`; `lean4export` (3.1.0) → export + sha256 — this scores **P3**; `#print axioms` for the
   three targets → `axioms.txt`.
2. **Phone session (nanoda 0.4.8-beta):** run with `pp_to_stdout:true`, `unpermitted_axiom_hard_error:true`,
   `permitted_axioms` = what `Init` declares; keep stdout verbatim → `nanoda.out` + exit code — this
   scores **P4** and decides PASS vs PASS-DEGRADED (the "Unable to print axioms" printer bug is the
   known DEGRADED path).
3. Either box: `bundle_check.py <dir>` → the first PASS or PASS-DEGRADED bundle in the fleet, then
   `verify.sh` run by the *other* box.
