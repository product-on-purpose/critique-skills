# what-it-is:   the guard on SECURITY.md's claims about what shipped code does
# what-it-does: parses every shipped Python file under skills/ and contract/ with ast, and fails on a
#               subprocess or network import, eval, exec, __import__, or an os call that starts a process
# why:          SECURITY.md promised no network and no subprocess, and nothing checked it after the
#               page was written (E101)
# used-by:      python -m pytest (the CI unit-python job)
"""Guards for the claims SECURITY.md makes about shipped code (E101).

SECURITY.md ("What runs, and where") says the scripted lanes and the contract validator import no
``subprocess``, no network module, and call no ``eval`` or ``exec``. Until E101 that sentence was
checked by hand once, when the page was written, and nothing would have noticed a later change
that made it false. This test reads every shipped Python file under ``skills/`` and ``contract/``
with the ``ast`` module, so a name in a string or a comment cannot trip it and an aliased import
(``import subprocess as sp``) cannot slip past it.

Tests are excluded, because they are not shipped behaviour: a test may legitimately start a
subprocess to exercise a CLI. ``bench/`` is out of scope on purpose. SECURITY.md names the bench
harness as the one part of the repository that reaches a model, through the ``claude`` CLI.

If this test fails, either remove the call or change SECURITY.md in the same pull request, so the
page and the code agree. Do not widen the exclusions to make it pass.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SHIPPED_DIRS = ("skills", "contract")

# Top-level module names whose import contradicts SECURITY.md: process execution and every
# standard-library or common third-party network client.
FORBIDDEN_MODULES = frozenset(
    {
        "subprocess",
        "socket",
        "ssl",
        "urllib",
        "http",
        "ftplib",
        "smtplib",
        "poplib",
        "imaplib",
        "telnetlib",
        "xmlrpc",
        "asyncio",
        "requests",
        "httpx",
        "aiohttp",
    }
)

# Builtins that run arbitrary code.
FORBIDDEN_BUILTINS = frozenset({"eval", "exec", "__import__"})

# os functions that start a process, which is the same claim as "no subprocess".
FORBIDDEN_OS_CALLS = frozenset(
    {
        "system",
        "popen",
        "execl",
        "execle",
        "execlp",
        "execlpe",
        "execv",
        "execve",
        "execvp",
        "execvpe",
        "spawnl",
        "spawnle",
        "spawnlp",
        "spawnlpe",
        "spawnv",
        "spawnve",
        "spawnvp",
        "spawnvpe",
        "startfile",
        "fork",
        "forkpty",
        "posix_spawn",
        "posix_spawnp",
    }
)


def violations_in_source(source: str, filename: str = "<string>") -> list[str]:
    """Every forbidden import or call in one Python source, as ``line: description`` strings."""
    tree = ast.parse(source, filename=filename)
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in FORBIDDEN_MODULES:
                    found.append(f"{node.lineno}: import {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            # A relative import (level > 0) names a sibling module of this package, not a stdlib one.
            if node.level == 0 and node.module:
                top = node.module.split(".")[0]
                if top in FORBIDDEN_MODULES:
                    found.append(f"{node.lineno}: from {node.module} import ...")
                if top == "os":
                    for alias in node.names:
                        if alias.name in FORBIDDEN_OS_CALLS:
                            found.append(f"{node.lineno}: from os import {alias.name}")
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in FORBIDDEN_BUILTINS:
                found.append(f"{node.lineno}: call to {func.id}()")
            elif (
                isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.value.id == "os"
                and func.attr in FORBIDDEN_OS_CALLS
            ):
                found.append(f"{node.lineno}: call to os.{func.attr}()")
    return found


def shipped_python_files() -> list[Path]:
    """Every .py file under the shipped directories, excluding test code and caches."""
    files: list[Path] = []
    for top in SHIPPED_DIRS:
        for path in sorted((ROOT / top).rglob("*.py")):
            parts = set(path.relative_to(ROOT).parts)
            if "tests" in parts or "__pycache__" in parts:
                continue
            if path.name.startswith("test_") or path.name == "conftest.py":
                continue
            files.append(path)
    return files


def test_the_scan_covers_the_files_security_md_describes():
    files = shipped_python_files()
    rel = {p.relative_to(ROOT).as_posix() for p in files}
    # The validator and at least one scripted lane per shipped skill must be in scope, or the
    # guard below passes vacuously.
    assert "contract/validate.py" in rel
    assert "skills/_shared/runner.py" in rel
    lanes = [r for r in rel if r.startswith("skills/critique-") and r.endswith("/scripts/checks.py")]
    assert len(lanes) >= 7, lanes


def test_shipped_code_makes_no_process_network_or_eval_calls():
    problems = []
    for path in shipped_python_files():
        for item in violations_in_source(path.read_text(encoding="utf-8"), str(path)):
            problems.append(f"{path.relative_to(ROOT).as_posix()}:{item}")
    assert not problems, (
        "SECURITY.md says shipped code under skills/ and contract/ starts no process, makes no "
        "network call and runs no eval/exec. These lines contradict it; remove them or change "
        "SECURITY.md in the same PR:\n" + "\n".join(problems)
    )


@pytest.mark.parametrize(
    "source, expected",
    [
        ("import subprocess\n", "import subprocess"),
        ("import subprocess as sp\n", "import subprocess"),
        ("import urllib.request\n", "import urllib.request"),
        ("from http.client import HTTPConnection\n", "from http.client import ..."),
        ("from socket import socket\n", "from socket import ..."),
        ("x = eval('1')\n", "call to eval()"),
        ("exec('pass')\n", "call to exec()"),
        ("import os\nos.system('ls')\n", "call to os.system()"),
        ("from os import popen\n", "from os import popen"),
    ],
)
def test_the_detector_catches_each_forbidden_shape(source, expected):
    found = violations_in_source(source)
    assert any(expected in item for item in found), found


@pytest.mark.parametrize(
    "source",
    [
        "# import subprocess\n",
        "TEXT = 'call eval() here'\n",
        "import importlib.util\n",
        "from . import http\n",
        "import os\nos.path.join('a', 'b')\n",
        "def evaluate(x):\n    return x\nevaluate(1)\n",
    ],
)
def test_the_detector_ignores_lookalikes(source):
    assert violations_in_source(source) == []
