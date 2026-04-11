# proof-anywhere

Portable proof verification across all devices. Find proofs anywhere. Verify proofs anywhere.

## What this is

A project to make formal proof verification portable — from desktop to tablet to phone. Starting with Lean 4 on Android via proot-distro, with a trajectory toward custom tooling or a specialized engine if the ecosystem doesn't cover our needs.

## Current status

**Tier 0: Lean 4 on Android via proot-distro** — the thirty-minute test.

Lean 4 ships aarch64-linux-gnu binaries. Android's Termux can't run them natively (bionic vs glibc). But proot-distro runs a full glibc Linux inside Termux. Someone has already done this successfully (Bulhwi Cha, documented on Lean Zulip). The setup:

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

**Tier 1: nanoda_lib** — independent proof checker in Rust, under 5K lines. Cross-compiles to any target Rust supports. Can run natively in Termux without proot.

**Tier 2: Custom tooling** — if the ecosystem path hits walls, build specialized tooling for the proof domains we actually work in (combinatorics, graph theory, number theory).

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
