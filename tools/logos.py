"""Writes ichor/foundations/logos.blood from the real logos of services, in tools/logos.

    python3 tools/logos.py              writes them
    python3 tools/logos.py look.svg     only shows them, large and at the size of a row

To add a logo, put its SVG file in tools/logos, name it in LOGOS and run this again. A logo keeps its
own colours. One drawn in a single black or white takes the ink of the window, and a colour that
would vanish on a surface moves only as far as it takes to be seen.
"""
import math, pathlib, re, subprocess, sys
import xml.etree.ElementTree as xml
import icons, languages

HERE = pathlib.Path(__file__).parent
# The name in code, the name people read, and what else people call it.
LOGOS = [line.split("|") for line in """
AceVault|Ace Vault
Airtable|Airtable
Anthropic|Anthropic|claude
Apple|Apple
Asana|Asana
Atlassian|Atlassian|jira confluence
Bitwarden|Bitwarden
Box|Box
Canva|Canva
Chrome|Google Chrome|chrome
Cloudflare|Cloudflare
Context7|Context7
Cursor|Cursor
Dashlane|Dashlane
DeepSeek|DeepSeek
Doppler|Doppler
Exa|Exa
Figma|Figma
Firefox|Firefox
Gemini|Gemini
GitHub|GitHub
Gmail|Gmail
Google|Google
GoogleCalendar|Google Calendar
GoogleDrive|Google Drive
Granola|Granola
Grok|Grok|xai
HubSpot|HubSpot
HuggingFace|Hugging Face
Infisical|Infisical
Intercom|Intercom
Kimi|Kimi|moonshot
LastPass|LastPass
Linear|Linear
Monday|monday.com|monday
Neon|Neon
Netlify|Netlify
Notion|Notion
OnePassword|1Password
OpenAi|OpenAI|chatgpt codex
OpenBao|OpenBao
OpenRouter|OpenRouter
Postgres|PostgreSQL|postgres
PostHog|PostHog
ProtonPass|Proton Pass
Sentry|Sentry
Slack|Slack
Square|Square
Stripe|Stripe
Supabase|Supabase
Vault|HashiCorp Vault
Vercel|Vercel
Webflow|Webflow
Zapier|Zapier
""".strip().splitlines()]
FILES = {"AceVault": "ace-vault", "OnePassword": "1password", "ProtonPass": "proton-pass", "GoogleCalendar": "google-calendar", "GoogleDrive": "google-drive", "HuggingFace": "hugging-face"}
# A colour that a project draws differently in a dark window: the file has the one for a light window.
DARK = {("Netlify", "014847"): "FFFFFF", ("PostHog", "000000"): "FFFFFF"}
# What shows through the cuts of a logo that has a tile of its own: a colour in a box of the square of 24.
BACK = {"Zapier": ("FFFFFF", (2, 6, 20, 12))}
SEEN = (1.5, 1.15)
# How large the cells of a shape are that runs from one colour to another, and how far each goes under the next.
CELL, UNDER = 1.5, 0.3
SIDE = 24.0


def hexed(c):
    c = {"white": "ffffff", "black": "000000"}.get(c, c.lstrip("#"))
    return (c * 2 if len(c) == 3 and len(set(c)) == 1 else "".join(x * 2 for x in c) if len(c) == 3 else c).upper()


def rgb(c): return [int(c[i:i + 2], 16) for i in (0, 2, 4)]
def told(v): return "".join(f"{min(max(round(x), 0), 255):02X}" for x in v)


def matrix(text):
    """The transforms of a gradient as one matrix."""
    m = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r"(\w+)\(([^)]*)\)", text or ""):
        v = [float(x) for x in icons.NUM.findall(args)]
        if name == "translate": t = (1, 0, 0, 1, v[0], v[1])
        elif name == "scale": t = (v[0], 0, 0, v[-1], 0, 0)
        elif name == "rotate": c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0])); t = (c, s, -s, c, 0, 0)
        elif name == "matrix": t = tuple(v)
        else: raise SystemExit(f"unknown transform {name}")
        a, b, c, d, e, f = m
        m = (a * t[0] + c * t[1], b * t[0] + d * t[1], a * t[2] + c * t[3], b * t[2] + d * t[3], a * t[4] + c * t[5] + e, b * t[4] + d * t[5] + f)
    return m


