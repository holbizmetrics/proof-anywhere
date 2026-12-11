# proof-anywhere

Portable proof verification across all devices. Find proofs anywhere. Verify proofs anywhere.

## What this is

A project to make formal proof verification portable — from desktop to tablet to phone. Starting with Lean 4 on Android via proot-distro, with a trajectory toward custom tooling or a specialized engine if the ecosystem doesn't cover our needs.

## Where it stands now (2026-12-11)

The April demo below (32 declarations) is no longer the headline. What has since been checked on the phone, natively in Termux with `nanoda_bin`:

- **Full-size exports (2026-07-03).** Two full-environment Lean exports, `Init` included, about 58,670 declarations and 329 MB unpacked each, type-checked with zero errors in 2m07s and 3m26s. The export is streamed in with `zcat export.gz | nanoda_bin config.json` (`use_stdin: true`), so only the 52 MB `.gz` sits on disk. Details and config notes: [`research/tier1-nanoda-native-termux.md`](research/tier1-nanoda-native-termux.md) § "Scale + stdin: VALIDATED".
- **Axiom audit (2026-12-11).** An audit of which axioms a target really depends on, tested with 21 controls run through nanoda on the phone. Measured along the way: nanoda's axiom list is what the file *declares*, not what the target *uses*, so the audit is a separate step. Recorded in Prometheus-Crystal-Lab-Auto, commit `c87c8929` (track 11).
- **End-to-end test run (2026-12-11).** A Nicomachus theorem exported on Windows was checked on the phone: nanoda PROVED-CLEAN (2,870 declarations, 3 s), audit PASS with the three standard axioms, and the checksum and statement hash equal to the Windows side. Prometheus-Crystal-Lab-Auto, commit `fc29f921` (track 11).

Not covered by any of this: the proot/Lean-elaboration route below still needs Lean itself; the phone checks exports, it does not elaborate source.

## Current status (as written 2026-04-12)

**Tier 1 is working today.** On 2026-04-12, `nanoda_bin` running natively in Termux on an aarch64 Android phone type-checked `Nat.add_succ : ∀ (n m : Nat), n + (m + 1) = (n + m) + 1` from Lean 4's standard library, along with its 31 transitive dependencies — 32 declarations green, no proot, no glibc shim, a 1.25 MB Rust binary. Full walkthrough including the build recipe and a reusable export-format translation is in [`research/tier1-nanoda-native-termux.md`](research/tier1-nanoda-native-termux.md).

The tier ordering below reflects what actually happened when we tried each path on-device.

**Tier 1 — nanoda_lib native in Termux (WORKING).**
Independent Lean 4 external type checker in Rust (~5K LOC), [ammkrn/nanoda_lib](https://github.com/ammkrn/nanoda_lib). Builds from the Termux `rust` package, runs natively on aarch64 Android, no proot, no nesting.

```bash
# In Termux
pkg install rust
git clone --depth 1 https://github.com/ammkrn/nanoda_lib.git
cd nanoda_lib
cargo build --release
cargo test  --release   # 34/34 pass on-device
```

This is now the **primary recommended path** for proof-anywhere on Android. The phone becomes a Lean checker: any `lean4export`-produced export file can be verified here without trusting the producer. The one thing it cannot do is *author* fresh theorems — producing an export still requires Lean itself, which on Android means Tier 0.

**Tier 0 — Lean 4 via proot-distro (conditional).**
Lean 4 ships aarch64-linux-gnu binaries; Android's Termux can't run them natively (bionic vs glibc); `proot-distro` bridges the gap by running a full glibc Linux inside Termux. Documented as working on a native Termux by Bulhwi Cha on the Lean Zulip. Setup:

```bash
# In Termux
pkg install proot-distro
proot-distro install ubuntu
proot-distro login ubuntu

# Inside Ubuntu (proot)
curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh
source ~/.elan/env
lean --version   # If this prints, you have Lean 4 on Android
```

This is the path when you need full Lean (authoring + checking) on-device and your Termux is not itself nested inside another proot. See the **Known environments** section below for the nested-proot caveat we hit in the field.

**Tier 2 — Custom tooling.**
If the ecosystem path hits walls we can't bridge, build specialized tooling for the proof domains we actually work in (combinatorics, graph theory, number theory). Held in reserve; Tier 1 has absorbed most of what Tier 2 was meant to cover.

## Known environments

Tier 0 has a hard precondition: the Termux session must **not already be running under proot**. If it is, `proot-distro install ubuntu` aborts with:

```
Error: proot-distro should not be executed under PRoot.
```

You cannot nest proot inside proot. This hits some managed / sandboxed Android environments where the Termux shell itself is already wrapped. The `setup/termux-proot-lean.sh` script will install the `proot-distro` package successfully and then fail at the Ubuntu install step. That is the environment talking, not a script bug.

| Environment | Tier 0 (proot-distro + Lean) | Tier 1 (nanoda_lib, native) |
|---|---|---|
| Native Termux on unrooted Android | ✅ expected to work | ✅ expected to work |
| Termux inside an existing proot wrapper | ❌ nested-proot blocked | ✅ **verified 2026-04-12** (32-declaration Lean stdlib theorem checked on-device) |
| Desktop Linux (glibc) | ✅ (use elan directly, skip proot) | ✅ |

**Rule of thumb:** if `pkg install proot-distro` works but `proot-distro install ubuntu` refuses, you are in a nested-proot environment — skip Tier 0 entirely and go to Tier 1.

A minimal detection step the setup script could add: run `proot-distro install ubuntu --help` (or a cheap probe) and bail early with a pointer to Tier 1 if the PRoot-under-PRoot error appears. Not yet implemented — filed as future work.

## Ecosystem

| Tool | What | Language | Status |
|------|------|----------|--------|
| [nanoda_lib](https://github.com/ammkrn/nanoda_lib) | Independent Lean 4 proof checker | Rust (~5K LOC) | Active, endorsed by de Moura |
| [lean4lean](https://github.com/digama0/lean4lean) | Full Lean kernel reimplementation | Lean 4 | Active, checks all Mathlib |
| [lean4export](https://github.com/leanprover/lean4export) | Export Lean proofs to plain-text format | Lean 4 | Active (official) |
| [leanchecker](https://github.com/leanprover/lean4) | Built-in proof replay checker (v4.28.0+) | C++/Lean | Ships with Lean |
| [kontroli](https://github.com/01mf02/kontroli-rs) | Dedukti checker (universal proof format) | Rust (no_std) | Active |

## Project structure

```
setup/              — Installation scripts for each platform
research/           — Findings, analysis, ecosystem survey
docs/               — Architecture decisions, scope
```

## Origin

Born from a conversation between Eve (FVPA persona) and Prometheus-Crystal Lab about getting Lean 4 onto an Android tablet. Eve produced a four-option analysis ranking from porting to building from scratch. Crystal Lab did the actual ecosystem search and found that proot-distro + existing aarch64 binaries collapses the problem to a thirty-minute setup — and that nanoda_lib already implements the kernel-checker route Eve proposed. The interference pattern between two instances produced a better answer than either alone.

## License

MIT
