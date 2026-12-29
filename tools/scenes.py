"""Writes ichor/foundations/pictures.blood from the drawings in tools/scenes.

    python3 tools/scenes.py              writes them
    python3 tools/scenes.py look.svg     only shows how each looks at rest, dark and light

A picture is an SVG file of 160 by 120, of a few flat shapes. A `fill` or `stroke` is one of the roles below and never a colour.
A stroke has round ends. One thing in it is blue: what the page is about.

The light comes from above, and nothing is blurred. `data-deep="4"` makes a shape so thick: a lit edge on top, and its own
colour in the shade below. `data-cast="2.5 mid"` lets it throw a shadow so far down on something of that role.

What a group does is in its `data-move`, one or more of MOVES with a `;` between them. Points and lengths are those of the
group it stands in, times are seconds after the picture came on the page. Groups in groups move with them.
"""
import math, pathlib, re, sys
import xml.etree.ElementTree as xml
import icons, logos

HERE = pathlib.Path(__file__).parent
WIDE, HIGH = 400, 300
# What one step in a drawing is in the page.
STEP = 2.5
# Each role in a dark and in a light window.
ROLES = {k: v.split() for k, v in dict(soft="2C2E34 E9EBF0", body="48403D E5D7CA", mid="655953 99877A", firm="9E8E81 726157", blue="F1A067 BE5C25", white="FFF3E4 FFF3E4", ground="151211 E0D4C9").items()}
# The same roles where the light falls on them, and where it does not.
LIT = {k: v.split() for k, v in dict(soft="373A41 F4F5F8", body="605551 F8EFE6", mid="847368 B9A699", firm="BAA89A 958071", blue="FFC896 EA9659").items()}
SHADE = {k: v.split() for k, v in dict(soft="232529 D6DAE2", body="322B29 C6B6A9", mid="493F3B 79675D", firm="706158 514139", blue="B95F31 904222").items()}
EDGE = 1.0
# What each move takes: x and y of a point, l a length, n a number that is not one. Each happens once.
MOVES = dict(
    rise="ln",       # comes from so far under its place, after so long
    pop="xynln",     # grows from this point, from this share of its size and so far under it, at this time
    drop="ln",       # is so far off, and falls into its place at this time
    slide="lln",     # is so far to a side and down, and goes to its place at this time
    turn="xynn",     # is turned by so many degrees, and turns into its place at this time
    show="n",        # is there from this time
    flash="nn")      # lights up, this far into its turn, once in so many seconds
NAMES = list(MOVES)
FAR = 0.12


def matrix(text):
    """The scale and the place a `transform` asks for. Nothing here is turned."""
    k, x, y = 1.0, 0.0, 0.0
    for name, args in re.findall(r"(\w+)\(([^)]*)\)", text or ""):
        v = [float(n) for n in args.replace(",", " ").split()]
        if name == "translate": x, y = x + k * v[0], y + k * v[1]
        elif name == "scale" and len(v) == 1: k *= v[0]
        else: raise SystemExit(f"{name} is not a transform a picture may use")
    return k, x, y


def under(m, n): return m[0] * n[0], m[1] + m[0] * n[1], m[2] + m[0] * n[2]


def moves(text, m, name):
    out = []
    for one in filter(None, (t.strip() for t in (text or "").split(";"))):
        kind, *v = one.split()
        takes = MOVES[kind]
        assert len(v) == len(takes), f"{name}: {one}"
        put = dict(x=lambda n: m[1] + m[0] * n, y=lambda n: m[2] + m[0] * n, l=lambda n: m[0] * n, n=lambda n: n)
        got = [put[t](float(n)) for t, n in zip(takes, v)]
        out.append((NAMES.index(kind), *got, *[0.0] * (5 - len(got))))
    return tuple(out)


def round_stroke(path, r):
    """A stroke with round ends, as one pill for each of its short sides."""
    parts, out = [], []
    for c in path:
        if c[0] == "M": parts.append([c])
        else: parts[-1].append(c)
    for part in parts:
        pts = icons.outline(part)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            if math.dist((ax, ay), (bx, by)) < 1e-6: continue
            a = math.atan2(by - ay, bx - ax)
            ring = [(bx + r * math.cos(a - math.pi / 2 + math.pi * i / 12), by + r * math.sin(a - math.pi / 2 + math.pi * i / 12)) for i in range(13)]
            ring += [(ax + r * math.cos(a + math.pi / 2 + math.pi * i / 12), ay + r * math.sin(a + math.pi / 2 + math.pi * i / 12)) for i in range(13)]
            out += [("M" if i == 0 else "L", *p) for i, p in enumerate(ring)] + [("L", *ring[0])]
    return out


