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
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var played: String?
    @State private var startedAt: Date?

    func body(content: Content) -> some View {
        let active = effect == "glimmer" || effect == "bloom"
        let allowed = active && !systemReduced && !appReduced && intensity != .still && phase == .active
        content
            .padding(.bottom, 3)
            .overlay(alignment: .bottom) {
                if allowed, played == effect, let start = startedAt {
                    TimelineView(.animation) { context in
                        GeometryReader { geometry in
                            let bloom = effect == "bloom"
                            let duration = bloom ? 0.9 : 0.78
                            let t = min(1, max(0, context.date.timeIntervalSince(start) / duration))
                            let width = geometry.size.width * CGFloat(bloom ? 0.22 + 0.58 * t : 0.36)
                            let center = geometry.size.width * CGFloat(bloom ? 0.5 : t)
                            let ink = tint.opacity(sin(t * .pi) * (intensity == .gentle ? 0.34 : 0.62))
                            LinearGradient(colors: [.clear, ink, .clear], startPoint: .leading, endPoint: .trailing)
                                .frame(width: width, height: 1.25)
                                .offset(x: center - width / 2)
                        }
                        .clipped()
                    }
                    .frame(height: 1.25)
                    .accessibilityHidden(true)
                    .allowsHitTesting(false)
                }
            }
            .task(id: "\(effect ?? "")|\(allowed)") {
                startedAt = nil
                if effect == "still" { played = nil }
                guard allowed, played != effect else { return }
                played = effect
                startedAt = Date()
                do { try await Task.sleep(for: .milliseconds(effect == "bloom" ? 900 : 780)) }
                catch { return }
                startedAt = nil
            }
    }
}
