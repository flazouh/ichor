// The shape maths of `tools/icons.py`: reads the parts of each icon and writes the outlines of one
// filled shape. CoreGraphics does the unions, the cuts and the widening of lines.
//
//   icon NAME     starts an icon
//   part KIND     body: filled. over: filled, on top of the bodies with a gap around it. hole: cut out
//                 of the bodies. cut: a line, cut where it crosses a body and drawn where it does
//                 not. under: filled, and not widened. thick: a wide line, part of the bodies. apart: a line with a gap around it. line: a line, always drawn.
//   M x y / L x y / C x y x y x y
import CoreGraphics
import Foundation

let THICK = 2.7, EDGE = 1.5, CUT = 1.6, LINE = 1.9, GAP = 1.25, TOLERANCE = 0.06

func wide(_ p: CGPath, _ w: Double) -> CGPath { p.copy(strokingWithWidth: w, lineCap: .round, lineJoin: .round, miterLimit: 4).normalized() }

struct Part { var kind: String; var path = CGMutablePath() }

func finish(_ name: String, _ parts: [Part]) {
    let none = CGPath(rect: .null, transform: nil) as CGPath
    var body = none, cut = none, lines = none, room = none, top = none, drawn = none
    for p in parts where p.kind == "body" { body = body.union(p.path.normalized()).union(wide(p.path, EDGE)) }
    for p in parts where p.kind == "under" { body = body.union(p.path.normalized()) }
    for p in parts where p.kind == "thick" { body = body.union(wide(p.path, THICK)) }
    let solid = parts.contains { $0.kind == "body" || $0.kind == "thick" || $0.kind == "over" }
    for p in parts {
        switch p.kind {
        case "hole": cut = cut.union(p.path.normalized())
        case "cut": cut = cut.union(wide(p.path, CUT)); lines = lines.union(wide(p.path, solid ? CUT : LINE))
        case "over":
            room = room.union(p.path.normalized()).union(wide(p.path, EDGE + GAP * 2))
            top = top.union(p.path.normalized()).union(wide(p.path, EDGE))
        case "apart": room = room.union(wide(p.path, CUT + GAP * 2)); top = top.union(wide(p.path, CUT))
        case "line": drawn = drawn.union(wide(p.path, solid ? CUT : LINE))
        default: break
        }
    }
    let shape = body.subtracting(cut).union(lines.subtracting(body)).subtracting(room).union(top).union(drawn)
    print("icon \(name)")
    var last = CGPoint.zero
    shape.flattened(threshold: TOLERANCE).applyWithBlock { e in
        let q = e.pointee
        switch q.type {
        case .moveToPoint: last = q.points[0]; print("ring\n\(last.x) \(last.y)")
        case .addLineToPoint: last = q.points[0]; print("\(last.x) \(last.y)")
        default: break
        }
    }
}

var name = "", parts: [Part] = []
while let l = readLine() {
    let w = l.split(separator: " ").map(String.init)
    let n = w.dropFirst().compactMap(Double.init)
    switch w[0] {
    case "icon": if !name.isEmpty { finish(name, parts) }; name = w[1]; parts = []
    case "part": parts.append(Part(kind: w[1]))
    case "M": parts[parts.count - 1].path.move(to: CGPoint(x: n[0], y: n[1]))
    case "L": parts[parts.count - 1].path.addLine(to: CGPoint(x: n[0], y: n[1]))
    case "C": parts[parts.count - 1].path.addCurve(to: CGPoint(x: n[4], y: n[5]), control1: CGPoint(x: n[0], y: n[1]), control2: CGPoint(x: n[2], y: n[3]))
    default: break
    }
}
finish(name, parts)
