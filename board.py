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

"""What math practice writes on the screen - the board: the problem in
big numbers ("7 × 8 = ?"), the answer, dots to count for small numbers,
a times table, and a hundred square for counting.

Only numbers and the signs + − × ÷ %, which read the same in every
language; the numbers are written the language's way (3,5 in Danish,
3.5 in English, 12 345 with a space). Every function returns an SVG body
for screen.py's 400 x 400 picture.
"""
from .screen import BLUE, DIM, GREEN, GREY, WHITE, esc, text

SIGN = {"add": "+", "subtract": "−", "multiply": "×", "divide": "÷", "percent": "% ×"}
COMMA_LANGS = ("da", "de", "es", "fr", "it", "nl", "pt", "ca", "gl", "eu")


def num(value, lang="en-us"):
    """A number as it is written in `lang`."""
    if isinstance(value, float) and value == int(value) and abs(value) < 1e15:
        value = int(value)
    if isinstance(value, int):
        s = f"{value:,}" if abs(value) >= 10000 else str(value)
        return s.replace(",", " ")
    s = f"{round(value, 2):g}"
    if lang and lang.split("-")[0].lower() in COMMA_LANGS:
        s = s.replace(".", ",")
    return s


def expression(parts, lang="en-us"):
    """[a, op, b, op, c] as "a + b × c"; a percentage as "30 % × 40"."""
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 0:
            out.append(num(part, lang))
        elif part == "percent":
            out[-1] = out[-1] + " %"
            out.append("×")
        else:
            out.append(SIGN.get(part, part))
    return " ".join(out)


def _size(s, width=360, biggest=72):
    return max(26, min(biggest, int(width / (max(len(s), 1) * 0.56))))


def problem(parts, lang="en-us", answer=None, ok=None, y=200):
    """The problem, big, with "= ?" - or "= 56" once answered (green when
    right)."""
    left = expression(parts, lang)
    if answer is None:
        right, colour = "?", BLUE
    else:
        right, colour = num(answer, lang), (GREEN if ok else WHITE)
    whole = f"{left} = {right}"
    size = _size(whole)
    if len(whole) > 16:  # a long one: the answer on a line of its own
        size = _size(left + " =")
        return (text(200, y - size * 0.2, left + " =", size, WHITE, weight="bold")
                + text(200, y + size * 1.0, right, size, colour, weight="bold"))
    # one line, the "?" or the answer in its own colour
    return (f'<text x="200" y="{y}" font-size="{size}" font-family="system-ui,sans-serif" '
            f'font-weight="bold" text-anchor="middle" fill="{WHITE}">{esc(left)} = '
            f'<tspan fill="{colour}">{esc(right)}</tspan></text>')


def _dot(x, y, r, fill):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"/>'


def dots(operation, a, b, top=250, bottom=385):
    """Dots to count, for small numbers: a × b as a rows-and-columns
    grid, a + b as two groups, a − b with b of a crossed out, a ÷ b as b
    rows. Nothing for numbers too big to count."""
    if not all(isinstance(v, int) for v in (a, b)):
        return ""
    if operation == "multiply" and 1 <= a <= 10 and 1 <= b <= 10:
        rows, cols, colour_of = a, b, (lambda r, c: BLUE)
    elif operation == "divide" and 1 <= b <= 10 and a <= 60 and a % b == 0:
        rows, cols, colour_of = b, a // b, (lambda r, c: BLUE if r % 2 == 0 else WHITE)
    elif operation == "add" and 0 <= a <= 10 and 0 <= b <= 10 and a + b > 0:
        rows, cols = 1, a + b
        colour_of = (lambda r, c: WHITE if c < a else BLUE)
        if a + b > 10:
            rows, cols = 2, 10
            colour_of = (lambda r, c: WHITE if r * 10 + c < a else (BLUE if r * 10 + c < a + b else None))
    elif operation == "subtract" and 0 < a <= 20 and 0 <= b <= a:
        rows, cols = (1, a) if a <= 10 else (2, 10)
        colour_of = (lambda r, c: None if r * cols + c >= a else (DIM if r * cols + c >= a - b else BLUE))
    else:
        return ""
    gap = min(34, 340 / max(cols, 1), (bottom - top) / max(rows, 1))
    r = gap * 0.36
    x0 = 200 - gap * (cols - 1) / 2
    y0 = (top + bottom) / 2 - gap * (rows - 1) / 2
    out = ""
    for row in range(rows):
        for col in range(cols):
            colour = colour_of(row, col)
            if colour is None:
                continue
            x, y = x0 + col * gap, y0 + row * gap
            out += _dot(x, y, r, colour)
            if colour == DIM:  # crossed out
                d = r * 0.9
                out += (f'<path d="M{x - d:.1f} {y - d:.1f}L{x + d:.1f} {y + d:.1f}" '
                        f'stroke="{GREY}" stroke-width="3"/>')
    return out


def can_count(operation, a, b):
    return bool(dots(operation, a, b))


def table(n, upto=10, lit=None, lang="en-us"):
    """The times table of n, 1 × n to upto × n, in two columns; row `lit`
    in blue."""
    out = ""
    half = (upto + 1) // 2
    for i in range(1, upto + 1):
        col, row = (0, i - 1) if i <= half else (1, i - 1 - half)
        x, y = 105 + col * 195, 74 + row * 62
        colour = BLUE if lit == i else (WHITE if lit is None or i < lit else GREY)
        line = f"{num(i, lang)} × {num(n, lang)} = {num(i * n, lang)}"
        out += text(x, y, line, 30, colour, weight="bold" if lit == i else "normal")
    return out


def hundred(n, lit_colour=BLUE):
    """A hundred square with the first n lit - for counting to n."""
    out, size, gap = "", 30, 4
    x0 = 200 - (10 * size + 9 * gap) / 2
    y0 = 40
    for i in range(100):
        r, c = divmod(i, 10)
        x, y = x0 + c * (size + gap), y0 + r * (size + gap)
        fill = lit_colour if i < n else "#1a1a1a"
        out += f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="5" fill="{fill}"/>'
    if 0 < n <= 100:
        out += text(200, 390, str(n), 30, WHITE, weight="bold")
    return out
