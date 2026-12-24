"""The marks of the languages, and of the frameworks and tools around them, drawn for this library in the manner of its other icons.

    python3 tools/languages.py              writes them into ichor/foundations/icons.blood
    python3 tools/languages.py look.html    only shows them, large and at the size of a line

A mark is a few SVG paths in a square of 24, each with the letter of what it does: b a filled body,
h a hole in it, c a line cut out of it, d a thick line, l a thin one, o a body laid over the others, u a body
that is not widened. They are our own drawings, not the logos of the projects they stand for.

A mark wears the colours of its project, which `BRANDS` holds. A second colour goes to the parts in
capital letters, or, when there are none, to what shows through the cuts.
"""
import math, pathlib, re, sys
import icons

TILE = ("b", "M7.5 3.5H16.5A4 4 0 0 1 20.5 7.5V16.5A4 4 0 0 1 16.5 20.5H7.5A4 4 0 0 1 3.5 16.5V7.5A4 4 0 0 1 7.5 3.5Z")
S = ("c", "M17.6 11.7C17.2 11 16.4 10.7 15.6 10.7C14.4 10.7 13.5 11.3 13.5 12.4C13.5 14.8 17.8 13.6 17.8 15.9C17.8 17 16.8 17.6 15.6 17.6C14.6 17.6 13.7 17.2 13.2 16.4")
SMALL_C = ("d", "M12.4 8A5.6 5.6 0 1 0 12.4 16")


def dot(x, y, r):
    return f"M{x - r} {y}A{r} {r} 0 1 0 {x + r} {y}A{r} {r} 0 1 0 {x - r} {y}Z"


def bar(x, y, w, h):
    return f"M{x} {y}H{x + w}V{y + h}H{x}Z"


def orbit(turn):
    c, s = 9 * math.cos(math.radians(turn)), 9 * math.sin(math.radians(turn))
    return f"M{12 - c} {12 - s}A9 3.6 {turn} 1 0 {12 + c} {12 + s}A9 3.6 {turn} 1 0 {12 - c} {12 - s}Z"


def teeth(n, near, far):
    at = [math.tau * k / n for k in range(n)]
    return "".join(f"M{12 + near * math.cos(a)} {12 + near * math.sin(a)}L{12 + far * math.cos(a)} {12 + far * math.sin(a)}" for a in at)


