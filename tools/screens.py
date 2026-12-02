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

"""Writes docs/screens.svg: what the quizzes look like on a screen, for the
README. Needs the skill installed (pip install -e .).

    python tools/screens.py [lang]
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock

import ovos_skill_math_practice as skill_module
from ovos_skill_math_practice import screen as S

ROOT = Path(__file__).resolve().parents[1]


def skill(lang):
    s = skill_module.MathPractice.__new__(skill_module.MathPractice)
    s.log = MagicMock()
    s.status = MagicMock()
    s._bus = MagicMock()
    s.skill_id = "ovos-skill-math-practice.docs"
    type(s).lang = lang
    s.res_dir = str(ROOT)
    s._lang_resources = {}
    return s


def screens(s):
    from ovos_skill_math_practice import board as B
    return [
        S.progress([True], 5) + s._problem_picture([7, "multiply", 8]),
        S.progress([True, True], 5) + s._problem_picture([4, "multiply", 6], 24, True) + S.verdict(True),
        S.progress([True, True, False], 5) + s._problem_picture([13, "subtract", 5], 8, True) + S.verdict(True),
        S.progress([True], 5) + s._estimate_picture([487, "multiply", 3953], [1925111, 192511, 2000000], 1, 0)
        + S.verdict(False),
        s._teach_picture("multiply", (4, 7, 28), 4, 10, 7),
        B.hundred(37),
    ]


def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else "en-us"
    size, gap = 260, 16
    bodies = screens(skill(lang))
    cells = "".join(
        f'<g transform="translate({i * (size + gap)} 0) scale({size / 400})">'
        f'<rect width="400" height="400" rx="28" fill="#000" stroke="#333" stroke-width="4"/>{b}</g>'
        for i, b in enumerate(bodies))
    width = len(bodies) * (size + gap) - gap
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'viewBox="0 0 {width} {size}" fill="none" '
           f'stroke-linecap="round" stroke-linejoin="round">{cells}</svg>\n')
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "screens.svg").write_text(out, encoding="utf-8")
    print("docs/screens.svg:", len(bodies), "screens,", len(out) // 1024, "kB")


if __name__ == "__main__":
    main()
