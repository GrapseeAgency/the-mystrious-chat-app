import SwiftUI

/// The shared URL-loading cache is distinct from retained attachment files,
/// recording and upload journals, ephemeral sessions, and the SQLite store.
private actor PulseURLCacheMaintenance {
    static let shared = PulseURLCacheMaintenance()
    func diskUsage() -> Int { URLCache.shared.currentDiskUsage }
    func clear() throws -> Int {
        try Task.checkCancellation()
        let cache = URLCache.shared
        cache.removeAllCachedResponses()
        return cache.currentDiskUsage
    }
}

@MainActor
struct PulseCacheManagement: View {
    @Environment(\.scenePhase) private var phase
    @State private var foreground = UUID()
    @State private var sample = UUID()
    @State private var bytes: Int?
    @State private var confirm = false
    @State private var confirmedForeground: UUID?
    @State private var operation: UUID?
    @State private var note: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 7) {
            Text("Network cache").font(.subheadline.weight(.semibold))
            if let bytes, operation == nil {
                Text(ByteCountFormatter.string(fromByteCount: Int64(bytes), countStyle: .file) + " on disk")
                    .font(.footnote).foregroundStyle(.secondary)
            } else if operation == nil {
                ProgressView("Measuring network cache…")
            }
            Text("Clears replaceable network responses on this device. Chats, drafts, and saved attachments stay.")
                .font(.footnote).foregroundStyle(.secondary)
            Button("Clear network cache") {
                guard phase == .active, operation == nil else { return }
                confirmedForeground = foreground
                confirm = true
            }.disabled(operation != nil || phase != .active)
            if operation != nil { ProgressView("Clearing network cache…") }
            if let note { Text(note).font(.footnote).foregroundStyle(.secondary) }
        }
        .task(id: sample) { await measure() }
        .task(id: operation) { await clearConfirmed() }
        .onChange(of: phase) { _, next in
            if next != .active { invalidateReview() }
            else if operation == nil { sample = UUID() }
        }
        .onDisappear { invalidateReview(); operation = nil }
        .confirmationDialog("Clear network cache?", isPresented: $confirm, titleVisibility: .visible) {
            Button("Clear network cache", role: .destructive) {
                guard phase == .active, confirmedForeground == foreground, operation == nil else { return }
                note = nil; bytes = nil; sample = UUID(); operation = UUID()
            }
            Button("Cancel", role: .cancel) { confirmedForeground = nil }
        } message: {
            Text("Content may reload from the network. Your chats and saved files are kept.")
        }
    }

    private func invalidateReview() {
        foreground = UUID()
        confirmedForeground = nil
        confirm = false
        bytes = nil
        note = nil
    }

    private func measure() async {
        guard phase == .active, operation == nil else { return }
        let stamp = foreground, ticket = sample
        let measured = await PulseURLCacheMaintenance.shared.diskUsage()
        guard !Task.isCancelled, phase == .active, ticket == sample, stamp == foreground, operation == nil else { return }
        bytes = measured
    }

    private func clearConfirmed() async {
        guard let ticket = operation else { return }
        let stamp = foreground
        defer {
            if operation == ticket {
                operation = nil
                if phase == .active && bytes == nil { sample = UUID() }
            }
        }
        guard !Task.isCancelled, phase == .active, confirmedForeground == stamp else { return }
        confirmedForeground = nil
        do {
            let remaining = try await PulseURLCacheMaintenance.shared.clear()
            guard !Task.isCancelled, phase == .active, foreground == stamp, operation == ticket else { return }
            bytes = remaining
            note = remaining == 0 ? "Network cache cleared." :
                "Some network responses are on disk again after clearing."
        } catch is CancellationError {
            return
        } catch {
            if phase == .active, foreground == stamp, operation == ticket {
                note = "Couldn’t confirm that the network cache was cleared."
            }
        }
    }
}
