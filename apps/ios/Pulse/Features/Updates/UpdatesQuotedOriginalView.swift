import SwiftUI

private enum UpdateOriginalCopy {
    static func back(saved: Bool) -> String { saved ? "Back to Saved" : "Back to feed" }

    static func author(name: String, handle: String?) -> String {
        let display = name.trimmingCharacters(in: .whitespacesAndNewlines)
        if !display.isEmpty { return display }
        let user = (handle ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        guard !user.isEmpty, user != "@" else { return "Updates author" }
        return user.hasPrefix("@") ? user : "@" + user
    }

    static func audience(_ audience: String) -> String {
        switch audience {
        case "public": return "Public"
        case "connections": return "Connections"
        default: return "Audience unavailable"
        }
    }
}

struct UpdatesQuotedOriginalView: View {
    @ObservedObject var session: PulseSession
    let target: UpdateQuoteTarget
    let entryEpoch: UUID
    @Environment(\.scenePhase) private var scene
    @Environment(\.dismiss) private var dismiss
    @State private var source: UpdateQuotedSource?
    @State private var failed = false
    @State private var retry = UUID()
    private var current: Bool { scene == .active && session.ownsForegroundSignIn(session.api, epoch: entryEpoch) }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    if let value = source, current {
                        article(value)
                    } else if failed && current {
                        Text("The original could not be confirmed. No saved copy is shown.")
                            .font(.body).foregroundStyle(PulseSoftSurface.ink)
                        Button { retry = UUID() } label: {
                            Text("Check again").font(.body.weight(.semibold))
                                .frame(minHeight: 44).contentShape(Rectangle())
                        }.tint(PulseSoftSurface.accent)
                    } else if current {
                        ProgressView().accessibilityLabel("Checking the quoted update")
                    }
                }
                .frame(maxWidth: 620, alignment: .leading)
                .padding(.horizontal, 16).padding(.vertical, 16)
                .frame(maxWidth: .infinity, alignment: .top)
            }
            .background(PulseSoftSurface.floor)
            .navigationTitle("Original update")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(UpdateOriginalCopy.back(saved: target.saved)) { dismiss() }
                }
            }
        }
    .privacySensitive().opacity(current ? 1:0).task(id:session.sessionGeneration.uuidString+retry.uuidString+(current ? "-active":"-inactive")){
        source=nil;failed=false
        let api=session.api,epoch=entryEpoch
        while !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:epoch){
            do{
                let value=try await api.readQuotedUpdate(target)
                guard !Task.isCancelled,current,session.ownsForegroundSignIn(api,epoch:epoch) else{return}
                source=value
            }catch{if !Task.isCancelled,session.ownsForegroundSignIn(api,epoch:epoch){source=nil;failed=true};return}
            do{try await Task.sleep(nanoseconds:45_000_000_000)}catch{return}
        }
    }}

    @ViewBuilder private func article(_ value: UpdateQuotedSource) -> some View {
        VStack(alignment: .leading, spacing: 14) {
            VStack(alignment: .leading, spacing: 5) {
                Text(verbatim: UpdateOriginalCopy.author(name: value.author.name, handle: value.author.username))
                    .font(.title2.weight(.semibold))
                    .foregroundStyle(PulseSoftSurface.ink)
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityAddTraits(.isHeader)
                Label {
                    Text(UpdateOriginalCopy.audience(value.audience))
                } icon: {
                    Image(systemName: value.audience == "public" ? "globe" : "person.2")
                        .accessibilityHidden(true)
                }
                .font(.subheadline).foregroundStyle(PulseSoftSurface.quiet)
            }
            if !value.body.isEmpty {
                Text(verbatim: value.body)
                    .font(.body).foregroundStyle(PulseSoftSurface.ink)
                    .fixedSize(horizontal: false, vertical: true)
                    .padding(.leading, 12)
                    .overlay(alignment: .leading) {
                        Capsule().fill(PulseSoftSurface.accent).frame(width: 2)
                            .allowsHitTesting(false).accessibilityHidden(true)
                    }
            }
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(PulseSoftSurface.panel, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
        // Media keeps the original phone-width reading inset, outside the text card.
        if !value.media.isEmpty { UpdateImages(session: session, items: value.media) }
    }
}
