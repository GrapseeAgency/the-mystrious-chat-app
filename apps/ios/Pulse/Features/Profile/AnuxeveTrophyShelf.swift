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
    @State private var retry = 0
    @State private var saveTask: Task<Void, Never>?

    private var reducesMotion: Bool { systemReduceMotion || PulseMotion.reduceMotion }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if let shelf {
                Text("Trophy shelf").font(.headline)
                if shelf.dormant==true{
                    if session.viewer?.id==subject{
                        Text("Your shelf is saved but inactive. Connections cannot see it.").font(.footnote).foregroundStyle(.secondary)
                        if shelf.visibility=="connections"{
                            Button(saveTask == nil ? "Keep shelf, make private" : "Updating privacy…"){
                                makePrivate(shelf.revision)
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
            } else if failure != nil, session.viewer?.id == subject {
                Button("Retry trophy shelf") { failure = nil; retry += 1 }
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .modifier(PulseBotanicalPanelChrome(showsContent: shelf != nil || failure != nil))
        .task(id: "\(session.sessionGeneration):\(subject):\(phase):\(retry):\(saveTask != nil)") {
            if phase != .active {
                shelf = nil
                editRevision = nil
                saveTask?.cancel()
                saveTask = nil
                return
            }
            guard saveTask == nil else { return }
            let generation = session.sessionGeneration
            let api = session.api
            while current(generation, api) {
                do {
                    let loaded = try await api.trophyShelf(subject: subject)
                    guard current(generation, api) else { return }
                    shelf = loaded
                    if loaded == nil || loaded?.dormant==true { editRevision = nil }
                } catch {
                    guard current(generation, api) else { return }
                    failure = session.viewer?.id==subject ? "Trophy shelf unavailable. Refresh to try again." : nil
                    shelf = nil
                }
                do { try await Task.sleep(for: .seconds(30)) } catch { return }
            }
        }
        .onDisappear { saveTask?.cancel(); saveTask = nil; shelf = nil; editRevision = nil }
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
            Picker("Audience", selection: $visibility) {
                Text("Only me").tag("private")
                Text("Connections").tag("connections")
            }
            Picker("Featured trophy", selection: $featured) {
                Text("None").tag("")
                ForEach(model.earned, id: \.self) { id in Text(name(id)).tag(id) }
            }
            .disabled(saveTask != nil)
            Button(saveTask == nil ? "Save arrangement" : "Saving…") { save(revision) }
                .disabled(saveTask != nil || revision != model.revision ||
                    (featured == model.featured && visibility == model.visibility))
            if revision != model.revision {
                Text("The shelf changed. Cancel and review the latest arrangement.").font(.footnote)
            }
        }
    }

    private func name(_ id: String) -> String {
        id == "connections-100" ? "100 Connections" : "Six-month loyalty"
    }

    private func current(_ generation: UUID, _ api: PulseAPIClient) -> Bool {
        !Task.isCancelled && phase == .active && session.ready &&
        session.sessionGeneration == generation && session.viewer?.id == api.userId && session.api.baseURL == api.baseURL
    }

    private func makePrivate(_ revision:Int){
        let generation=session.sessionGeneration,api=session.api
        guard saveTask==nil,current(generation,api),api.userId==subject,
              shelf?.dormant==true,shelf?.revision==revision else{return}
        failure=nil
        saveTask=Task{
            defer{if session.sessionGeneration==generation{saveTask=nil}}
            do{
                let next=try await api.makeTrophyShelfPrivate(subject:subject,revision:revision)
                guard current(generation,api) else{return}
                shelf=next;editRevision=nil
            }catch{
                if current(generation,api){failure="Privacy change wasn’t confirmed. Review the latest shelf before retrying."}
            }
        }
    }

    private func save(_ revision: Int) {
        let generation = session.sessionGeneration, api = session.api
        let audience = visibility, item = featured
        guard saveTask == nil, current(generation, api), api.userId == subject else { return }
        saveTask = Task {
            defer { if session.sessionGeneration == generation { saveTask = nil } }
            do {
                let confirmed = try await api.saveTrophyShelf(subject: subject, revision: revision, visibility: audience, featured: item)
                guard current(generation, api) else { return }
                shelf = confirmed; editRevision = nil; failure = nil
            } catch {
                guard current(generation, api) else { return }
                editRevision = nil
                failure = "Shelf save was not confirmed. Review the latest settings before retrying."
            }
        }
    }
}
