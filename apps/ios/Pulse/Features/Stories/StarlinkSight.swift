import SwiftUI

// A transparent drawing plate that only consumes geometry already on the active, authorized page.
// No media, story actions, timers outside the selected cue, or external resources.
enum StarlinkSightInk {
    static let paper = Color(red: 1, green: 241.0 / 255, blue: 207.0 / 255)
    static let shadow = Color(red: 16.0 / 255, green: 23.0 / 255, blue: 34.0 / 255)
    static let copper = Color(red: 244.0 / 255, green: 182.0 / 255, blue: 121.0 / 255)

    static func engrave(_ route: [String], points: [String: CGPoint], raised: Bool, into context: GraphicsContext) {
        guard route.count > 1 else { return }
        var outline = Path()
        for (i, id) in route.enumerated() {
            guard let p = points[id] else { return }
            if i == 0 { outline.move(to: p) } else { outline.addLine(to: p) }
        }
        context.stroke(outline, with: .color(shadow), style: StrokeStyle(lineWidth: 5, lineCap: .round, lineJoin: .round))
        context.stroke(outline, with: .color(raised ? .white : paper),
                       style: StrokeStyle(lineWidth: 2, lineCap: .round, lineJoin: .round))
    }

    static func drawJaws(at here: CGPoint, scale q: CGFloat, raised: Bool, glint: Double, into context: GraphicsContext) {
        var jaws = Path(), pins = Path()
        for hand in [CGFloat(-1), CGFloat(1)] {
            func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: here.x + hand*x*q, y: here.y + y*q) }
            jaws.move(to: pt(7,-9)); jaws.addLine(to: pt(10,-9))
            jaws.addQuadCurve(to: pt(14,-5), control: pt(14,-9)); jaws.addLine(to: pt(14,5))
            jaws.addQuadCurve(to: pt(10,9), control: pt(14,9)); jaws.addLine(to: pt(7,9))
            jaws.move(to: pt(14,0)); jaws.addLine(to: pt(17,0))
            pins.move(to: pt(14,-3)); pins.addLine(to: pt(14,3))
        }
        context.stroke(jaws, with: .color(StarlinkSightInk.shadow), style: StrokeStyle(lineWidth: 4, lineCap: .round))
        context.stroke(jaws, with: .color(raised ? .white : StarlinkSightInk.copper),
                       style: StrokeStyle(lineWidth: 1.6, lineCap: .round))
        if !raised && glint > 0.01 {
            context.stroke(pins, with: .color(StarlinkSightInk.paper.opacity(glint)), style: StrokeStyle(lineWidth: 1.8, lineCap: .round))
        }
    }
}

struct StarlinkSightPlate: View {
    let chart: StarMapLayout.Chart
    let focus: String
    let route: [String]
    let started: ContinuousClock.Instant?
    let gentle: Bool
    let raised: Bool

    var body: some View {
        Group {
            if let started {
                TimelineView(.animation(minimumInterval: 1.0 / 30.0)) { _ in
                    let d = started.duration(to: ContinuousClock().now).components
                    let elapsed = Double(d.seconds) + Double(d.attoseconds) / 1e18
                    artwork(min(1, max(0, elapsed / (gentle ? 0.40 : 1.56))))
                }
            } else {
                artwork(1)
            }
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }

    private func artwork(_ t: Double) -> some View {
        Canvas { context, size in
            guard let selected = chart.points[focus] else { return }
            let scale = min(size.width, size.height) * 0.45 / 1000
            func location(_ p: StarMapLayout.Point) -> CGPoint {
                CGPoint(x: size.width * 0.5 + CGFloat(p.x) * scale, y: size.height * 0.5 + CGFloat(p.y) * scale)
            }
            let here = location(selected)
            if !gentle && !raised && started != nil && t < 0.57 && route.count >= 2 {
                let f = t / 0.57 * Double(route.count - 1)
                let segment = min(route.count - 2, max(0, Int(f)))
                if let a = chart.points[route[segment]], let b = chart.points[route[segment + 1]] {
                    let start = location(a), end = location(b)
                    let m = CGFloat(min(1, max(0, f - Double(segment))))
                    let p = CGPoint(x: start.x + (end.x - start.x) * m, y: start.y + (end.y - start.y) * m)
                    for (r, ink) in [(CGFloat(3.5), StarlinkSightInk.shadow), (CGFloat(1.9), StarlinkSightInk.paper)] {
                        context.fill(Path(ellipseIn: CGRect(x: p.x-r, y: p.y-r, width: r*2, height: r*2)), with: .color(ink))
                    }
                }
            }
            let q: CGFloat = selected == StarMapLayout.Point(0, 0) ? 1.26 : 1
            let glint = gentle ? 0.28 * sin(.pi * t) : sin(.pi * min(1, max(0, (t - 0.57) / 0.43)))
            StarlinkSightInk.drawJaws(at: here, scale: q, raised: raised, glint: glint, into: context)
        }
    }
}

/// A sight rather than a stock sparkles symbol; its central star implies no particular network.
struct StarlinkEntryMark: View {
    @Environment(\.pulseRaisedContrast) private var appRaised
    @Environment(\.colorSchemeContrast) private var contrast
    var body: some View {
        Canvas { context, size in
            let here = CGPoint(x: size.width / 2, y: size.height / 2)
            let raised = appRaised || contrast == .increased
            func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: here.x + x, y: here.y + y) }
            var gem = Path()
            gem.move(to: pt(0,-5)); gem.addQuadCurve(to: pt(5,0), control: pt(1,-1))
            gem.addQuadCurve(to: pt(0,5), control: pt(1,1))
            gem.addQuadCurve(to: pt(-5,0), control: pt(-1,1))
            gem.addQuadCurve(to: pt(0,-5), control: pt(-1,-1)); gem.closeSubpath()
            context.stroke(gem, with: .color(StarlinkSightInk.shadow), lineWidth: 3)
            context.fill(gem, with: .color(raised ? .white : StarlinkSightInk.paper))
            StarlinkSightInk.drawJaws(at: here, scale: 0.58, raised: raised, glint: 0, into: context)
        }
        .accessibilityHidden(true)
    }
}
