# Glossary

Tools and concepts this project depends on, explained from scratch.

## Lean 4

An interactive theorem prover and dependently-typed programming language. You write mathematical statements, construct proofs, and the kernel mechanically verifies every step. If it compiles, it's proven. Built by Leonardo de Moura at Microsoft Research, now maintained by the Lean FRO (Focused Research Organization). The Mathlib library contains hundreds of thousands of formalized theorems.

- Site: https://lean-lang.org
- Repo: https://github.com/leanprover/lean4

## elan

Version manager for Lean. Like rustup (Rust), nvm (Node.js), or pyenv (Python). Installs Lean, manages multiple versions side by side, switches per-project automatically. When a Lean project specifies a toolchain version, elan downloads and uses it. The official and recommended way to install Lean 4 — the Lean developers explicitly say "use elan, not a system package manager."

- Repo: https://github.com/leanprover/elan

## lake

Lean's build system and package manager (comes with elan). Creates projects, manages dependencies (like Mathlib), compiles, runs tests. Analogous to cargo (Rust) or npm (Node.js).

## Mathlib

The community mathematics library for Lean 4. Hundreds of thousands of formalized theorems, from basic algebra to perfectoid spaces. Large (~2 GB compiled). Distributes precompiled caches via `lake exe cache get` so you don't have to build from source.

- Repo: https://github.com/leanprover-community/mathlib4

## proot-distro

A Termux tool that runs full Linux distributions (Ubuntu, Debian, Arch, etc.) inside Android — no root required. Uses `proot` under the hood, which intercepts system calls via `ptrace` to fake a root environment and remap file paths.

**Why it matters here:** Lean 4's binaries are linked against glibc (standard Linux C library). Termux uses bionic (Android's C library). They're incompatible. proot-distro sidesteps this by running a real glibc-based Linux inside Termux. Inside that environment, Lean's binaries just run.

**Performance:** 3-8% overhead on syscall-heavy operations (file I/O, process creation). Pure computation is almost unaffected — no CPU emulation, it's native aarch64 on aarch64 with intercepted syscalls.

**Mental model:** A lightweight container. Not a VM (no hardware emulation), not Docker (no kernel namespaces, no root). A userspace trick that makes programs think they're on a normal Linux box.

- Repo: https://github.com/termux/proot-distro
- Size: the tool itself is tiny (bash scripts + proot binary). The distro inside it is where the size lives (Ubuntu: ~300-500 MB unpacked).

## proot

The underlying tool that proot-distro wraps. Intercepts system calls via Linux's `ptrace` mechanism to translate file paths and fake root identity. Originally created for running Linux binaries on systems where you don't have root access.

- Repo: https://github.com/proot-me/proot

## Termux

A terminal emulator and Linux environment for Android. Provides a package manager (`pkg`), shell, and hundreds of Linux tools — all without rooting the device. Uses bionic (Android's libc) rather than glibc, which is why some Linux software doesn't run natively and needs proot-distro.

- Site: https://termux.dev
- Repo: https://github.com/termux/termux-app

## scoop

A command-line package manager for Windows. Like apt (Linux) or brew (macOS). Installs software cleanly into `~/scoop/` without admin rights. Optional — elan can also be installed via curl or direct download.

- Site: https://scoop.sh

## nanoda_lib

An independent Lean 4 proof checker written from scratch in Rust. Under 5,000 lines of code. Reads Lean's export format (via lean4export) and verifies proofs without using Lean's own kernel. Caught a kernel bug the official C++ implementation missed. Cross-compiles to any target Rust supports.

- Repo: https://github.com/ammkrn/nanoda_lib
- Guide: https://ammkrn.github.io/type_checking_in_lean4/

## lean4lean

A complete reimplementation of the Lean 4 kernel written in pure Lean 4. Created by Mario Carneiro. Can verify all of Mathlib. Runs 20-50% slower than the C++ kernel. The fact that it's written in Lean means it can itself be formally verified.

- Repo: https://github.com/digama0/lean4lean
- Paper: https://arxiv.org/abs/2403.14064

## leanchecker

A proof replay checker built into Lean since v4.28.0. Ships with every toolchain. Replays all declarations through the kernel to verify consistency. Invoke with `lake env leanchecker --fresh <Module>`.

## oleans

Lean's compiled/serialized output files (.olean). Contain type-checked declarations and serialized heap regions. Mathlib distributes precompiled oleans so you don't need to rebuild from source. May be architecture-dependent (CI builds on x86_64; whether they work on aarch64 is an open question for this project).

## CIC (Calculus of Inductive Constructions)

The type theory underlying Lean 4 (with extensions). A formal logical system where propositions are types and proofs are programs. Also the foundation of Coq. The "inference rules of CIC" are what a proof checker verifies against — each proof step must type-check according to these rules.
