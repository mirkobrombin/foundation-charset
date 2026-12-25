"""Writes the tables of the package from the files of the Encoding Standard.

Usage: main.py <directory with encodings.json and the index files>.

A table holds one code point for each place, written with three symbols of
base64url, and zero where there is none.
"""

import json
import os
import sys

FROM = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
SYMBOLS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
PART = 24000
KINDS = {
    "UTF-8": 1,
    "UTF-16LE": 2,
    "UTF-16BE": 3,
    "x-user-defined": 4,
    "replacement": 5,
    "GBK": 6,
    "gb18030": 7,
    "Big5": 8,
    "EUC-JP": 9,
    "Shift_JIS": 10,
    "ISO-2022-JP": 11,
    "EUC-KR": 12,
}


def index(name):
    with open(os.path.join(FROM, f"index-{name}.txt"), encoding="utf-8") as file:
        for line in file:
            cells = line.split("\t")
            if len(cells) >= 2 and not line.startswith("#"):
                yield int(cells[0]), int(cells[1], 16)


def number(value):
    out = SYMBOLS[value // 4096] + SYMBOLS[value // 64 % 64]
    return out + SYMBOLS[value % 64]


def packed(pairs, size=0):
    known = dict(pairs)
    size = max(size, max(known) + 1)
    return "".join(number(known.get(at, 0)) for at in range(size))


def literal(value):
    lines = [value[at : at + 66] for at in range(0, len(value), 66)]
    return " +\n        ".join(f'"{line}"' for line in lines)


def table(file, name, value, purpose):
    parts = [value[at : at + PART] for at in range(0, len(value), PART)]
    body = "package charset\n\nimport octets\n\n"
    for at, part in enumerate(parts):
        body += f"fn {name}Part{at}() String {{\n    {literal(part)}\n}}\n\n"
    body += f"// Returns {purpose}.\nfn {name}() octets.Octets {{\n"
    body += "    var out = octets.New()\n"
    for at in range(len(parts)):
        body += f"    out.AddText({name}Part{at}())\n"
    body += "    out\n}\n"
    write(f"src/{file}.fn", body)


def write(path, body):
    with open(os.path.join(HERE, "..", path), "w", encoding="utf-8") as file:
        file.write(body)


def main():
    with open(os.path.join(FROM, "encodings.json"), encoding="utf-8") as file:
        groups = json.load(file)
    labels = "/"
    single = ""
    count = 0
    for group in groups:
        for encoding in group["encodings"]:
            name = encoding["name"]
            kind = KINDS.get(name, 0)
            place = 0
            if kind == 0:
                source = name.lower().replace("-8-i", "-8")
                single += packed(index(source), 128)
                place = count
                count += 1
            for label in encoding["labels"]:
                labels += f"{label}={name}={kind}={place}/"
    body = "package charset\n\n"
    body += "// Holds a label, a name, a kind and the number of a table.\n"
    body += f"fn labels() String {{\n    {literal(labels)}\n}}\n"
    write("src/labels.fn", body)
    table("singles", "singles", single, "the tables with one byte for each")
    for file, name, words in (
        ("jis0208", "jis0208", "the Japanese characters of JIS X 0208"),
        ("jis0212", "jis0212", "the Japanese characters of JIS X 0212"),
        ("big5", "big5", "the characters of Big5"),
        ("euc-kr", "korean", "the characters of Korean"),
        ("gb18030", "chinese", "the characters of GB 18030 with two bytes"),
    ):
        table(name, name, packed(index(file)), words)
    ranges = "".join(
        number(pointer) + number(code)
        for pointer, code in index("gb18030-ranges")
    )
    table("ranges", "ranges", ranges, "where the ranges of GB 18030 begin")


main()
