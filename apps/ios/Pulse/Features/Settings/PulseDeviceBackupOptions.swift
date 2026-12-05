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
    @State private var runner: Task<Void, Never>?
    @State private var message: String?
    private struct Review {
        let current: PulseDevicePreferenceBackup
        let replacement: PulseDevicePreferenceBackup
        let generation: UUID
    }
    @State private var preview: Review?

    var body: some View {
        if !owner.isEmpty {
            VStack(alignment: .leading, spacing: 8) {
                Text("Backup options").font(.subheadline.weight(.semibold))
                Text("Save or restore an encrypted file with motion, minimum text size, contrast, and two chat-photo preferences. Chats, drafts, media, and permissions are not included.")
                    .font(.footnote).foregroundStyle(.secondary)
                Button("Create encrypted settings backup") {
                    message = nil
                    entry = .create
                }
                Button("Choose a settings backup") {
                    message = nil
                    choosing = true
                }
                if let preview { review(preview) }
                if busy && !exporting { ProgressView("Preparing backup…").font(.footnote) }
                if let message { Text(message).font(.footnote).foregroundStyle(.secondary) }
            }
            .disabled(busy)
            .sheet(item: $entry, onDismiss: resetPassphrase) { kind in passphraseSheet(kind) }
            .fileImporter(isPresented: $choosing, allowedContentTypes: [.pulseDeviceBackup, .data], onCompletion: chooseBackup)
            .fileExporter(isPresented: $exporting, document: document,
                contentType: .pulseDeviceBackup, defaultFilename: "Anuxeve-device-settings") { result in
                document = nil
                switch result {
                case .success: message = "Encrypted settings backup saved."
                case .failure: message = "Couldn’t save the backup. Choose another destination and try again."
                }
            }
            .onChange(of: exporting) { _, active in
                if !active { busy = false }
            }
            .onDisappear {
                runner?.cancel()
                runner = nil
                input = nil
                document = nil
                preview = nil
                resetPassphrase()
            }
        }
    }

    private func passphraseSheet(_ kind: Entry) -> some View {
        NavigationStack {
            Form {
                Text(kind == .create ? "Use a unique passphrase of 12 or more characters. It isn’t stored and can’t be recovered."
                    : "Enter the passphrase you used when creating this file.")
                SecureField("Passphrase", text: $passphrase).textContentType(.none)
                if kind == .create {
                    SecureField("Confirm passphrase", text: $repeated).textContentType(.none)
                }
                Button(kind == .create ? "Choose where to save" : "Review settings") { unlock(kind) }
                    .disabled(!PulseDeviceBackup.acceptable(passphrase) || (kind == .create && passphrase != repeated))
            }
            .onChange(of: passphrase) { _, value in if value.count > 256 { passphrase = String(value.prefix(256)) } }
            .onChange(of: repeated) { _, value in if value.count > 256 { repeated = String(value.prefix(256)) } }
            .navigationTitle(kind == .create ? "Protect backup" : "Unlock backup")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .cancellationAction) {
                Button("Cancel") { entry = nil }
            } }
            .presentationDetents([.medium, .large])
        }
    }

    private func review(_ review: Review) -> some View {
        let backup = review.replacement
        return VStack(alignment: .leading, spacing: 5) {
            Divider()
            Text("Replace these five device settings?").font(.subheadline.weight(.semibold))
            let current = review.current
            Text(change("Motion", motionLabel(current.motion), motionLabel(backup.motion)))
            Text(change("Minimum text", current.textSize.capitalized, backup.textSize.capitalized))
            Text(change("Increased contrast", current.contrast ? "On" : "Off", backup.contrast ? "On" : "Off"))
            Text(change("Photo downloads", downloadLabel(current.photoDownload), downloadLabel(backup.photoDownload)))
            Text(change("Photo quality", qualityLabel(current.photoQuality), qualityLabel(backup.photoQuality)))
            Button("Restore five settings") {
                self.preview = nil
                do {
                    guard session.viewer?.id == owner, session.sessionGeneration == review.generation,
                          try prefs.restoreDevicePreferenceBackup(backup, replacing: review.current) else {
                        message = "The account or device settings changed. Open the backup again to review before restoring."
                        return
                    }
                    message = "Device settings restored."
                } catch {
                    message = "Couldn’t restore these settings."
                }
            }
            Button("Cancel restore") { preview = nil }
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
        busy = true
        runner = Task {
            do {
                let contents = try await Task.detached(priority: .userInitiated) { try PulseDeviceBackup.read(url) }.value
                guard !Task.isCancelled else { return }
                input = contents
                entry = .open
            } catch {
                if !Task.isCancelled { message = "Couldn’t read this backup file." }
            }
            if !Task.isCancelled { busy = false }
        }
    }

    private func unlock(_ kind: Entry) {
        let phrase = passphrase
        let source = input
        let current = prefs.devicePreferenceBackup
        let generation = session.sessionGeneration
        resetPassphrase()
        entry = nil
        busy = true
        runner = Task {
            do {
                if kind == .create {
                    let contents = try await Task.detached(priority: .userInitiated) {
                        try PulseDeviceBackup.seal(current, phrase: phrase)
                    }.value
                    guard !Task.isCancelled else { return }
                    document = PulseDeviceBackupDocument(data: contents)
                    exporting = true
                } else {
                    guard let source else { throw PulseDeviceBackup.Failure.invalid }
                    let restored = try await Task.detached(priority: .userInitiated) {
                        try PulseDeviceBackup.open(source, phrase: phrase)
                    }.value
                    guard !Task.isCancelled else { return }
                    busy = false
                    guard session.viewer?.id == owner, session.sessionGeneration == generation else { return }
                    preview = Review(current: prefs.devicePreferenceBackup, replacement: restored, generation: generation)
                }
            } catch {
                if !Task.isCancelled {
                    busy = false
                    message = kind == .create ? "Couldn’t prepare the backup." :
                        "Couldn’t unlock the file. The passphrase may be wrong or the backup may be invalid."
                }
            }
        }
    }

    private func resetPassphrase() {
        passphrase = ""
        repeated = ""
        input = nil
    }
}