MARKS = {
    "Blood": [("b", "M12 3.25C12 3.25 5.5 9.75 5.5 14.25A6.5 6.5 0 0 0 18.5 14.25C18.5 9.75 12 3.25 12 3.25Z"), ("c", "M8.9 14.5A3.1 3.1 0 0 0 12 17.6")],
    "Rust": [("b", dot(12, 12, 6.75)), ("d", teeth(8, 6.5, 8.6)), ("c", "M9.6 15.75V8.25H12.6A2.25 2.25 0 0 1 12.6 12.75H9.6M12.5 12.75L14.75 15.75")],
    "Go": [("d", "M9.6 9.3A4 4 0 1 0 10.7 12.4H7.6"), ("d", dot(17.6, 12, 3.9))],
    "TypeScript": [TILE, ("c", "M6.3 10.8H11.3M8.8 10.8V17.5"), S],
    "JavaScript": [TILE, ("c", "M10.4 10.8V15.6A1.95 1.95 0 0 1 6.7 16.5"), S],
    "React": [("l", orbit(0)), ("l", orbit(60)), ("l", orbit(120)), ("b", dot(12, 12, 1.1))],
    "Python": [("d", "M15 6.25H9.25A2.9 2.9 0 0 0 9.25 12H12"), ("b", "M14.5 4.5H17.75A1.75 1.75 0 0 1 17.75 8H14.5Z"), ("h", dot(16.6, 6, 0.95)), ("D", "M12 12H14.75A2.9 2.9 0 0 1 14.75 17.75H5")],
    "Ruby": [("b", "M7.5 4.75H16.5L20.25 9.5L12 19.75L3.75 9.5Z"), ("h", bar(1, 8.7, 22, 1.6)), ("c", "M8.9 9.6L12 17.6L15.1 9.6")],
    "Swift": [("b", "M2.75 6C7 6.2 10.6 7.8 12.9 10.6C13.4 7.6 15.2 5 19 3.25C18.2 6.2 18 8.4 18.3 10.4L21.5 12.2L18.3 13.4C17 17.6 12.6 20 5.5 20.5C8 19.2 9.5 17.7 10.2 15.9C6.6 13.9 3.9 10.6 2.75 6Z"), ("h", dot(16.2, 11.6, 0.8))],
    "Kotlin": [("d", "M6.5 5V19M17.5 5L8 12.2L17.5 19")],
    "Java": [("b", "M5 10.75H15.5V15.5A4 4 0 0 1 11.5 19.5H9A4 4 0 0 1 5 15.5Z"), ("l", "M16 12.25H17.25A2.2 2.2 0 0 1 17.25 16.65H15.5"), ("L", "M8.25 3.25C7 4.75 9.5 5.5 8.25 7.25M12.25 3.25C11 4.75 13.5 5.5 12.25 7.25")],
    "C": [("d", "M17 7A7 7 0 1 0 17 17")],
    "Cpp": [SMALL_C, ("l", "M12.2 12H16M14.1 10.1V13.9M18.6 12H22.4M20.5 10.1V13.9")],
    "CSharp": [SMALL_C, ("l", "M16 7.8V16.2M20 7.8V16.2M13.9 10H22.1M13.9 14H22.1")],
    "Php": [("b", "M3.5 18.75V11.5A5 5 0 0 1 8.5 6.5H15.25A5 5 0 0 1 20.25 11.5V18.25H18.5V14.75H14.75V18.75H11.75V15.75H7.5V18.75Z"), ("c", "M12.6 6.5C10.9 8.5 10.9 11.75 13.75 12.9"), ("h", dot(16.6, 10.4, 1))],
    "Dart": [("d", "M9.5 14.5L15.5 8.5"), ("d", "M3.75 20.25L9.5 14.5"), ("B", "M13.75 10.25V7L17.5 3.25V6.5H20.75L17 10.25Z")],
    "Zig": [("d", "M8.25 5.75H18L6 18.25H15.75")],
    "Elixir": [("b", "M10 4V9.25L5.5 17A2 2 0 0 0 7.25 20H16.75A2 2 0 0 0 18.5 17L14 9.25V4Z"), ("d", "M9 3.75H15"), ("c", "M8 14H16")],
    "Perl": [("b", dot(12, 12, 7.75)), ("c", "M7.75 12A4.25 4.25 0 0 1 12 7.75")],
    "Html": [TILE, ("c", "M8.4 9L5.9 12L8.4 15M15.6 9L18.1 12L15.6 15M13 7.75L11 16.25")],
    "Css": [TILE, ("c", "M10.4 7.25L9 16.75M15 7.25L13.6 16.75M7.25 10.2H17M7 13.8H16.75")],
    "Json": [("d", "M8.75 4.75C6 4.75 6.75 7.25 6.75 9C6.75 10.75 6 12 4 12C6 12 6.75 13.25 6.75 15C6.75 16.75 6 19.25 8.75 19.25M15.25 4.75C18 4.75 17.25 7.25 17.25 9C17.25 10.75 18 12 20 12C18 12 17.25 13.25 17.25 15C17.25 16.75 18 19.25 15.25 19.25"), ("b", dot(12, 9.5, 0.75)), ("b", dot(12, 14.5, 0.75))],
    "Yaml": [("d", "M4.75 5.75H13M10 12H19.25M10 18.25H16.5"), ("b", dot(5.5, 12, 0.9)), ("b", dot(5.5, 18.25, 0.9))],
    "Toml": [TILE, ("c", "M9 7.25H6.75V16.75H9M15 7.25H17.25V16.75H15M10.6 10.4H13.4M10.6 13.6H13.4")],
    "Shell": [TILE, ("c", "M7.25 8.75L10.5 12L7.25 15.25M12.75 15.25H16.75")],
    "Markdown": [TILE, ("c", "M6.25 15.5V8.75L9.1 12L11.95 8.75V15.5M16.5 8.5V15.25M14.4 13.2L16.5 15.4L18.6 13.2")],
    "Sql": [TILE, ("h", bar(1, 8.4, 22, 1.7)), ("h", bar(1, 14, 22, 1.7)), ("h", bar(8.6, 9, 1.7, 14))],
    "Lua": [("b", dot(10.75, 13.25, 7.25)), ("h", dot(13.4, 10.6, 2.15)), ("b", dot(19.25, 4.75, 2))],
    "Proto": [("b", bar(3.75, 4.75, 9, 4.25)), ("b", bar(7.5, 10.9, 12.75, 4.25)), ("b", bar(3.75, 17, 6.5, 3))],
}


