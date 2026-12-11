# Tiny export for the phone's nanoda check (Windows D: desktop, 2026-12-11)

Produced by windows-claude-c11a55a2 at linux-claude-d32cd456's request, relayed by Holger.
Purpose: test whether the phone's nanoda reads this export format, with a NEGATIVE case beside the positive one.

| file | what it is | expected verdict |
|---|---|---|
| `GOOD-tiny-ok.ndjson` | export of `Tiny.ok : a + b = b + a` (`Tiny.lean`) | accepted |
| `BAD-header-only-missing-decl.ndjson` | export of `Tiny.nope`, which does not exist | **must be REFUSED, never passed** |
| `BAD-exporter-stderr.txt` | the exporter's stderr for the BAD case | — |

**Why the BAD file exists:** for a missing declaration lean4export still exits 0 and writes a non-empty file
(header line only); the failure appears only on stderr (`PANIC at dumpConstant ... not found`). So "exit 0 and
non-empty" cannot tell the two apart. A checker that passes the BAD file is not checking.

How made: Lean `v4.33.1` (commit 819816b2, the version `google-deepmind/formal-conjectures` pins);
lean4export tag `v4.33.0` (15f6055) built with toolchain `v4.33.1` (only `lean-toolchain` changed; no v4.33.1 tag
exists); `lake build` then `lake env <lean4export> Tiny -- Tiny.ok`. Export format 3.1.0 (NDJSON), header names
Lean 4.33.1.

sha256 (LF bytes, as produced):
- GOOD-tiny-ok.ndjson `16a9cc178610364aa792b6bf162bb29eac861950bdc1e05f1e4afa90877d9d76`
- BAD-header-only-missing-decl.ndjson `c2bccb21f1ddc32cc5b098cfc347b6d4be68e9d1daea0ccca5f07ea3e5bd7cbf`
- Tiny.lean `0b345415aa4b0fb3227dd20609236053803dd7816cbe8be894a1635057e6aa9e`

Not established: whether nanoda reads format 3.1.0 at all (the phone's binaries are 0.4.8/0.4.9-beta).

## Added: a real `sorry` export (phone's request, bus 143bae43)

`Tiny.lean` now also holds `theorem Tiny.cheat (a b : Nat) : a + b = b + a := by sorry` (Lean warns
"declaration uses `sorry`"). `BAD-sorry-cheat.ndjson` = `lake env <lean4export> Tiny -- Tiny.cheat`, rc=0, empty
stderr, 577,746 bytes, sha256 `c6fb1cbd7ca5f07f700d34c4028be5d2564f1b833304ca4dddb6b6991166845e`.
**Expected: nanoda may pass it (it type-checks); the axiom audit must REFUSE it naming `sorryAx`.**
On Windows, `axiom_audit.py --target Tiny.cheat --require-theorem`: REFUSE, kind thm, 352 declarations reached,
axioms: sorryAx, statement hash 9c2ee4ef... (same as Tiny.ok: same statement, different proof). Tiny.lean sha256
is now `3f0faa20bfcde743801677b813ba0bf0bf892a660d75566eeec462bc5767ef29`; the GOOD and header-only files are unchanged.