def read(file):
    """The parts of a picture from the back: what each does, and its shapes."""
    out = []

    def walk(node, m, does):
        for n in node:
            if not isinstance(n.tag, str): continue
            tag = n.tag.split("}")[1]
            if tag == "g":
                walk(n, under(m, matrix(n.get("transform"))), does + moves(n.get("data-move"), m, file.stem))
                continue
            k, x, y = under(m, matrix(n.get("transform")))
            path = [(op, *(v * k + (y if j % 2 else x) for j, v in enumerate(p))) for op, *p in icons.shape(tag, n.attrib)]
            if n.get("stroke"): path = round_stroke(path, float(n.get("stroke-width")) * k / 2)
            if not out or out[-1][0] != does: out.append((does, []))
            role = n.get("stroke") or n.get("fill")
            down = lambda far, ink: out[-1][1].append((f"shape {n.get('fill-rule', 'nonzero')} 1 0 0 0 0 0", [(op, *(v + (far * k if j % 2 else 0) for j, v in enumerate(p))) for op, *p in path], ink))
            if n.get("data-cast"): far, on = n.get("data-cast").split(); down(float(n.get("data-deep", 0)) + float(far), SHADE[on])
            if n.get("data-deep"): down(float(n.get("data-deep")), SHADE[role]); down(0, LIT[role]); down(EDGE, ROLES[role])
            else: down(0, ROLES[role] if role in ROLES else SHADE[role.removesuffix("shade")])

    walk(xml.parse(file).getroot(), (STEP, 0.0, 0.0), ())
    return out


def main(look=None):
    logos.SIDE = max(WIDE, HIGH)
    files = sorted((HERE / "scenes").glob("*.svg"))
    drawn = [(f.stem.capitalize(), read(f)) for f in files]
    rings = iter(logos.solid([s for _, parts in drawn for _, shapes in parts for s in shapes]))
    drawn = [(n, [(does, [(next(rings), s[2]) for s in shapes]) for does, shapes in parts]) for n, parts in drawn]
    if look: return show(drawn, look)
    first, part_at, does_at, acts, starts, inks, corners, faces = [], [], [], [], [], [], [], []
    for n, parts in drawn:
        first.append(len(part_at))
        for does, shapes in parts:
            part_at.append(len(starts)); does_at.append(len(acts) // 6)
            for one in does: acts += [f"{v:.3f}".rstrip("0") + ("0" if float(v).is_integer() else "") for v in one]
            for whole, role in shapes:
                for piece in logos.apart(whole):
                    starts.append((len(corners) // 2, len(faces)))
                    icons.pack(n, [logos.thinned(r + r[:1], FAR)[:-1] for r in piece], corners, faces)
                    inks += [f"0x{ink.lower()}" for ink in role]
    first.append(len(part_at)); part_at.append(len(starts)); does_at.append(len(acts) // 6); starts.append((len(corners) // 2, len(faces)))
    names = [n for n, _ in drawn]
    out = ["/// Generated by `tools/scenes.py`. Do not edit: change what is in `tools/scenes` and run it again.", "namespace ichor", "",
           "/// The pictures that stand where a page has little to show, or where one step begins.", "@derive(Copy, Eq, Show)", "pub enum Picture {"]
    out += [f"    {n}" for n in names] + ["}", "", "/// Every picture in order, for a page that shows them.",
            f"pub const PICTURES: [Picture; {len(names)}] = [" + ", ".join("." + n for n in names) + "]", "", "fn Picture.ix(p: Picture) -> u64 {", "    match p {"]
    out += [f"        .{n} => {i}" for i, n in enumerate(names)] + ["    }", "}", ""]
    out += [f"priv const DOES_{n.upper()}: u64 = {i}" for i, n in enumerate(NAMES)]
    out += icons.table("SCENE_FIRST", "u32", [str(v) for v in first], "The first part of each picture, and at the end how many there are.")
    out += icons.table("SCENE_PARTS", "u32", [str(v) for v in part_at], "The first layer of each part, and at the end how many there are.")
    out += icons.table("SCENE_DOES", "u32", [str(v) for v in does_at], "The first move of each part, and at the end how many there are.")
    out += icons.table("SCENE_MOVES", "f32", acts, "What each move is, one of `DOES_`, and its five numbers.")
    out += icons.table("SCENE_INKS", "u32", inks, "The colour of each layer, in a dark and then in a light window.")
    out += icons.table("SCENE_STARTS", "u32", [str(v) for s in starts for v in s], "Where each layer starts, as in `ICON_STARTS`.")
    out += icons.table("SCENE_CORNERS", "u16", corners, "x and y in hundredths, in a page of 400 by 300.")
    out += icons.table("SCENE_FACES", "u32", faces, "As in `ICON_FACES`.")
    (HERE.parent / "ichor" / "foundations" / "pictures.blood").write_text("\n".join(out) + "\n")
    print(len(names), "pictures,", len(starts) - 1, "layers,", len(faces), "triangles, at most", max(starts[part_at[b]][1] - starts[part_at[a]][1] for a, b in zip(first, first[1:])), "in one")


def show(drawn, look):
    out, rows = "", -(-len(drawn) // 5) * 320
    for t, page in enumerate(("171717", "F4F4F4")):
        out += f'<rect y="{t * rows}" width="2050" height="{rows}" fill="#{page}"/>'
        for i, (_, parts) in enumerate(drawn):
            body = "".join(f'<path d="{"".join("M" + "L".join(f"{a} {b}" for a, b in r) + "Z" for r in rings)}" fill-rule="evenodd" fill="#{ink[t]}"/>'
                           for does, shapes in parts if not any(NAMES[d[0]] == "flash" for d in does) for rings, ink in shapes)
            out += f'<g transform="translate({i % 5 * 410 + 5},{i // 5 * 320 + t * rows + 5})">{body}</g>'
    pathlib.Path(look).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="2050" height="{rows * 2}">{out}</svg>')


if __name__ == "__main__":
    main(*sys.argv[1:])
