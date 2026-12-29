"""Count CSV fields per line with the brief's quote scanner.

Input: the single ``<id>.in`` file in the input directory
(``MAKEFUN_INPUT_DIR``, default ``/input``).
Output: ``<id>.out`` in the output directory
(``MAKEFUN_OUTPUT_DIR``, default ``/output``), one decimal field
count per input line, each followed by an LF.

The scanner works on raw bytes.  Only three byte values mean
anything: LF (0x0A) ends a line, the double-quote (0x22) toggles
the inside-quotes flag, and a comma (0x2C) outside quotes ends a
field.  UTF-8 never uses bytes below 0x80 inside a multi-byte
sequence, so every other character -- other scripts' commas and
quotation marks, emoji, a byte-order mark, NUL, vertical tab,
U+2028 and friends -- is inert payload, exactly as required.
"""

import os


def count_fields(line):
    """Field count of one line (no trailing LF) by the scanner.

    The brief's scanner toggles the inside-quotes flag at each
    double-quote, except that a doubled double-quote while inside
    consumes both and leaves the flag on.  Consuming the pair has
    the same net effect as toggling twice, and no comma can sit
    between the two quotes of a pair, so a comma is outside
    quotes exactly when an even number of double-quotes precede
    it on the line.  Splitting the line at its double-quotes
    therefore alternates outside and inside pieces, starting
    outside, and the field count is one plus the commas in the
    even-indexed pieces.  An empty line has one field, a trailing
    comma adds its empty field, and an unclosed quote simply
    makes the last piece an inside piece.  ``bytes.split`` and
    ``bytes.count`` do the walking in C, which keeps the largest
    files (12 MB, 500,000 lines, 70,000 quotes on a line) fast.
    """
    if b'"' not in line:
        return line.count(b",") + 1
    pieces = line.split(b'"')
    commas = 0
    for piece in pieces[::2]:
        commas += piece.count(b",")
    return commas + 1


def solve(data):
    """Answer bytes for a whole input file's bytes.

    Lines end at LF and nowhere else.  The file ends with a
    trailing LF, so splitting on LF leaves one final empty piece
    that is not a line; drop exactly that piece.  Empty lines in
    the middle, first or last, survive the split untouched.
    """
    if not data:
        return b""
    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        lines.pop()
    answers = [str(count_fields(line)) for line in lines]
    return ("\n".join(answers) + "\n").encode("ascii")


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    names.sort()
    for name in names:
        with open(os.path.join(input_dir, name), "rb") as handle:
            data = handle.read()
        out_name = name[:-3] + ".out"
        with open(os.path.join(output_dir, out_name), "wb") as handle:
            handle.write(solve(data))


if __name__ == "__main__":
    main()
