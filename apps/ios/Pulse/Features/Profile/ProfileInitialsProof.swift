import SwiftUI

/// Only the signed owner sees this preview. No URL, subject or photo asset is accepted here.
struct ProfileInitialsProof: View {
    let savedName: String
    let savedColor: String
    let draftName: String
    let draftColor: String
    let available: () -> Bool
    let restoreSavedColor: () -> Void
    @Environment(\.scenePhase) private var phase
    @State private var open = false

    var body: some View {
        let active = phase == .active && available()
        return Group {
            if active {
                VStack(alignment:.leading,spacing:8) {
                    Button {
                        if phase == .active && available() { open.toggle() }
                    } label: {
                        Text(open ? "Close initials preview" : "Preview initials").frame(minHeight:44).contentShape(Rectangle())
                    }.buttonStyle(.borderless)
                    if open {
                        Text("See the avatar that appears without a photo. Your profile photo is unchanged.").font(.footnote)
                        entry("Saved", name:savedName, color:savedColor)
                        let name = draftName.trimmingCharacters(in:.whitespaces)
                        if name.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty {
                            Text("Enter a display name to preview draft initials.").font(.footnote)
                        } else if name == savedName.trimmingCharacters(in:.whitespaces), draftColor == savedColor {
                            Text("Your draft uses the saved name and color.").font(.footnote)
                        } else {
                            entry("Draft", name:name, color:draftColor)
                        }
                        if draftColor != savedColor {
                            Button {
                                if phase == .active && available() { restoreSavedColor() }
                            } label: {
                                Text("Use saved color only").frame(minHeight:44).contentShape(Rectangle())
                            }.buttonStyle(.borderless)
                        }
                    }
                }
            }
        }
        .onChange(of: active) { _, allowed in if !allowed { open = false } }
        .onChange(of: savedName) { _, _ in open = false }
        .onChange(of: savedColor) { _, _ in open = false }
        .onDisappear { open = false }
    }

    private func entry(_ label: LocalizedStringKey, name: String, color: String) -> some View {
        let tint: String
        if let known = PulseTheme.profileAvatarColorName(color) { tint = known.capitalized }
        else if color.range(of:"^#[0-9a-fA-F]{6}$",options:.regularExpression) != nil {
            tint = String(localized:"Custom \(color.uppercased())")
        } else { tint = String(localized:"Custom color") }
        return HStack(spacing:12) {
            PulseAvatar(name:name, color:PulseTheme.color(named:color), photoURL:nil, online:false, size:48)
            VStack(alignment:.leading) {
                Text(label).font(.subheadline.weight(.medium))
                Text(tint).font(.footnote).foregroundStyle(.secondary)
            }
        }
        .accessibilityElement(children:.ignore)
        .accessibilityLabel(Text("\(Text(label)) initials: \(PulseFormat.initials(of:name)). Color: \(tint)."))
    }
}
