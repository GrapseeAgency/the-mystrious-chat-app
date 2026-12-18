import SwiftUI
import ImageIO

/// Two transparent offline plates, layered underneath native letter controls.
@MainActor
struct ExplosiveTypeLock: View {
    let strokeAt: TimeInterval?
    let mayMove: Bool
    @State private var plates: Plates?
    @State private var liveStroke: TimeInterval?

    private struct Plates: @unchecked Sendable {
        let base: CGImage
        let rest: CGImage
        let stroke: [CGImage]
    }
    // Bundle-only art, never message/body data. Serial actor bounds decode and caches one copy.
    private actor Studio {
        static let shared = Studio()
        private var still: Plates?
        private var moving: Plates?
        func load(motion: Bool) -> Plates? {
            if let prior = motion ? moving : still { return prior }
            func image(_ name: String, width: Int, height: Int) -> CGImage? {
                guard let url = Bundle.main.url(forResource: "explosive-lock-" + name, withExtension: "png"),
                      let src = CGImageSourceCreateWithURL(url as CFURL, nil),
                      let bitmap = CGImageSourceCreateImageAtIndex(src, 0, [kCGImageSourceShouldCacheImmediately:true] as CFDictionary),
                      bitmap.width == width, bitmap.height == height else { return nil }
                return bitmap
            }
            let base = still?.base ?? image("base", width:144, height:120)
            let rest = still?.rest ?? image("rest", width:144, height:120)
            guard let base, let rest else { return nil }
            let fixed = Plates(base:base,rest:rest,stroke:[])
            still = fixed
            guard motion, let atlas = image("stroke", width:864, height:240) else { return fixed }
            var frames: [CGImage] = []
            frames.reserveCapacity(12)
            for index in 0..<12 {
                let x = CGFloat((index % 6) * 144)
                let y = CGFloat((index / 6) * 120)
                let bounds = CGRect(x: x, y: y, width: 144, height: 120)
                guard let frame = atlas.cropping(to: bounds) else { return fixed }
                frames.append(frame)
            }
            let complete = Plates(base:base,rest:rest,stroke:frames)
            moving = complete; return complete
        }
    }

    var body: some View {
        ZStack {
            if let plates {
                layer(plates.base)
                if let t = liveStroke, t == strokeAt, mayMove, plates.stroke.count == 12 {
                    TimelineView(.animation(minimumInterval: 1.0/30)) { _ in
                        let age = ProcessInfo.processInfo.systemUptime - t
                        if age >= 0, age < 0.36 {
                            layer(plates.stroke[min(11, Int(age/0.03))])
                        } else { layer(plates.rest) }
                    }
                } else { layer(plates.rest) }
            }
        }
        .frame(width:38,height:32)
        .allowsHitTesting(false).accessibilityHidden(true)
        .task(id:mayMove) {
            let loaded = await Studio.shared.load(motion:mayMove)
            if !Task.isCancelled { plates = loaded }
        }
        .task(id:mayMove ? strokeAt : nil) {
            liveStroke=nil
            guard mayMove, let start=strokeAt else {return}
            let remaining=0.36-(ProcessInfo.processInfo.systemUptime-start)
            guard remaining > 0, remaining <= 0.36 else {return}
            liveStroke=start
            do {try await Task.sleep(for:.seconds(remaining))} catch {return}
            if liveStroke == start {liveStroke=nil}
        }
    }
    private func layer(_ image:CGImage)->some View {
        Image(decorative:image,scale:1).resizable().interpolation(.high).scaledToFit()
    }
}