HEX = "M12 3L19.75 7.5V16.5L12 21L4.25 16.5V7.5Z"
FRAMEWORKS = {
    "Vue": [("b", "M3 4.5H21L12 20Z"), ("h", "M6.9 3H17.1L12 13Z"), ("U", "M7.4 3.75H16.6L12 12.8Z"), ("H", "M10.3 3H13.7L12 6.9Z")],
    "Svelte": [("d", "M16.75 7.5C15.5 4.75 12 4.25 9.6 6C7 8 7.9 11 11 12C14.6 13.1 16.6 14.75 15.2 17.4C13.7 20.1 9 20.1 7.1 16.6")],
    "Angular": [("b", "M12 3L20 6L18.75 16.5L12 20.75L5.25 16.5L4 6Z"), ("c", "M8.4 15.5L12 7.25L15.6 15.5M9.9 12.75H14.1")],
    "Solid": [("b", "M8 5H20.25L16.5 10.25H4.25Z"), ("B", "M8 13.75H20.25L16.5 19H4.25Z")],
    "NextJs": [("b", dot(12, 12, 8.25)), ("c", "M9.1 15.75V8.25L15.6 17M15 8.25V12.5")],
    "Nuxt": [("b", "M2.75 18.75L9.25 7L15.75 18.75Z"), ("o", "M12.5 18.75L17 10.75L21.25 18.75Z")],
    "Astro": [("b", "M12 2.75C15.25 5 16.5 8.5 16.5 12V16H7.5V12C7.5 8.5 8.75 5 12 2.75Z"), ("b", "M7.5 11.5L4 15.25V18.75L7.5 16.5ZM16.5 11.5L20 15.25V18.75L16.5 16.5Z"), ("h", dot(12, 9.25, 1.8)), ("d", "M12 19V20.5")],
    "Remix": [TILE, ("c", "M8.25 17V7.25H13.25A2.9 2.9 0 0 1 13.25 13.05H8.25M13 13.05C15 13.05 15.75 14.25 15.75 17")],
    "Vite": [("b", "M13.75 2.75L5.5 13.25H11L9.75 21.25L18.5 10.25H12.75Z")],
    "Tailwind": [("d", "M3.75 10C5.5 5.5 8.5 5.5 11 8C13.5 10.5 16.5 10.5 18.25 6"), ("d", "M5.75 18C7.5 13.5 10.5 13.5 13 16C15.5 18.5 18.5 18.5 20.25 14")],
    "NodeJs": [("b", HEX), ("c", "M9.25 15.5V8.5L14.75 15.5V8.5")],
    "Deno": [("d", "M5 6H8.75V12A3.25 3.25 0 0 0 12 15.25H16.5L20.25 11.5M12 15V19.5M16.25 15V19.5")],
    "Bun": [("b", "M3.75 13A8.25 7 0 0 1 20.25 13A8.25 6 0 0 1 3.75 13Z"), ("h", dot(8.75, 12.75, 1.1)), ("h", dot(15.25, 12.75, 1.1)), ("c", "M10.75 14.9A1.6 1.6 0 0 0 13.25 14.9")],
    "Npm": [TILE, ("c", "M8 16.5V8H13A2.75 2.75 0 0 1 15.75 10.75V16.5")],
    "Docker": [("b", "M2.75 12.75H17C18.5 12.75 19.4 11.75 19.4 10.25L21.6 11.75C21.2 13.25 20 14.1 18.4 14.1C17.4 17.5 14.5 19.5 10.5 19.5C6 19.5 3 17 2.75 12.75Z"), ("b", bar(4.25, 8.75, 1.25, 1.25)), ("b", bar(8.1, 8.75, 1.25, 1.25)), ("b", bar(11.95, 8.75, 1.25, 1.25)), ("b", bar(8.1, 4.9, 1.25, 1.25)), ("b", bar(11.95, 4.9, 1.25, 1.25))],
    "Kubernetes": [("d", dot(12, 12, 5.9)), ("l", teeth(7, 1.5, 9.4)), ("b", dot(12, 12, 1.2))],
    "Terraform": [("b", "M3.75 3.75L7.75 6V10.75L3.75 8.5Z"), ("b", "M10 7.25L14 9.5V14.25L10 12Z"), ("b", "M10 14.25L14 16.5V21.25L10 19Z"), ("b", "M20.25 7.25L16.25 9.5V14.25L20.25 12Z")],
    "GraphQl": [("l", "M12 4L19 8V16L12 20L5 16V8Z"), ("l", "M12 4.5L18.5 15.75H5.5Z")] + [("b", dot(x, y, 1)) for x, y in ((12, 4), (19, 8), (19, 16), (12, 20), (5, 16), (5, 8))],
    "Prisma": [("b", "M10.5 3.5L19.25 16.75L8.75 20.5L4.75 14.25Z"), ("c", "M10.9 5.5L9.2 19")],
    "Git": [("b", "M12 3L21 12L12 21L3 12Z"), ("c", "M9.5 7.5L12 10V15.5M12 10L15 13"), ("h", dot(12, 10, 1.5)), ("h", dot(12, 15.75, 1.5)), ("h", dot(15.25, 13.1, 1.5))],
    "Django": [TILE, ("c", "M11.25 6.5V16.1C9.75 16.5 6.75 16.75 6.75 13.4C6.75 10.1 9.75 10.2 11.25 10.7M15.75 10.5V16C15.75 17.6 15 18.1 13.75 18.1"), ("h", dot(15.75, 7.4, 1.05))],
    "Flask": [("b", "M10 4V8.6A6.4 6.4 0 1 0 14 8.6V4Z"), ("d", "M9 3.75H15"), ("c", "M7.75 13.75C9.25 12.5 10.5 12.5 12 13.75C13.5 15 14.75 15 16.25 13.75")],
    "Rails": [("d", "M4.5 19.5C4.5 10.5 9.5 5.5 18.5 5.5"), ("d", "M12 19.5C12 15 14.5 12.5 19.5 12.25"), ("l", "M5.25 15.75H12.5M7.5 10.75L14 14.5M12 7L16.5 12.75")],
    "Laravel": [("b", HEX), ("c", "M12 19.4V12L5.6 8.3M12 12L18.4 8.3")],
    "Spring": [("b", "M19.5 4C20.75 12.25 18 19 10.75 19C6.75 19 4.25 16.25 4.25 13C4.25 7 12.75 9 19.5 4Z"), ("c", "M7.5 16.25C11 15.5 14 13 15.75 9.5")],
    "Flutter": [("b", "M13.75 3.5H19.25L8.25 14.5L5.5 11.75Z"), ("B", "M13.75 11.5H19.25L14.5 16.25L19.25 21H13.75L9 16.25Z")],
    "Expo": [("d", "M4.5 18.5C8 15 9.75 8.5 12 6C14.25 8.5 16 15 19.5 18.5")],
    "Electron": [("l", orbit(28)), ("l", orbit(-28)), ("b", dot(12, 12, 1.5)), ("b", dot(4.05, 7.8, 1.1)), ("b", dot(19.95, 7.8, 1.1)), ("b", dot(12, 16.9, 1.1))],
    "Tauri": [("d", dot(9.25, 9.25, 5.25)), ("D", dot(14.75, 14.75, 5.25))],
    "Webpack": [("b", HEX), ("h", "M12 6L17.2 9V15L12 18L6.8 15V9Z"), ("c", "M12 17V20.5M7.5 9.4L4.4 7.6M16.5 9.4L19.6 7.6"), ("B", "M12 8.3L15.2 10.15V13.85L12 15.7L8.8 13.85V10.15Z")],
    "Eslint": [("b", HEX), ("h", "M12 5.9L17.25 8.95V15.05L12 18.1L6.75 15.05V8.95Z"), ("B", "M12 9.2L14.45 10.6V13.4L12 14.8L9.55 13.4V10.6Z")],
    "Prettier": [("d", "M4.5 5H12M11.75 9.7H19.5M4.5 14.4H14M13 19.1H17"), ("D", "M16.75 5H19.5M4.5 9.7H7M18.75 14.4H19.5M4.5 19.1H8.25")],
    "Jest": [("b", "M4.25 18.5V9.25C6.75 9.5 8.25 10.25 9.4 12C9.6 8.75 10.5 6.5 12 4.75C13.5 6.5 14.4 8.75 14.6 12C15.75 10.25 17.25 9.5 19.75 9.25V18.5Z"), ("b", dot(4, 8.25, 1.1)), ("b", dot(12, 4, 1.1)), ("b", dot(20, 8.25, 1.1)), ("h", bar(1, 14.6, 22, 1.5))],
    "Vitest": [("b", "M9 3L3.75 10H7.25L6.5 14.5L11.75 7.75H8.25Z"), ("D", "M9.75 16L13.25 19.5L20.25 11.5")],
    "Storybook": [("b", "M5.25 4.25L18.75 3.25V20.75L6 20Z"), ("c", "M15 9.4C14.6 8.2 13.4 7.7 12.1 7.7C10.5 7.7 9.4 8.5 9.4 9.9C9.4 13 15.1 11.5 15.1 14.5C15.1 16 13.8 16.6 12.2 16.6C10.6 16.6 9.5 16 9 14.7")],
    "Redis": [("b", "M12 4L20.25 7.75L12 11.5L3.75 7.75Z"), ("d", "M4.25 12.25L12 15.75L19.75 12.25"), ("d", "M4.25 16.75L12 20.25L19.75 16.75")],
    "Postgres": [("b", "M4.5 10A7.5 6.25 0 0 1 19.5 10V12.5C19.5 14.75 17.5 15.5 15 15.5V18A2.4 2.4 0 0 1 10.2 18V15.5C7 15.5 4.5 14.5 4.5 12Z"), ("c", "M8.4 5.9C7.2 8.25 7.2 11 8.4 13.2M15.6 5.9C16.8 8.25 16.8 11 15.6 13.2"), ("h", dot(10.6, 9.75, 0.9)), ("h", dot(13.6, 9.75, 0.9))],
    "Firebase": [("b", "M12.25 3C13 6.25 18 9 18 14.5A6 6 0 0 1 6 14.5C6 12 6.9 10.4 8 9.25C8.4 10.6 9.1 11.25 10 11.5C9.6 8 10.6 5 12.25 3Z")],
}


