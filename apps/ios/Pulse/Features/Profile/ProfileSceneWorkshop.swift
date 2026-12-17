import SwiftUI

/// Owner-only preview and a revision-checked save for the existing signed
/// scene choices. No local simulation can publish settings on its own.
@MainActor
struct ProfileSceneWorkshop: View {
    @ObservedObject var session: PulseSession
    let subject: String
    let enabled: Bool
    @Environment(\.scenePhase) private var phase

    @State private var opened = false
    @State private var command: UUID?
    @State private var operation: Task<Void, Never>?
    @State private var receipt: AnuxeveWorldReceipt?
    @State private var draft: AnuxeveSceneSettings?
    @State private var viewingSaved = false
    @State private var status: String?
    @State private var packOpen = false

    private let themes = [("classic", "Classic"), ("forest", "Forest"), ("ocean", "Ocean"), ("city", "City")]
    private let atmospheres = [("natural", "Natural"), ("mist", "Mist"), ("honey", "Honey"), ("moonlit", "Moonlit")]

    private var authority: PulseProfileSignedScope? {
        let api = session.api
        guard subject == api.userId else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, api, viewer: session.viewer?.id, subject: subject)
    }

    private func editable(_ response: AnuxeveWorldReceipt?) -> AnuxeveWorldSettings? {
        guard let response, response.viewerId == subject, response.subjectId == subject,
              let settings = response.settings, settings.canCustomizeTree,
              settings.scene?.atmosphere != nil else { return nil }
        return settings
    }

    var body: some View {
        if authority != nil {
            Section("Profile scene") {
                if !opened {
                    Button("Scene workshop") {
                        guard enabled, phase == .active else { return }
                        opened = true
                        readScene()
                    }.disabled(!enabled)
                } else {
                    if packOpen {
                        ProfileScenePackPreview(session: session, subject: subject,
                                                scenePreviewAllowed: editable(receipt)?.scene != nil,
                                                enabled: enabled && opened, close: { packOpen = false })
                    } else if let saved = editable(receipt)?.scene, let draft {
                        let showing = viewingSaved ? saved : draft
                        Text(viewingSaved ? "Saved scene" : "Draft scene").font(.headline)
                        AnuxeveProfileScene(theme: showing.theme, interactive: true, atmosphere: showing.atmosphere ?? "natural")
                            .id([showing.theme, showing.atmosphere ?? "natural", viewingSaved ? "saved" : "draft"])
                            .frame(height: 188)
                            .clipShape(RoundedRectangle(cornerRadius: 16))
                        Text("Drag to look around in the workshop. The sky follows your local time; profile panning requires Immersive layout.")
                            .font(.caption).foregroundStyle(.secondary)
                        Picker("View scene", selection: Binding(get: { viewingSaved }, set: { savedSide in
                             if command == nil { viewingSaved = savedSide }
                         })) {
                            Text("Draft").tag(false)
                            Text("Saved").tag(true)
                        }.pickerStyle(.segmented).disabled(command != nil)
                        Picker("Setting", selection: Binding(get: { draft.theme }, set: editTheme)) {
                            ForEach(themes.indices, id: \.self) { index in
                                Text(themes[index].1).tag(themes[index].0)
                            }
                        }.disabled(command != nil)
                        Picker("Atmosphere", selection: Binding(get: { draft.atmosphere ?? "natural" }, set: editAtmosphere)) {
                            ForEach(atmospheres.indices, id: \.self) { index in
                                Text(atmospheres[index].1).tag(atmospheres[index].0)
                            }
                        }.disabled(command != nil)
                        let audience = saved.visibility == "connections" ? "Connections" : "Only me"
                        Text("Current audience: \(audience). An uploaded cover can take precedence.")
                            .font(.caption).foregroundStyle(.secondary)
                        if viewingSaved && draft != saved {
                            Text("View your draft before saving it.").font(.caption).foregroundStyle(.secondary)
                        }
                        Button("Save scene · \(audience)") { save(renderedDraft: draft, renderedSaved: saved) }
                            .disabled(command != nil || viewingSaved || draft == saved || !enabled)
                    } else if command != nil {
                        ProgressView("Checking scene access…")
                    } else if receipt == nil {
                        Button("Refresh verified scene", action: readScene).disabled(!enabled)
                    }
                    if !packOpen {
                        Button("Manage private scene pack") {
                            if command == nil && enabled && phase == .active && authority != nil { packOpen = true }
                        }.disabled(command != nil || !enabled)
                    }
                    if let status { Text(status).font(.caption).foregroundStyle(.secondary) }
                    Button(draft != editable(receipt)?.scene ? "Close and discard scene draft" : "Close workshop", action: close)
                        .disabled(command != nil)
                }
            }
            .onChange(of: authority) { _, _ in close() }
            .onChange(of: phase) { _, next in if next != .active { close() } }
            .onChange(of: enabled) { _, ready in if !ready { close() } }
            .onDisappear(perform: close)
        }
    }

    private func editTheme(_ theme: String) {
        guard command == nil, enabled, themes.contains(where: { $0.0 == theme }) else { return }
        draft?.theme = theme
        viewingSaved = false
        status = nil
    }

    private func editAtmosphere(_ atmosphere: String) {
        guard command == nil, enabled, atmospheres.contains(where: { $0.0 == atmosphere }) else { return }
        draft?.atmosphere = atmosphere
        viewingSaved = false
        status = nil
    }

    private func close() {
        operation?.cancel()
        operation = nil
        command = nil
        opened = false; packOpen = false
        receipt = nil; draft = nil; viewingSaved = false; status = nil
    }

    private func owns(_ scope: PulseProfileSignedScope, _ id: UUID) -> Bool {
        opened && enabled && phase == .active && authority == scope && command == id && !Task.isCancelled
    }

    private func finish(_ id: UUID) {
        if command == id { command = nil; operation = nil }
    }

    private func readScene() {
        guard opened, enabled, phase == .active, let authority, command == nil else { return }
        let api = session.api, id = UUID()
        command = id
        operation = Task {
            defer { finish(id) }
            do {
                let fresh = try await api.anuxeveWorld(subject: subject)
                guard owns(authority, id) else { return }
                let live = editable(fresh)?.scene
                receipt = fresh
                if let live, var retained = draft {
                    retained.visibility = live.visibility
                    draft = retained
                    viewingSaved = retained != live
                } else { draft = live; viewingSaved = false }
                if draft == nil { status = "This workshop requires an active Elite or Legacy scene grant." }
                else if viewingSaved { status = "Latest scene loaded. Compare it with your draft before saving." }
                else { status = nil }
            } catch {
                if owns(authority, id) { status = "Couldn’t confirm your scene. Try again." }
            }
        }
    }

    private func save(renderedDraft: AnuxeveSceneSettings, renderedSaved: AnuxeveSceneSettings) {
        guard opened, !packOpen, !viewingSaved, enabled, phase == .active, command == nil, let authority,
              let expected = editable(receipt), let saved = expected.scene,
              let choice = draft, choice != saved, choice == renderedDraft, saved == renderedSaved,
              choice.visibility == saved.visibility else { return }
        let api = session.api, id = UUID()
        command = id
        status = nil
        operation = Task {
            defer { finish(id) }
            do {
                let fresh = try await api.anuxeveWorld(subject: subject)
                guard owns(authority, id) else { return }
                let latest = editable(fresh)
                guard latest == expected else {
                    receipt = fresh
                    if let live = latest?.scene {
                        var kept = choice
                        kept.visibility = live.visibility
                        draft = kept
                    } else { draft = nil }
                    viewingSaved = true
                    status = latest == nil ? "Scene access changed. Nothing was saved."
                        : "The scene changed elsewhere. Compare the saved scene and your draft before saving."
                    return
                }
                var selected = expected
                selected.scene = choice
                let response = try await api.anuxeveWorldSave(selected, reviewedOperation: fresh?.saveOperationVersion == 1) {
                    owns(authority, id)
                }
                guard owns(authority, id) else { return }
                guard editable(response)?.scene == choice else { throw CocoaError(.coderInvalidValue) }
                receipt = response
                draft = choice
                status = "Scene saved. Its existing audience was kept."
            } catch {
                if owns(authority, id) {
                    receipt = nil
                    status = "Save wasn’t confirmed. Refresh the scene before trying again."
                }
            }
        }
    }
}
