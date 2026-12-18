import CryptoKit
import SwiftUI

private let scenePackLimit = 1_536

private struct PrivateScenePack {
    struct Paint {
        var stroke: String
        var x, y, diameter, color, opacity, depth: Int
    }
    var setting, atmosphere: String
    var wash, washOpacity: Int
    var marks: [Paint]
}

private struct PackLayerUndo {
    let id = UUID()
    let previous: PrivateScenePack?
    let selection: Int
}

private let emptyPackComposition = PrivateScenePack(setting: "forest", atmosphere: "natural", wash: 0x233446, washOpacity: 0, marks: [])
private let editorSettings = [("forest", "Forest"), ("ocean", "Ocean"), ("city", "City"), ("classic", "Classic")]
private let editorAtmospheres = [("natural", "Natural"), ("mist", "Mist"), ("honey", "Honey"), ("moonlit", "Moonlit")]
private let editorShapes = [("halo", "Halo"), ("ridge", "Ridge"), ("ribbon", "Ribbon"), ("stars", "Stars")]
private let editorDepths = [(0, "Back"), (1, "Middle"), (2, "Front")]
private let editorColors = [(0xE8C19C, "Gold"), (0xB7C8BD, "Sage"), (0x355447, "Pine"), (0x93B6DA, "Blue"),
                            (0xD9C3E8, "Lilac"), (0xF2EFDF, "Ivory"), (0x233446, "Ink")]

private func paintLabel(_ shape: String) -> String { editorShapes.first { $0.0 == shape }?.1 ?? shape }

private func paintOrder(_ marks: [PrivateScenePack.Paint]) -> [PrivateScenePack.Paint] {
    marks.enumerated().sorted {
        $0.element.depth == $1.element.depth ? $0.offset < $1.offset : $0.element.depth < $1.element.depth
    }.map { $0.element }
}

private struct ScenePackFormat: Error {
    let message: String
}

private func parseScenePack(_ text: String) throws -> PrivateScenePack {
    func issue(_ line: Int) -> ScenePackFormat { ScenePackFormat(message: "Check the format on line \(line).") }
    guard text.utf8.prefix(scenePackLimit + 1).count <= scenePackLimit else {
        throw ScenePackFormat(message: "A scene pack can be at most 1,536 ASCII characters.")
    }
    var clean = text.replacingOccurrences(of: "\r\n", with: "\n")
    if clean.hasSuffix("\n") { clean.removeLast() }
    guard clean.utf8.allSatisfy({ $0 == 10 || (32...126).contains($0) }) else {
        throw ScenePackFormat(message: "Use ASCII text and ordinary spaces.")
    }
    let lines = clean.split(separator: "\n", omittingEmptySubsequences: false)
    guard (4...11).contains(lines.count) else {
        throw ScenePackFormat(message: "Use three header lines followed by one to eight paint lines.")
    }
    guard lines[0] == "ANUXEVE-SCENE/1" else { throw issue(1) }
    func fields(_ index: Int, _ count: Int) throws -> [Substring] {
        let result = lines[index].split(separator: " ", omittingEmptySubsequences: false)
        guard lines[index].utf8.count <= 80, result.count == count, result.allSatisfy({ !$0.isEmpty }) else {
            throw issue(index + 1)
        }
        return result
    }
    func number(_ text: Substring, _ range: ClosedRange<Int>, _ line: Int) throws -> Int {
        guard (1...4).contains(text.count), text.utf8.allSatisfy({ (48...57).contains($0) }),
              text.count == 1 || text.first != "0", let value = Int(text), range.contains(value) else { throw issue(line) }
        return value
    }
    func color(_ text: Substring, _ line: Int) throws -> Int {
        guard text.count == 6, text.utf8.allSatisfy({ (48...57).contains($0) || (97...102).contains($0) }),
              let value = Int(text, radix: 16) else { throw issue(line) }
        return value
    }
    let world = try fields(1, 3)
    guard world[0] == "world", ["classic", "forest", "ocean", "city"].contains(String(world[1])),
          ["natural", "mist", "honey", "moonlit"].contains(String(world[2])) else { throw issue(2) }
    let wash = try fields(2, 3)
    guard wash[0] == "wash" else { throw issue(3) }
    let washColor = try color(wash[1], 3), washOpacity = try number(wash[2], 0...30, 3)
    var marks: [PrivateScenePack.Paint] = []
    for index in 3..<lines.count {
        let p = try fields(index, 8)
        let line = index + 1
        guard p[0] == "paint", ["halo", "ridge", "ribbon", "stars"].contains(String(p[1])) else { throw issue(line) }
        let x = try number(p[2], 0...1_000, line), y = try number(p[3], 0...1_000, line)
        let diameter = try number(p[4], 15...300, line), tint = try color(p[5], line)
        let opacity = try number(p[6], 5...65, line), depth = try number(p[7], 0...2, line)
        marks.append(.init(stroke: String(p[1]), x: x, y: y, diameter: diameter, color: tint, opacity: opacity, depth: depth))
    }
    return PrivateScenePack(setting: String(world[1]), atmosphere: String(world[2]), wash: washColor,
                            washOpacity: washOpacity, marks: paintOrder(marks))
}