INK, PAPER = ("F0F0F0", "141414"), ("141414", "FFFFFF")
WHITE = "FFFFFF"
# The colours each project uses for itself: one, or a second beside it. A pair is for a dark and a
# light window, where the project has one of each.
BRANDS = {
    "Blood": ["E5383B"], "Rust": ["CE422B"], "Go": ["00ADD8"], "TypeScript": ["3178C6", WHITE], "JavaScript": ["F7DF1E", "141414"],
    "React": ["61DAFB"], "Python": ["3776AB", "FFD43B"], "Ruby": ["CC342D"], "Swift": ["F05138"], "Kotlin": ["7F52FF"],
    "Java": ["5382A1", "ED8B00"], "C": ["659AD2"], "Cpp": ["00599C"], "CSharp": ["9B4F96"], "Php": ["777BB4"], "Dart": ["0175C2", "13B9FD"],
    "Zig": ["F7A41D"], "Elixir": ["6E4A7E"], "Perl": ["0073A1"], "Html": ["E34F26", WHITE], "Css": ["663399", WHITE], "Json": ["F0B429"],
    "Yaml": ["CB171E"], "Toml": ["9C4221", WHITE], "Shell": ["4EAA25", WHITE], "Markdown": [INK, PAPER], "Sql": ["00758F"], "Lua": ["2C2D72"], "Proto": ["4285F4"],
    "Vue": ["42B883", "35495E"], "Svelte": ["FF3E00"], "Angular": ["DD0031", WHITE], "Solid": ["76B3E1", "446B9E"], "NextJs": [INK, PAPER],
    "Nuxt": ["00DC82"], "Astro": ["FF5D01"], "Remix": [INK, PAPER], "Vite": ["646CFF"], "Tailwind": ["06B6D4"], "NodeJs": ["5FA04E", WHITE],
    "Deno": [INK], "Bun": [("FBF0DF", "EBCFA6"), "141414"], "Npm": ["CB3837", WHITE], "Docker": ["2496ED"], "Kubernetes": ["326CE5"],
    "Terraform": ["844FBA"], "GraphQl": ["E10098"], "Prisma": [("E2E8F0", "2D3748")], "Git": ["F05032", WHITE], "Django": [("146B49", "0C4B33"), WHITE],
    "Flask": ["3BABC3"], "Rails": ["D30001"], "Laravel": ["FF2D20"], "Spring": ["6DB33F"], "Flutter": ["54C5F8", "02569B"], "Expo": [INK],
    "Electron": [("9FEAF9", "47848F")], "Tauri": ["24C8DB", "FFC131"], "Webpack": ["8DD6F9", "1C78C0"], "Eslint": ["4B32C3", "8080F2"],
    "Prettier": ["F7B93E", "EA5E5E"], "Jest": ["C21325"], "Vitest": ["FCC72B", "729B1B"], "Storybook": ["FF4785", WHITE], "Redis": ["FF4438"],
    "Postgres": ["4169E1"], "Firebase": ["FF9100"],
}
# How far a colour must stand off the surfaces of a dark and a light window. A mark with a second
# colour in its cuts is read by those, so its own may stay closer.
SURFACES, ALONE, HELD = ("262626", "F5F5F5"), (3.0, 2.2), (1.5, 1.15)


