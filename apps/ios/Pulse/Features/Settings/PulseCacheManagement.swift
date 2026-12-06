import SwiftUI

/// A queued clear may start only while its review still belongs to this view.
private final class CacheClearPermit: @unchecked Sendable {
    private let lock = NSLock()
    private var valid = true

    func revoke() {
        lock.lock()
        valid = false
        lock.unlock()
    }

    func claim() -> Bool {
        lock.lock()
        defer { lock.unlock() }
        guard valid else { return false }
        valid = false
        return true
    }
}

/// The shared URL-loading cache is distinct from retained attachment files,
/// recording and upload journals, ephemeral sessions, and the SQLite store.
private actor PulseURLCacheMaintenance {
    static let shared = PulseURLCacheMaintenance()
    func usage() -> Sample {
        let cache = URLCache.shared
        return Sample(disk: cache.currentDiskUsage, memory: cache.currentMemoryUsage)
    }
    struct Sample: Sendable {
        let disk: Int
        let memory: Int
    }

    func clear(using permit: CacheClearPermit) throws -> Sample {
        let cache = URLCache.shared
        try Task.checkCancellation()
        guard permit.claim() else { throw CancellationError() }
        cache.removeAllCachedResponses()
        return Sample(disk: cache.currentDiskUsage, memory: cache.currentMemoryUsage)
    }
}

@MainActor
struct PulseCacheManagement: View {
    @Environment(\.scenePhase) private var phase
    @State private var foreground = UUID()
    @State private var sample = UUID()
    @State private var usage: PulseURLCacheMaintenance.Sample?
    @State private var confirm = false
    @State private var confirmedForeground: UUID?
    @State private var operation: UUID?
    @State private var permit: CacheClearPermit?
    @State private var note: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 7) {
            Text("Network cache").font(.subheadline.weight(.semibold))
            if let usage, operation == nil {
                Text("On disk: \(formatted(usage.disk))").font(.footnote).foregroundStyle(.secondary)
                Text("In memory: \(formatted(usage.memory))").font(.footnote).foregroundStyle(.secondary)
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
            Button("Measure again") {
                guard phase == .active, operation == nil else { return }
                usage = nil; note = nil; sample = UUID()
            }.disabled(operation != nil || phase != .active)
            if operation != nil { ProgressView("Clearing and measuring network cache…") }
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
                note = nil; usage = nil; sample = UUID()
                permit = CacheClearPermit()
                operation = UUID()
            }
            Button("Cancel", role: .cancel) { confirmedForeground = nil }
        } message: {
            Text("Content may reload from the network. Your chats and saved files are kept.")
        }
    }

    private func formatted(_ bytes: Int) -> String {
        ByteCountFormatter.string(fromByteCount: Int64(bytes), countStyle: .file)
    }

    private func invalidateReview() {
        permit?.revoke()
        permit = nil
        foreground = UUID()
        confirmedForeground = nil
        confirm = false
        usage = nil
        note = nil
    }

    private func measure() async {
        guard phase == .active, operation == nil else { return }
        let stamp = foreground, ticket = sample
        let measured = await PulseURLCacheMaintenance.shared.usage()
        guard !Task.isCancelled, phase == .active, ticket == sample, stamp == foreground, operation == nil else { return }
        usage = measured
    }

    private func clearConfirmed() async {
        guard let ticket = operation else { return }
        let stamp = foreground
        defer {
            if operation == ticket {
                permit?.revoke()
                permit = nil
                operation = nil
                if phase == .active && usage == nil { sample = UUID() }
            }
        }
        guard !Task.isCancelled, phase == .active, confirmedForeground == stamp, let permit else { return }
        confirmedForeground = nil
        do {
            let remaining = try await PulseURLCacheMaintenance.shared.clear(using: permit)
            guard !Task.isCancelled, phase == .active, foreground == stamp, operation == ticket else { return }
            usage = remaining
            note = remaining.disk == 0 && remaining.memory == 0 ? "Network cache cleared." :
                "Some network responses were cached again after clearing."
        } catch is CancellationError {
            return
        } catch {
            if phase == .active, foreground == stamp, operation == ticket {
                note = "Couldn’t confirm that the network cache was cleared."
            }
        }
    }
}
