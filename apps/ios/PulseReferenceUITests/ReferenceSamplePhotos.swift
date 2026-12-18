import UIKit

/// Original synthetic imagery. It ships in neither the app nor its asset
/// catalogue. Repeatable, distinguishable JPEG inputs exercise the complete
/// native media decode/display path without copying anyone's photographs.
@MainActor
enum ReferenceSamplePhotos {
    private struct RNG {
        var state: UInt64
        mutating func next() -> CGFloat {
            state = state &* 6_364_136_223_846_793_005 &+ 1
            return CGFloat(state >> 40) / CGFloat(1 << 24)
        }
    }

    static func jpeg(_ index: Int) -> Data? {
        let isPortrait = index > 4
        let size = isPortrait ? CGSize(width: 132, height: 162) : CGSize(width: 286, height: 240)
        let format = UIGraphicsImageRendererFormat()
        format.scale = 1
        format.opaque = true
        let renderer = UIGraphicsImageRenderer(size: size, format: format)
        return renderer.jpegData(withCompressionQuality: 0.70) { canvas in
            let context = canvas.cgContext
            var rng = RNG(state: UInt64(index * 31 + 5))
            if isPortrait { portrait(index - 5, size, context, rng: &rng) }
            else { landscape(index - 1, size, context, rng: &rng) }
            for _ in 0..<1200 {
                let x = rng.next() * size.width, y = rng.next() * size.height
                let a = rng.next() * 0.11
                context.setFillColor(UIColor(white: rng.next() > 0.48 ? 1 : 0, alpha: a).cgColor)
                context.fill(CGRect(x: x, y: y, width: 1, height: 1))
            }
        }
    }

    private static func color(_ rgb: UInt32, alpha: CGFloat = 1) -> UIColor {
        UIColor(red: CGFloat((rgb >> 16) & 255) / 255,
                green: CGFloat((rgb >> 8) & 255) / 255,
                blue: CGFloat(rgb & 255) / 255, alpha: alpha)
    }

