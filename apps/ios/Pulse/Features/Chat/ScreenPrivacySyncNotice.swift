import SwiftUI

struct ScreenPrivacySyncNotice: View {
    @ObservedObject var prefs: PulsePrefs
    let room: String

    @Environment(\.pulseBotanicalTheme) private var theme

    private var seasonal: Bool { theme.seasonalAppearance != nil }
    private var rowMaterial: Color? { seasonal ? PulseTheme.emberChrome : nil }
    private var secondaryInk: Color {
        seasonal ? PulseTheme.emberLabelInk(fallback: .secondary) : .secondary
    }

    var body: some View {
        Text("Screen security cannot prevent individual screenshots on iOS.")
            .font(.footnote)
            .foregroundStyle(secondaryInk)
            .listRowBackground(rowMaterial)
        if let error = prefs.screenPrivacyReadError {
            Label {
                Text(error)
                    .foregroundStyle(secondaryInk)
            } icon: {
                Image(systemName: "exclamationmark.shield")
                    .foregroundStyle(.orange)
                    .accessibilityHidden(true)
            }
            .font(.footnote)
            .listRowBackground(rowMaterial)
            action("Reload saved security choices") { prefs.reloadScreenPrivacy() }
        }
        if let note = prefs.screenPrivacyNotes[room] {
            Text(note)
                .font(.footnote)
                .foregroundStyle(secondaryInk)
                .listRowBackground(rowMaterial)
        }
        if prefs.screenPrivacyPending.contains(room) {
            action("Retry screen-security sync") { prefs.retryScreenPrivacy(conversationId: room) }
        }
    }

    private func action(_ title: String, perform: @escaping () -> Void) -> some View {
        Button(action: perform) {
            Label(title, systemImage: "arrow.clockwise")
                .font(.footnote.weight(.semibold))
                .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                .contentShape(Rectangle())
        }
        .tint(seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent)
        .listRowBackground(rowMaterial)
    }
}
