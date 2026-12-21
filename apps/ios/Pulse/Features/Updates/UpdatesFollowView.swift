import SwiftUI

struct UpdatesFollowView: View {
    @ObservedObject var session: PulseSession
    let target: UpdateFollowTarget, onClose: (Bool) -> Void
    @Environment(\.dynamicTypeSize) private var typeSize
    @State private var card: UpdateFollowCard?
    @State private var busy = false
    @State private var refresh = false
    @State private var note: String?
    @State private var job: Task<Void, Never>?

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    if let card { authorCard(card) }
                    if busy {
                        ProgressView().accessibilityLabel("Checking following status")
                    }
                    if let note {
                        Text(note).font(.subheadline)
                            .foregroundStyle(PulseSoftSurface.ink)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    Text("This only changes your Following feed and recommendations. It doesn’t send a Spark or Flare or unlock private posts.")
                        .font(.footnote)
                        .foregroundStyle(PulseSoftSurface.quiet)
                        .fixedSize(horizontal: false, vertical: true)
                    if card == nil && !busy {
                        Button("Review current state", action: load)
                            .buttonStyle(UpdatesFollowActionStyle())
                    }
                }
                .frame(maxWidth: 590, alignment: .leading)
                .padding(.horizontal, 16).padding(.vertical, 16)
                .frame(maxWidth: .infinity, alignment: .top)
            }
            .background(PulseSoftSurface.floor)
            .navigationTitle("Following in Updates")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Done") { onClose(refresh) }.disabled(busy)
                }
            }
        }
        .interactiveDismissDisabled(busy || refresh).task{load()}.onDisappear{job?.cancel()}
    }

    private func authorCard(_ card: UpdateFollowCard) -> some View {
        let following = card.review.enabled
        let name = card.author.name.isEmpty ? (card.author.username ?? "Updates author") : card.author.name
        return VStack(alignment: .leading, spacing: 12) {
            VStack(alignment: .leading, spacing: 4) {
                Text(verbatim: name).font(.title2.weight(.semibold))
                    .foregroundStyle(PulseSoftSurface.ink)
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityAddTraits(.isHeader)
                Text(target.role == "reposter" ? "Shared this repost." : "Author of this update.")
                    .font(.subheadline).foregroundStyle(PulseSoftSurface.quiet)
                    .fixedSize(horizontal: false, vertical: true)
            }
            Divider().accessibilityHidden(true)
            if typeSize.isAccessibilitySize {
                stackedAction(following)
            } else {
                ViewThatFits(in: .horizontal) {
                    HStack(spacing: 10) {
                        relationship(following).fixedSize()
                        Spacer(minLength: 0)
                        followAction(following).fixedSize(horizontal: true, vertical: false)
                    }
                    stackedAction(following)
                }
            }
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(PulseSoftSurface.panel, in: RoundedRectangle(cornerRadius: 17, style: .continuous))
    }

    private func stackedAction(_ following: Bool) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            relationship(following)
            followAction(following)
        }.frame(maxWidth: .infinity, alignment: .leading)
    }

    private func relationship(_ following: Bool) -> some View {
        Label {
            Text(following ? "Following" : "Not following")
                .fixedSize(horizontal: false, vertical: true)
        } icon: {
            Image(systemName: following ? "checkmark.circle" : "person")
                .accessibilityHidden(true)
        }
        .font(.subheadline).foregroundStyle(PulseSoftSurface.quiet)
        .accessibilityLabel(following ? "You follow this account in Updates." : "You don’t follow this account in Updates.")
    }

    private func followAction(_ following: Bool) -> some View {
        Button(following ? "Unfollow in Updates" : "Follow in Updates", action: apply)
            .buttonStyle(UpdatesFollowActionStyle())
            .disabled(busy)
    }

    private func load(){
        let c=session.api,e=session.sessionGeneration;guard !busy,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;card=nil;note=nil
        job=Task{@MainActor in defer{busy=false}
            do{let v=try await c.readUpdateFollow(target)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                card=v
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                if let status=(error as? PulseAPIClient.Failure)?.status,[401,403,404,410].contains(status){refresh=true}
                note="These following options are unavailable. Check the current update."
            }}
        }
    }
    private func apply(){
        let c=session.api,e=session.sessionGeneration;guard !busy,let prior=card,session.ownsForegroundSignIn(c,epoch:e) else{return}
        busy=true;refresh=true;note=nil
        job=Task{@MainActor in defer{busy=false}
            do{let r=try await c.writeUpdateFollow(target,expected:prior.review,enabled:!prior.review.enabled)
                guard !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e) else{return}
                card=UpdateFollowCard(review:r,author:prior.author);note=r.enabled ? "Following in Updates." : "No longer following in Updates."
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(c,epoch:e){
                card=nil;note=(error as? PulseAPIClient.Failure)?.status==409 ? "This changed elsewhere. Review the current state before trying again." : "The change wasn’t confirmed. Review the current state."
            }}
        }
    }
}


private enum UpdatesFollowInk {
    // The reaction reference uses a warm, isolated pill. Pair every state
    // with dark readable ink instead of using the warm color for text.
    static let darkInk: UInt32 = 0x2B1813
    static func fill(dark: Bool, pressed: Bool) -> UInt32 {
        if dark { return pressed ? 0xE29973 : 0xF2AC85 }
        return pressed ? 0xE49470 : 0xF2A17A
    }
}

private struct UpdatesFollowActionStyle: ButtonStyle {
    @Environment(\.colorScheme) private var scheme
    @Environment(\.colorSchemeContrast) private var contrast
    @Environment(\.isEnabled) private var enabled

    func makeBody(configuration: Configuration) -> some View {
        let high = contrast == .increased
        let dark = scheme == .dark
        let ink: Color = !enabled ? PulseSoftSurface.ink
            : high ? (dark ? .black : .white) : color(UpdatesFollowInk.darkInk)
        let fill: Color = !enabled ? PulseSoftSurface.control
            : high ? (dark ? .white : .black) : color(UpdatesFollowInk.fill(dark: dark, pressed: configuration.isPressed))
        let outline = RoundedRectangle(cornerRadius: 21, style: .continuous)
        configuration.label
            .font(.subheadline.weight(.semibold))
            .fixedSize(horizontal: false, vertical: true)
            .foregroundStyle(ink)
            .padding(.horizontal, 14).padding(.vertical, 7)
            .frame(minWidth: 44, minHeight: 44)
            .background(fill, in: outline)
            .contentShape(outline)
    }

    private func color(_ rgb: UInt32) -> Color {
        Color(red: Double((rgb >> 16) & 255) / 255,
              green: Double((rgb >> 8) & 255) / 255,
              blue: Double(rgb & 255) / 255)
    }
}
