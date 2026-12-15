import SwiftUI

/// The conversation and swatch share normalized coordinates. The centre stays calm for text.
struct ChatPaper: View {
    let paper: PulseWallpaper

    var body: some View {
        Canvas { context, size in
            let w = size.width, h = size.height, unit = min(w, h)
            guard unit > 0 else { return }
            switch paper {
            case .forest:
                for side in 0...1 {
                    let ink = side == 0 ? Color(red: 0.137, green: 0.502, blue: 0.392) : Color(red: 0.447, green: 0.596, blue: 0.286)
                    func p(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
                        side == 0 ? CGPoint(x: x * unit, y: y * unit) : CGPoint(x: w - x * unit, y: h - y * unit)
                    }
                    var stem = Path()
                    stem.move(to: p(-0.02, 0.59))
                    stem.addCurve(to: p(0.18, -0.03), control1: p(0.19, 0.32), control2: p(-0.02, 0.26))
                    context.stroke(stem, with: .color(ink.opacity(0.2)), lineWidth: 0.003 * unit)
                    for i in 0..<9 {
                        let t = CGFloat(i + 1) / 10, v = 1 - t
                        let x = -0.02*v*v*v + 0.57*v*v*t - 0.06*v*t*t + 0.18*t*t*t
                        let y = 0.59*v*v*v + 0.96*v*v*t + 0.78*v*t*t - 0.03*t*t*t
                        let reach: CGFloat = (i.isMultiple(of: 2) ? 1 : -1) * (0.075 + 0.021 * CGFloat(i % 4))
                        let start = p(x, y), tip = p(x + reach, y - 0.075)
                        var leaf = Path()
                        leaf.move(to: start)
                        leaf.addQuadCurve(to: tip, control: p(x + reach * 0.16, y - 0.079))
                        leaf.addQuadCurve(to: start, control: p(x + reach * 0.86, y - 0.005))
                        leaf.closeSubpath()
                        context.fill(leaf, with: .color(ink.opacity(0.075 + Double(i % 3) * 0.028)))
                        var vein = Path()
                        vein.move(to: start); vein.addLine(to: tip)
                        context.stroke(vein, with: .color(ink.opacity(0.12)), lineWidth: 0.0015 * unit)
                    }
                }
            case .aurora:
                for i in 0..<3 {
                    let y = (0.11 + 0.055 * CGFloat(i)) * h
                    var band = Path()
                    band.move(to: CGPoint(x: 0, y: y))
                    band.addCurve(to: CGPoint(x: w, y: y + 0.04 * h),
                                  control1: CGPoint(x: 0.38 * w, y: y + 0.21 * h), control2: CGPoint(x: 0.56 * w, y: y - 0.22 * h))
                    band.addLine(to: CGPoint(x: w, y: y + 0.10 * h))
                    band.addCurve(to: CGPoint(x: 0, y: y + 0.02 * h),
                                  control1: CGPoint(x: 0.68 * w, y: y - 0.16 * h), control2: CGPoint(x: 0.38 * w, y: y + 0.23 * h))
                    band.closeSubpath()
                    let gradient = Gradient(colors: [.teal.opacity(0.04), .purple.opacity(0.14), .mint.opacity(0.07)])
                    context.fill(band, with: .linearGradient(gradient, startPoint: .zero, endPoint: CGPoint(x: w, y: 0)))
                }
                for i in 0..<33 {
                    let x = CGFloat((i * 47 + 9) % 103) / 103 * w
                    let y = CGFloat((i * i * 29 + 7) % 109) / 109 * 0.46 * h
                    let r = unit * (0.0022 + 0.0011 * CGFloat(i % 3))
                    context.fill(Path(ellipseIn: CGRect(x: x-r, y: y-r, width: r*2, height: r*2)), with: .color(.indigo.opacity(0.31)))
                }
            case .dusk:
                let sun = CGPoint(x: w * 0.78, y: h * 0.2)
                let halo = unit * 0.25, r = unit * 0.073
                let glow = Gradient(colors: [.orange.opacity(0.28), .clear])
                context.fill(Path(ellipseIn: CGRect(x: sun.x-halo, y: sun.y-halo, width: halo*2, height: halo*2)),
                             with: .radialGradient(glow, center: sun, startRadius: 0, endRadius: halo))
                context.fill(Path(ellipseIn: CGRect(x: sun.x-r, y: sun.y-r, width: r*2, height: r*2)), with: .color(.orange.opacity(0.21)))
                for i in 0..<4 {
                    let y = h - (0.1 + 0.042 * CGFloat(i)) * unit
                    var ridge = Path()
                    ridge.move(to: CGPoint(x: 0, y: y))
                    ridge.addCurve(to: CGPoint(x: w, y: y - unit * 0.035 * CGFloat(i)),
                                   control1: CGPoint(x: 0.2 * w, y: y - unit * 0.21), control2: CGPoint(x: 0.64 * w, y: y + unit * 0.22))
                    ridge.addLine(to: CGPoint(x: w, y: h)); ridge.addLine(to: CGPoint(x: 0, y: h)); ridge.closeSubpath()
                    context.fill(ridge, with: .color(Color(red: 0.603, green: 0.325, blue: 0.431).opacity(0.06)))
                }
            case .mono, .none: break
            }
        }
        .clipped()
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }
}
