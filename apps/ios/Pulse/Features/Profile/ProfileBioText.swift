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
    @Environment(\.pulseRaisedContrast) private var highContrast
    @State private var light: Double = 0.5
    @State private var sweeping = false
    @State private var lift: CGFloat = 0
    @State private var presented: AnimationKey?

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

    var body: some View {
        let gradient=(useGradient ?? (style=="gradient")) && !highContrast
        let motion=(animate ?? (style=="gradient")) && !highContrast && intensity != .still &&
            !systemReduced && !PulseMotion.reduceMotion && phase == .active
        let key=AnimationKey(text:text,style:style,typeface:typeface,gradient:useGradient,animate:animate)
        let center = CGFloat(sweeping && motion ? light : 0.5)
        let stops: [Gradient.Stop] = [
            .init(color: accent, location: 0),
            .init(color: foreground, location: max(0.08, center - 0.14)),
            .init(color: Color.white, location: center),
            .init(color: foreground, location: min(0.92, center + 0.14)),
            .init(color: accent, location: 1)
        ]
        Text(text)
            .font(bioFont)
            .foregroundStyle(gradient ? AnyShapeStyle(LinearGradient(stops: stops, startPoint: .leading, endPoint: .trailing))
                : AnyShapeStyle(foreground))
            .offset(y: motion && !gradient ? lift : 0)
            .task(id: motion ? key : nil) {
                guard !Task.isCancelled else { return }
                sweeping = false
                lift = 0
                guard motion, presented != key else { return }
                presented = key
                let duration = intensity == .gentle ? 0.64 : 0.94
                if gradient {
                    light = 0.19
                    sweeping = true
                    withAnimation(.easeInOut(duration: duration)) { light = 0.81 }
                    do { try await Task.sleep(for: .seconds(duration)) } catch { return }
                    sweeping = false
                } else {
                    withAnimation(.easeOut(duration: duration / 2)) { lift = -1.5 }
                    do { try await Task.sleep(for: .seconds(duration / 2)) } catch { return }
                    withAnimation(.easeIn(duration: duration / 2)) { lift = 0 }
                }
            }
    }
}