class Gradient:
    def __init__(self, node):
        self.node, self.radial = node, node.tag.endswith("radialGradient")
        self.stops = []
        for s in node:
            o = s.get("offset", "0")
            self.stops.append((float(o.rstrip("%")) / (100 if "%" in o else 1), rgb(hexed(s.get("stop-color"))), float(s.get("stop-opacity", "1"))))

    def at(self, x, y, box):
        g = lambda k: (lambda v: float(v.rstrip("%")) / (100 if "%" in v else 1))(self.node.get(k, "0"))
        if self.node.get("gradientUnits") != "userSpaceOnUse":
            x, y = (x - box[0]) / (box[2] - box[0]), (y - box[1]) / (box[3] - box[1])
        a, b, c, d, e, f = matrix(self.node.get("gradientTransform"))
        det = a * d - b * c
        x, y = (d * (x - e) - c * (y - f)) / det, (a * (y - f) - b * (x - e)) / det
        if self.radial: t = math.hypot(x - g("cx"), y - g("cy")) / g("r")
        else:
            dx, dy = g("x2") - g("x1"), g("y2") - g("y1")
            t = ((x - g("x1")) * dx + (y - g("y1")) * dy) / (dx * dx + dy * dy)
        t = min(max(t, 0), 1)
        if t <= self.stops[0][0]: return self.stops[0][1:]
        for (o, p, u), (q, r, w) in zip(self.stops, self.stops[1:]):
            if t <= q:
                k = (t - o) / (q - o) if q > o else 1
                return [i + (j - i) * k for i, j in zip(p, r)], u + (w - u) * k
        return self.stops[-1][1:]


def read(name):
    """The painted shapes of a file, moved into a square of 24."""
    root = xml.parse(HERE / "logos" / (FILES.get(name, name.lower()) + ".svg")).getroot()
    short = lambda n: n.tag.split("}")[1]
    paints = {n.get("id"): Gradient(n) for n in root.iter() if short(n).endswith("Gradient")}
    out = []

    def walk(node, have):
        have = have | {k: node.get(k) for k in ("fill", "stroke", "stroke-width", "fill-rule", "fill-opacity") if node.get(k)}
        assert not node.get("transform") and node.get("opacity") is None, name
        tag = short(node)
        if tag in ("defs", "clipPath", "title"): return
        if tag in ("svg", "g"):
            for n in node: walk(n, have)
            return
        a = dict(node.attrib)
        if tag == "polygon": tag, a = "path", {"d": "M" + a["points"] + "Z"}
        path = icons.shape(tag, a)
        fill = have.get("fill", "black")
        paint = None if fill == "none" else paints[fill[5:-1]] if fill.startswith("url") else hexed(fill)
        stroke = float(have.get("stroke-width", "1")) if have.get("stroke", "none") != "none" else 0.0
        assert not stroke or hexed(have["stroke"]) == paint, name
        out.append(dict(path=path, paint=paint, fade=float(have.get("fill-opacity", "1")), rule=have.get("fill-rule", "nonzero"), stroke=stroke))

    walk(root, {})
    for o in out:
        parts = []
        for c in o["path"]:
            if c[0] == "M": parts.append([c])
            else: parts[-1].append(c)
        o["rings"] = [icons.outline(p) for p in parts]
        pts = [q for r in o["rings"] for q in r]
        o["box"] = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
    # The logo itself fills the square, whatever room its file leaves around it.
    x0, y0 = (min(o["box"][i] - o["stroke"] / 2 * (o["stroke"] > 1) for o in out) for i in (0, 1))
    x1, y1 = (max(o["box"][i] + o["stroke"] / 2 * (o["stroke"] > 1) for o in out) for i in (2, 3))
    view = [float(v) for v in root.get("viewBox").split()]
    x0, y0, x1, y1 = max(x0, view[0]), max(y0, view[1]), min(x1, view[0] + view[2]), min(y1, view[1] + view[3])
    k = SIDE / max(x1 - x0, y1 - y0)
    return out, k, (SIDE - (x1 - x0) * k) / 2 - x0 * k, (SIDE - (y1 - y0) * k) / 2 - y0 * k


def covers(s, x, y): return sum(icons.inside((x, y), r) for r in s["rings"]) % 2 == 1


