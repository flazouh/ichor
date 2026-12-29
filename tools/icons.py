"""Writes ichor/foundations/icons.blood from the free Hugeicons set (MIT, https://hugeicons.com).

    python3 tools/icons.py path/to/node_modules/@hugeicons/core-free-icons

To add an icon, add one line to ICONS and run it again. Nothing else in the system can name one.
An arrow has its whole head, two strokes that meet. The set also draws some with half of one, such as
its Refresh, RotateCw and RotateClockwise: do not take those.
Pass the name of an HTML file after the folder to see every icon beside the drawing it came from.

    python3 tools/icons.py --add Name=file.svg Name=file.svg

adds icons of the same set from its SVG files, without the rest of it. Run tools/languages.py after
it, which puts the marks of the languages behind them again. What the set lacks is drawn for Ichor, in
tools/drawings.
"""
import math, pathlib, re, subprocess, sys

ICONS = """
Add=PlusSign Remove=MinusSign Check=Tick02 Close=Cancel01 Search=Search01 More=MoreHorizontal
ArrowUp=ArrowUp02 ArrowDown=ArrowDown02 ArrowLeft=ArrowLeft02 ArrowRight=ArrowRight02
ChevronUp=ArrowUp01 ChevronDown=ArrowDown01 ChevronLeft=ArrowLeft01 ChevronRight=ArrowRight01
ChevronUpDown=UnfoldMore Copy=Copy01 Duplicate=Copy02 Edit=PencilEdit02 Delete=Delete02
Archive=Archive Undo=Undo02 Redo=Redo02 Refresh=Refresh01 Share=Share08 Send=Sent
Upload=Upload04 Download=Download04 Link=Link04 Open=LinkSquare02 Attach=Attachment01
Filter=FilterHorizontal Sort=Sorting05 Settings=Settings01 Menu=Menu01 Sidebar=SidebarLeft
Expand=ArrowExpand01 Compress=ArrowShrink02 Home=Home03 Inbox=Inbox Folder=Folder01 File=File01
Document=File02 Library=Library Book=BookOpen01 Calendar=Calendar03 Clock=Clock01 Mail=Mail01
Message=BubbleChat Notification=Notification03 Bookmark=Bookmark01 Tag=Tag01 Pin=Pin Star=Star
Heart=Favourite Image=Image01 Mic=Mic01 Play=Play Pause=Pause Stop=Stop Globe=Globe02
Window=Browser Dashboard=DashboardSquare01 Chart=ChartLineData01 Layers=Layers01 Code=SourceCode
Terminal=ComputerTerminal01 Branch=GitBranch Database=Database Cloud=Cloud Magic=AiMagic
User=User UserAdd=UserAdd01 Users=UserGroup Lock=SquareLock02 Show=View Hide=ViewOff
Card=CreditCard Cart=ShoppingCart01 LogOut=Logout01 Help=HelpCircle Info=InformationCircle
Success=CheckmarkCircle02 Warning=Alert02 Error=AlertCircle Failed=CancelCircle Sun=Sun03 Moon=Moon02
Bold=TextBold Italic=TextItalic Underline=TextUnderline ListBullets=LeftToRightListBullet
ListNumbers=LeftToRightListNumber ThumbUp=ThumbsUp ThumbDown=ThumbsDown
""".split()

NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?")


def arc(x1, y1, rx, ry, phi, large, sweep, x2, y2):
    """An SVG arc as cubic Béziers."""
    rx, ry, phi = abs(rx), abs(ry), math.radians(phi)
    if not rx or not ry:
        return [("L", x2, y2)]
    c, s = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    xp, yp = c * dx + s * dy, -s * dx + c * dy
    k = max(1.0, math.sqrt(xp * xp / rx / rx + yp * yp / ry / ry))
    rx, ry = rx * k, ry * k
    den = rx * rx * yp * yp + ry * ry * xp * xp
    q = math.sqrt(max(0.0, (rx * rx * ry * ry - den) / den)) if den else 0.0
    q = -q if large == sweep else q
    cxp, cyp = q * rx * yp / ry, -q * ry * xp / rx
    cx, cy = c * cxp - s * cyp + (x1 + x2) / 2, s * cxp + c * cyp + (y1 + y2) / 2
    a = math.atan2((yp - cyp) / ry, (xp - cxp) / rx)
    d = math.atan2((-yp - cyp) / ry, (-xp - cxp) / rx) - a
    d = d - 2 * math.pi if not sweep and d > 0 else d + 2 * math.pi if sweep and d < 0 else d
    n = max(1, math.ceil(abs(d) / (math.pi / 2) - 1e-6))
    t, out = d / n, []
    h = 4 / 3 * math.tan(t / 4)
    at = lambda u, v: (c * rx * u - s * ry * v + cx, s * rx * u + c * ry * v + cy)
    for i in range(n):
        p, r = a + i * t, a + (i + 1) * t
        out.append(("C", *at(math.cos(p) - h * math.sin(p), math.sin(p) + h * math.cos(p)),
                    *at(math.cos(r) + h * math.sin(r), math.sin(r) - h * math.cos(r)), *at(math.cos(r), math.sin(r))))
    return out


