import SwiftUI

/// Displays only earned tokens returned by the authorized profile endpoint.
@MainActor
struct AnuxeveTrophyShelf: View {
    @ObservedObject var session: PulseSession
    let subject: String
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var systemReduceMotion
    @State private var shelf: TrophyShelfState?
    @State private var editRevision: Int?
    @State private var visibility = "private"
    @State private var featured = ""
    @State private var turn = 0.0
    @State private var failure: String?
    @State private var loadFailed = false
    @State private var foreground = UUID()
    @State private var retry = 0
    @State private var saveTask: Task<Void, Never>?

    private var reducesMotion: Bool { systemReduceMotion || PulseMotion.reduceMotion }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if phase == .active, session.ready, let shelf,
               shelf.subjectId == subject, shelf.viewerId == session.viewer?.id {
                Text("Trophy shelf").font(.headline)
                if shelf.dormant==true{
                    if session.viewer?.id==subject{
                        Text("Your shelf is saved but inactive. Connections cannot see it.").font(.footnote).foregroundStyle(.secondary)
                        if shelf.visibility=="connections"{
                            Button(saveTask == nil ? "Keep shelf, make private" : "Updating privacy…"){
                                makePrivate(shelf)
                            }.disabled(saveTask != nil)
                        }else{
                            Text("Sharing is set to Only me.").font(.footnote).foregroundStyle(.secondary)
                        }
                    }
                }else if shelf.earned.isEmpty {
                    Text("No trophies unlocked yet.").font(.footnote).foregroundStyle(.secondary)
                } else {
                    let ordered = shelf.earned.filter { $0 == shelf.featured } +
                        shelf.earned.filter { $0 != shelf.featured }
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(ordered, id: \.self) { id in
                                trophy(id, featured: shelf.featured == id)
                            }
                        }
                        .padding(4)
                    }
                    if !reducesMotion {
                        Slider(value: $turn, in: -18...18) {
                            Text("Turn the trophy shelf")
                        }
                        .accessibilityLabel("Turn the trophy shelf")
                    }
                }
                if shelf.canEdit { ownerEditor(shelf) }
                if let failure { Text(failure).font(.footnote).foregroundStyle(.secondary) }
            } else if phase == .active, session.viewer?.id == subject, loadFailed || failure != nil {
                Text(failure ?? "Trophy shelf unavailable.").font(.footnote).foregroundStyle(.secondary)
                Button("Refresh trophy shelf") { retry += 1 }.disabled(saveTask != nil)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .modifier(PulseBotanicalPanelChrome(showsContent: shelf != nil || loadFailed || failure != nil))
        .onChange(of: phase) { _, next in if next != .active { clearForeground() } }
        .onChange(of: session.sessionGeneration) { _, _ in clearForeground() }
        .onChange(of: subject) { _, _ in clearForeground() }
        .task(id: "\(session.sessionGeneration):\(subject):\(phase):\(retry):\(saveTask != nil):\(foreground)") {
            guard phase == .active, saveTask == nil else { return }
            let generation = session.sessionGeneration
            let api = session.api
            let stamp = foreground
            while current(generation, api, stamp) {
                do {
                    let loaded = try await api.trophyShelf(subject: subject)
                    guard current(generation, api, stamp), saveTask == nil else { return }
                    shelf = loaded
                    loadFailed = false
                    if failure != nil, let loaded, let editRevision, loaded.revision > editRevision,
                       loaded.visibility == visibility, loaded.featured == featured {
                        self.editRevision = nil
                        failure = "The saved arrangement matches your review."
                    } else if loaded?.canEdit != true { editRevision = nil }
                } catch {
                    guard current(generation, api, stamp), saveTask == nil else { return }
                    loadFailed = session.viewer?.id == subject
                    shelf = nil
                }
                do { try await Task.sleep(for: .seconds(30)) } catch { return }
            }
        }
        .onDisappear { clearForeground() }
    }

    private func clearForeground() {
        foreground = UUID()
        saveTask?.cancel(); saveTask = nil
        shelf = nil; editRevision = nil; failure = nil; loadFailed = false
    }

    private func trophy(_ id: String, featured: Bool) -> some View {
        VStack(spacing: 7) {
            Image(systemName: id == "connections-100" ? "trophy.fill" : "star.fill")
                .font(.title2).foregroundStyle(PulseTheme.emberGlowTop)
                .accessibilityHidden(true)
            Text(name(id)).font(.subheadline.weight(.semibold))
            if featured { Text("Featured").font(.caption).foregroundStyle(.secondary) }
        }
        .multilineTextAlignment(.center)
        .frame(minWidth: 112, minHeight: 72)
        .padding(10)
        .background(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.09)), in: RoundedRectangle(cornerRadius: 13))
        .overlay {
            RoundedRectangle(cornerRadius: 13)
                .strokeBorder(featured ? PulseTheme.emberGlowTop : PulseTheme.hairlineSoft, lineWidth: 1)
        }
        .rotation3DEffect(.degrees(reducesMotion ? 0 : turn), axis: (x: 0, y: 1, z: 0), perspective: 0.25)
    }

    @ViewBuilder private func ownerEditor(_ model: TrophyShelfState) -> some View {
        Text(model.visibility == "connections" ? "Visible to your accepted connections." : "Only you can see this shelf.")
            .font(.footnote).foregroundStyle(.secondary)
        Button(editRevision == nil ? "Arrange shelf" : "Cancel arrangement") {
            failure = nil
            if editRevision == nil {
                editRevision = model.revision
                visibility = model.visibility
                featured = model.featured
            } else { editRevision = nil }
        }.disabled(saveTask != nil)
        if let revision = editRevision {
            let currentReview = revision == model.revision && (featured.isEmpty || model.earned.contains(featured))
            Picker("Audience", selection: $visibility) {
                Text("Only me").tag("private")
                Text("Connections").tag("connections")
            }
            .disabled(saveTask != nil || !currentReview)
            Picker("Featured trophy", selection: $featured) {
                Text("None").tag("")
                ForEach(model.earned, id: \.self) { id in Text(name(id)).tag(id) }
            }
            .disabled(saveTask != nil || !currentReview)
            Button(saveTask == nil ? "Save arrangement" : "Saving…") { save(model, revision: revision) }
                .disabled(saveTask != nil || !currentReview ||
                    (featured == model.featured && visibility == model.visibility))
            if !currentReview {
                Text("The shelf changed. Cancel and review the latest arrangement.").font(.footnote)
            }
        }
    }

    private func name(_ id: String) -> String {
        id == "connections-100" ? "100 Connections" : "Six-month loyalty"
    }

    private func current(_ generation: UUID, _ api: PulseAPIClient, _ stamp: UUID) -> Bool {
        !Task.isCancelled && phase == .active && session.ready && foreground == stamp &&
        session.sessionGeneration == generation && session.viewer?.id == api.userId && session.api.baseURL == api.baseURL
    }

    private func stillShows(_ reviewed: TrophyShelfState) -> Bool {
        guard let shelf else { return false }
        return shelf.subjectId == reviewed.subjectId && shelf.viewerId == reviewed.viewerId &&
            shelf.revision == reviewed.revision && shelf.visibility == reviewed.visibility &&
            shelf.featured == reviewed.featured && shelf.earned == reviewed.earned &&
            shelf.canEdit == reviewed.canEdit && shelf.dormant == reviewed.dormant
    }

    private func makePrivate(_ reviewed: TrophyShelfState) {
        let generation = session.sessionGeneration, api = session.api, stamp = foreground
        guard saveTask == nil, current(generation, api, stamp), api.userId == subject,
              reviewed.dormant == true, reviewed.visibility == "connections", stillShows(reviewed) else { return }
        failure = nil
        saveTask = Task {
            defer { if session.sessionGeneration == generation && foreground == stamp { saveTask = nil } }
            guard current(generation, api, stamp), stillShows(reviewed) else { return }
            do {
                let next = try await api.makeTrophyShelfPrivate(subject: subject, revision: reviewed.revision)
                guard current(generation, api, stamp) else { return }
                shelf = next; editRevision = nil
            } catch {
                if current(generation, api, stamp) {
                    shelf = nil
                    failure = "Privacy change wasn’t confirmed. Review the latest shelf before retrying."
                }
            }
        }
    }

    private func save(_ reviewed: TrophyShelfState, revision: Int) {
        let generation = session.sessionGeneration, api = session.api, stamp = foreground
        let audience = visibility, item = featured
        guard saveTask == nil, current(generation, api, stamp), api.userId == subject, stillShows(reviewed),
              reviewed.canEdit, reviewed.revision == revision, editRevision == revision,
              item.isEmpty || reviewed.earned.contains(item),
              item != reviewed.featured || audience != reviewed.visibility else { return }
        failure = nil
        saveTask = Task {
            defer { if session.sessionGeneration == generation && foreground == stamp { saveTask = nil } }
            guard current(generation, api, stamp), stillShows(reviewed), editRevision == revision,
                  audience == visibility, item == featured else { return }
            do {
                let confirmed = try await api.saveTrophyShelf(subject: subject, revision: revision, visibility: audience, featured: item)
                guard current(generation, api, stamp) else { return }
                shelf = confirmed; editRevision = nil; failure = nil
            } catch {
                guard current(generation, api, stamp) else { return }
                shelf = nil
                failure = "Shelf save wasn’t confirmed. Review the latest arrangement before retrying."
            }
        }
    }
}
