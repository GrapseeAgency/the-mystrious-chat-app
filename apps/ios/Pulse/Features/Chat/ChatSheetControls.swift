import SwiftUI

/// Busy, secondary, and explicit-destructive actions stay text-led; compact
/// width and large Dynamic Type stack them rather than shrink labels.
struct ChatSheetActionLabel: View {
    enum Emphasis { case primary, quiet, destructive }

    let title: String
    var mark: ChatInk? = nil
    var emphasis: Emphasis = .quiet
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var stronger
    @Environment(\.isEnabled) private var enabled

    var body: some View {
        let seasonal = theme.usesSeasonalChatChrome
        let shape = RoundedRectangle(cornerRadius: 13, style: .continuous)
        HStack(spacing: 7) {
            if let mark { mark.glyph(16) }
            Text(title)
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
        }
        .font(.subheadline.weight(.semibold))
        .padding(.horizontal, 11)
        .padding(.vertical, 6)
        .frame(minHeight: 44)
        .foregroundStyle(ink(seasonal: seasonal))
        .background(fill(seasonal: seasonal), in: shape)
        .overlay {
            if stronger { shape.strokeBorder(PulseSoftSurface.strongStroke).allowsHitTesting(false) }
        }
        .opacity(enabled ? 1 : 0.48)
        .contentShape(shape)
    }

    private func ink(seasonal: Bool) -> Color {
        switch emphasis {
        case .primary: seasonal ? PulseTheme.emberChrome : PulseSoftSurface.onAction
        case .quiet: seasonal ? PulseTheme.emberText : PulseSoftSurface.ink
        case .destructive: seasonal ? PulseTheme.emberRed : PulseSoftSurface.failure
        }
    }

    private func fill(seasonal: Bool) -> Color {
        switch emphasis {
        case .primary: seasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.accent
        case .quiet, .destructive: seasonal ? PulseTheme.emberQuietFill(fallback: .white.opacity(0.12)) : PulseSoftSurface.control
        }
    }
}

struct ChatSheetActionRail<Content: View>: View {
    let content: Content
    @Environment(\.dynamicTypeSize) private var textSize

    init(@ViewBuilder content: () -> Content) { self.content = content() }

    var body: some View {
        if textSize.isAccessibilitySize {
            VStack(alignment: .leading, spacing: 5) { content }
        } else {
            ViewThatFits(in: .horizontal) {
                HStack(spacing: 6) { content }.fixedSize(horizontal: true, vertical: false)
                VStack(alignment: .leading, spacing: 5) { content }
            }
        }
    }
}

struct ChatSheetFooter<Content: View>: View {
    let content: Content
    @Environment(\.pulseBotanicalTheme) private var theme

    init(@ViewBuilder content: () -> Content) { self.content = content() }

    var body: some View {
        content
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, ChatMeasure.gutter)
            .padding(.vertical, 8)
            .background {
                (theme.usesSeasonalChatChrome ? PulseTheme.emberChrome : PulseSoftSurface.panel)
                    .ignoresSafeArea(edges: .bottom)
            }
    }
}

/// Visual content for metadata actions. The owning Button, Menu, or Toggle
/// supplies the accessibility role and value; do not create a second focus
/// item inside its label.
struct ChatMetadataRow: View {
    let title: String
    let glyph: ChatInk
    var detail: String? = nil
    var chevron = true
    @Environment(\.pulseBotanicalTheme) private var theme

    var body: some View {
        let seasonal = theme.usesSeasonalChatChrome
        let quiet = seasonal ? PulseTheme.emberText.opacity(0.77) : PulseSoftSurface.quiet
        HStack(spacing: 10) {
            glyph.glyph(17)
                .foregroundStyle(seasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.accent)
                .frame(width: 31, height: 31)
                .background(seasonal ? Color.white.opacity(0.09) : PulseSoftSurface.control,
                    in: RoundedRectangle(cornerRadius: 10))
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(.subheadline.weight(.medium))
                    .fixedSize(horizontal: false, vertical: true)
                if let detail {
                    Text(detail).font(.caption).foregroundStyle(quiet)
                        .fixedSize(horizontal: false, vertical: true)
                }
            }
            Spacer(minLength: 4)
            if chevron { ChatInk.chevronRight.glyph(12).foregroundStyle(quiet) }
        }
        .foregroundStyle(seasonal ? PulseTheme.emberText : PulseSoftSurface.ink)
        .padding(.vertical, 3)
        .frame(minHeight: 48)
        .contentShape(Rectangle())
    }
}
