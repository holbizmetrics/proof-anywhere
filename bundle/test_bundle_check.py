#!/usr/bin/env python3
"""Corpus for bundle_check.py. THE CASE is one internally consistent bundle that must PASS;
every other arm is a single mutation that must produce the named negative. A validator that
has only ever said PASS has been shown to run, not to work -- so the negatives outnumber the
positive, and the planted-sorry export from PCLA's track-11 control is a real fixture, not a
synthetic one.

Run: python3 test_bundle_check.py      (exit 1 on any failure; prints RECORD line)
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bundle_check as bc  # noqa: E402

PLANTED = HERE / "fixtures" / "planted-sorry.export"
LEAN_V = "4.27.0-rc1"
META = ('{"meta":{"exporter":{"name":"lean4export","version":"3.1.0"},"format":{"version":"3.1.0"},'
        f'"lean":{{"githash":"2fcce7258eeb6e324366bc25f9058293b04b7547","version":"{LEAN_V}"}}}}}}\n')
GOOD_OUT = "no typechecker errors\naxiom propext\naxiom Quot.sound\n"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def make_bundle(d: pathlib.Path, **mut) -> pathlib.Path:
    """Write THE CASE into d, then apply keyword mutations. Returns d."""
    src = b"theorem t : 1 + 1 = 2 := rfl\n"
    exp = (META + '{"in":1,"str":{"pre":0,"str":"t"}}\n').encode()
    if mut.get("export_bytes") is not None:
        exp = mut["export_bytes"]
    (d / "T.lean").write_bytes(src)
    (d / "T.export").write_bytes(exp)
    (d / "lean-toolchain").write_text(mut.get("toolchain", f"leanprover/lean4:v{LEAN_V}\n"))
    (d / "axioms.txt").write_text(mut.get("axioms", "'t' depends on axioms: [propext, Quot.sound]\n"))
    (d / "nanoda.json").write_text(json.dumps({
        "export_file_path": "T.export", "permitted_axioms": ["propext", "Quot.sound"],
        "unpermitted_axiom_hard_error": mut.get("hard_error", True),
        "print_success_message": True, "pp_to_stdout": mut.get("pp", True)}))
    (d / "nanoda.out").write_text(mut.get("out", GOOD_OUT))
    (d / "verify.sh").write_text(mut.get("verify", "#!/bin/sh\nsha256sum -c SHA256SUMS && nanoda_bin nanoda.json\n"))
    m = {
        "bundle_version": 1, "theorem": "T", "targets": mut.get("targets", ["t"]),
        "source": "T.lean", "export": "T.export", "toolchain": "lean-toolchain",
        "lake": None, "mathlib": mut.get("mathlib", "none"),
        "sha256": {"source": mut.get("src_sha", sha(src)), "export": mut.get("exp_sha", sha(exp))},
        "producer": {"lean_version": LEAN_V, "axioms_file": "axioms.txt"},
        "checker": {"name": "nanoda_lib", "version": "0.4.8-beta", "config": "nanoda.json",
                    "output": "nanoda.out", "exit_code": mut.get("rc", 0)},
        "verify": "verify.sh",
    }
    if mut.get("manifest") == "drop":
        return d
    (d / "MANIFEST.json").write_text(mut["manifest"] if isinstance(mut.get("manifest"), str) else json.dumps(m))
    return d


def main() -> int:
    fails = []

    def check(name, cond, detail=""):
        if not cond:
            fails.append(name)
        print(f"  [{'PASS' if cond else 'FAIL'}] {name}{('  ' + detail) if detail and not cond else ''}")

    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)

        def arm(name, **mut):
            d = root / name; d.mkdir()
            return bc.judge(make_bundle(d, **mut))

        v, code, lines = arm("good")
        check("THE CASE: a consistent bundle with nanoda disclosure PASSES, exit 0", v == "PASS" and code == 0, str(lines))

        v, code, lines = arm("hash", exp_sha="0" * 64)
        check("F1: a substituted export (sha mismatch) FAILS by name", v == "FAIL" and any(l.startswith("F1") for l in lines), str(lines))

        v, code, lines = arm("toolchain", toolchain="\n")
        check("F2: blank lean-toolchain FAILS", v == "FAIL" and any(l.startswith("F2") for l in lines), str(lines))

        v, code, lines = arm("mathlib", mathlib={"rev": "main"})
        check("F3: Mathlib without a 40-hex rev FAILS", v == "FAIL" and any(l.startswith("F3") for l in lines), str(lines))

        old = META.replace('"format":{"version":"3.1.0"}', '"format":{"version":"3.0.0"}', 1)
        assert old != META, "fixture did not mutate the format version"
        exp30 = (old + '{"in":1,"str":{"pre":0,"str":"t"}}\n').encode()
        v, code, lines = arm("fmt", export_bytes=exp30, exp_sha=sha(exp30))
        check("F4: export format 3.0.0 FAILS (nanoda needs 3.1.0)", v == "FAIL" and any("F4" in l and "format" in l for l in lines), str(lines))

        v, code, lines = arm("pp", pp=False)
        check("F5: pp_to_stdout:false FAILS even with green output (the sorryAx-control arm-1 config)",
              v == "FAIL" and any(l.startswith("F5") for l in lines), str(lines))

        v, code, lines = arm("sorry_out", out="no typechecker errors\naxiom sorryAx\n")
        check("F6: nanoda disclosing 'axiom sorryAx' FAILS", v == "FAIL" and any("sorryAx" in l and l.startswith("F6") for l in lines), str(lines))

        v, code, lines = arm("sorry_ax", axioms="'t' depends on axioms: [propext, sorryAx]\n")
        check("F7: producer axioms.txt naming sorryAx FAILS", v == "FAIL" and any(l.startswith("F7") and "sorryAx" in l for l in lines), str(lines))

        v, code, lines = arm("missing_target", targets=["t", "t2"])
        check("F7: a target with no '#print axioms' line FAILS (no line, no certificate)",
              v == "FAIL" and any("t2" in l for l in lines), str(lines))

        v, code, lines = arm("verify", verify="#!/bin/sh\necho ok\n")
        check("F8: a hollow verify.sh FAILS", v == "FAIL" and any(l.startswith("F8") for l in lines), str(lines))

        v, code, lines = arm("degraded", out="no typechecker errors\nUnable to print axioms\n")
        check("D1: 'Unable to print axioms' is PASS-DEGRADED, exit 3 -- never folded into PASS",
              v == "PASS-DEGRADED" and code == 3 and any(l.startswith("D1") for l in lines), str(lines))

        v, code, lines = arm("nomanifest", manifest="drop")
        check("UNRUNNABLE: no MANIFEST.json is exit 2 with a reason, not an empty PASS", v == "UNRUNNABLE" and code == 2 and lines, str(lines))

        v, code, lines = arm("badmanifest", manifest="{not json")
        check("UNRUNNABLE: unparseable manifest is exit 2", v == "UNRUNNABLE" and code == 2, str(lines))

        # The real fixture: PCLA track-11's planted export whose target depends on sorryAx.
        planted = PLANTED.read_bytes()
        v, code, lines = arm("planted_deny", export_bytes=planted, exp_sha=sha(planted), rc=1,
                             out="unpermitted axiom sorryAx\n", targets=["planted_target"],
                             axioms="'planted_target' depends on axioms: [sorryAx]\n")
        check("REAL FIXTURE: planted-sorry export + honest DENY_HARD output FAILS on F6 and F7",
              v == "FAIL" and any(l.startswith("F6") for l in lines) and any(l.startswith("F7") for l in lines), str(lines))

        v, code, lines = arm("planted_laundered", export_bytes=planted, exp_sha=sha(planted),
                             targets=["planted_target"], axioms="'planted_target' does not depend on any axioms\n")
        check("RECORDED BLIND SPOT: planted-sorry export with a laundered axioms.txt + green output PASSES -- "
              "the validator does NOT read the export body; verify.sh on a second box is what catches this",
              v == "PASS", str(lines))

        v, code, lines = arm("laundered_pp_off", export_bytes=planted, exp_sha=sha(planted), pp=False,
                             targets=["planted_target"], axioms="'planted_target' does not depend on any axioms\n")
        check("REAL FIXTURE: the same laundering with the arm-1 config (pp off) is caught by F5",
              v == "FAIL" and any(l.startswith("F5") for l in lines), str(lines))

    n = 16
    print(f"RECORD: {n} checks run, {len(fails)} failed")
    if fails:
        print(f"CORPUS: {len(fails)} FAILURE(S) -> {fails}"); return 1
    print("CORPUS: ALL GREEN. The validator can say FAIL, PASS-DEGRADED and UNRUNNABLE, and its one "
          "documented blind spot (it does not read the export body) is a recorded arm, not a hidden one.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