    private static func gradient(_ context: CGContext, _ colors: [UInt32], _ start: CGPoint, _ end: CGPoint) {
        guard let ramp = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(),
                                    colors: colors.map { color($0).cgColor } as CFArray, locations: nil) else { return }
        context.drawLinearGradient(ramp, start: start, end: end, options: [.drawsBeforeStartLocation, .drawsAfterEndLocation])
    }

    private static func ellipse(_ context: CGContext, _ x: CGFloat, _ y: CGFloat,
                                _ width: CGFloat, _ height: CGFloat, _ rgb: UInt32, alpha: CGFloat = 1) {
        context.setFillColor(color(rgb, alpha: alpha).cgColor)
        context.fillEllipse(in: CGRect(x: x, y: y, width: width, height: height))
    }

    private static func polygon(_ context: CGContext, _ points: [CGPoint], _ rgb: UInt32, alpha: CGFloat = 1) {
        guard let first = points.first else { return }
        context.beginPath()
        context.move(to: first)
        context.addLines(between: Array(points.dropFirst()))
        context.closePath()
        context.setFillColor(color(rgb, alpha: alpha).cgColor)
        context.fillPath()
    }

    private static let land: [[UInt32]] = [
        [0x344958, 0xB27669, 0xFFBC83, 0x4F5352, 0x293839, 0x211D20],
        [0x12283F, 0x547B9A, 0xA5CBD1, 0x486671, 0x253B51, 0x152632],
        [0x6B4335, 0xC27353, 0xF0B45E, 0x9D603B, 0x613A31, 0x2D1E25],
        [0x392E48, 0x7A4C6C, 0xF19585, 0x524458, 0x302D4A, 0x202238]
    ]

    private static func landscape(_ index: Int, _ size: CGSize, _ ctx: CGContext, rng: inout RNG) {
        let p = land[index], w = size.width, h = size.height
        gradient(ctx, Array(p.prefix(3)), .zero, CGPoint(x: 0, y: h * 0.65))
        let sunX = w * [0.69, 0.24, 0.60, 0.77][index]
        let sunY = h * [0.34, 0.27, 0.43, 0.37][index]
        for layer in stride(from: 14, through: 0, by: -1) {
            let radius = CGFloat(layer + 7) * 2.2
            ellipse(ctx, sunX - radius, sunY - radius, radius * 2, radius * 2,
                index == 1 ? 0xE1E5DA : 0xFFDBA7, alpha: layer <= 2 ? 0.70 : 0.045)
        }
        for band in 0..<3 {
            let baseline = h * (0.61 + CGFloat(band) * 0.106)
            var points = [CGPoint(x: -5, y: baseline)]
            for step in 0...33 {
                let x = w * CGFloat(step) / 32
                let wave = sin(CGFloat(step) * 0.42 + CGFloat(index + band) * 1.3) * (13 + CGFloat(band) * 3)
                points.append(CGPoint(x: x, y: baseline + wave - rng.next() * (17 - CGFloat(band) * 3)))
            }
            points += [CGPoint(x: w + 5, y: h + 4), CGPoint(x: -5, y: h + 4)]
            polygon(ctx, points, p[3 + band])
        }
        if index == 1 || index == 3 {
            for n in 0..<66 {
                let y = h * 0.79 + CGFloat(n) * 0.68, length = 8 + rng.next() * 54
                let x = sunX - length * 0.5 + (rng.next() - 0.5) * 44
                ctx.setFillColor(color(p[2], alpha: 0.08 + rng.next() * 0.23).cgColor)
                ctx.fill(CGRect(x: x, y: y, width: length, height: 0.7))
            }
        } else {
            for _ in 0..<115 {
                let x = rng.next() * w, y = h * (0.86 + rng.next() * 0.155)
                let tall = 5 + rng.next() * 34
                polygon(ctx, [CGPoint(x: x - tall * 0.18, y: y), CGPoint(x: x + tall * 0.17, y: y),
                              CGPoint(x: x - tall * 0.07, y: y - tall)], p[5], alpha: 0.36 + rng.next() * 0.5)
            }
        }
    }

    private static let portraits: [[UInt32]] = [
        [0x2C272E, 0x99634D, 0xC78667, 0x4C2527, 0x2D1A19, 0x606059],
        [0x231D21, 0xBD764B, 0xD69D75, 0x6F3654, 0x1C171D, 0x5B5F55],
        [0x2D3843, 0x9B6B65, 0x945941, 0x2E457A, 0x221924, 0x64674E],
        [0x2A2436, 0x94554F, 0xD6A478, 0x923D36, 0x1F2024, 0x7C695B],
        [0x1D3738, 0xAB8F62, 0xA46852, 0x4F593E, 0x332724, 0x68574F],
        [0x1D252E, 0x777887, 0xD39B79, 0x343648, 0x1B1716, 0x82685C]
    ]

    private static func portrait(_ index: Int, _ size: CGSize, _ ctx: CGContext, rng: inout RNG) {
        let p = portraits[index], w = size.width, h = size.height
        gradient(ctx, [p[0], p[1], p[0]], .zero, CGPoint(x: w, y: h))
        for _ in 0..<36 {
            let r = 3 + rng.next() * 27, x = rng.next() * w, y = rng.next() * h
            ellipse(ctx, x - r, y - r, r * 2, r * 2, p[2], alpha: 0.04 + rng.next() * 0.09)
        }
        let cx = w * (0.50 + CGFloat(index % 3 - 1) * 0.03)
        let cy = h * 0.44
        ellipse(ctx, cx - 54, cy + 33, 108, 92, p[3])
        ellipse(ctx, cx - 38, cy - 47, 75, index.isMultiple(of: 2) ? 96 : 109, p[4])
        ellipse(ctx, cx - 13, cy + 21, 26, 29, p[2])
        ellipse(ctx, cx - 28, cy - 30, 56, 69, p[2])
        ellipse(ctx, cx - 23, cy - 26, 45, 59, 0xFFD8B4, alpha: 0.11)
        ellipse(ctx, cx - 29, cy - 42, 59, 19, p[4])
        for _ in 0..<22 {
            let x = cx - 28 + rng.next() * 53, y = cy - 36 + rng.next() * 7
            ellipse(ctx, x, y, 7, 12, p[4], alpha: 0.53 + rng.next() * 0.4)
        }
        for offset in [-12.0, 12.0] as [CGFloat] {
            ellipse(ctx, cx + offset - 4, cy - 8, 8, 1.8, p[4], alpha: 0.70)
            ellipse(ctx, cx + offset - 2.5, cy - 3, 5, 3.4, p[4], alpha: 0.92)
            ellipse(ctx, cx + offset - 1.6, cy - 3.1, 1.4, 1.4, 0xF1DDCD, alpha: 0.70)
        }
        ellipse(ctx, cx - 2, cy + 6, 5, 6, p[5], alpha: 0.50)
        ellipse(ctx, cx - 7, cy + 19, 14, 3, p[5], alpha: 0.80)
        ellipse(ctx, cx - 5, cy + 19, 10, 1.1, 0xE3B8A2, alpha: 0.66)
    }
}
