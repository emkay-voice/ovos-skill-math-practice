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

"""The board on the screen: the problem, the answer, dots to count, the
score - and that nothing is shown without a screen."""
import base64
import xml.etree.ElementTree as ET
from unittest.mock import MagicMock, patch

import pytest

from ovos_skill_math_practice import board
from ovos_skill_math_practice import screen as screen_mod


def _msg(**data):
    m = MagicMock()
    m.data = data
    return m


@pytest.fixture
def gui(skill, monkeypatch):
    gui = MagicMock()
    gui.connected = True
    monkeypatch.setattr(type(skill), "gui", gui, raising=False)
    monkeypatch.setattr(type(skill), "settings", {}, raising=False)
    monkeypatch.setattr(screen_mod, "RELEASE_AFTER", 0)
    skill.speak_dialog = MagicMock()
    skill.speak = MagicMock()
    return gui


def pictures(gui):
    out = []
    for c in gui.__setitem__.call_args_list:
        if c.args[0] == "image":
            picture = base64.b64decode(c.args[1].split(",", 1)[1]).decode()
            ET.fromstring(picture)  # every picture is well-formed
            out.append(picture)
    return out


def test_numbers_are_written_the_language_s_way():
    assert board.num(7.5, "da-dk") == "7,5"
    assert board.num(7.5, "en-us") == "7.5"
    assert board.num(1925000) == "1 925 000"
    assert board.num(4.0) == "4"
    assert board.expression([4, "add", 3, "multiply", 2]) == "4 + 3 × 2"
    assert board.expression([30, "percent", 40]) == "30 % × 40"


def test_quiz_shows_the_problem_then_the_answer_and_the_score(skill, gui):
    skill.listen_for_answer = MagicMock(return_value="56")
    with patch("mathpractice_skill.generate_problem", return_value=(7, 8, 56)):
        skill.handle_quiz_operation(_msg(operation="multiplication"))
    shown = pictures(gui)
    assert len(shown) == 11
    assert "7 × 8 = " in shown[0] and ">?<" in shown[0]
    assert ">56<" in shown[1] and "<circle" in shown[1]  # the answer and dots to count
    assert "5 / 5" in shown[-1]
    gui.release.assert_called_once()


def test_estimate_shows_the_three_choices(skill, gui):
    skill.listen_for_answer = MagicMock(return_value="A")
    skill.voc_match = MagicMock(side_effect=lambda utt, voc: voc == "choice_a")
    problem = (487, "multiply", 3953, 1925111, [1925111, 192511, 2000000], 0)
    with patch("mathpractice_skill.generate_estimate_problem", return_value=problem):
        skill.handle_quiz_estimate(_msg())
    first = pictures(gui)[0]
    for letter in "ABC":
        assert f">{letter}<" in first
    assert "1 925 111" in first


def test_counting_shows_a_hundred_square(skill, gui):
    skill.handle_count_to(_msg(number="37"))
    assert ">37<" in pictures(gui)[0]


def test_reciting_shows_the_table(skill, gui):
    skill.handle_recite_table(_msg(number="7"))
    assert "10 × 7 = 70" in pictures(gui)[0]


def test_teaching_lights_each_row(skill, gui):
    skill.listen_for_answer = MagicMock(return_value="next")
    skill.voc_match = MagicMock(return_value=False)
    skill.handle_teach_me(_msg(number="7"))
    assert len(pictures(gui)) == 10


@pytest.mark.parametrize("op,a,b", [("multiply", 3, 4), ("add", 7, 5), ("subtract", 13, 5), ("divide", 12, 3)])
def test_dots_for_small_numbers(op, a, b):
    assert board.can_count(op, a, b)


@pytest.mark.parametrize("op,a,b", [("multiply", 12, 11), ("add", 40, 30), ("divide", 600, 20)])
def test_no_dots_for_big_numbers(op, a, b):
    assert not board.can_count(op, a, b)


def test_nothing_is_shown_with_pictures_turned_off(skill, monkeypatch):
    gui = MagicMock()
    gui.connected = True
    monkeypatch.setattr(type(skill), "gui", gui, raising=False)
    monkeypatch.setattr(type(skill), "settings", {"show_pictures": False}, raising=False)
    skill.speak_dialog = MagicMock()
    skill.listen_for_answer = MagicMock(return_value="1")
    skill.handle_quiz_general(_msg())
    gui.show_page.assert_not_called()
    assert skill.listen_for_answer.call_count == 5
