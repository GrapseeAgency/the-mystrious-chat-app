import SwiftUI

struct VideoStoryStickerArtwork: View {
    let sticker: String?

    var body: some View {
        if let sticker, ["star", "heart", "moon"].contains(sticker) {
            Canvas { context, size in
                let r = min(size.width, size.height) / 2
                let c = CGPoint(x: size.width / 2, y: size.height / 2)
                func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint { .init(x: c.x + x * r, y: c.y + y * r) }
                context.fill(Path(ellipseIn: CGRect(x: c.x-r, y: c.y-r, width: 2*r, height: 2*r)),
                             with: .color(Color(red: 0.09, green: 0.15, blue: 0.22).opacity(0.87)))
                var p = Path()
                let tint: Color
                switch sticker {
                case "star":
                    tint = Color(red: 1, green: 0.83, blue: 0.49)
                    for i in 0..<10 {
                        let a = 2 * CGFloat.pi * CGFloat(i) / 10 - CGFloat.pi / 2
                        let extent: CGFloat = i.isMultiple(of: 2) ? 0.73 : 0.32
                        let point = pt(cos(a) * extent, sin(a) * extent)
                        if i == 0 { p.move(to: point) } else { p.addLine(to: point) }
                    }
                case "heart":
                    tint = Color(red: 0.94, green: 0.63, blue: 0.68)
                    p.move(to: pt(0, 0.65))
                    p.addCurve(to: pt(-0.34, -0.58), control1: pt(-0.90, -0.05), control2: pt(-0.87, -0.75))
                    p.addCurve(to: pt(0, -0.28), control1: pt(-0.18, -0.56), control2: pt(-0.08, -0.40))
                    p.addCurve(to: pt(0.34, -0.58), control1: pt(0.08, -0.40), control2: pt(0.18, -0.56))
                    p.addCurve(to: pt(0, 0.65), control1: pt(0.87, -0.75), control2: pt(0.90, -0.05))
                default:
                    tint = Color(red: 0.94, green: 0.91, blue: 0.80)
                    p.move(to: pt(0.25, -0.74))
                    p.addCurve(to: pt(-0.12, 0.72), control1: pt(-0.77, -0.83), control2: pt(-0.95, 0.48))
                    p.addCurve(to: pt(0.70, 0.26), control1: pt(0.28, 0.83), control2: pt(0.59, 0.57))
                    p.addCurve(to: pt(0.25, -0.74), control1: pt(-0.04, 0.53), control2: pt(-0.40, -0.24))
                }
                p.closeSubpath()
                context.fill(p, with: .color(tint))
            }
            .accessibilityLabel(Text(sticker.capitalized + " sticker"))
            .allowsHitTesting(false)
        }
    }
}
