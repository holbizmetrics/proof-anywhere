#!/usr/bin/env python3
"""bundle_check.py -- validate a Lean-proof retry bundle against BUNDLE-SPEC.md.

A bundle is what a third party needs to re-run a claim: source, toolchain pin, lake/Mathlib
pin, lean4export output, producer-side axiom sets, the checker's exact config + verbatim
output, and verify.sh. This script judges the bundle's internal consistency and whether the
checker run COULD have disclosed a sorry. It runs neither Lean nor nanoda -- verify.sh does.

Verdicts: PASS (0) / PASS-DEGRADED (3) / FAIL (1) / UNRUNNABLE (2). Every failure is named.
UNRUNNABLE is a first-class outcome: a missing manifest is not an empty bundle that passes.

Usage:
    bundle_check.py <bundle-dir>
    bundle_check.py --self-test          # runs test_bundle_check.py next to this file
"""
from __future__ import annotations

import gzip
import hashlib
import json
import pathlib
import re
import sys

EXPORT_FORMAT = "3.1.0"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
# Lean's `#print axioms` prints one of these two shapes per target.
AX_DEPENDS = re.compile(r"^'(?P<name>[^']+)' depends on axioms: \[(?P<axioms>[^\]]*)\]\s*$")
AX_NONE = re.compile(r"^'(?P<name>[^']+)' does not depend on any axioms\s*$")

REQUIRED_KEYS = ("bundle_version", "theorem", "targets", "source", "export", "toolchain",
                 "sha256", "producer", "checker", "verify")


class Unrunnable(Exception):
    """Raised when the bundle cannot be judged at all. Carries the reason; never swallowed."""


