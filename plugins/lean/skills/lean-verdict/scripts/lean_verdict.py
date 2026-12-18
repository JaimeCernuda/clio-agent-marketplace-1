# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Decide whether a complete Lean proof of one theorem exists, from the build and the kernel.

    uv run --no-project lean_verdict.py FILE THEOREM [--project DIR] [--module NAME]

Run from the Lean project folder (the one with ``lean-toolchain`` and a lakefile), or
name it with ``--project``. ``FILE`` is the ``.lean`` file inside the project that
declares the theorem and ``THEOREM`` is its full name (namespaces included).

The script

1. builds the file's module with ``lake build <module>``;
2. asks Lean, in a scratch file that imports the module, what kind of declaration the
   name is, how Lean prints its statement, and which axioms it rests on
   (``#print axioms``);
3. exits 0 only when the build succeeded, the name is a theorem, and its axioms are
   within ``propext``, ``Classical.choice`` and ``Quot.sound``;
4. prints one JSON object on standard output: the verdict and its reasons, the
   statement as Lean prints it, the axioms found, and each error and each ``sorry``
   with its position.

Exit codes: 0 proved; 1 not proved (the JSON says why); 2 the check could not run (no
Lean, no project, no such file). Nothing the caller writes changes the exit: it comes
from the build and from Lean's own answer about the theorem.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

STANDARD_AXIOMS = ("propext", "Classical.choice", "Quot.sound")
LAKEFILES = ("lakefile.toml", "lakefile.lean")
MARK = "lean-verdict:"

# A diagnostic line as `lake build` and `lean` print it:
#   error: Proofs/Basic.lean:12:4: unsolved goals
#   Proofs/Basic.lean:12:4: warning: declaration uses 'sorry'
_LAKE_LINE = re.compile(r"^(?P<sev>error|warning|info): (?P<file>.+?\.lean):(?P<line>\d+):(?P<col>\d+): ?(?P<msg>.*)$")
_LEAN_LINE = re.compile(r"^(?P<file>.+?\.lean):(?P<line>\d+):(?P<col>\d+): (?P<sev>error|warning|info): ?(?P<msg>.*)$")
_PROGRESS = re.compile(r"^(?:[✔✖⚠ℹ] )?\[\d+/\d+\] |^(?:error|warning|info): (?!.+?\.lean:\d+:\d+:)|^Build completed|^Some required ")
_SORRY = re.compile(r"declaration uses [`'‘\"]?sorry")
_KERNEL_OFF = re.compile(r"debug\.skipKernelTC\s+true")
_NAME = re.compile(r"^[^\s`()\[\]{}:=,]+$")


def find_program(name: str) -> str | None:
    """``name`` on PATH, else in elan's home (``ELAN_HOME`` or ``~/.elan``)."""
    found = shutil.which(name)
    if found:
        return found
    home = Path(os.environ.get("ELAN_HOME") or Path.home() / ".elan")
    for candidate in (home / "bin" / name, home / "bin" / f"{name}.exe"):
        if candidate.is_file():
            return str(candidate)
    return None


def is_project(folder: Path) -> bool:
    return (folder / "lean-toolchain").is_file() and any((folder / f).is_file() for f in LAKEFILES)


def project_of(path: Path) -> Path | None:
    """The nearest folder at or above ``path`` that is a Lean project."""
    for folder in (path, *path.parents):
        if is_project(folder):
            return folder
    return None


def parse_diagnostics(text: str) -> list[dict[str, Any]]:
    """Every ``file:line:column`` diagnostic in build or compiler output, with its message."""
    found: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for raw in text.splitlines():
        line = raw.rstrip()
        match = _LAKE_LINE.match(line) or _LEAN_LINE.match(line)
        if match:
            current = {
                "severity": match["sev"],
                "file": match["file"],
                "line": int(match["line"]),
                "column": int(match["col"]),
                "message": match["msg"],
            }
            found.append(current)
        elif _PROGRESS.match(line):
            current = None
        elif current is not None and line:
            current["message"] = f"{current['message']}\n{line}".strip()
    unique: list[dict[str, Any]] = []
    for item in found:
        if item not in unique:
            unique.append(item)
    return unique


def kernel_check_off(project: Path) -> list[dict[str, Any]]:
    """Places where the project's own sources switch the kernel's check off."""
    hits: list[dict[str, Any]] = []
    for path in sorted(project.rglob("*.lean")):
        relative = path.relative_to(project)
        if relative.parts and relative.parts[0] in {".lake", "lake-packages", ".git"}:
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, start=1):
            match = _KERNEL_OFF.search(line)
            if match and not line.lstrip().startswith("--"):
                hits.append({"file": relative.as_posix(), "line": number, "column": match.start()})
    return hits