def parse(d):
    """Every command as absolute M, L or C."""
    out, x, y, sx, sy, prev = [], 0.0, 0.0, 0.0, 0.0, None
    for cmd, args in re.findall(r"([a-zA-Z])([^a-zA-Z]*(?:e-?\d+[^a-zA-Z]*)*)", d):
        up, rel = cmd.upper(), cmd.islower()
        if up == "A":
            # The two flags may be written without a space after them.
            vals, rest = [], args
            while rest.strip(" ,\n"):
                one = []
                for i in range(7):
                    rest = rest.lstrip(" ,\n")
                    m = re.match(r"[01]", rest) if i in (3, 4) else NUM.match(rest)
                    one.append(float(m.group())); rest = rest[m.end():]
                vals.append(one)
            for rx, ry, phi, large, sweep, ex, ey in vals:
                ex, ey = (ex + x, ey + y) if rel else (ex, ey)
                out += arc(x, y, rx, ry, phi, large, sweep, ex, ey); x, y = ex, ey
            prev = None
            continue
        v = [float(n) for n in NUM.findall(args)]
        size = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "Z": 0}[up]
        for i in range(0, max(len(v), 1), max(size, 1)):
            p = v[i:i + size]
            ox, oy = (x, y) if rel else (0.0, 0.0)
            if up == "Z":
                if (x, y) != (sx, sy): out.append(("L", sx, sy))
                x, y, prev = sx, sy, None
            elif up in "ML":
                x, y, prev = p[0] + ox, p[1] + oy, None
                first = up == "M" and i == 0
                if first: sx, sy = x, y
                out.append(("M" if first else "L", x, y))
            elif up in "HV":
                x, y, prev = (p[0] + ox, y, None) if up == "H" else (x, p[0] + oy, None)
                out.append(("L", x, y))
            elif up in "CS":
                if up == "S":
                    a, b = (2 * x - prev[0], 2 * y - prev[1]) if prev else (x, y)
                    p = [a - ox, b - oy] + p
                q = [p[j] + (ox if j % 2 == 0 else oy) for j in range(6)]
                out.append(("C", *q)); prev, x, y = (q[2], q[3]), q[4], q[5]
            elif up == "Q":
                q = [p[j] + (ox if j % 2 == 0 else oy) for j in range(4)]
                a = (x + 2 / 3 * (q[0] - x), y + 2 / 3 * (q[1] - y))
                b = (q[2] + 2 / 3 * (q[0] - q[2]), q[3] + 2 / 3 * (q[1] - q[3]))
                out.append(("C", *a, *b, q[2], q[3])); x, y, prev = q[2], q[3], None
    return out


def shape(tag, a):
    g = lambda k, z="0": float(a.get(k, z))
    if tag == "path": return parse(a["d"])
    if tag in ("circle", "ellipse"):
        rx, ry = (g("r"), g("r")) if tag == "circle" else (g("rx"), g("ry"))
        x, y = g("cx"), g("cy")
        return parse(f"M{x+rx} {y}A{rx} {ry} 0 0 1 {x-rx} {y}A{rx} {ry} 0 0 1 {x+rx} {y}")
    if tag == "line": return parse(f"M{g('x1')} {g('y1')}L{g('x2')} {g('y2')}")
    if tag == "rect":
        x, y, w, h = g("x"), g("y"), g("width"), g("height")
        r = min(g("rx", a.get("ry", "0")), w / 2, h / 2)
        k = f"a{r} {r} 0 0 1 " if r else "l"
        return parse(f"M{x+r} {y}h{w-2*r}{k}{r} {r}v{h-2*r}{k}{-r} {r}h{2*r-w}{k}{-r} {-r}v{2*r-h}{k}{r} {-r}")
    raise SystemExit(f"unknown shape {tag}")


