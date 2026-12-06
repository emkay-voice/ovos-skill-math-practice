# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Shared pytest fixtures for the math-practice skill test suite."""
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# the package is installed (pip install -e .), so its own modules (screen.py)
# import as they do on a device
import ovos_skill_math_practice as _module  # noqa: E402
sys.modules["mathpractice_skill"] = _module  # the tests' own name for it

MathPractice = _module.MathPractice


@pytest.fixture
def skill(monkeypatch):
    s = MathPractice.__new__(MathPractice)
    s.log = MagicMock()
    s.skill_id = "ovos-skill-math-practice.test"
    s.status = MagicMock()
    s._bus = MagicMock()
    monkeypatch.setattr(MathPractice, "lang", "en-us", raising=False)
    monkeypatch.setattr(MathPractice, "_auto_register_entity_files", lambda *a, **k: None, raising=False)
    s.res_dir = str(Path(__file__).resolve().parents[1])
    s._lang_resources = {}
    s._taught_facts = []  # normally set by initialize(), which __new__() bypasses
    s._taught_operation = "multiply"
    return s