def scratch_source(module: str, theorem: str) -> tuple[str, int, int]:
    """The scratch file, and the lines of its ``#check`` and ``#print axioms`` commands."""
    lines = [
        "import Lean",
        f"import {module}",
        "open Lean Elab Command in",
        "run_cmd do",
        f"  match (← getEnv).find? `{theorem} with",
        f'  | none => logInfo "{MARK} kind missing"',
        f'  | some (.thmInfo _) => logInfo "{MARK} kind theorem"',
        f'  | some (.axiomInfo _) => logInfo "{MARK} kind axiom"',
        f'  | some (.defnInfo _) => logInfo "{MARK} kind definition"',
        f'  | some (.opaqueInfo _) => logInfo "{MARK} kind opaque"',
        f'  | some _ => logInfo "{MARK} kind other"',
        f"#check {theorem}",
        f"#print axioms {theorem}",
    ]
    return "\n".join([*lines, ""]), len(lines) - 1, len(lines)


def read_scratch(output: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Lean's ``--json`` messages, and any line that is not one."""
    messages: list[dict[str, Any]] = []
    other: list[str] = []
    for line in output.splitlines():
        try:
            item = json.loads(line)
        except ValueError:
            if line.strip():
                other.append(line)
            continue
        if isinstance(item, dict) and "data" in item and "severity" in item:
            messages.append(item)
        elif line.strip():
            other.append(line)
    return messages, other


def axioms_of(text: str) -> list[str] | None:
    """The axiom names in a ``#print axioms`` answer (``None`` when it is not one)."""
    flat = " ".join(text.split())
    if "does not depend on any axioms" in flat:
        return []
    match = re.search(r"depends on axioms: \[(.*?)\]", flat)
    if not match:
        return None
    return [name.strip() for name in match.group(1).split(",") if name.strip()]


def run(argv: list[str], cwd: Path) -> tuple[int, str]:
    done = subprocess.run(  # noqa: S603 - argv is built here, never from a shell string
        argv,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return done.returncode, done.stdout


def verdict(file: Path, theorem: str, project: Path | None, module: str | None) -> tuple[int, dict[str, Any]]:
    result: dict[str, Any] = {
        "verdict": "not_proved",
        "reasons": [],
        "theorem": theorem,
        "file": str(file),
        "module": module,
        "project": None,
        "toolchain": None,
        "kind": None,
        "statement": None,
        "axioms": None,
        "axioms_beyond_standard": None,
        "standard_axioms": list(STANDARD_AXIOMS),
        "build": None,
        "errors": [],
        "sorries": [],
        "kernel_check_off": [],
    }

    def cannot_run(reason: str, detail: str) -> tuple[int, dict[str, Any]]:
        result["reasons"] = [reason]
        result["detail"] = detail
        return 2, result

    if not _NAME.match(theorem):
        return cannot_run("theorem_name_invalid", "THEOREM is one Lean name, with its namespaces.")
    start = (project or Path.cwd()).resolve()
    target = file if file.is_absolute() else start / file
    if not target.is_file():
        return cannot_run("file_not_found", f"No file at {target}.")
    target = target.resolve()
    root = project.resolve() if project else project_of(target.parent)
    if root is None or not is_project(root):
        return cannot_run(
            "not_a_project",
            "No Lean project (lean-toolchain and a lakefile) at or above the file.",
        )
    result["project"] = str(root)
    result["toolchain"] = (root / "lean-toolchain").read_text(encoding="utf-8").strip()
    try:
        relative = target.relative_to(root)
    except ValueError:
        return cannot_run("file_outside_project", f"{target} is not inside {root}.")
    result["file"] = relative.as_posix()
    if module is None:
        module = ".".join(relative.with_suffix("").parts)
    result["module"] = module
    lake = find_program("lake")
    if lake is None:
        return cannot_run(
            "lean_not_found",
            "No lake on PATH or in elan's home. The install-lean skill covers finding or installing Lean.",
        )

    build_code, build_out = run([lake, "build", module], root)
    diagnostics = parse_diagnostics(build_out)
    errors = [d for d in diagnostics if d["severity"] == "error"]
    sorries = [d for d in diagnostics if d["severity"] == "warning" and _SORRY.search(d["message"])]
    result["build"] = {"command": f"lake build {module}", "exit_code": build_code}
    result["errors"] = [{k: d[k] for k in ("file", "line", "column", "message")} for d in errors]
    result["sorries"] = [{k: d[k] for k in ("file", "line", "column", "message")} for d in sorries]
    result["kernel_check_off"] = kernel_check_off(root)
    reasons: list[str] = []
    if build_code != 0:
        reasons.append("build_failed")
        if not errors:
            result["build"]["output_tail"] = build_out[-2000:]
        result["reasons"] = reasons
        return 1, result

    with tempfile.TemporaryDirectory(prefix="lean-verdict-") as scratch_dir:
        scratch = Path(scratch_dir) / "Verdict.lean"
        source, check_line, axioms_line = scratch_source(module, theorem)
        scratch.write_text(source, encoding="utf-8")
        scratch_code, scratch_out = run([lake, "env", "lean", "--json", str(scratch)], root)
    messages, other = read_scratch(scratch_out)
    scratch_errors = [m for m in messages if m.get("severity") == "error"]
    for message in messages:
        text = str(message.get("data", ""))
        line = (message.get("pos") or {}).get("line")
        if text.startswith(MARK):
            result["kind"] = text.removeprefix(MARK).split()[-1]
        elif message.get("severity") == "information" and line == check_line:
            result["statement"] = text.strip()
        elif message.get("severity") == "information" and line == axioms_line:
            result["axioms"] = axioms_of(text)
    if result["kind"] == "missing":
        reasons.append("theorem_not_found")
    elif result["kind"] is None or result["axioms"] is None:
        reasons.append("scratch_failed")
        result["scratch"] = {
            "exit_code": scratch_code,
            "errors": [str(m.get("data", "")) for m in scratch_errors],
            "output": other[-20:],
        }
    else:
        if result["kind"] != "theorem":
            reasons.append("not_a_theorem")
        beyond = [name for name in result["axioms"] if name not in STANDARD_AXIOMS]
        result["axioms_beyond_standard"] = beyond
        if "sorryAx" in beyond:
            reasons.append("sorry")
        if [name for name in beyond if name != "sorryAx"]:
            reasons.append("axioms_beyond_standard")
    if result["kernel_check_off"]:
        reasons.append("kernel_check_off")
    result["reasons"] = reasons
    if reasons:
        return 1, result
    result["verdict"] = "proved"
    return 0, result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("file", type=Path, help="the .lean file that declares the theorem")
    parser.add_argument("theorem", help="the theorem's full name")
    parser.add_argument("--project", type=Path, default=None, help="the Lean project folder")
    parser.add_argument("--module", default=None, help="the file's module name, when it is not its path")
    args = parser.parse_args()
    code, result = verdict(args.file, args.theorem, args.project, args.module)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