# What the parts of an icon are, where the rule in `kinds` reads it wrongly: one letter per part in
# the order of the file. b body, o a body that stands on the others with a gap around it, h hole,
# c cut, g a line with a gap around it, l line, x left out.
KINDS = dict(line.split("=") for line in """
Search=ll Copy=ob Edit=ooxb Delete=bglcc Share=bbbll Open=bggg Filter=llllbb Notification=box Book=bbc
Database=occcb Cloud=bbxx Magic=bxxxxb User=bb UserAdd=bllb Users=oobbbb Lock=chlb Cart=bbbcc
LogOut=bgg Branch=llllbbb Pin=lb ThumbUp=ob ThumbDown=ob Globe=bccc Folder=b Bold=ll
""".split())
WORDS = dict(b="body", o="over", h="hole", c="cut", g="apart", l="line", d="thick", u="under", x="none")
# Parts the file does not have as a line of their own.
EXTRA = {"Book": "M12 7.5V21"}


def outline(part):
    """The part as points, for measuring."""
    out, at = [], (0, 0)
    for op, *p in part:
        if op == "C":
            a, b, c = (p[0], p[1]), (p[2], p[3]), (p[4], p[5])
            for i in range(1, 9):
                t = i / 8; u = 1 - t
                out.append(tuple(u**3 * at[k] + 3 * u * u * t * a[k] + 3 * u * t * t * b[k] + t**3 * c[k] for k in (0, 1)))
            at = c
        else:
            at = (p[0], p[1]); out.append(at)
    return out


def area(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def inside(q, pts):
    odd = False
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]:
            odd = not odd
    return odd


def kinds(parts):
    """A closed shape is a body, or a hole when it is in one. What is open is cut out of a body."""
    pts = [outline(p) for p in parts]
    shut = [math.dist(p[0], p[-1]) < 0.05 and abs(area(p)) > 5 for p in pts]
    out = []
    for i, p in enumerate(pts):
        held = any(j != i and shut[j] and abs(area(pts[j])) > abs(area(p)) and all(inside(q, pts[j]) for q in p[::4]) for j in range(len(pts)))
        out.append("c" if not shut[i] else "h" if held else "b")
    return "".join(out)


def load(src, name, file):
    """The parts of an icon: each is a run of commands that starts with a move."""
    parts = []
    for tag, body in re.findall(r'\["(\w+)", \{(.*?)\}\]', (src / f"{file}Icon.js").read_text(), re.S):
        for c in shape(tag, dict(re.findall(r'(\w+): "([^"]*)"', body))):
            if c[0] == "M": parts.append([c])
            else: parts[-1].append(c)
    return parts + ([parse(EXTRA[name])] if name in EXTRA else [])


def solids(icons):
    """Every icon as the rings of one filled shape."""
    text = []
    for name, parts in icons.items():
        text.append(f"icon {name}")
        for part, k in zip(parts, KINDS.get(name) or kinds(parts), strict=True):
            text.append(f"part {WORDS[k]}")
            text += [" ".join([op, *map(str, p)]) for op, *p in part]
    tool = pathlib.Path(__file__).with_name("icons.swift")
    r = subprocess.run(["swift", str(tool)], input="\n".join(text) + "\n", capture_output=True, text=True, check=True)
    out = {}
    for line in r.stdout.splitlines():
        if line.startswith("icon"): rings = out[line.split()[1]] = []
        elif line == "ring": rings.append([])
        else:
            q = tuple(round(float(x), 2) for x in line.split())
            if not rings[-1] or q != rings[-1][-1]: rings[-1].append(q)
    for name, rings in out.items():
        rings = [r[:-1] if r[0] == r[-1] else r for r in rings]
        out[name] = [r for r in rings if len(r) > 2 and abs(area(r)) > 0.3]
    return out


