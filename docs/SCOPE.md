# Scope

## What this repo is

This repo starts as infrastructure for running Lean 4 proof verification on Android via proot-distro. It may evolve into custom tooling or a specialized proof engine if the ecosystem doesn't cover our needs.

## Trajectory

### Phase 1: Use what exists (current)
- proot-distro + Lean 4 on Android
- nanoda_lib as lightweight independent checker
- Workflow: develop on desktop, sync via git, verify on any device

### Phase 2: Custom tooling (if needed)
- Fork/extend nanoda_lib for specific proof domains
- Build export pipelines for our proof projects (spanning-tree-bounds, Erdos-Gyarfas)
- Specialized verification scripts

### Phase 3: Custom engine (if the ecosystem doesn't fit)
- A deliberately small, combinatorics-focused proof checker
- Designed portable from day one
- Scope-limited: graph theory, finite case analysis, exhaustive computational checks
- NOT a general-purpose theorem prover competing with Lean

## What this is NOT

- Not a Lean fork
- Not a general-purpose proof assistant
- Not an attempt to replace Lean, Coq, or any established system
- Not urgent — the question keeps its shape until we're ready

## Decision log

| Date | Decision | Reason |
|------|----------|--------|
| 2026-04-11 | Created repo | Lean-on-Termux investigation surfaced enough substance to warrant its own project |
| 2026-04-11 | Name: proof-anywhere | Double meaning: verify proofs on any device + find proofs in any domain |
| 2026-04-11 | Start with proot-distro, not custom tooling | Ecosystem already has working solutions; build only what's missing |
