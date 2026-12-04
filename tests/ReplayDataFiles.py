############################ Copyrights and license ############################
#                                                                              #
# Copyright 2026 Enrico Minack <github@enrico.minack.dev>                      #
#                                                                              #
# This file is part of PyGithub.                                               #
# http://pygithub.readthedocs.io/                                              #
#                                                                              #
# PyGithub is free software: you can redistribute it and/or modify it under    #
# the terms of the GNU Lesser General Public License as published by the Free  #
# Software Foundation, either version 3 of the License, or (at your option)    #
# any later version.                                                           #
#                                                                              #
# PyGithub is distributed in the hope that it will be useful, but WITHOUT ANY  #
# WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS    #
# FOR A PARTICULAR PURPOSE. See the GNU Lesser General Public License for more #
# details.                                                                     #
#                                                                              #
# You should have received a copy of the GNU Lesser General Public License     #
# along with PyGithub. If not, see <http://www.gnu.org/licenses/>.             #
#                                                                              #
################################################################################
"""
Static checks of the replay data in ``tests/ReplayData``.

``Framework.BasicTestCase`` resolves the replay file of a request from the test class name and the running
``setUp`` / ``tearDown`` / ``test*`` method (``<Class>.<method>.txt``), unless a test selects a file explicitly
with ``replayData("<file>")``. So the set of files any test can ever load is determined by the test code alone,
independent of which tests run, are skipped, or which environment they run in. Files outside that set are never
used.

Files that a test could load but does not (because it sends no request) are detected at runtime by
``Framework.BasicTestCase`` for each test individually.

"""

from __future__ import annotations

import ast
import os
from collections import defaultdict

TESTS_DIR = os.path.dirname(__file__)
REPLAY_DATA_DIR = os.path.join(TESTS_DIR, "ReplayData")
RESOLVED_METHODS = ("setUp", "tearDown")


def _base_name(node: ast.expr) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _parse_tests() -> tuple[dict[str, set[str]], dict[str, set[str]], set[str], list[str]]:
    """
    Returns methods and base classes per class name, explicitly selected replay files, and replayData() calls with
    a non-literal argument.
    """
    methods: dict[str, set[str]] = defaultdict(set)
    bases: dict[str, set[str]] = defaultdict(set)
    explicit: set[str] = set()
    non_literal: list[str] = []
    for file_name in sorted(os.listdir(TESTS_DIR)):
        if not file_name.endswith(".py"):
            continue
        with open(os.path.join(TESTS_DIR, file_name), encoding="utf-8") as file:
            tree = ast.parse(file.read(), file_name)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # classes with the same name (in different modules) share their replay files
                bases[node.name].update(name for name in map(_base_name, node.bases) if name)
                methods[node.name].update(
                    item.name
                    for item in node.body
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and (item.name.startswith("test") or item.name in RESOLVED_METHODS)
                    # see BasicTestCase.__resolveFileName
                    and item.name != "test"
                )
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "replayData":
                argument = node.args[0] if node.args else None
                if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
                    explicit.add(argument.value)
                else:
                    non_literal.append(f"{file_name}:{node.lineno}")
    return methods, bases, explicit, non_literal


def _all_methods(name: str, methods: dict[str, set[str]], bases: dict[str, set[str]], seen: frozenset = frozenset()):
    result = set(methods.get(name, set()))
    for base in bases.get(name, set()) - seen:
        result |= _all_methods(base, methods, bases, seen | {name})
    return result


def _loadable_replay_files() -> set[str]:
    methods, bases, explicit, _ = _parse_tests()
    loadable = set(explicit)
    for name in methods:
        loadable.update(f"{name}.{method}.txt" for method in _all_methods(name, methods, bases))
    return loadable


def testReplayDataIsSelectedByLiteral():
    # the static check below can only consider replay files selected by a string literal
    _, _, _, non_literal = _parse_tests()
    assert non_literal == [], f"replayData() must be called with a string literal: {non_literal}"


def testAllReplayDataFilesAreLoadable():
    unused = sorted(set(os.listdir(REPLAY_DATA_DIR)) - _loadable_replay_files())
    assert unused == [], f"No test can load these replay data files, remove them: {unused}"


def testAllExplicitReplayDataFilesExist():
    _, _, explicit, _ = _parse_tests()
    missing = sorted(name for name in explicit if not os.path.exists(os.path.join(REPLAY_DATA_DIR, name)))
    assert missing == [], f"replayData() selects missing replay data files: {missing}"
