#!/usr/bin/env python3
"""Finds what the compiler cannot refuse: values outside the scales, and engine types in the open.

    python3 tools/drift.py lib ichor       the library itself
    python3 tools/drift.py app path/to/app any app built on it

An app may write `ui.` in one place only: the `ui.WindowHost` its main provides.
Prints one line per finding and exits with 1 if there are any.
"""
import pathlib
import re
import sys

# Where values are defined, or are maths about colours and pictures.
SOURCES = {"scale", "tokens", "glass", "icon", "icons", "brands", "colors", "rig", "sky", "backdrop", "palette"}
STEPS = {0, 1, 2, 4, 6, 8, 12, 16, 24, 32}

NUMBER = r"-?\d+(?:\.\d+)?"
RAW = [
    (re.compile(r"ui\.Color\.(?:from_rgb|srgb|mix\w*|oklch|hsl)\b|(?<!-> )ui\.Color \{"), "a raw colour"),
    (re.compile(r"ui\.Font(?:\.\w+\(| \{)"), "a raw font"),
    (re.compile(r"ui\.motion\.(?:Spring|Token) ?[.{]"), "a raw spring"),
    (re.compile(r"\.veil\("), "a raw tint"),
    (re.compile(r"shadow_(?:blur|dy|alpha): *\d"), "a raw shadow"),
    (re.compile(r"\bsystem_symbol\("), "an icon from outside the set"),
    # It answers for the nearest thing around a part that takes a click, which can be the whole window.
    (re.compile(r"\binherit_hover:|\bpressed_opacity:"), "a press taken from what is around (ask raw_is_pressed)"),
]


def strip(line):
    """The line without its comment and with its strings emptied."""
    return re.sub(r"//.*", "", re.sub(r'"(?:[^"\\]|\\.)*"', '""', line))


def signatures(lines):
    """Every public signature or public struct, on one line, with where it starts."""
    i = 0
    while i < len(lines):
        if re.match(r"\s*pub (?:fn|struct|enum|trait|const)\b", lines[i]):
            start, text = i, lines[i]
            is_fn = re.match(r"\s*pub fn", text)
            while not (re.search(r"\{\s*$", text) if is_fn else text.count("{") == text.count("}")):
                if is_fn and text.count("(") == text.count(")") and "{" in text:
                    break
                i += 1
                if i >= len(lines):
                    break
                text += "\n" + lines[i]
            yield start + 1, text, bool(is_fn)
        i += 1


def head(text):
    """A function's signature without its body: up to the brace after the parameters."""
    depth = 0
    for i, c in enumerate(text):
        depth += (c in "([") - (c in ")]")
        if c == "{" and depth == 0 and not text[:i].rstrip().endswith("needs"):
            return text[:i]
    return text


def library(root):
    for f in sorted(root.rglob("*.blood")):
        if not f.is_file() or f.stem.endswith("_tests") or f.stem == "package":
            continue
        lines = [strip(l) for l in f.read_text().split("\n")]
        for n, line in enumerate(lines, 1):
            # Blood 0.0.19 treats an unmarked item as public; only a free `priv` one stays inside.
            if re.match(r"(?:fn [a-z_]\w*[(<]|fn Page\.|const |struct |enum |trait )", line):
                yield f, n, "unmarked, so an app can reach it: write `priv` or `pub`"
        for at, text, is_fn in signatures(lines):
            text = head(text) if is_fn else "\n".join(l for l in text.split("\n") if not re.search(r"\bpriv \w+:", l))
            text = re.sub(r"\bpriv \w+: [^,}]+", "", text).replace("ui.WindowHost", "")
            if re.search(r"\bui\.", text):
                yield f, at, "an engine type in a public signature"
        if f.stem in SOURCES:
            continue
        for n, line in enumerate(lines, 1):
            for pattern, what in RAW:
                if pattern.search(line):
                    yield f, n, what
            found = re.findall(rf"\b(?:gap|radius|pad): ({NUMBER})", line)
            found += re.findall(rf"\blet (?:\w*pad|gap|radius|inset|corner)(?:: f32)? = ({NUMBER})$", line)
            for call in re.findall(r"Insets(?:\.(?:all|xy)\(([^()]*)\)| \{([^{}]*)\})", line):
                found += re.findall(rf"(?<!\* )(?<![\w.])({NUMBER})(?=$|[,)]| \Z)", "".join(call))
            for v in found:
                if abs(float(v)) not in STEPS:
                    yield f, n, f"{v} is not a step of the spacing scale"
            for v in re.findall(rf"\.Fixed\(({NUMBER})\)|Box\.fixed\(({NUMBER}), ({NUMBER})\)", line):
                for x in v:
                    if x and float(x) % 2:
                        yield f, n, f"{x} is off the grid of 2"


def app(root):
    for f in sorted(root.rglob("*.blood")):
        if not f.is_file():
            continue
        text = f.read_text()
        if f.name == "package.blood":
            for name in re.findall(r'Dep \{ name: "([^"]+)"', text):
                if name == "ui" or name.startswith("ui."):
                    yield f, 1, f"depends on {name}, so it can draw around the system"
            if re.search(r"symbols: \[\s*[^\]\s]", text):
                yield f, 1, "links symbols of its own"
            continue
        for n, line in enumerate(text.split("\n"), 1):
            line = strip(line)
            rest = re.sub(r"(?:provide|needs) \{ ?ui\.WindowHost(?:, ichor\.System)? ?\}", "", line)
            if re.search(r"(?<![\w.])ui\.", rest):
                yield f, n, "reaches past Ichor into the engine"
            if re.match(r"namespace ichor\b", line):
                yield f, n, "poses as the library"


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("lib", "app"):
        sys.exit(__doc__)
    root = pathlib.Path(sys.argv[2])
    if not any(root.rglob("*.blood")):
        sys.exit(f"no Blood source in {root}")
    found = list((library if sys.argv[1] == "lib" else app)(root))
    for f, n, what in found:
        print(f"{f}:{n}: {what}")
    print(f"{len(found)} stray{'' if len(found) == 1 else 's'} in {root}")
    sys.exit(1 if found else 0)


main()
