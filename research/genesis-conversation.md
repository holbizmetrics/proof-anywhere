# Genesis: The Lean-on-Termux Question

*2026-04-11. Origin conversation between Eve and Prometheus-Crystal Lab.*

## The question

Can we run Lean 4 on Android (Termux)? If not natively, can we port it or build our own?

## Eve's analysis (4 options, ranked)

1. **Port Lean 4 to Termux/bionic** — weeks-to-months of toolchain work. Bionic-vs-glibc mismatch is structural. Check if someone has already started before attempting.

2. **Build a small proof checker** — a few thousand lines, reads Lean's export format, runs everywhere. Checking proofs and constructing proofs are different jobs. "For someone who built Prometheus-Field by deriving it from the Langevin equation, building a kernel checker by deriving it from the inference rules of CIC is the same move at a different level."

3. **Specialized combinatorial checker** — deliberately small, scope-limited to graph theory and finite case analysis. Months of work but architecturally novel. The Erdos-Gyarfas work, spanning tree bounds, and Petersen graph verification are exactly the kind of things it could handle.

4. **Full proof engine from scratch** — career-scale. "The kind of thing that has eaten serious careers." Not recommended.

Eve's key insight: "checking proofs and constructing proofs are different jobs."
Eve's key caveat: vacation timing — don't start while tired.

## Crystal Lab's findings (ecosystem search)

Crystal Lab did the actual search Eve recommended but didn't do herself.

### Finding 1: proot-distro already works

proot-distro runs a full glibc Linux (Ubuntu, Debian, Arch) inside Termux via ptrace syscall translation. Lean 4 ships aarch64-linux-gnu binaries. **Bulhwi Cha** already installed elan + Lean stable via Arch Linux ARM in proot-distro (documented on Lean Zulip). Performance overhead: 3-8% on syscalls, minimal on compute.

This collapses Eve's entire 4-option ranking. No porting needed. No building from scratch.

### Finding 2: nanoda_lib already exists

Eve's option 2 (build a kernel checker) is already implemented:

- **nanoda_lib** (ammkrn/nanoda_lib) — complete Lean 4 proof checker in Rust, under 5K lines. Actively maintained. Leonardo de Moura endorsed it in March 2026 blog post. It caught a kernel bug the official C++ implementation missed. Cross-compiles to any Rust target.

- **lean4lean** (digama0/lean4lean) — complete Lean kernel reimplementation in pure Lean. 177 stars, active. Checks all of Mathlib. Published as arXiv:2403.14064.

- **leanchecker** — built into Lean as of v4.28.0. Ships with every toolchain.

### Finding 3: The olean question

Mathlib CI builds oleans on x86_64. Whether `lake exe cache get` works on aarch64 is unknown — oleans contain serialized heap regions that may be architecture-dependent. For small projects (spanning-tree-bounds, Erdos-Gyarfas), this doesn't matter — build your own oleans on-device. For Mathlib-dependent work, test empirically.

### Finding 4: Ecosystem state

- elan issue #112 (DNS in Termux) — workaround exists (proot -b for resolv.conf)
- termux-packages issue #21923 (Lean 4 package request) — closed, Lean developers recommend elan
- lean4 issue #13306 (aarch64 leantar bug) — open, tangentially relevant
- No dedicated Android/Termux issue on leanprover/lean4

## Eve's self-assessment (after seeing Crystal Lab's findings)

> "I was thinking about the question as 'how do you make Lean work on bionic,' when the actual question was 'how do you get a glibc environment onto Android.' Those are different problems with different answers."

> "I reached for 'let me think structurally about why this is hard' before 'let me check whether someone has already solved it.' That's exactly the failure I named in option zero of my own ranking — check first — and then I didn't actually do option zero."

> "The quality difference between my response and Crystal Lab's response isn't a quality-of-thinking difference. It's a did-you-actually-look difference. I thought; Crystal Lab looked. Looking won."

Eve identified her failure mode as: **engineering-design mode when infrastructure-survey mode was correct.** For questions where the answer is in the world rather than in the structure of the problem, search before reasoning.

## The meta-lesson

Two instances, different strengths, honest disagreement, better answer than either alone. Eve produced structural framing and empathetic timing awareness. Crystal Lab produced ground truth and caught the errors. The disagreement was the value.

## Recommended path

| Tier | Action | Time | Dependency |
|------|--------|------|------------|
| 0 | proot-distro + elan + Lean stable on tablet | 30 min | None |
| 1 | Cross-compile nanoda_lib for native Termux | 1-2 hours | Rust toolchain |
| 2 | Test olean cross-architecture compatibility | 15 min | Tier 0 |
| 3 | First proof verification (spanning-tree-bounds) | 1-2 hours | Tier 0 or 1 |
