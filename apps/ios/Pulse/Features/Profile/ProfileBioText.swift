import SwiftUI

/// The saved style decorates the existing authorized bio; it does not change its audience.
struct ProfileBioText: View {
    let text: String
    let style: String?
    let accent: Color
    let foreground: Color
    var size: Font.TextStyle = .footnote
    var typeface: String? = nil
    var useGradient: Bool? = nil
    var animate: Bool? = nil
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.pulseRaisedContrast) private var raisedContrast
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.self) private var colorEnvironment
    @State private var sweepStart: ContinuousClock.Instant?
    @State private var presented: AnimationKey?

    private var highContrast: Bool { raisedContrast || systemContrast == .increased }

    private struct AnimationKey: Equatable {
        let text: String
        let style, typeface: String?
        let gradient, animate: Bool?
    }

    private var design: Font.Design {
        switch style {
        case "serif": return .serif
        case "mono": return .monospaced
        default: return .default
        }
    }

    private var bioFont: Font {
        // Native shaping supplies fallback glyphs without replacing or splitting the bio.
        switch typeface {
        case "pixel": return .custom("PixelifySans-Regular", size: baseSize, relativeTo: size)
        case "calligraphy": return .custom("DancingScript-Regular", size: baseSize, relativeTo: size)
        case "modern": return .system(size)
        case "minimal": return Font.system(size).weight(highContrast ? .regular : .light)
        default: return .system(size, design: design)
        }
    }

    private var baseSize: CGFloat {
        switch size {
        case .subheadline: return 15
        default: return 13
        }
    }

    /// Keep the semantic foreground's opacity and cap only the tint that
    /// pushes its luminance toward the middle, as in the Android renderer.
    private func inkColors() -> (edge: Color, reflection: Color) {
        let base = foreground.resolve(in: colorEnvironment)
        let tint = accent.resolve(in: colorEnvironment)
        func tone(_ color: Color.Resolved) -> Float {
            0.2126 * color.linearRed + 0.7152 * color.linearGreen + 0.0722 * color.linearBlue
        }
        let darkInk = tone(base) < 0.42
        let towardMid = darkInk ? tone(tint) - tone(base) : tone(base) - tone(tint)
        let amount = towardMid > 0 ? min(0.34, 0.052 / towardMid) : 0.34
        func mix(_ r: Float, _ g: Float, _ b: Float, _ t: Float) -> Color {
            func component(_ from: Float, _ to: Float) -> Double { Double(min(1, max(0, from + (to - from) * t))) }
            return Color(.sRGBLinear,
                         red: component(base.linearRed, r), green: component(base.linearGreen, g),
                         blue: component(base.linearBlue, b), opacity: Double(base.opacity))
        }
        let clearSide: Float = darkInk ? 0 : 1
        return (mix(tint.linearRed, tint.linearGreen, tint.linearBlue, amount),
                mix(clearSide, clearSide, clearSide, 0.17))
    }

    var body: some View {
        let gradient = (useGradient ?? (style == "gradient")) && !highContrast
        let motion = (animate ?? (style == "gradient")) && !highContrast && intensity != .still &&
            !systemReduced && !PulseMotion.reduceMotion && phase == .active
        let key = AnimationKey(text: text, style: style, typeface: typeface, gradient: useGradient, animate: animate)
        let duration = Duration.milliseconds(intensity == .gentle ? 640 : 920)
        let ink = gradient ? inkColors() : (edge: foreground, reflection: foreground)

        TimelineView(.animation(minimumInterval: 1.0 / 30, paused: !motion || sweepStart == nil)) { _ in
            // Derive each displayed stop from true elapsed time, regardless
            // of whether the style interpolator animates a type-erased brush.
            let elapsed = motion ? sweepStart?.duration(to: ContinuousClock().now) : nil
            let progress = elapsed.map { min(1, max(0, $0 / duration)) }
            let eased = progress.map { $0 * $0 * (3 - 2 * $0) }
            let center = CGFloat(eased.map { 0.19 + 0.62 * $0 } ?? 0.5)
            let lift = !gradient ? CGFloat(progress.map { -1.5 * sin(Double.pi * $0) } ?? 0) : 0
            let stops: [Gradient.Stop] = [
                .init(color: ink.edge, location: 0),
                .init(color: foreground, location: center - 0.14),
                .init(color: ink.reflection, location: center),
                .init(color: foreground, location: center + 0.14),
                .init(color: ink.edge, location: 1)
            ]
            Text(text)
                .font(bioFont)
                .foregroundStyle(gradient
                    ? AnyShapeStyle(LinearGradient(stops: stops, startPoint: .leading, endPoint: .trailing))
                    : AnyShapeStyle(foreground))
                .offset(y: lift)
        }
        .task(id: motion ? key : nil) {
            guard !Task.isCancelled else { return }
            sweepStart = nil
            guard motion, presented != key else { return }
            presented = key
            let clock = ContinuousClock(), started = ContinuousClock().now
            sweepStart = started
            do { try await clock.sleep(until: started.advanced(by: duration)) } catch { return }
            if !Task.isCancelled, sweepStart == started { sweepStart = nil }
        }
        .onDisappear { sweepStart = nil; presented = nil }
    }
}