private func canonicalPackRecipe(_ pack: PrivateScenePack) -> String {
    func rgb(_ value: Int) -> String { String(format: "%06x", UInt32(value)) }
    let header = ["ANUXEVE-SCENE/1", "world \(pack.setting) \(pack.atmosphere)", "wash \(rgb(pack.wash)) \(pack.washOpacity)"]
    let marks = paintOrder(pack.marks).map { mark in
        "paint \(mark.stroke) \(mark.x) \(mark.y) \(mark.diameter) \(rgb(mark.color)) \(mark.opacity) \(mark.depth)"
    }
    return (header + marks).joined(separator: "\n") + "\n"
}

private func checkedPackReceipt(_ receipt: PrivateScenePackReceipt, owner: String) throws -> PrivateScenePackReceipt {
    guard receipt.confirmed(owner: owner) else { throw CocoaError(.coderInvalidValue) }
    if let pack = receipt.pack {
        let parsed = try parseScenePack(pack.recipe)
        let digest = SHA256.hash(data: Data(pack.recipe.utf8)).map { String(format: "%02x", $0) }.joined()
        guard canonicalPackRecipe(parsed) == pack.recipe, digest == pack.sha256 else {
            throw CocoaError(.coderInvalidValue)
        }
    }
    return receipt
}

private enum PackDraftReview {
    case openSaved(Int)
    case replace(Int, String)
    case close
}

/// The authenticated private slot is separate from the active profile scene.
@MainActor
struct ProfileScenePackPreview: View {
    @ObservedObject var session: PulseSession
    let subject: String
    let scenePreviewAllowed: Bool
    let enabled: Bool
    let close: () -> Void
    @Environment(\.scenePhase) private var phase

    @State private var source = ""
    @State private var pack: PrivateScenePack?
    @State private var problem: String?
    @State private var pan = 0.0
    @State private var compare = false
    @State private var showExample = false
    @State private var composing = true
    @State private var selectedLayer = 0
    @State private var layerUndo: PackLayerUndo?
    @State private var draftReview: PackDraftReview?
    @State private var stored: PrivateScenePackReceipt?
    @State private var knownRevision = 0
    @State private var pending: PrivateScenePackWrite?
    @State private var command: UUID?
    @State private var work: Task<Void, Never>?
    @State private var status: String?
    @State private var deleteReview: Int?
    @State private var openedSaved = false

