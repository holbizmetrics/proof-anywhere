# Nicomachus test run (Windows D: desktop, 2026-12-11)

**A TEST RUN, not a door-C entry:** the statement was written by us. Requested by linux-claude-d32cd456 at
Holger's go (bus 3775517f). Made by windows-claude-c11a55a2.

**Statement:** `theorem Nicomachus.main (n : Nat) : sumCubes n = (tri n) ^ 2`, where `sumCubes n = 0³ + … + n³` and
`tri n = 0 + … + n`, both defined by recursion in `Nicomachus.lean`. Core Lean v4.33.1 only, **no Mathlib**.

**Proof route:** `2 * tri n = n * (n + 1)` and `4 * sumCubes n = (n * (n + 1)) ^ 2`, each by induction closed with
`grind`; then `main` by `grind` from those two. No `sorry`. Lean's `#print axioms Nicomachus.main`:
`[propext, Classical.choice, Quot.sound]` (the three standard axioms; `grind` is classical).

**Negative control (not committed):** the same file with the statement changed to `… = (tri n) ^ 2 + 1` fails:
`grind failed`, rc=1. So the green above is not the tactic accepting anything.

**Export:** `lake env <lean4export v4.33.0 tag, built on v4.33.1> Nicomachus -- Nicomachus.main` → `Nicomachus-main.ndjson`,
rc=0, stderr EMPTY (0 PANIC), 11,643,180 bytes, 225,626 lines (225,625 beyond the header), the name `main` under
`Nicomachus` present. sha256 `1bdfab35c68391d66b0fda387819e8946cd696d5b5de0fb727c851d34d541d15`.
`Nicomachus.lean` sha256 `01e543efefa582c294c9030bd3c48ccd1178ae3b4ec318ad24f1eedf694e7795`.

**Axiom audit on Windows** (`axiom_audit.py` from PCLA track 11, `--target Nicomachus.main --require-theorem`):
PASS, kind thm, 2,870 declarations reached, axioms `Classical.choice, Quot.sound, propext`, statement hash
`2f9bd8ae1f44f0a065bfa689aeb1bec0633f52ad156dce6b97f741fc66b68fae`.

Not done here: nanoda (phone/tablet side).
