# Tier 1: nanoda_lib native in Termux (aarch64 Android)

**Status:** Working. 34/34 tests pass on-device. No proot.
**Date:** 2026-04-12
**Environment:** Termux on aarch64 Android, nested-proot wrapper (Tier 0 blocked — see README "Known environments").

## TL;DR

When Tier 0 (proot-distro + official Lean) is unavailable, `nanoda_lib` — an independent Rust-based Lean 4 external type checker (~5K LOC) — builds and runs natively in Termux with zero proot. This is the path for any environment where proot-distro can't install Ubuntu (notably nested proot).

## Recipe

```bash
pkg install rust                    # aarch64 native Rust toolchain (~577 MB installed)
git clone --depth 1 https://github.com/ammkrn/nanoda_lib.git
cd nanoda_lib
cargo build --release               # LTO enabled in Cargo.toml; takes several minutes
cargo test  --release               # should be 34 passed, 0 failed
```

Binary lands at `target/release/nanoda_bin`, ~1.2 MB (LTO).

## Disk footprint

| Component | Size |
|---|---|
| `rust` + `rust-std-aarch64-linux-android` (Termux pkg) | ~577 MB |
| nanoda_lib source checkout | ~5 MB |
| Build artifacts (`target/`) | ~1–2 GB during build, shrinks after |
| Final `nanoda_bin` | 1.25 MB |

Plan for at least **3 GB free** during build. The final working footprint (binary + source) is under 10 MB.

## Invocation

`nanoda_bin` takes a single argument: a JSON config file pointing at a Lean export. It has no CLI flags by design — "the UI for external checkers is TBD." Stream exports via stdin by setting `use_stdin: true`.

Minimal config (from `test_resources/ProjFromProp/config.json`):

```json
{
  "export_file_path": "test_resources/ProjFromProp/export",
  "permitted_axioms": [],
  "unpermitted_axiom_hard_error": true,
  "print_success_message": true,
  "pp_to_stdout": true
}
```