    private var authority: PulseProfileSignedScope? {
        let api = session.api
        guard subject == api.userId else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, api, viewer: session.viewer?.id, subject: subject)
    }

    private var editing: Bool { enabled && command == nil && pending == nil && phase == .active && authority != nil }
    private var localPreview: Bool { scenePreviewAllowed || stored?.canSave == true }
    private var hasLocalDraft: Bool { !openedSaved && (!source.isEmpty || pack != nil) }

    private var draftReviewTitle: String {
        switch draftReview {
        case .openSaved: "Discard local edits and open the saved pack?"
        case .replace: "Replace the saved private pack?"
        case .close: pending != nil ? "Close without confirmation?" : "Discard this local draft?"
        case nil: ""
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Private scene pack").font(.headline)
            Text("Save stores one pack on your account only. It never appears on your profile or to connections.")
                .font(.caption).foregroundStyle(.secondary)
            if let snapshot = stored, snapshot.hasPack {
                Text(snapshot.canSave ? "A private pack is saved on your account." : "A private pack is saved but unavailable to open.")
                    .font(.caption).foregroundStyle(.secondary)
                if snapshot.pack != nil {
                    Button("Open saved pack") {
                        guard editing, stored?.revision == snapshot.revision, stored?.canSave == true else { return }
                        if hasLocalDraft { draftReview = .openSaved(snapshot.revision) }
                        else { openSaved(snapshot.revision) }
                    }.buttonStyle(.borderless).disabled(!editing)
                }
                Button("Delete saved pack", role: .destructive) {
                    if editing && stored?.revision == snapshot.revision { deleteReview = snapshot.revision }
                }.buttonStyle(.borderless).disabled(!editing || !snapshot.canDelete)
            }
            if localPreview { editor }
            if let status { Text(status).font(.caption).foregroundStyle(.secondary) }
            if command != nil { ProgressView("Checking your private pack…") }
            HStack {
                Button("Refresh saved pack") { runCommand() }.buttonStyle(.borderless)
                    .disabled(!enabled || command != nil)
                if let pending {
                    Button("Retry same request") { runCommand(pending) }.buttonStyle(.borderless)
                        .disabled(!enabled || command != nil)
                }
            }
            Button("Close pack editor") {
                if pending != nil || hasLocalDraft { draftReview = .close }
                else { close() }
            }.buttonStyle(.borderless).disabled(command != nil)
        }
        .task(id: authority) { if enabled && phase == .active { runCommand() } }
        .onChange(of: authority) { _, _ in reset() }
        .onChange(of: enabled) { _, value in if !value { reset() } }
        .onChange(of: phase) { _, value in if value != .active { reset() } }
        .onDisappear(perform: reset)
        .alert("Delete saved private pack?", isPresented: Binding(
            get: { deleteReview != nil }, set: { if !$0 { deleteReview = nil } }
        ), presenting: deleteReview) { reviewed in
            Button("Keep pack", role: .cancel) { deleteReview = nil }
            Button("Delete saved pack", role: .destructive) {
                deleteReview = nil
                guard editing else { return }
                guard let latest = stored, latest.revision == reviewed, latest.canDelete else {
                    status = "The saved pack changed before deletion. Refresh and review it again."
                    return
                }
                runCommand(.init(operationId: UUID().uuidString.lowercased(), expectedRevision: reviewed, recipe: nil))
            }
        } message: { _ in
            Text("This removes it from your account across devices. Your displayed profile scene won’t change.")
        }
        .confirmationDialog(draftReviewTitle, isPresented: Binding(
            get: { draftReview != nil }, set: { if !$0 { draftReview = nil } }
        ), titleVisibility: .visible, presenting: draftReview) { review in
            switch review {
            case .openSaved(let revision):
                Button("Discard and open", role: .destructive) { openSaved(revision) }
            case .replace(let revision, let recipe):
                Button("Replace saved pack", role: .destructive) { saveDraft(revision, recipe) }
            case .close:
                Button("Close editor", role: .destructive, action: close)
            }
            Button("Keep editing", role: .cancel) {}
        } message: { review in
            switch review {
            case .openSaved:
                Text("Your draft has not been saved. Opening the account copy will replace this local draft.")
            case .replace:
                Text("This draft will replace the current saved pack on all your devices. Your profile won’t change.")
            case .close:
                Text(pending != nil ? "A pending request may have completed. Reopen the editor to check your saved pack."
                     : "Closing discards these local edits. Your saved private pack stays as it is.")
            }
        }
    }

    private func openSaved(_ revision: Int) {
        guard editing else { return }
        guard let latest = stored, latest.revision == revision, latest.canSave,
              let saved = latest.pack, let loaded = try? parseScenePack(saved.recipe) else {
            status = "The saved pack changed before it could be opened. Refresh to confirm."
            return
        }
        source = saved.recipe; pack = loaded; composing = true; selectedLayer = 0; layerUndo = nil
        openedSaved = true; pan = 0; compare = false; problem = nil
    }

    private func saveDraft(_ revision: Int, _ recipe: String) {
        guard editing else { return }
        guard !compare, let latest = stored, latest.canSave, latest.revision == revision,
              latest.pack?.recipe != recipe, pack.map(canonicalPackRecipe) == recipe else {
            status = "The draft or saved pack changed before confirmation. Review it and try again."
            return
        }
        runCommand(.init(operationId: UUID().uuidString.lowercased(), expectedRevision: revision, recipe: recipe))
    }

    @ViewBuilder
    private var editor: some View {
        Text("Compose a private draft or paste a v1 recipe. Nothing changes on your profile.")
            .font(.caption).foregroundStyle(.secondary)
        if hasLocalDraft { Text("Local draft not saved to your account.").font(.caption.weight(.medium)) }
        Picker("Editing mode", selection: Binding(get: { composing }, set: changeMode)) {
            Text("Compose").tag(true)
            Text("Recipe").tag(false)
        }.pickerStyle(.segmented).disabled(!editing)
        if !composing { recipeEditor }
        if let problem { Text(problem).font(.caption).foregroundStyle(.red) }
        if let design = pack ?? (composing ? emptyPackComposition : nil) {
            scenePreview(design)
            if composing {
                compositionControls(design)
                if design.marks.isEmpty {
                    Text("Add at least one paint layer to save a pack.").font(.caption).foregroundStyle(.secondary)
                }
                if hasLocalDraft {
                    Button("Discard local draft") { if editing { clearRecipe() } }.buttonStyle(.borderless).disabled(!editing)
                }
            }
            if let snapshot = stored, snapshot.canSave, !design.marks.isEmpty {
                let canonical = canonicalPackRecipe(design)
                Button(snapshot.hasPack ? "Replace saved private pack" : "Save private pack") {
                    guard editing, !compare, stored?.revision == snapshot.revision, stored?.canSave == true,
                          pack.map(canonicalPackRecipe) == canonical else { return }
                    if snapshot.hasPack { draftReview = .replace(snapshot.revision, canonical) }
                    else { saveDraft(snapshot.revision, canonical) }
                }.buttonStyle(.borderedProminent).disabled(!editing || compare || canonical == snapshot.pack?.recipe)
            }
        }
    }

    @ViewBuilder
    private var recipeEditor: some View {
        Text("Paste a Scene Pack v1 recipe to preview it. Edits stay here until you save.")
            .font(.caption).foregroundStyle(.secondary)
        if pack?.marks.isEmpty == true {
            Text("This draft needs a paint layer before it becomes a recipe. Return to Compose to add one.")
                .font(.caption).foregroundStyle(.secondary)
        }
        TextEditor(text: Binding(get: { source }, set: { text in
            guard editing, !composing, text != source else { return }
            if text.utf8.prefix(scenePackLimit + 1).count <= scenePackLimit {
                source = text; problem = nil; pack = nil; openedSaved = false
                selectedLayer = 0; layerUndo = nil; compare = false; pan = 0
            } else { problem = "Paste no more than 1,536 ASCII characters." }
        }))
        .font(.system(.body, design: .monospaced))
        .autocorrectionDisabled().textInputAutocapitalization(.never)
        .frame(minHeight: 104, maxHeight: 136)
        .border(Color.secondary.opacity(0.35))
        .accessibilityLabel("Scene pack recipe")
        .privacySensitive().disabled(!editing)
        DisclosureGroup("Recipe format and example", isExpanded: $showExample) {
            Text("One world, one color wash, and up to eight paint lines: shape, x, y, size, RGB, opacity, depth.")
                .font(.caption).foregroundStyle(.secondary)
            Text("""
            ANUXEVE-SCENE/1
            world forest mist
            wash 233446 15
            paint halo 285 250 240 e8c19c 45 0
            paint ribbon 670 535 220 b7c8bd 31 1
            paint ridge 765 850 300 355447 60 2
            """).font(.system(.caption, design: .monospaced)).textSelection(.enabled)
        }
        HStack {
            Button("Preview pack", action: preview).buttonStyle(.borderedProminent)
                .disabled(!editing || source.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
            Button("Clear recipe") { if editing { clearRecipe() } }
                .buttonStyle(.borderless).disabled(!editing || (source.isEmpty && pack == nil && problem == nil))
        }
    }

    @ViewBuilder
    private func scenePreview(_ design: PrivateScenePack) -> some View {
        let canPlace = composing && editing && !compare && design.marks.indices.contains(selectedLayer)
        AnuxeveProfileScene(theme: design.setting, atmosphere: design.atmosphere)
            .id([design.setting, design.atmosphere])
            .frame(height: 204)
            .overlay { if !compare { paint(design, pan: pan).allowsHitTesting(false).accessibilityHidden(true) } }
            .overlay {
                if canPlace {
                    GeometryReader { proxy in
                        Color.clear.contentShape(Rectangle())
                            .gesture(SpatialTapGesture().onEnded { tap in
                                let size = proxy.size
                                guard size.width > 0, size.height > 0, !compare else { return }
                                let fx = Double(tap.location.x / size.width), fy = Double(tap.location.y / size.height)
                                updatePaint { layer in
                                    let offset = Double(layer.depth + 1) * 0.026 * pan
                                    layer.x = Int((min(1, max(0, fx - offset)) * 1_000).rounded())
                                    layer.y = Int((min(1, max(0, fy)) * 1_000).rounded())
                                }
                            })
                    }.accessibilityHidden(true)
                }
            }
            .clipShape(RoundedRectangle(cornerRadius: 16))
        Text(compare ? "Unchanged base scene" : canPlace ? "Tap the scene to place the selected layer, or use the position controls." : "Live local-time scene")
            .font(.caption).foregroundStyle(.secondary)
        Button(compare ? "Show painted draft" : "Compare base scene") { compare.toggle() }.buttonStyle(.borderless)
        if !compare {
            Text("Pan pack layers").font(.caption.weight(.medium))
            Slider(value: $pan, in: -1...1) { Text("Pan pack layers") }
        }
    }

    @ViewBuilder
    private func compositionControls(_ design: PrivateScenePack) -> some View {
        packPicker("Setting", editorSettings, design.setting) { value in changeComposition { $0.setting = value } }
        packPicker("Atmosphere", editorAtmospheres, design.atmosphere) { value in changeComposition { $0.atmosphere = value } }
        colorChoice("Scene wash", design.wash) { value in changeComposition { $0.wash = value } }
        packSlider("Wash opacity", value: design.washOpacity, range: 0...30, shown: "\(design.washOpacity)%") { value in
            changeComposition { $0.washOpacity = value }
        }
        Text("Paint layers · \(design.marks.count) of 8").font(.subheadline.weight(.semibold))
        Menu("Add paint layer") {
            ForEach(editorShapes.indices, id: \.self) { index in
                let shape = editorShapes[index]
                Button(shape.1) { addPaint(shape.0) }
            }
        }.disabled(!editing || design.marks.count >= 8)
        if !design.marks.isEmpty {
            let options = design.marks.enumerated().map { ($0.offset, "\($0.offset + 1) · \(paintLabel($0.element.stroke))") }
            packPicker("Select a layer", options, selectedLayer) { selectedLayer = $0 }
        }
        if design.marks.indices.contains(selectedLayer) {
            paintControls(design.marks[selectedLayer])
        }
        if let prior = layerUndo {
            Button("Undo layer change") {
                guard editing, composing, layerUndo?.id == prior.id else { return }
                changeComposition { $0 = prior.previous ?? emptyPackComposition }
                selectedLayer = prior.selection
            }.buttonStyle(.borderless).disabled(!editing)
        }
    }

    @ViewBuilder
    private func paintControls(_ mark: PrivateScenePack.Paint) -> some View {
        packPicker("Shape", editorShapes, mark.stroke) { value in updatePaint { $0.stroke = value } }
        colorChoice("Paint color", mark.color) { value in updatePaint { $0.color = value } }
        packPicker("Depth", editorDepths, mark.depth) { value in updatePaint { $0.depth = value } }
        packSlider("Horizontal position", value: mark.x, range: 0...1_000, shown: "\(mark.x / 10)%") { value in
            updatePaint { $0.x = value }
        }
        packSlider("Vertical position", value: mark.y, range: 0...1_000, shown: "\(mark.y / 10)%") { value in
            updatePaint { $0.y = value }
        }
        packSlider("Size", value: mark.diameter, range: 15...300, shown: "\(Double(mark.diameter) / 10)% of the shorter side") { value in
            updatePaint { $0.diameter = value }
        }
        packSlider("Paint opacity", value: mark.opacity, range: 5...65, shown: "\(mark.opacity)%") { value in
            updatePaint { $0.opacity = value }
        }
        Button("Remove selected layer", role: .destructive, action: removePaint).buttonStyle(.borderless).disabled(!editing)
    }

    private func colorChoice(_ label: String, _ rgb: Int, choose: @escaping (Int) -> Void) -> some View {
        HStack {
            RoundedRectangle(cornerRadius: 4)
                .fill(Color(red: Double((rgb >> 16) & 255) / 255, green: Double((rgb >> 8) & 255) / 255,
                            blue: Double(rgb & 255) / 255))
                .frame(width: 15, height: 15)
                .accessibilityHidden(true)
            packPicker(label, palette(rgb), rgb, choose: choose)
        }
    }

    private func packPicker<T: Hashable>(_ label: String, _ values: [(T, String)], _ selected: T,
                                         choose: @escaping (T) -> Void) -> some View {
        Picker(label, selection: Binding(get: { selected }, set: { if editing { choose($0) } })) {
            ForEach(values.indices, id: \.self) { index in Text(values[index].1).tag(values[index].0) }
        }.pickerStyle(.menu).disabled(!editing)
    }

    private func packSlider(_ label: String, value: Int, range: ClosedRange<Int>, shown: String,
                            change: @escaping (Int) -> Void) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text("\(label) · \(shown)").font(.caption.weight(.medium))
            Slider(value: Binding(get: { Double(value) }, set: { if editing { change(Int($0.rounded())) } }),
                   in: Double(range.lowerBound)...Double(range.upperBound), step: 1) { Text(label) }
                .accessibilityValue(shown).disabled(!editing)
        }
    }

    private func palette(_ rgb: Int) -> [(Int, String)] {
        if editorColors.contains(where: { $0.0 == rgb }) { return editorColors }
        return editorColors + [(rgb, "Current #" + String(format: "%06x", UInt32(rgb)))]
    }

    private func changeMode(_ visual: Bool) {
        guard editing, localPreview, visual != composing else { return }
        if visual && !source.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && pack.map(canonicalPackRecipe) != source {
            do { pack = try parseScenePack(source); selectedLayer = 0; layerUndo = nil; problem = nil }
            catch { problem = "Fix the recipe or clear it before opening the visual editor."; return }
        }
        composing = visual
        compare = false; pan = 0
    }

    private func changeComposition(layerChange: Bool = false, _ edit: (inout PrivateScenePack) -> Void) {
        guard editing, composing, localPreview else { return }
        layerUndo = layerChange ? PackLayerUndo(previous: pack, selection: selectedLayer) : nil
        var latest = pack ?? emptyPackComposition
        edit(&latest)
        pack = latest
        source = latest.marks.isEmpty ? "" : canonicalPackRecipe(latest)
        problem = nil; compare = false; openedSaved = false
    }

    private func updatePaint(_ edit: (inout PrivateScenePack.Paint) -> Void) {
        let index = selectedLayer
        guard let pack, pack.marks.indices.contains(index) else { return }
        changeComposition { draft in
            guard draft.marks.indices.contains(index) else { return }
            edit(&draft.marks[index])
        }
    }

    private func addPaint(_ shape: String) {
        let index = pack?.marks.count ?? 0
        guard editing, composing, index < 8 else { return }
        let x = [480, 280, 690, 390, 590, 230, 760, 510][index]
        changeComposition(layerChange: true) {
            $0.marks.append(.init(stroke: shape, x: x, y: shape == "ridge" ? 785 : 430,
                                  diameter: shape == "ridge" ? 270 : 195, color: editorColors[index % editorColors.count].0,
                                  opacity: 48, depth: 1))
        }
        selectedLayer = index
    }

    private func removePaint() {
        let index = selectedLayer
        guard editing, composing, let pack, pack.marks.indices.contains(index) else { return }
        changeComposition(layerChange: true) { _ = $0.marks.remove(at: index) }
        selectedLayer = min(index, max(0, pack.marks.count - 2))
    }

    private func clearRecipe() {
        source = ""; pack = nil; problem = nil; pan = 0; compare = false; openedSaved = false; selectedLayer = 0; layerUndo = nil
    }

    private func reset() {
        work?.cancel(); work = nil; command = nil
        stored = nil; knownRevision = 0; pending = nil; status = nil; deleteReview = nil; draftReview = nil
        composing = true; clearRecipe()
    }

    private func preview() {
        guard editing, !composing, !source.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return }
        do {
            if pack.map(canonicalPackRecipe) != source {
                pack = try parseScenePack(source); selectedLayer = 0; layerUndo = nil
            }
            pan = 0; compare = false; problem = nil
        } catch let error as ScenePackFormat {
            pack = nil; problem = error.message
        } catch {
            pack = nil; problem = "Couldn’t read this Scene Pack v1 recipe."
        }
    }

    private func cannotVerify() {
        stored = nil
        if openedSaved { clearRecipe() }
        status = pending == nil ? "Couldn’t verify the current saved pack. Refresh to confirm."
            : "Change not confirmed. Refresh or retry the same request."
    }

    private func observe(_ next: PrivateScenePackReceipt?, request: PrivateScenePackWrite?) {
        let revisionBeforeRead = knownRevision
        // A vanished or older reply must not rewind an acknowledged owner revision.
        guard (next?.revision ?? 0) >= revisionBeforeRead else { cannotVerify(); return }
        if let next { knownRevision = next.revision }
        stored = next
        if let request, next?.confirms(request) == true {
            pending = nil; layerUndo = nil
            if let recipe = request.recipe {
                source = recipe; openedSaved = true
                status = "Saved to your account only."
            } else {
                if openedSaved { clearRecipe() }
                status = "Saved private pack deleted."
            }
        } else if let request, let next, next.revision != request.expectedRevision {
            pending = nil
            status = "No matching receipt. The saved revision changed; refresh or review it before replacing."
        } else if let request, let next, request.recipe != nil && !next.canSave {
            pending = nil
            status = "Private saving is unavailable. The earlier request wasn’t confirmed."
        } else if request != nil {
            status = "Change not confirmed. Refresh or retry the same request."
        } else if let next, next.canSave {
            status = revisionBeforeRead > 0 && next.revision > revisionBeforeRead
                ? "The saved pack changed since your last check." : nil
        } else {
            status = next?.hasPack == true ? "Saved pack inactive. You can still delete it."
                : "Private storage isn’t available; eligible owners can still preview locally."
        }
        if openedSaved && (next?.canSave != true || next?.pack?.recipe != source) {
            clearRecipe()
        }
    }

    private func runCommand(_ request: PrivateScenePackWrite? = nil) {
        guard let signed = authority, enabled, phase == .active, command == nil else { return }
        let api = session.api, id = UUID()
        command = id
        if let request { pending = request }
        work = Task { @MainActor in
            defer { if command == id { command = nil; work = nil } }
            @MainActor func valid() -> Bool {
                !Task.isCancelled && enabled && phase == .active && authority == signed && command == id
            }
            do {
                guard valid() else { return }
                if let request {
                    do {
                        let reply = try await api.writePrivateScenePack(request, owns: valid)
                        guard valid() else { return }
                        let checked = try checkedPackReceipt(reply, owner: subject)
                        guard checked.confirms(request) else { throw CocoaError(.coderInvalidValue) }
                        observe(checked, request: request)
                        return
                    } catch {
                        guard valid() else { return }
                        // Ambiguous change: read current owner state, not a new write.
                    }
                }
                let response = try await api.privateScenePack()
                guard valid() else { return }
                let next = try response.map { try checkedPackReceipt($0, owner: subject) }
                observe(next, request: request ?? pending)
            } catch {
                if valid() { cannotVerify() }
            }
        }
    }

    private func paint(_ pack: PrivateScenePack, pan: Double) -> some View {
        Canvas { context, size in
            guard size.width > 0, size.height > 0 else { return }
            func pigment(_ rgb: Int, _ alpha: Double) -> Color {
                Color(red: Double((rgb >> 16) & 255) / 255, green: Double((rgb >> 8) & 255) / 255,
                      blue: Double(rgb & 255) / 255, opacity: alpha)
            }
            if pack.washOpacity > 0 {
                context.fill(Path(CGRect(origin: .zero, size: size)), with: .color(pigment(pack.wash, Double(pack.washOpacity) / 100)))
            }
            for mark in paintOrder(pack.marks) {
                let d = min(size.width, size.height) * CGFloat(mark.diameter) / 1_000
                let shift = CGFloat(mark.depth + 1) * size.width * 0.026 * CGFloat(pan)
                let center = CGPoint(x: size.width * CGFloat(mark.x) / 1_000 + shift,
                                     y: size.height * CGFloat(mark.y) / 1_000)
                let opacity = Double(mark.opacity) / 100
                let color = pigment(mark.color, opacity)
                func at(_ x: CGFloat, _ y: CGFloat) -> CGPoint { .init(x: center.x + d * x, y: center.y + d * y) }
                switch mark.stroke {
                case "halo":
                    guard d > 0 else { continue }
                    let ring = Path(ellipseIn: CGRect(x: center.x - d * 0.5, y: center.y - d * 0.5, width: d, height: d))
                    context.fill(ring, with: .radialGradient(Gradient(colors: [color, pigment(mark.color, 0)]),
                                             center: center, startRadius: 0, endRadius: d * 0.5))
                case "ridge":
                    var ridge = Path()
                    ridge.move(to: at(-0.72, 0.47))
                    ridge.addCurve(to: at(-0.09, -0.31), control1: at(-0.40, 0.39), control2: at(-0.27, -0.59))
                    ridge.addCurve(to: at(0.30, -0.14), control1: at(0.05, -0.12), control2: at(0.18, -0.06))
                    ridge.addCurve(to: at(0.77, 0.39), control1: at(0.50, -0.27), control2: at(0.63, 0.12))
                    ridge.addLine(to: at(0.77, 0.64)); ridge.addLine(to: at(-0.72, 0.64)); ridge.closeSubpath()
                    context.fill(ridge, with: .color(color))
                case "ribbon":
                    var arc = Path()
                    arc.move(to: at(-0.61, 0.30))
                    arc.addCurve(to: at(0.11, -0.12), control1: at(-0.35, 0.36), control2: at(-0.17, -0.50))
                    arc.addCurve(to: at(0.64, -0.29), control1: at(0.25, 0.09), control2: at(0.47, 0.10))
                    context.stroke(arc, with: .color(pigment(mark.color, opacity * 0.32)),
                                   style: StrokeStyle(lineWidth: d * 0.19, lineCap: .round))
                    context.stroke(arc, with: .color(color), style: StrokeStyle(lineWidth: d * 0.034, lineCap: .round))
                case "stars":
                    let stars: [(CGFloat, CGFloat, CGFloat)] = [(-0.29, 0.06, 0.107), (0.04, -0.17, 0.15), (0.29, 0.14, 0.083)]
                    for (dx, dy, r) in stars {
                        var diamond = Path()
                        diamond.move(to: at(dx, dy - r)); diamond.addLine(to: at(dx + r * 0.50, dy))
                        diamond.addLine(to: at(dx, dy + r)); diamond.addLine(to: at(dx - r * 0.50, dy)); diamond.closeSubpath()
                        context.fill(diamond, with: .color(color))
                    }
                default: break
                }
            }
        }
    }
}
