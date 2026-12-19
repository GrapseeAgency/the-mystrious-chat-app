import SwiftUI
import UIKit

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

    /// The transport supplies the real reason. Some refused forwards are
    /// intentionally discarded, so this UI must not invent a retry or a draft.
    func showDeliveryFailure(_ reason: String) {
        present(reason.isEmpty ? "The message could not be sent." : reason, deliveryFailure: true)
        if UIApplication.shared.applicationState == .active && UIAccessibility.isVoiceOverRunning {
            // Generic foreground announcement: do not speak private server detail.
            UIAccessibility.post(notification: .announcement, argument: "Message not sent.")
        }
    }

    private func present(_ text: String, deliveryFailure: Bool) {
        hideTask?.cancel()
        isDeliveryFailure = deliveryFailure
        withAnimation(PulseMotion.reduceMotion ? nil : .easeOut(duration: 0.16)) { message = text }
        let visibility: UInt64 = deliveryFailure ? 7_000_000_000 : 2_600_000_000
        hideTask = Task { [weak self] in
            try? await Task.sleep(nanoseconds: visibility)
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
                HStack(alignment: center.isDeliveryFailure ? .top : .center, spacing: 8) {
                    if center.isDeliveryFailure {
                        ChatInk.failed.glyph(17)
                            .foregroundStyle(theme.usesSeasonalChatChrome ? PulseTheme.rose500 : PulseSoftSurface.failure)
                    } else {
                        ChatInk.info.glyph(16)
                            .foregroundStyle(theme.usesSeasonalChatChrome ? PulseTheme.emberGlowTop : PulseSoftSurface.accent)
                    }
                    VStack(alignment: .leading, spacing: 3) {
                        if center.isDeliveryFailure {
                            Text("Message not sent").font(.subheadline.weight(.semibold))
                        }
                        Text(message)
                            .font(.subheadline)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    .foregroundStyle(theme.usesSeasonalChatChrome ? PulseTheme.titleOnPanel : PulseSoftSurface.ink)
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
                .padding(.horizontal, 12)
                .padding(.bottom, 110)
                .transition(.opacity)
            }
        }
        .allowsHitTesting(false)
        .animation(systemStill || intensity == .still || PulseMotion.reduceMotion ? nil : .easeOut(duration: 0.16), value: center.message)
    }
}