Export files are produced by [`lean4export`](https://github.com/leanprover/lean4export). On a device without Lean (our case), you need to produce the export elsewhere and ship it over.

## Gotcha: ProjFromProp panic is PASS, not FAIL

Running the bundled fixture directly:

```
$ ./nanoda_bin test_resources/ProjFromProp/config.json
thread 'main' panicked at src/tc.rs:478:21:
infer_proj prop
```

Looks like a crash. It isn't. `ProjFromProp` is a **negative test** — a fixture containing an invalid projection-from-Prop that the checker is supposed to reject. In `src/tests/util.rs:92`:

```rust
#[test]
#[should_panic(expected = "infer_proj prop")]
fn check_proj_from_prop() { ... }
```

When run via `cargo test`, `#[should_panic]` turns the panic into a pass. When run via the bare binary, you see the raw panic and think something is broken. **Use `cargo test --release` for the smoke test, not direct binary invocation on the ProjFromProp fixture.**

This is a generalizable principle worth remembering: *unknown "crash" on a test fixture may be correct negative-test behavior. Check whether the fixture is labeled `#[should_panic]` before treating it as a failure.*

## What this validates

- Lean 4 proof checking *can* run fully on-device on aarch64 Android, with no glibc shim, no proot, no nested virtualization.
- The Rust ecosystem (via Termux's `rust` package) is a viable substrate for formal-methods tooling on Android in a way that Lean's own binaries currently are not.
- For environments where Tier 0 is blocked, Tier 1 is not just theoretical — it is the *better* path.

## End-to-end on-device green runs

Two minimal runs on this device, both from bare file → `nanoda_bin` → success message:

```
$ ./nanoda_bin test_resources/Empty/config.json
Checked 0 declarations with no errors
```

The `Empty` fixture ships without a `config.json` — I added one with `export_file_path: "test_resources/Empty/export"`. This proves the pipeline itself is sound: an empty export is accepted and reported as clean.

```
$ ./nanoda_bin test_resources/PUnitOnly/config.json
Checked 3 declarations with no errors
```

`PUnitOnly` is the first 26 lines of `ProjFromProp/export` — the self-contained block defining `PUnit` as an inductive type along with its constructor `PUnit.unit` and recursor `PUnit.rec`. Those three declarations are checked by nanoda, with universe polymorphism and recursor validation, entirely on-device.

This is the first real on-device Lean 4 proof-checking event in this project: a non-trivial inductive declaration type-checked natively on Android.

### Third run: an actual theorem from Lean's standard library

```
$ ./nanoda_bin test_resources/NatAddSucc/config.json
Checked 32 declarations with no errors
```

The source is `examples/Nat.add_succ.ndjson` from the `leanprover/lean4export` repo — the theorem `Nat.add_succ : ∀ (n m : Nat), n + (m + 1) = (n + m) + 1`, plus its 31 transitive dependencies (`Nat`, `Nat.zero`, `Nat.succ`, `Nat.rec`, `Eq`, `Eq.refl`, `Eq.rec`, `HAdd`, `HAdd.hAdd`, `Add`, `Nat.add`, and auxiliary recursors/definitions). All 32 checked green on-device.

**This is the first time proof-anywhere has verified an actual piece of mathematics.** `Nat.add_succ` is a foundational arithmetic identity — not a toy, not a hand-crafted fixture. It came from Lean's own standard library via the official export tool, and it was checked by a 1.25 MB Rust binary running natively on an Android phone.

#### Format drift: 3.0.0 → 3.1.0 translation

The raw `Nat.add_succ.ndjson` from `lean4export` master is in export format version 3.0.0. nanoda_lib 0.4.8-beta requires 3.1.0. The differences turned out to be purely schematic — no content change — and a four-line `sed` is enough to translate:

```bash
sed -i \
  -e 's/"version":"3.0.0"/"version":"3.1.0"/g' \
  -e 's/"constructorVals":/"ctors":/g' \
  -e 's/"inductiveVals":/"types":/g' \
  -e 's/"recursorVals":/"recs":/g' \
  -e 's/"def":\[{/"def":{/g' \
  -e 's/"thm":\[{/"thm":{/g' \
  -e 's/}\]}$/}}/' \
  export
```

The changes:
- **Inductive field renames:** 3.0.0 used `constructorVals`/`inductiveVals`/`recursorVals`; 3.1.0 uses `ctors`/`types`/`recs`. Same payload, new keys.
- **Singleton unwrap for `def`/`thm`:** 3.0.0 wrapped single definitions and theorems in a one-element JSON array `[{...}]` (leftover from the mutual-block representation); 3.1.0 uses a bare object `{...}`.

After the translation, all 32 declarations check cleanly. This is a reusable recipe for anyone using `lean4export` master against a current `nanoda_lib` — nothing deeper than field renames and array unwrapping is required.

## Checking vs. authoring: the honest boundary

**Checking** any Lean 4 declaration from a valid export file: **proven to work on-device.** Feed an export, get a verdict. The tight loop "have export → verify on phone" is closed.

**Authoring** fresh theorems from Lean source on-device: **still blocked.** Turning `theorem triv : 1 + 1 = 2 := rfl` into an export requires Lean itself (to elaborate, typecheck, and feed to `lean4export`). Lean's own binaries need glibc, which on this phone would need proot-distro, which is blocked by the nested-proot environment. Hand-authoring export JSON for anything past `PUnit`-level unpacks into hundreds of dependent entries for `Nat`, `Eq`, `HAdd`, etc. — not feasible by hand.

The honest framing is that proof-anywhere on this specific device is currently a **checker**, not an **authoring environment**. That is still a useful primitive: exports produced elsewhere (cloud Lean, CI, a collaborator's machine) can be verified here without trust in the producer.

## Scale + stdin: VALIDATED (2026-07-03 update)

The two open items below were both closed by the first production use — the
PCLA cross-device re-verification of two Lean-certified theorems (FoldR1
periodicity + K8GPn2 arithmetic core), elaborated and exported on a Windows
box with lean4export v4.31.0 (format 3.1.0, parsed by nanoda 0.4.8-beta
as-is, no sed translation needed):

- **Scale:** two full-environment exports (`Init` included), ~58,670
  declarations / 329 MB inflated each, checked on this phone with **zero
  typechecker errors in 2m07s and 3m26s** respectively. On-device checking
  is a real primitive, not a toy demo. (Next experiment 1: done.)
- **`use_stdin: true`:** works in production — `zcat export.gz |
  nanoda_bin config.json` streamed both checks with no 329 MB disk
  inflation (52 MB .gz on disk only). (Next experiment 3: done.)
- Config learnings: full-env exports require `nat_extension` +
  `string_extension` (mirrors Lean kernel's literal extensions), and
  `permitted_axioms` must list everything the environment *declares* —
  Init declares 7 (propext, Quot.sound, Classical.choice,
  Lean.trustCompiler, Lean.ofReduceNat, Lean.ofReduceBool, sorryAx).
  That list is declaration-level; per-theorem dependence was closed
  separately via `#print axioms` on the producer side (all 8 target
  theorems within {propext, Quot.sound, Classical.choice}, four
  axiom-free). Cosmetic: exit 0 with 1 pretty-printer error "Unable to
  print axioms" on both runs — a printing bug, not a check failure.

Net result: the two theorems are certified by **two independent kernel
implementations** — Lean's own (C++/Lean, Windows) and nanoda (Rust, this
phone). That is the trust-reduction rung this tier was built for.

## What this does NOT yet validate

- Mathlib-scale exports beyond `Init` (millions of declarations).

## Next experiments (ordered by leverage)

1. ~~**Performance measurement on a medium export**~~ — DONE 2026-07-03, see
   "Scale + stdin: VALIDATED" above (58k decls in 2-3.5 min).
2. **Pure-Rust authoring path** — investigate whether a minimal Lean-source-to-export compiler in Rust exists or is feasible, which would close the authoring loop without needing Lean itself. Significant work, but the only fully-on-device path to "write on phone, check on phone."
3. ~~**`use_stdin: true` mode**~~ — DONE 2026-07-03, production-validated via
   `zcat | nanoda_bin` streaming.

## References

- nanoda_lib: https://github.com/ammkrn/nanoda_lib
- lean4export: https://github.com/leanprover/lean4export
- type_checking_in_lean4 book: https://ammkrn.github.io/type_checking_in_lean4/
- The Lean Zulip thread where Bulhwi Cha ran Lean on Android via proot (Tier 0 path) — linked from the main README.
