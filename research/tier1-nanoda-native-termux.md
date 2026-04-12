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

## What this does NOT yet validate

- End-to-end: "write a theorem on the phone → check it on the phone." We have the checker but not the export producer. Producing an export requires Lean itself, which is the thing we couldn't install. Closing this loop needs one of:
  - Remote Lean build producing the export, shipped over (defeats "anywhere" partially)
  - A tiny hand-written export by hand in the lean4export JSON format (real, but tedious)
  - A minimal Lean-syntax-to-export compiler written in Rust (significant work)
- Mathlib-scale exports. The test fixtures are tiny (72 lines). Real exports are millions of lines. Performance on-device is unknown.

## Next experiments (ordered by leverage)

1. **Hand-author a trivial export** (~1 theorem like `theorem triv : 1 + 1 = 2 := rfl`) to validate the full file → checker → green path without needing Lean installed locally. This is the smallest possible end-to-end.
2. **Measure checker performance** on a medium export (say, `Init` or a small Mathlib module) to see whether on-device verification at real scale is plausible.
3. **Document the `use_stdin: true` mode** — relevant for CI-style piping rather than file-based invocation.

## References

- nanoda_lib: https://github.com/ammkrn/nanoda_lib
- lean4export: https://github.com/leanprover/lean4export
- type_checking_in_lean4 book: https://ammkrn.github.io/type_checking_in_lean4/
- The Lean Zulip thread where Bulhwi Cha ran Lean on Android via proot (Tier 0 path) — linked from the main README.
