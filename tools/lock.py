#!/usr/bin/env python3
"""Proves the lock: an app that tries to leave the system does not compile.

Builds a throwaway app against this library. Every attempt below has to be refused, and the plain
page beside them has to pass. Run from anywhere: python3 tools/lock.py
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ATTEMPTS = {
    "a_gap_of_its_own": 'fluid.row(mut v, "r", fluid.Flow { gap: 13.0 }) { mut v => fluid.space(mut v) }',
    "a_step_that_is_not_there": 'fluid.row(mut v, "r", fluid.Flow { gap: .Huge }) { mut v => fluid.space(mut v) }',
    "a_width_in_points": 'fluid.row(mut v, "r", fluid.Flow { w: 317.0 }) { mut v => fluid.space(mut v) }',
    "a_type_size": 'fluid.text(mut v, "t", "Hello", 15.0)',
    "a_text_colour": 'fluid.text(mut v, "t", "Hello", .Body, .Normal, ui.Color.from_rgb(0xff00ff, 1.0))',
    "an_icon_by_name": 'fluid.icon_button(mut v, "i", "Bolt", "bolt.fill", fluid.ButtonSpec {}, .Tap)',
    "an_icon_that_is_not_there": 'fluid.icon_button(mut v, "i", "Bolt", .Bolt, fluid.ButtonSpec {}, .Tap)',
    "a_button_colour": 'fluid.button(mut v, "b", "Go", .None, fluid.ButtonSpec { bg: 0xff00ff }, .Tap)',
    "a_button_radius": 'fluid.button(mut v, "b", "Go", .None, fluid.ButtonSpec { radius: 9.0 }, .Tap)',
    "the_engine_under_the_page": 'v.v.rect("r", ui.Box {})',
    "the_engine_through_the_page": 'v.rect("r", ui.Box {})',
    "the_library_s_own_boxes": 'fluid.raw_rect(mut v, "r", ui.Box {})',
    "a_style": 'let _ = fluid.raw_style(mut v, ui.Style { radius: 9.0 })',
    "text_in_any_ink": 'fluid.draw_text(mut v, "t", "Hello", .Body, .Normal, ui.Color.clear(), fluid.Look.new(.Dark))',
    "another_look_for_a_part": 'fluid.raw_with(mut v, fluid.Look.new(.Dark).raise(5)) { _v => }',
    "a_look_by_hand": 'let _ = fluid.Look { level: 7 }',
    "another_look_on_the_page": 'v.look = fluid.Look.new(.Light)',
    "a_wider_page": 'v.room = 2000.0',
    "a_spring": 'fluid.glide(mut v, "g", true, ui.Rect.zero(), 9.0, ui.Color.clear(), fluid.FAST)',
    "the_sky_behind_a_page": 'fluid.draw_sky(mut v, "s", 800.0, 600.0)',
    "the_sky_as_a_card": 'fluid.card(mut v, "s", .Md, .Sky) { _v => }',
    "a_surface_of_its_own": 'fluid.floating(mut v, fluid.FloatSpec { width: 99.0, radius: 9.0, grow: 1.0 }, fluid.Look.new(.Dark)) { _v => }',
}
FINE = 'fluid.row(mut v, "r", fluid.Flow { gap: .Md }) { mut v => fluid.button(mut v, "b", "Go", .Some(.Add), fluid.ButtonSpec { kind: .Primary }, .Tap) }'

PACKAGE = """Package {
    name: "app"
    version: "0.1.0"
    entry: "app.main"
    ffi: Ffi { symbols: [] }
    deps: [Dep { name: "fluid", allow_ffi: true }]
}
"""
APP = """namespace app

@derive(Eq)
enum Msg { Tap }

struct State { taps: u64 = 0 }

impl fluid.App<Msg> for State {
    fn draw(_s: State, mut v: fluid.Page<Msg>) { fine(mut v) }
    fn on(mut s: State, _msg: Msg, mut _cmds: fluid.Cmds<Msg>) { s.taps += 1 }
    fn writings(mut _s: State, _each: |mut fluid.Writing| -> ()) {}
}

pub fn main() -> u8 { provide { ui.WindowHost, fluid.SystemTheme } { fluid.run<State, Msg>("App", State {}) } }

"""


def check(root, bodies):
    source = APP + "".join(f"fn {name}(mut v: fluid.Page<Msg>) {{ {body} }}\n" for name, body in bodies.items())
    (root / "app" / "app.blood").write_text(source)
    r = subprocess.run(["blood", "check", "--all-errors"], cwd=root, capture_output=True, text=True, timeout=100)
    return r.returncode, r.stdout + r.stderr


def main():
    library = pathlib.Path(__file__).resolve().parent.parent / "fluid"
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        shutil.copytree(library, root / "fluid", ignore=shutil.ignore_patterns(".blood", "*_tests.blood"))
        (root / "app").mkdir()
        (root / "app" / "package.blood").write_text(PACKAGE)
        (root / "workspace.blood").write_text('Workspace { members: ["fluid", "app"] }\n')
        subprocess.run(["blood", "pkg", "lock"], cwd=root, capture_output=True, timeout=100)
        code, out = check(root, {"fine": FINE})
        if code != 0:
            sys.exit(f"The plain page does not compile, so this proves nothing:\n{out}")
        # One at a time: an error in one attempt can hide the next.
        open_doors = []
        for name, body in ATTEMPTS.items():
            code, out = check(root, {"fine": FINE, name: body})
            reason = re.search(r"rejected (\w+)", out)
            if code == 0 or not reason:
                open_doors.append(name)
            print(f"{'refused' if code else 'COMPILES'}  {name}  {reason.group(1) if reason else ''}")
    print(f"{len(ATTEMPTS) - len(open_doors)} of {len(ATTEMPTS)} attempts refused")
    sys.exit(1 if open_doors else 0)


main()
