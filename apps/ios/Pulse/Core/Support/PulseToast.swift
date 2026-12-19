import SwiftUI

/// Honest-toast center - one visible message at a time, auto-dismiss.
/// The home page and the dock surface every not-yet-built feature through
/// this (no fakes, no dead taps). Lives on the session so every surface
/// can fire a toast without new plumbing.
@MainActor
public final class ToastCenter: ObservableObject {
    @Published public private(set) var message: String?
    private(set) var isDeliveryFailure = false
    private var hideTask: Task<Void, Never>?

    public init() {}

    public func show(_ text: String) { present(text, deliveryFailure: false) }

    func showDeliveryFailure(_ text: String) { present(text, deliveryFailure: true) }

    private func present(_ text: String, deliveryFailure: Bool) {
        hideTask?.cancel()
        isDeliveryFailure = deliveryFailure
        withAnimation(PulseMotion.reduceMotion ? nil : .easeOut(duration: 0.16)) { message = text }
        hideTask = Task { [weak self] in
            try? await Task.sleep(nanoseconds: 2_600_000_000)
            guard !Task.isCancelled, let self else { return }
            withAnimation(PulseMotion.reduceMotion ? nil : .easeOut(duration: 0.16)) { self.message = nil }
        }
    }
}

/// Bottom floating glass toast capsule - reads like the web sonner stack.
/// Hit-testing disabled so toasts never block the controls beneath them.
struct ToastHostView: View {
    @ObservedObject var center: ToastCenter
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.colorScheme) private var scheme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.accessibilityReduceTransparency) private var opaque
    @Environment(\.accessibilityReduceMotion) private var systemStill
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.dynamicTypeSize) private var typeSize

    var body: some View {
        VStack(spacing: 0) {
            Spacer(minLength: 0)
            if let message = center.message {
                Label {
                    Text(message)
                        .font(.footnote.weight(.medium))
                        .foregroundStyle(theme.usesSeasonalChatChrome ? PulseTheme.titleOnPanel : PulseSoftSurface.ink)
                        .multilineTextAlignment(.center)
                } icon: {
                    if center.isDeliveryFailure {
                        ChatInk.failed.glyph(16).foregroundStyle(PulseSoftSurface.failure)
                    } else {
                        Image(systemName: "info.circle")
                            .foregroundStyle(theme.usesSeasonalChatChrome ? PulseTheme.emberGlowTop : PulseSoftSurface.accent)
                            .accessibilityHidden(true)
                    }
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 11)
                .frame(maxWidth: 340)
                .background {
                    let plate=RoundedRectangle(cornerRadius:typeSize.isAccessibilitySize ? 14 : 17,style:.continuous)
                    if !theme.usesSeasonalChatChrome {
                        plate.fill(PulseSoftSurface.panel)
                        plate.strokeBorder(raised || contrast == .increased ? PulseSoftSurface.strongStroke : PulseSoftSurface.stroke)
                    } else if raised || contrast == .increased || opaque {
                        plate.fill(theme.seasonalAppearance == nil ? Color(.secondarySystemBackground) : PulseUiTheme.tokens(for:theme,dark:scheme == .dark).pageBg.color)
                        plate.strokeBorder(PulseContrast.outline(PulseTheme.hairlineStrong),lineWidth:1.5)
                    } else {
                        plate.fill(PulseTheme.readingSeasonMaterial(.ultraThinMaterial))
                        plate.strokeBorder(PulseTheme.hairlineStrong,lineWidth:1)
                    }
                }
                .accessibilityElement(children:.combine)
                .shadow(color: .black.opacity(0.11), radius: 7, y: 2)
                .padding(.bottom, 110)
                .transition(.opacity)
            }
        }
        .allowsHitTesting(false)
        .animation(systemStill || intensity == .still || PulseMotion.reduceMotion ? nil : .easeOut(duration: 0.16), value: center.message)
    }
}