def layers(name):
    """What to draw, from the back: a head for the shape tool, the path, and the colour in a dark and in a light window."""
    shapes, k, dx, dy = read(name)
    plain = {s["paint"] for s in shapes if isinstance(s["paint"], str)}
    single = len(plain) == 1 and all(isinstance(s["paint"], str) for s in shapes) and max(rgb(min(plain))) - min(rgb(min(plain))) < 8
    out = []
    if name in BACK:
        c, (x, y, w, h) = BACK[name]
        out.append(("shape nonzero 1 0 0 0 0 0", icons.parse(f"M{x} {y}h{w}v{h}h{-w}Z"), [c] * 2))
    for i, s in enumerate(shapes):
        path = [(op, *(v * k + (dy if j % 2 else dx) for j, v in enumerate(p))) for op, *p in s["path"]]
        head = lambda box=(0, 0, 0, 0): f"shape {s['rule']} {int(s['paint'] is not None)} {s['stroke'] * k} " + " ".join(map(str, box))
        # What the next shape of the same outline covers is drawn with it.
        if i + 1 < len(shapes) and shapes[i + 1]["path"] == s["path"]: continue
        if isinstance(s["paint"], str) and s["fade"] == 1:
            c = s["paint"]
            if single: both = languages.INK
            else:
                both = [DARK.get((name, c), c) if t == 0 else c for t in (0, 1)]
                both = [b if b == "FFFFFF" else languages.readable(b, t, SEEN[t]) for t, b in enumerate(both)]
            out.append((head(), path, both))
            continue
        flat = isinstance(s["paint"], str)
        left, top, right, foot = (s["box"][j] * k + (dy if j % 2 else dx) for j in range(4))
        size = max(right - left, foot - top) if flat else CELL
        for r in range(math.ceil((foot - top) / size - 1e-6)):
            for col in range(math.ceil((right - left) / size - 1e-6)):
                x, y = left + col * size, top + r * size
                mx, my = ((x + min(size, right - x) / 2) - dx) / k, ((y + min(size, foot - y) / 2) - dy) / k
                if flat: mx, my = next(((px, py) for px, py in ((mx + a, my + b) for a in range(-20, 21, 2) for b in range(-20, 21, 2)) if covers(s, px, py)))
                now = [255, 255, 255]
                for q in shapes[:i + 1]:
                    # Past its edge a shape goes on in the colour it has there.
                    if q["path"] != s["path"] and not covers(q, mx, my): continue
                    c, a = (rgb(q["paint"]), 1.0) if isinstance(q["paint"], str) else q["paint"].at(mx, my, q["box"])
                    now = [p + (z - p) * a * q["fade"] for p, z in zip(now, c)]
                out.append((head((x, y, size + UNDER, size + UNDER)), path, [told(now)] * 2))
    return out


def solid(all_layers):
    text = []
    for head, path, _ in all_layers:
        text.append(head)
        text += [" ".join([op, *map(str, p)]) for op, *p in path]
    r = subprocess.run(["swift", str(HERE / "logos.swift")], input="\n".join(text) + "\n", capture_output=True, text=True, check=True)
    out = []
    for line in r.stdout.splitlines():
        if line == "shape": out.append([])
        elif line == "ring": out[-1].append([])
        else:
            q = tuple(round(min(max(float(x), 0), SIDE), 2) for x in line.split())
            if not out[-1][-1] or q != out[-1][-1][-1]: out[-1][-1].append(q)
    tidy = lambda r: r[:-1] if r[0] == r[-1] else r
    return [[r for r in map(tidy, rings) if len(r) > 2 and abs(icons.area(r)) > 0.02] for rings in out]


def thinned(r, far):
    """The outline with fewer corners, none of them further off than `far`."""
    if len(r) < 3: return r
    (ax, ay), (bx, by) = r[0], r[-1]
    d = math.dist(r[0], r[-1])
    off = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / d if d else math.dist(r[0], (x, y)) for x, y in r[1:-1]]
    k = max(range(len(off)), key=off.__getitem__)
    return thinned(r[:k + 2], far)[:-1] + thinned(r[k + 1:], far) if off[k] > far else [r[0], r[-1]]


