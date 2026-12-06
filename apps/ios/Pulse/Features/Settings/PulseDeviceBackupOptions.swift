import SwiftUI
import UniformTypeIdentifiers

private extension UTType {
    static let pulseDeviceBackup = UTType(exportedAs: "app.pulse.device-preference-backup", conformingTo: .data)
}

private struct PulseDeviceBackupDocument: FileDocument {
    static var readableContentTypes: [UTType] { [.pulseDeviceBackup] }
    let data: Data

    init(data: Data) { self.data = data }

    init(configuration: ReadConfiguration) throws {
        guard let data = configuration.file.regularFileContents, data.count <= PulseDeviceBackup.limit else {
            throw PulseDeviceBackup.Failure.invalid
        }
        self.data = data
    }

    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
        FileWrapper(regularFileWithContents: data)
    }
}

@MainActor
struct PulseDeviceBackupOptions: View {
    @Environment(\.scenePhase) private var phase
    @ObservedObject var prefs: PulsePrefs
    @ObservedObject var session: PulseSession
    let owner: String

    private enum Entry: String, Identifiable {
        case create, open
        var id: String { rawValue }
    }

    @State private var entry: Entry?
    @State private var passphrase = ""
    @State private var repeated = ""
    @State private var input: Data?
    @State private var document: PulseDeviceBackupDocument?
    @State private var choosing = false
    @State private var exporting = false
    @State private var busy = false
    @State private var stage: Stage?
    @State private var exportGeneration: UUID?
    private enum Stage: String {
        case reading = "Reading encrypted backup…"
        case sealing = "Encrypting selected device settings…"
        case opening = "Unlocking and validating backup…"
    }
    @State private var runner: Task<Void, Never>?
    @State private var message: String?
    @State private var unlockError = false
    private struct Review {
        let current: PulseDevicePreferenceBackup
        let replacement: PulseDevicePreferenceBackup
        let generation: UUID
        var changed: Int {
            [current.motion != replacement.motion, current.textSize != replacement.textSize,
             current.contrast != replacement.contrast, current.photoDownload != replacement.photoDownload,
             current.photoQuality != replacement.photoQuality].filter { $0 }.count
        }
    }
    @State private var preview: Review?

    var body: some View {
        if !owner.isEmpty {
            VStack(alignment: .leading, spacing: 8) {
                Text("Backup options").font(.subheadline.weight(.semibold))
                Text("Save or restore an encrypted file with motion, minimum text size, contrast, and two chat-photo preferences. Chats, drafts, media, and permissions are not included.")
                    .font(.footnote).foregroundStyle(.secondary)
                Button("Create encrypted settings backup") {
                    guard preview == nil else { return }
                    message = nil
                    entry = .create
                }.disabled(busy || preview != nil || phase != .active)
                Button("Choose a settings backup") {
                    guard preview == nil else { return }
                    message = nil
                    choosing = true
                }.disabled(busy || preview != nil || phase != .active)
                if let preview { review(preview) }
                if busy, !exporting, let stage { ProgressView(stage.rawValue).font(.footnote) }
                if let message { Text(message).font(.footnote).foregroundStyle(.secondary) }
            }
            .sheet(item: $entry, onDismiss: resetPassphrase) { kind in passphraseSheet(kind) }
            .fileImporter(isPresented: $choosing, allowedContentTypes: [.pulseDeviceBackup, .data], onCompletion: chooseBackup)
            .fileExporter(isPresented: $exporting, document: document,
                contentType: .pulseDeviceBackup, defaultFilename: "Anuxeve-device-settings") { result in
                let generation = exportGeneration
                document = nil; exportGeneration = nil; stage = nil
                guard let generation, owns(generation) else { return }
                switch result {
                case .success: message = "Encrypted settings backup saved."
                case .failure: message = "Couldn’t save the backup. Choose another destination and try again."
                }
            }
            .onChange(of: exporting) { _, active in
                if !active { busy = false }
            }
            .onDisappear(perform: revokeWork)
            .onChange(of: session.ready) { _, ready in if !ready { revokeWork() } }
            .onChange(of: session.sessionGeneration) { _, _ in revokeWork() }
            .onChange(of: session.api.baseURL) { _, _ in revokeWork() }
            .onChange(of: phase) { _, next in
                if next == .background && !choosing && !exporting { revokeWork() }
            }
        }
    }

