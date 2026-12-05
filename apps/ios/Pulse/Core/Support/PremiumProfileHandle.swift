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