def sha256_of(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_export_head(path: pathlib.Path) -> str:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as fh:
        return fh.readline()


def load_manifest(bundle: pathlib.Path) -> dict:
    mpath = bundle / "MANIFEST.json"
    if not mpath.is_file():
        raise Unrunnable(f"MANIFEST.json missing in {bundle}")
    try:
        m = json.loads(mpath.read_text(encoding="utf-8"))
    except ValueError as e:
        raise Unrunnable(f"MANIFEST.json unparseable: {e}") from e
    missing = [k for k in REQUIRED_KEYS if k not in m]
    if missing:
        raise Unrunnable(f"MANIFEST.json lacks keys {missing}")
    return m


def resolve(bundle: pathlib.Path, m: dict) -> dict:
    """Every file the manifest names must exist, or the bundle is UNRUNNABLE."""
    names = {
        "source": m["source"], "export": m["export"], "toolchain": m["toolchain"],
        "axioms": m["producer"].get("axioms_file"), "config": m["checker"].get("config"),
        "output": m["checker"].get("output"), "verify": m["verify"],
    }
    if m.get("lake"):
        names["lake"] = m["lake"]
    paths, absent = {}, []
    for key, rel in names.items():
        if not rel:
            absent.append(f"{key} (not named in manifest)")
            continue
        p = bundle / rel
        if not p.is_file():
            absent.append(f"{key} -> {rel}")
        paths[key] = p
    if absent:
        raise Unrunnable("files named by the manifest are missing: " + "; ".join(absent))
    return paths


def parse_axioms(text: str) -> dict:
    """{target: set(axioms)} from `#print axioms` lines. Unparseable lines are ignored here and
    surface in F7 as 'target absent' -- a malformed line cannot certify anything."""
    out = {}
    for ln in text.splitlines():
        ln = ln.strip()
        md = AX_DEPENDS.match(ln)
        if md:
            out[md["name"]] = {a.strip() for a in md["axioms"].split(",") if a.strip()}
            continue
        mn = AX_NONE.match(ln)
        if mn:
            out[mn["name"]] = set()
    return out


def run_checks(bundle: pathlib.Path, m: dict, p: dict) -> tuple[list, list]:
    """Returns (failures, degradations); each entry is 'Fn: reason'."""
    fails, degraded = [], []

    # F1 hashes
    want = m["sha256"] or {}
    for key in ("source", "export"):
        w = str(want.get(key, ""))
        if not HEX64.match(w):
            fails.append(f"F1: manifest sha256.{key} is not 64 hex ({w[:16]!r})")
            continue
        got = sha256_of(p[key])
        if got != w:
            fails.append(f"F1: sha256 mismatch on {key}: manifest {w[:12]} vs file {got[:12]}")

    # F2 toolchain
    tc = p["toolchain"].read_text(encoding="utf-8").strip()
    if not tc or "lean4:" not in tc:
        fails.append(f"F2: lean-toolchain does not name a lean4 toolchain ({tc!r})")

    # F3 lake / mathlib
    mathlib = m.get("mathlib")
    if "lake" not in p and mathlib != "none":
        fails.append("F3: no lakefile and mathlib is not declared 'none'")
    if isinstance(mathlib, dict):
        rev = str(mathlib.get("rev", ""))
        if not HEX40.match(rev):
            fails.append(f"F3: Mathlib dependency without a 40-hex rev ({rev!r})")
    elif mathlib not in (None, "none"):
        fails.append(f"F3: mathlib field must be 'none' or {{rev}} ({mathlib!r})")

    # F4 export meta
    try:
        head = json.loads(read_export_head(p["export"]))
        meta = head.get("meta") or {}
        fmt = (meta.get("format") or {}).get("version")
        lean_v = (meta.get("lean") or {}).get("version")
        if fmt != EXPORT_FORMAT:
            fails.append(f"F4: export format version {fmt!r}, need {EXPORT_FORMAT}")
        claimed = m["producer"].get("lean_version")
        if lean_v != claimed:
            fails.append(f"F4: export produced by Lean {lean_v!r}, manifest claims {claimed!r}")
    except (ValueError, OSError, AttributeError) as e:
        fails.append(f"F4: export line 1 is not a meta record: {type(e).__name__}: {e}")

    # F5 checker config
    try:
        cfg = json.loads(p["config"].read_text(encoding="utf-8"))
        if cfg.get("pp_to_stdout") is not True:
            fails.append("F5: checker config pp_to_stdout is not true -- could not have disclosed an axiom")
        if cfg.get("unpermitted_axiom_hard_error") is not True:
            fails.append("F5: checker config unpermitted_axiom_hard_error is not true")
    except ValueError as e:
        fails.append(f"F5: checker config unparseable: {e}")

    # F6 checker output
    out = p["output"].read_text(encoding="utf-8", errors="replace")
    rc = m["checker"].get("exit_code")
    if rc != 0:
        fails.append(f"F6: checker exit_code {rc!r}, need 0")
    if "no typechecker errors" not in out:
        fails.append("F6: checker output lacks 'no typechecker errors'")
    if "unpermitted axiom" in out:
        fails.append("F6: checker output reports an unpermitted axiom")
    if "axiom sorryAx" in out:
        fails.append("F6: checker disclosed a dependence on sorryAx")
    if "Unable to print axioms" in out:
        degraded.append("D1: checker could not print axioms -- nanoda-side disclosure absent; "
                        "axiom purity rests on axioms.txt only")

    # F7 producer axiom sets
    ax = parse_axioms(p["axioms"].read_text(encoding="utf-8"))
    for t in m["targets"]:
        if t not in ax:
            fails.append(f"F7: target {t!r} has no parseable '#print axioms' line")
        elif "sorryAx" in ax[t]:
            fails.append(f"F7: target {t!r} depends on sorryAx")

    # F8 verify.sh
    vs = p["verify"].read_text(encoding="utf-8", errors="replace")
    if not vs.strip() or "sha256" not in vs or "nanoda" not in vs:
        fails.append("F8: verify.sh is missing, empty, or does not recompute sha256 / run nanoda")

    return fails, degraded


N_CHECKS = 8


def judge(bundle: pathlib.Path) -> tuple[str, int, list]:
    """(verdict, exit_code, lines). UNRUNNABLE carries its reason as the single line."""
    try:
        m = load_manifest(bundle)
        p = resolve(bundle, m)
    except Unrunnable as e:
        return "UNRUNNABLE", 2, [str(e)]
    fails, degraded = run_checks(bundle, m, p)
    lines = fails + degraded
    if fails:
        return "FAIL", 1, lines
    if degraded:
        return "PASS-DEGRADED", 3, lines
    return "PASS", 0, lines


def main(argv: list) -> int:
    if "--self-test" in argv:
        import runpy
        runpy.run_path(str(pathlib.Path(__file__).with_name("test_bundle_check.py")), run_name="__main__")
        return 0
    if len(argv) != 2:
        print(__doc__); return 2
    bundle = pathlib.Path(argv[1])
    verdict, code, lines = judge(bundle)
    print(f"bundle: {bundle}")
    for ln in lines:
        print(f"  {ln}")
    n_fail = sum(1 for ln in lines if ln.startswith("F"))
    n_deg = sum(1 for ln in lines if ln.startswith("D"))
    if verdict == "UNRUNNABLE":
        print("RECORD: checks=0 failed=0 degraded=0 (nothing judged)")
    else:
        print(f"RECORD: checks={N_CHECKS} failed={n_fail} degraded={n_deg}")
    print(f"VERDICT: {verdict}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