    private func passphraseSheet(_ kind: Entry) -> some View {
        NavigationStack {
            Form {
                Text(kind == .create ? "Use a unique passphrase of 12 or more characters. It isn’t stored and can’t be recovered."
                    : "Enter the passphrase you used when creating this file.")
                if kind == .open && unlockError {
                    Text("Couldn’t unlock this file. Check the passphrase and try again.")
                        .foregroundStyle(.red)
                }
                if busy, let stage { ProgressView(stage.rawValue) }
                SecureField("Passphrase", text: $passphrase).textContentType(.none).disabled(busy)
                if kind == .create {
                    SecureField("Confirm passphrase", text: $repeated).textContentType(.none)
                }
                Button(kind == .create ? "Choose where to save" : "Review settings") { unlock(kind) }
                    .disabled(busy || !PulseDeviceBackup.acceptable(passphrase) || (kind == .create && passphrase != repeated))
            }
            .onChange(of: passphrase) { _, value in
                if !value.isEmpty { unlockError = false }
                if value.count > 256 { passphrase = String(value.prefix(256)) }
            }
            .onChange(of: repeated) { _, value in if value.count > 256 { repeated = String(value.prefix(256)) } }
            .navigationTitle(kind == .create ? "Protect backup" : "Unlock backup")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .cancellationAction) {
                Button("Cancel") {
                    runner?.cancel()
                    runner = nil
                    busy = false
                    entry = nil
                    resetPassphrase()
                }
            } }
            .presentationDetents([.medium, .large])
            .interactiveDismissDisabled(busy)
        }
    }

    private func review(_ review: Review) -> some View {
        let backup = review.replacement
        return VStack(alignment: .leading, spacing: 5) {
            Divider()
            Text(review.changed == 0 ? "Settings already match" : "Review device settings").font(.subheadline.weight(.semibold))
            Text("\(review.changed) of 5 settings would change.").font(.caption).foregroundStyle(.secondary)
            let current = review.current
            Text(change("Motion", motionLabel(current.motion), motionLabel(backup.motion)))
            Text(change("Minimum text", current.textSize.capitalized, backup.textSize.capitalized))
            Text(change("Increased contrast", current.contrast ? "On" : "Off", backup.contrast ? "On" : "Off"))
            Text(change("Photo downloads", downloadLabel(current.photoDownload), downloadLabel(backup.photoDownload)))
            Text(change("Photo quality", qualityLabel(current.photoQuality), qualityLabel(backup.photoQuality)))
            Button(review.changed == 0 ? "Done" : "Restore reviewed settings") {
                guard phase == .active, self.preview?.generation == review.generation else { return }
                self.preview = nil
                guard review.changed > 0 else { return }
                do {
                    guard owns(review.generation),
                          try prefs.restoreDevicePreferenceBackup(backup, replacing: review.current) else {
                        message = "The account or device settings changed. Open the backup again to review before restoring."
                        return
                    }
                    message = "Device settings restored."
                } catch {
                    message = "Couldn’t restore these settings."
                }
            }
            if review.changed > 0 { Button("Cancel restore") { preview = nil } }
        }
        .font(.footnote)
    }

    private func change(_ name: String, _ current: String, _ replacement: String) -> String {
        current == replacement ? "\(name): \(current) (unchanged)" : "\(name): \(current) → \(replacement)"
    }

    private func motionLabel(_ value: String) -> String { value == "standard" ? "Full" : value.capitalized }
    private func downloadLabel(_ value: String) -> String { value == "any" ? "Any network" : value.capitalized }
    private func qualityLabel(_ value: String) -> String {
        value == "saver" ? "Data saver" : value == "detail" ? "More detail" : "Balanced"
    }

    private func chooseBackup(_ result: Result<URL, Error>) {
        guard case let .success(url) = result else { return }
        let generation = session.sessionGeneration
        guard owns(generation) else { return }
        busy = true; stage = .reading
        runner = Task {
            defer { if !Task.isCancelled, owns(generation) { busy = false; stage = nil } }
            do {
                let work = Task.detached(priority: .userInitiated) { try PulseDeviceBackup.read(url) }
                let contents = try await withTaskCancellationHandler(operation: { try await work.value }, onCancel: { work.cancel() })
                guard !Task.isCancelled, owns(generation) else { return }
                input = contents
                entry = .open
            } catch {
                if !Task.isCancelled { message = "Couldn’t read this backup file." }
            }
        }
    }

    private func unlock(_ kind: Entry) {
        let phrase = passphrase
        let source = input
        let current = prefs.devicePreferenceBackup
        let generation = session.sessionGeneration
        guard !busy, phase == .active, owns(generation) else { return }
        passphrase = ""
        repeated = ""
        unlockError = false
        if kind == .create { entry = nil }
        busy = true; stage = kind == .create ? .sealing : .opening
        runner = Task {
            defer { if !Task.isCancelled, owns(generation), !exporting { busy = false; stage = nil } }
            do {
                if kind == .create {
                    let work = Task.detached(priority: .userInitiated) {
                        try PulseDeviceBackup.seal(current, phrase: phrase)
                    }
                    let contents = try await withTaskCancellationHandler(operation: { try await work.value }, onCancel: { work.cancel() })
                    guard !Task.isCancelled, owns(generation) else { return }
                    guard phase == .active else { return }
                    document = PulseDeviceBackupDocument(data: contents)
                    exportGeneration = generation
                    exporting = true
                } else {
                    guard let source else { throw PulseDeviceBackup.Failure.invalid }
                    let work = Task.detached(priority: .userInitiated) {
                        try PulseDeviceBackup.open(source, phrase: phrase)
                    }
                    let restored = try await withTaskCancellationHandler(operation: { try await work.value }, onCancel: { work.cancel() })
                    guard !Task.isCancelled, phase == .active, owns(generation) else { return }
                    busy = false
                    entry = nil
                    input = nil
                    preview = Review(current: prefs.devicePreferenceBackup, replacement: restored, generation: generation)
                }
            } catch PulseDeviceBackup.Failure.authentication {
                if !Task.isCancelled, owns(generation), kind == .open {
                    busy = false
                    unlockError = true
                }
            } catch {
                if !Task.isCancelled, owns(generation) {
                    busy = false
                    entry = nil
                    input = nil
                    message = kind == .create ? "Couldn’t prepare the backup." :
                        "This file doesn’t contain supported device settings."
                }
            }
        }
    }

    private func owns(_ generation: UUID) -> Bool {
        session.ready && session.viewer?.id == owner && session.sessionGeneration == generation
    }

    private func revokeWork() {
        runner?.cancel()
        runner = nil
        choosing = false
        exporting = false
        document = nil
        exportGeneration = nil
        stage = nil
        message = nil
        preview = nil
        entry = nil
        busy = false
        resetPassphrase()
    }

    private func resetPassphrase() {
        passphrase = ""
        repeated = ""
        input = nil
        unlockError = false
    }
}