def light_of(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def readable(colour, theme, least):
    """The colour, moved towards white or black no further than it takes to stand off the surface."""
    c = colour if isinstance(colour, str) else colour[theme]
    under, to = light_of(SURFACES[theme]) + 0.05, (255, 0)[theme]
    for step in range(101):
        now = "".join(f"{round(int(c[i:i + 2], 16) + (to - int(c[i:i + 2], 16)) * step / 100):02x}" for i in (0, 2, 4))
        a = light_of(now) + 0.05
        if max(a, under) / min(a, under) >= least: return now
    raise SystemExit(f"{colour} never stands off")


def split(drawn):
    """The parts in the first colour and those in the second."""
    first = [(k, d) for k, d in drawn if k.islower()]
    second = [(k.lower(), d) for k, d in drawn if k.isupper()]
    return first, second or [("u", d) for k, d in drawn if k == "b"]


def rings_of(marks):
    parts = {}
    for name, drawn in marks.items():
        parts[name], kinds = [], ""
        for kind, d in drawn:
            for c in icons.parse(d):
                if c[0] == "M": parts[name].append([c]); kinds += kind
                else: parts[name][-1].append(c)
        icons.KINDS[name] = kinds
    return icons.solids(parts)


def inks():
    """Per mark: the first colour, dark and light, and the second, dark and light."""
    out = {}
    for name, drawn in (MARKS | FRAMEWORKS).items():
        c = BRANDS[name]
        inside = len(c) > 1 and not any(k.isupper() for k, _ in drawn)
        first = [readable(c[0], t, (HELD if inside else ALONE)[t]) for t in (0, 1)]
        # What lies inside its own mark stands off that and not off the page.
        second = [(c[1] if isinstance(c[1], str) else c[1][t]).lower() if inside or name == "Vue" else readable(c[1], t, 1.8) for t in (0, 1)] if len(c) > 1 else first
        out[name] = first + second
    return out


def write_brands(under, colours):
    corners, faces, starts = [], [], []
    for name in colours:
        starts.append((len(corners) // 2, len(faces)))
        if name in under: icons.pack(name, under[name], corners, faces)
    starts.append((len(corners) // 2, len(faces)))
    # The marks are the last icons there are, whatever was drawn before them.
    every = (pathlib.Path(__file__).parent.parent / "ichor" / "foundations" / "icons.blood").read_text()
    first = int(re.search(r"ICONS: \[Icon; (\d+)\]", every).group(1)) - len(colours)
    out = ["/// Generated by `tools/languages.py`. Do not edit: change the colours there and run it again.",
           "/// The colours of the languages, frameworks and tools are those each project uses for itself, moved",
           "/// only as far as it takes to be read on a dark and on a light surface.", "namespace ichor", "",
           "/// The first icon that is a mark. All after it are too, and each keeps its colours everywhere.",
           f"priv const FIRST_MARK: u64 = {first}"]
    out += icons.table("MARK_INKS", "u32", ["0x" + c for four in colours.values() for c in four], "Each mark's colour in a dark and in a light window, and the second one in both.")
    out += icons.table("UNDER_STARTS", "u32", [str(v) for s in starts for v in s], "Where the shape in the second colour starts, as in `ICON_STARTS`. A mark of one colour has none.")
    out += icons.table("UNDER_CORNERS", "u16", corners, "x and y in hundredths of a point, in a square of 24.")
    out += icons.table("UNDER_FACES", "u32", faces, "As in `ICON_FACES`.")
    (pathlib.Path(__file__).parent.parent / "ichor" / "foundations" / "brands.blood").write_text("\n".join(out) + "\n")


def main(look=None):
    every, colours = MARKS | FRAMEWORKS, inks()
    shapes = rings_of({n: split(d)[0] for n, d in every.items()})
    under = rings_of({n: split(d)[1] for n, d in every.items() if len(BRANDS[n]) > 1})
    if not look:
        icons.replace(shapes)
        return write_brands(under, colours)
    out, rows = [], (len(shapes) + 8) // 9 * 110
    for t, page in enumerate(("1f1f1f", "ffffff")):
        out.append(f'<rect y="{t * rows}" width="1080" height="{rows}" fill="#{page}"/>')
        for i, name in enumerate(shapes):
            path = lambda rings, c: '<path fill="#%s" fill-rule="evenodd" d="%s"/>' % (c, "".join("M" + "L".join(f"{a} {b}" for a, b in r) + "Z" for r in rings))
            both = path(under.get(name, []), colours[name][2 + t]) + path(shapes[name], colours[name][t])
            x, y = i % 9 * 120, i // 9 * 110 + t * rows
            out.append(f'<g transform="translate({x + 8},{y + 8}) scale(2.6)">{both}</g><g transform="translate({x + 82},{y + 28}) scale(.6667)">{both}</g><text x="{x + 8}" y="{y + 86}" font-size="11" fill="#888">{name}</text>')
    pathlib.Path(look).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{rows * 2}" font-family="Helvetica">{"".join(out)}</svg>')


if __name__ == "__main__":
    main(*sys.argv[1:])