def apart(rings):
    """A shape as its separate pieces, each with the holes in it, in groups that one table entry can hold."""
    deep = [sum(icons.inside(r[0], o) for o in rings if o is not r) for r in rings]
    out = []
    for i, r in enumerate(rings):
        if deep[i] % 2: continue
        piece = [r] + [h for j, h in enumerate(rings) if deep[j] == deep[i] + 1 and icons.inside(h[0], r)]
        far = 0.01
        while sum(map(len, piece)) > 360: piece, far = [thinned(q + q[:1], far)[:-1] for q in piece], far * 1.5
        n = sum(map(len, piece))
        if out and sum(map(len, out[-1])) + n <= 360: out[-1] += piece
        else: out.append(piece)
    return out


def main(look=None):
    names = [n for n, *_ in LOGOS]
    each = {n: layers(n) for n in names}
    rings = iter(solid([l for n in names for l in each[n]]))
    drawn = {n: [(piece, l[2]) for l in each[n] for piece in apart(next(rings))] for n in names}
    if look: return show(drawn, look)
    first, starts, inks, corners, faces = [], [], [], [], []
    for n in names:
        first.append(len(starts))
        for piece, (dark, light) in drawn[n]:
            starts.append((len(corners) // 2, len(faces)))
            icons.pack(n, piece, corners, faces)
            inks += [f"0x{dark.lower()}", f"0x{light.lower()}"]
    first.append(len(starts)); starts.append((len(corners) // 2, len(faces)))
    ends = lambda rows: ["    match l {"] + rows + ["    }", "}"]
    out = ["/// Generated by `tools/logos.py`. Do not edit: change what is in `tools/logos` and run it again.",
           "/// The logos belong to the services they stand for. See NOTICE for where the files come from.", "namespace ichor", "",
           "/// Every service whose own logo there is.", "@derive(Copy, Eq, Show)", "pub enum Logo {"]
    out += [f"    {n}" for n in names] + ["}", "", "/// Every logo in order, for a page that shows them.",
            f"pub const LOGOS: [Logo; {len(names)}] = [" + ", ".join("." + n for n in names) + "]", "",
            "/// What the service calls itself.", "pub fn Logo.name(l: Logo) -> str {"]
    out += ends([f'        .{n} => "{said}"' for n, said, *_ in LOGOS])
    out += ["", "/// What people call it, in small letters.", "priv fn logo_words(l: Logo) -> str {"]
    out += ends([f'        .{n} => " {" ".join(dict.fromkeys([said.lower().replace(" ", "")] + (more[0].split() if more else [])))} "' for n, said, *more in LOGOS])
    out += ["", "fn Logo.ix(l: Logo) -> u64 {"] + ends([f"        .{n} => {i}" for i, n in enumerate(names)])
    out += icons.table("LOGO_FIRST", "u32", [str(v) for v in first], "The first layer of each logo, and at the end how many there are.")
    out += icons.table("LOGO_INKS", "u32", inks, "The colour of each layer in a dark and in a light window.")
    out += icons.table("LOGO_STARTS", "u32", [str(v) for s in starts for v in s], "Where each layer starts, as in `ICON_STARTS`.")
    out += icons.table("LOGO_CORNERS", "u16", corners, "x and y in hundredths of a point, in a square of 24.")
    out += icons.table("LOGO_FACES", "u32", faces, "As in `ICON_FACES`.")
    (HERE.parent / "ichor" / "foundations" / "logos.blood").write_text("\n".join(out) + "\n")
    print(len(names), "logos,", len(starts) - 1, "layers,", len(corners) // 2, "corners,", len(faces), "triangles")


def show(drawn, look):
    out, rows = [], (len(drawn) + 8) // 9 * 110
    for t, page in enumerate(("1f1f1f", "ffffff")):
        out.append(f'<rect y="{t * rows}" width="1080" height="{rows}" fill="#{page}"/>')
        for i, (n, ls) in enumerate(drawn.items()):
            body = "".join('<path fill="#%s" fill-rule="evenodd" d="%s"/>' % (c[t], "".join("M" + "L".join(f"{a} {b}" for a, b in r) + "Z" for r in piece)) for piece, c in ls)
            x, y = i % 9 * 120, i // 9 * 110 + t * rows
            out.append(f'<g transform="translate({x + 8},{y + 8}) scale(2.6)">{body}</g><g transform="translate({x + 82},{y + 28}) scale(.6667)">{body}</g><text x="{x + 8}" y="{y + 86}" font-size="11" fill="#888">{n} {len(ls)}</text>')
    pathlib.Path(look).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{rows * 2}" font-family="Helvetica">{"".join(out)}</svg>')


if __name__ == "__main__":
    main(*sys.argv[1:])
