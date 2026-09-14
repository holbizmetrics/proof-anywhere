# Retry bundle — the sharing contract for a Lean 4 proof (v1, 2026-09-14)

**Why this exists.** proof-anywhere can *check* a Lean export on a phone (Tier 1, since 2026-04-12). It has
never said what a third party needs in order to *retry* a claim we publish. Measured 2026-09-14 over every
checkout on the linux box (`find /home/user -name lean-toolchain`, scope: that box only): 16 `.lean` files,
**0 toolchain pins, 0 lakefiles**, and the one artifact with an export (`FoldR1Periodic`) carries a header
saying it was never elaborated, plus a nanoda "green" produced under the config that
`tracks/11-proof-anywhere-integration/sorryax-control/test_sorryax_seam.py` (PCLA) proves certifies
nothing — `sorryAx` whitelisted, axiom printing off. A checker that works and a claim nobody can re-run is
the exact "verified" that this lab's discipline calls absence-of-data rendered as data.

A **bundle** is one directory per theorem. `bundle_check.py` validates it; `verify.sh` inside it is what a
stranger runs. The validator is the contract's negative case: it must be able to say FAIL, and the corpus
proves it does (`test_bundle_check.py`).

## Layout (all paths relative to the bundle directory, named in `MANIFEST.json`)

| file | required | what it is |
|---|---|---|
| `MANIFEST.json` | yes | the index below; unparseable or missing → the bundle is **UNRUNNABLE**, never "empty but fine" |
| source `.lean` | yes | the theorem as authored |
| `lean-toolchain` | yes | exact Lean version (`leanprover/lean4:v4.x.y`) — without it "it compiled" has no referent |
| `lakefile.lean` / `lakefile.toml` **or** `"mathlib": "none"` | one of | a Mathlib dependency must carry a pinned `rev` (40-hex) in the manifest; `"none"` declares Init-only |
| export (`.export`, `.ndjson`, optionally `.gz`) | yes | `lean4export` output, format **3.1.0** (nanoda_lib 0.4.8 requires it; 3.0.0 needs the four-line sed from `research/tier1-nanoda-native-termux.md`) |
| `axioms.txt` | yes | producer-side `#print axioms <target>` output, one line per target — the per-theorem axiom set (declaration-level `permitted_axioms` cannot stand in for it: a full-env export must permit `sorryAx` because `Init` declares it) |
| checker config (`nanoda.json`) | yes | the exact config the checker ran with; **`pp_to_stdout` must be `true`** and `unpermitted_axiom_hard_error` must be `true` — the config that could have disclosed an axiom |
| checker output (`nanoda.out`) + `exit_code` | yes | verbatim stdout+stderr of the run |
| `verify.sh` | yes | recomputes both sha256s, runs the checker with the bundled config, diffs the axiom set — the retry, executable by someone who has never seen this repo |

`MANIFEST.json`:

```json
{
  "bundle_version": 1,
  "theorem": "FoldR1Periodic",
  "targets": ["FoldR1Periodic.period_eight"],
  "source": "FoldR1Periodic.lean",
  "export": "FoldR1Periodic.export",
  "toolchain": "lean-toolchain",
  "lake": "lakefile.lean",
  "mathlib": "none",
  "sha256": {"source": "<64 hex>", "export": "<64 hex>"},
  "producer": {"lean_version": "4.27.0-rc1", "axioms_file": "axioms.txt"},
  "checker": {"name": "nanoda_lib", "version": "0.4.8-beta", "config": "nanoda.json", "output": "nanoda.out", "exit_code": 0},
  "verify": "verify.sh"
}
```

## Verdicts (`bundle_check.py <dir>`)

| verdict | exit | meaning |
|---|---|---|
| `PASS` | 0 | every check below passed AND nanoda disclosed the axiom set itself |
| `PASS-DEGRADED` | 3 | every check passed, but the checker output says `Unable to print axioms` — nanoda's own axiom disclosure did not fire (the known pretty-printer bug), so axiom purity rests on the producer-side `axioms.txt` **only**. Named, not folded into PASS |
| `FAIL` | 1 | at least one named check failed; every failure is printed by name |
| `UNRUNNABLE` | 2 | the manifest or a file it names is missing/unreadable — nothing was judged |

Checks, each with the way it comes back negative:

| id | check | FAILS IF |
|---|---|---|
| F1 | sha256 of source and export equal the manifest | either differs (a substituted export is the first thing a reviewer must be able to catch — track-11 SPEC review question "is the export the actual export of the source?") |
| F2 | `lean-toolchain` present, non-empty, names a `lean4:` toolchain | missing/blank |
| F3 | a lakefile is present, or `mathlib` is `"none"`; a Mathlib dependency carries a 40-hex `rev` | neither, or an unpinned Mathlib |
| F4 | export line 1 is a `meta` record with `format.version == "3.1.0"` and `lean.version == producer.lean_version` | wrong format, or the export was produced by a different Lean than the manifest claims |
| F5 | checker config: `pp_to_stdout: true`, `unpermitted_axiom_hard_error: true` | either false — the config could not have disclosed a sorry (PCLA sorryAx control, arm 1) |
| F6 | checker output: `exit_code == 0`, contains `no typechecker errors`, contains neither `unpermitted axiom` nor `axiom sorryAx` | any of those |
| F7 | `axioms.txt` lists every target; no target's set contains `sorryAx` | a target is absent, or depends on `sorryAx` |
| F8 | `verify.sh` present, non-empty, mentions `sha256` and the checker | missing or hollow |
| D1 | (degrades, does not fail) output contains `Unable to print axioms` | → `PASS-DEGRADED` |

`RECORD: checks=N failed=M degraded=K` closes every run.

## Honest boundary

- The validator judges a bundle's **internal consistency and disclosure**. It does not run Lean or nanoda;
  `verify.sh` does that, on a box that has them. A bundle can be internally consistent and wrong if the
  producer lied in every file at once — that is what the *second* box running `verify.sh` is for.
- `axioms.txt` is producer-side text. F7 trusts its format, not its truth; nanoda's disclosure (D1) is the
  independent half, which is why its absence is a distinct verdict.
- First target: `FoldR1Periodic` — see `PREREG-foldr1-bundle.md`. Producing its export needs a box with
  Lean (Windows, per PCLA track-11 SPEC); cross-checking needs the phone's nanoda. Neither is the linux box.