def sheet(icons, shapes, path):
    """Both versions of every icon side by side, to look at."""
    across, cell = 12, 92
    out = []
    for i, name in enumerate(icons):
        x, y = i % across * cell, i // across * (cell - 10)
        d = "".join("M" + "L".join(f"{a} {b}" for a, b in r) + "Z" for r in shapes[name])
        thin = "".join(op + " ".join(map(str, p)) for part in icons[name] for op, *p in part)
        out.append(f'<g transform="translate({x + 6},{y + 8}) scale(1.55)"><path d="{d}" fill-rule="evenodd"/></g>'
                   f'<g transform="translate({x + 50},{y + 8}) scale(1.4)"><path d="{thin}" fill="none" stroke="#99a" stroke-width="1.5"/></g>'
                   f'<text x="{x + 6}" y="{y + 60}" font-size="9" font-family="Helvetica">{name} {KINDS.get(name) or kinds(icons[name])}</text>')
    w, h = across * cell, -(-len(icons) // across) * (cell - 10)
    pathlib.Path(path).write_text(f'<html><body style="margin:0;background:#fff"><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{"".join(out)}</svg>')


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def meet(a, b, c, d):
    """Whether two lines cross or touch, unless they share an end."""
    if {a, b} & {c, d}:
        return False
    return cross(a, b, c) * cross(a, b, d) <= 0 and cross(c, d, a) * cross(c, d, b) <= 0


def opens(path, y, q, pts):
    """Whether the corner at `y` of a path opens towards `q`. A bridge passes a corner twice, and only
    one of the two is on the right side."""
    a, b, c = pts[path[y - 1]], pts[path[y]], pts[path[(y + 1) % len(path)]]
    if cross(a, b, c) >= 0:
        return cross(a, b, q) >= 0 and cross(b, c, q) >= 0
    return cross(a, b, q) >= 0 or cross(b, c, q) >= 0


def triangles(rings):
    """The shape as triangles of numbered corners, each with the sides that are on its outline."""
    pts = [q for r in rings for q in r]
    first, loops = 0, []
    for r in rings:
        loops.append(list(range(first, first + len(r)))); first += len(r)
    rim = {frozenset((r[i - 1], r[i])) for r in loops for i in range(len(r))}
    sides = [tuple(e) for e in rim]
    depth = [sum(inside(r[0], o) for o in rings if o is not r) for r in rings]
    out = []
    for i, loop in enumerate(loops):
        if depth[i] % 2:
            continue
        flip = lambda l, up: l if (area([pts[k] for k in l]) > 0) == up else l[::-1]
        path = flip(loop, True)
        holes = [flip(loops[j], False) for j in range(len(rings)) if depth[j] == depth[i] + 1 and inside(rings[j][0], rings[i])]
        while holes:
            # The shortest bridge from any hole that crosses nothing.
            best = None
            for h in holes:
                for x, a in enumerate(h):
                    for y, b in enumerate(path):
                        far = math.dist(pts[a], pts[b])
                        if (best is None or far < best[0]) and opens(path, y, pts[a], pts) and not any(meet(pts[a], pts[b], pts[c], pts[d]) for c, d in sides):
                            best = (far, h, x, y)
            _, h, x, y = best
            path = path[:y + 1] + h[x:] + h[:x + 1] + path[y:]
            holes.remove(h)
        while len(path) > 3:
            pick = None
            for slack in (0, 1e-6, 1e-3):
                for k in range(len(path)):
                    a, b, c = path[k - 1], path[k], path[(k + 1) % len(path)]
                    pa, pb, pc = pts[a], pts[b], pts[c]
                    if cross(pa, pb, pc) <= 1e-9:
                        continue
                    if any(min(cross(pa, pb, pts[q]), cross(pb, pc, pts[q]), cross(pc, pa, pts[q])) >= slack for q in path if pts[q] not in (pa, pb, pc)):
                        continue
                    # The roundest ear first, so that no triangle is a needle.
                    size = max(math.dist(pa, pb), math.dist(pb, pc), math.dist(pc, pa))
                    score = cross(pa, pb, pc) / size ** 2
                    if pick is None or score > pick[0]:
                        pick = (score, k, (a, b, c))
                if pick:
                    break
            if pick is None:
                k = min(range(len(path)), key=lambda k: abs(cross(pts[path[k - 1]], pts[path[k]], pts[path[(k + 1) % len(path)]])))
                assert abs(cross(pts[path[k - 1]], pts[path[k]], pts[path[(k + 1) % len(path)]])) < 1e-3, "no ear"
                path.pop(k)
                continue
            out.append(pick[2]); path.pop(pick[1])
        out.append(tuple(path))
    whole = sum(abs(area(r)) * (-1) ** d for r, d in zip(rings, depth))
    drawn = sum(cross(*(pts[k] for k in t)) / 2 for t in out)
    assert abs(whole - drawn) < 0.05, (whole, drawn)
    return pts, [(t, [frozenset(e) in rim for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]) for t in out]


def table(name, kind, values, what):
    rows = [", ".join(values[i:i + 24]) for i in range(0, len(values), 24)]
    return ["", f"/// {what}", f"priv const {name}: [{kind}; {len(values)}] = ["] + [f"    {r}," for r in rows] + ["]"]


def held(text, name):
    return re.search(rf"priv const {name}: [^=]*= \[(.*?)\n\]", text, re.S).group(1).replace(",", " ").split()


def add(*pairs):
    """The icons there are, as they stand, and new ones after them."""
    text = (pathlib.Path(__file__).parent.parent / "ichor" / "foundations" / "icons.blood").read_text()
    names = re.findall(r"\.(\w+)", re.search(r"ICONS: .*? = \[(.*?)\]", text).group(1))
    starts, icons = [int(v) for v in held(text, "ICON_STARTS")], {}
    for name, file in (p.split("=") for p in pairs):
        assert name not in names, name
        icons[name] = []
        for d in re.findall(r'<path d="([^"]*)"', pathlib.Path(file).read_text()):
            for c in parse(d):
                if c[0] == "M": icons[name].append([c])
                else: icons[name][-1].append(c)
    write(solids(icons), names, held(text, "ICON_CORNERS"), held(text, "ICON_FACES"), list(zip(starts[::2], starts[1::2]))[:-1])


def replace(shapes):
    """The icons there are, with `shapes` in the place of those of the same name and new ones after."""
    text = (pathlib.Path(__file__).parent.parent / "ichor" / "foundations" / "icons.blood").read_text()
    names = re.findall(r"\.(\w+)", re.search(r"ICONS: .*? = \[(.*?)\]", text).group(1))
    starts, corners, faces = ([int(v) for v in held(text, f"ICON_{x}")] for x in ("STARTS", "CORNERS", "FACES"))
    kept, at, k, f = [], [], [], []
    for i, name in enumerate(names):
        if name in shapes: continue
        (a, b), (c, d) = starts[2 * i:2 * i + 2], starts[2 * i + 2:2 * i + 4]
        kept.append(name); at.append((len(k) // 2, len(f)))
        k += corners[2 * a:2 * c]; f += faces[b:d]
    write(shapes, kept, [str(v) for v in k], [str(v) for v in f], at)


def main(root, look=None):
    src = pathlib.Path(root) / "dist" / "esm"
    icons = {name: load(src, name, file) for name, file in (line.split("=") for line in ICONS)}
    shapes = solids(icons)
    if look:
        sheet(icons, shapes, look)
    write(shapes, [], [], [], [])


def pack(name, rings, corners, faces):
    """Adds one shape to the tables."""
    try:
        pts, tris = triangles(rings)
    except AssertionError as e:
        sys.exit(f"{name}: {e}")
    assert len(pts) < 512, name
    corners += [str(max(round(v * 100), 0)) for q in pts for v in q]
    # A side inside the shape is sharp: only the outline is smoothed.
    faces += [str(a | b << 9 | c << 18 | sum((not on) << 27 + i for i, on in enumerate(rim))) for (a, b, c), rim in tris]


def write(shapes, names, corners, faces, starts):
    for name, rings in shapes.items():
        starts.append((len(corners) // 2, len(faces)))
        pack(name, rings, corners, faces)
    starts.append((len(corners) // 2, len(faces)))
    names = names + list(shapes)
    out = ["/// Generated by `tools/icons.py`. Do not edit: add the icon there and run it again.",
           "/// The shapes are made from Hugeicons' free rounded set, MIT, (c) 2025 Hugeicons, but for the\n/// marks of the languages, which `tools/languages.py` draws, and those in `tools/drawings`.", "namespace ichor", "",
           "/// Every icon there is. An app names one of these and never a file or a symbol of its own.",
           "@derive(Copy, Eq, Show)", "pub enum Icon {"]
    out += [f"    {x}" for x in names]
    out += ["}", "", "/// Every icon in order, for a page that shows them.",
            f"pub const ICONS: [Icon; {len(names)}] = [" + ", ".join(f".{x}" for x in names) + "]", "",
            "fn Icon.ix(i: Icon) -> u64 {", "    match i {"]
    out += [f"        .{x} => {i}" for i, x in enumerate(names)] + ["    }", "}"]
    out += table("ICON_STARTS", "u32", [str(v) for s in starts for v in s], "Where each icon's corners and its triangles start, and at the end where the last ones stop.")
    out += table("ICON_CORNERS", "u16", corners, "x and y in hundredths of a point, in a square of 24.")
    out += table("ICON_FACES", "u32", faces, "Three corners of 9 bits each, then a bit for each side that lies inside the shape.")
    (pathlib.Path(__file__).parent.parent / "ichor" / "foundations" / "icons.blood").write_text("\n".join(out) + "\n")
    print(len(names), "icons,", len(corners) // 2, "corners,", len(faces), "triangles, at most", max(b[1] - a[1] for a, b in zip(starts, starts[1:])), "in one")


if __name__ == "__main__":
    add(*sys.argv[2:]) if sys.argv[1] == "--add" else main(*sys.argv[1:])
