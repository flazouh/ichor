// The shape maths of `tools/logos.py`: CoreGraphics turns the fills and lines of a logo into the
// outlines of filled shapes, and cuts them to a box where one is given.
//
//   shape RULE FILL STROKE X Y W H   starts a shape. RULE: nonzero or evenodd. FILL: 1 or 0. STROKE: a width, or 0.
//   M x y / L x y / C x y x y x y
import CoreGraphics
import Foundation

let TOLERANCE = 0.03

func finish(_ w: [String], _ path: CGPath) {
    let n = w.dropFirst().map { Double($0) ?? 0 }
    var shape = CGPath(rect: .null, transform: nil) as CGPath
    if n[1] > 0 { shape = path.normalized(using: w[1] == "evenodd" ? .evenOdd : .winding) }
    if n[2] > 0 { shape = shape.union(path.copy(strokingWithWidth: n[2], lineCap: .butt, lineJoin: .miter, miterLimit: 4).normalized()) }
    if n[5] > 0 { shape = shape.intersection(CGPath(rect: CGRect(x: n[3], y: n[4], width: n[5], height: n[6]), transform: nil)) }
    print("shape")
    shape.flattened(threshold: TOLERANCE).applyWithBlock { e in
        let q = e.pointee
        switch q.type {
        case .moveToPoint: print("ring\n\(q.points[0].x) \(q.points[0].y)")
        case .addLineToPoint: print("\(q.points[0].x) \(q.points[0].y)")
        default: break
        }
    }
}

var head: [String] = [], path = CGMutablePath()
while let l = readLine() {
    let w = l.split(separator: " ").map(String.init)
    let n = w.dropFirst().compactMap(Double.init)
    switch w[0] {
    case "shape": if !head.isEmpty { finish(head, path) }; head = w; path = CGMutablePath()
    case "M": path.move(to: CGPoint(x: n[0], y: n[1]))
    case "L": path.addLine(to: CGPoint(x: n[0], y: n[1]))
    case "C": path.addCurve(to: CGPoint(x: n[4], y: n[5]), control1: CGPoint(x: n[0], y: n[1]), control2: CGPoint(x: n[2], y: n[3]))
    default: break
    }
}
if !head.isEmpty { finish(head, path) }
