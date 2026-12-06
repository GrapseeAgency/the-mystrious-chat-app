import SwiftUI

/// One brief light pass. No reusable premium animations in the chat roster,
/// directory, notifications or any anonymous attribution.
struct PremiumProfileHandle:View{
    let text:String
    let enabled:Bool
    let tint:Color
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced=false
    @State private var shine=0.0
    @State private var played=false

    var body:some View{
        let allowed=enabled && !systemReduced && !appReduced && intensity != .still && phase == .active
        Text(text).foregroundStyle(tint)
            .overlay{
                Text(text).foregroundStyle(Color.white.opacity(allowed ? shine:0))
                    .accessibilityHidden(true).allowsHitTesting(false)
            }
            .task(id:"\(text)|\(allowed)|\(enabled)"){
                if !enabled{played=false}
                guard allowed,!played else{shine=0;return}
                played=true
                withAnimation(.easeOut(duration:0.30)){shine=intensity == .gentle ? 0.24 : 0.52}
                do{try await Task.sleep(nanoseconds:300_000_000)}catch{shine=0;return}
                withAnimation(.easeOut(duration:0.70)){shine=0}
            }
    }
}

struct ProfileStatusMotion: ViewModifier {
    let effect: String?
    let tint: Color
    let glyph: String?
    let text: String?
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var played: ContentStamp?
    @State private var startedAt: ContinuousClock.Instant?

    private struct ContentStamp: Equatable {
        let effect: String?
        let glyph: String?
        let text: String?
    }

    private struct Cue: Equatable {
        let stamp: ContentStamp
        let allowed: Bool
        let gentle: Bool
    }

    func body(content: Content) -> some View {
        let active = effect == "glimmer" || effect == "bloom"
        let allowed = active && !systemReduced && !appReduced && intensity != .still && phase == .active
        let bloom = effect == "bloom"
        let gentle = intensity == .gentle
        let duration = Duration.milliseconds(gentle ? 500 : bloom ? 920 : 760)
        let stamp = ContentStamp(effect: effect, glyph: glyph, text: text)
        let cue = Cue(stamp: stamp, allowed: allowed, gentle: gentle)
        content
            .padding(.bottom, 4)
            .overlay(alignment: .bottom) {
                if allowed, played == stamp, let start = startedAt {
                    TimelineView(.animation(minimumInterval: 1.0 / 30)) { _ in
                        let t = min(1, max(0, start.duration(to: ContinuousClock().now) / duration))
                        Canvas { context, size in
                            let y = size.height / 2
                            let progress = CGFloat(t)
                            let center = size.width * (bloom ? 0.5 : 0.08 + 0.84 * progress)
                            let reach = min(size.width * 0.42, bloom ? 72 : 30)
                            let envelope = 1 - abs(t * 2 - 1)
                            let ink = tint.opacity(envelope * (gentle ? 0.45 : 0.82))
                            var rule = Path()
                            for side in [CGFloat(-1), 1] {
                                let end = min(size.width, max(0, center + side * reach * (bloom ? 0.26 + 0.74 * progress : 1)))
                                let bow = gentle ? 0 : size.height * 0.45 * (side < 0 ? 1 : -1)
                                rule.move(to: CGPoint(x: center, y: y))
                                rule.addQuadCurve(to: CGPoint(x: end, y: y), control: CGPoint(x: (center + end) / 2, y: y + bow))
                            }
                            context.stroke(rule, with: .color(ink), style: StrokeStyle(lineWidth: 0.8, lineCap: .round))
                            if !gentle {
                                let tip = min(min(1.8, size.height / 2), min(center, size.width - center))
                                var facet = Path()
                                facet.move(to: CGPoint(x: center, y: y - tip))
                                facet.addLine(to: CGPoint(x: center + tip, y: y))
                                facet.addLine(to: CGPoint(x: center, y: y + tip))
                                facet.addLine(to: CGPoint(x: center - tip, y: y))
                                facet.closeSubpath()
                                context.fill(facet, with: .color(ink))
                            }
                        }
                    }
                    .frame(height: 4)
                    .accessibilityHidden(true)
                    .allowsHitTesting(false)
                }
            }
            .task(id: cue) {
                guard !Task.isCancelled else { return }
                startedAt = nil
                let fresh = played != cue.stamp
                played = cue.stamp
                guard cue.allowed, fresh else { return }
                let time = ContinuousClock().now
                startedAt = time
                do { try await Task.sleep(for: duration) } catch { return }
                if !Task.isCancelled, startedAt == time { startedAt = nil }
            }
    }
}
