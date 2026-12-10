import Combine
import SwiftUI
import UIKit

/// A queued clear may start only while its review still belongs to this view.
private final class CacheClearPermit: @unchecked Sendable {
    private let lock = NSLock()
    private enum State: Equatable { case proposed, approved, spent }
    private var state = State.proposed

    func approve() -> Bool {
        lock.lock(); defer { lock.unlock() }
        guard state == .proposed else { return false }
        state = .approved; return true
    }
    func revoke() {
        lock.lock(); state = .spent; lock.unlock()
    }
    func claim() -> Bool {
        lock.lock(); defer { lock.unlock() }
        guard state == .approved else { return false }
        state = .spent; return true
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

private struct CacheClearReview: Identifiable, Sendable {
    let id = UUID()
    let visit: UUID
    let reading: PulseURLCacheMaintenance.Sample
    let permit = CacheClearPermit()
}

@MainActor
struct PulseCacheManagement: View {
    @Environment(\.scenePhase) private var phase
    @State private var foreground = UUID()
    @State private var sample = UUID()
    @State private var usage: PulseURLCacheMaintenance.Sample?
    @State private var proposed: CacheClearReview?
    @State private var accepted: CacheClearReview?
    @State private var note: String?
    private enum Focus: Hashable { case open, review, result }
    @AccessibilityFocusState private var focus: Focus?

    private var active: Bool { phase == .active && UIApplication.shared.applicationState == .active }

    var body: some View {
        VStack(alignment: .leading, spacing: 7) {
            Text("Network cache").font(.subheadline.weight(.semibold))
            if proposed == nil && accepted == nil {
                if let usage {
                    Text("On disk: \(formatted(usage.disk))").font(.footnote).foregroundStyle(.secondary)
                    Text("In memory: \(formatted(usage.memory))").font(.footnote).foregroundStyle(.secondary)
                } else { ProgressView("Measuring network cache…") }
            }
            Text("Clears replaceable network responses on this device. Chats, drafts, and saved attachments stay.")
                .font(.footnote).foregroundStyle(.secondary)
            if let review = proposed {
                VStack(alignment: .leading, spacing: 6) {
                    Text("Review network cache clearing").font(.subheadline.weight(.semibold))
                        .accessibilityAddTraits(.isHeader).accessibilityFocused($focus, equals: .review)
                    Text("Last measured on disk: \(formatted(review.reading.disk))")
                    Text("Last measured in memory: \(formatted(review.reading.memory))")
                    Text("Cache usage can change while you review. These are not guaranteed savings.")
                    Text("Content may reload from the network. Your chats and saved files are kept.")
                    Button("Keep cache") { cancel(review) }.buttonStyle(.bordered)
                    Button("Clear network cache", role: .destructive) { submit(review) }.buttonStyle(.bordered)
                }.font(.footnote).accessibilityElement(children: .contain)
            } else if accepted == nil {
                Button("Clear network cache…") {
                    guard active, proposed == nil, accepted == nil, let usage else { return }
                    note = nil; proposed = CacheClearReview(visit: foreground, reading: usage); focus = .review
                }.disabled(!active || usage == nil).accessibilityFocused($focus, equals: .open)
                Button("Measure again") {
                    guard active, proposed == nil, accepted == nil else { return }
                    usage = nil; note = nil; sample = UUID()
                }.disabled(!active)
            }
            if accepted != nil { ProgressView("Clearing and measuring network cache…") }
            if let note { Text(note).font(.footnote).foregroundStyle(.secondary).accessibilityFocused($focus, equals: .result) }
        }
        .task(id: sample) { await measure() }
        .task(id: accepted?.id) { [review = accepted] in if let review { await clearConfirmed(review) } }
        .onReceive(NotificationCenter.default.publisher(for: UIApplication.willResignActiveNotification)) { _ in invalidateReview() }
        .onChange(of: phase) { _, next in
            if next != .active { invalidateReview() }
            else if accepted == nil { sample = UUID() }
        }
        .onDisappear { invalidateReview() }
    }

    private func formatted(_ bytes: Int) -> String {
        ByteCountFormatter.string(fromByteCount: Int64(bytes), countStyle: .file)
    }
    private func cancel(_ review: CacheClearReview) {
        guard proposed?.id == review.id else { return }
        review.permit.revoke(); proposed = nil; focus = .open
    }
    private func submit(_ review: CacheClearReview) {
        guard active, proposed?.id == review.id, foreground == review.visit, accepted == nil, review.permit.approve() else { return }
        proposed = nil; accepted = review; usage = nil; note = nil; sample = UUID()
    }
    private func invalidateReview() {
        proposed?.permit.revoke(); accepted?.permit.revoke()
        proposed = nil; accepted = nil; foreground = UUID(); usage = nil; note = nil; focus = nil
    }

    private func measure() async {
        guard phase == .active, accepted == nil, proposed == nil else { return }
        let stamp = foreground, ticket = sample
        let measured = await PulseURLCacheMaintenance.shared.usage()
        guard !Task.isCancelled, phase == .active, ticket == sample, stamp == foreground, accepted == nil, proposed == nil else { return }
        usage = measured
    }
    private func owns(_ review: CacheClearReview) -> Bool {
        active && foreground == review.visit && accepted?.id == review.id && !Task.isCancelled
    }
    private func clearConfirmed(_ review: CacheClearReview) async {
        defer {
            review.permit.revoke()
            if accepted?.id == review.id {
                accepted = nil
                if phase == .active && usage == nil { sample = UUID() }
            }
        }
        guard owns(review) else { return }
        do {
            let remaining = try await PulseURLCacheMaintenance.shared.clear(using: review.permit)
            guard owns(review) else { return }
            usage = remaining
            note = remaining.disk == 0 && remaining.memory == 0 ? "Network cache cleared." :
                "Some network responses were cached again after clearing."
            focus = .result
        } catch is CancellationError { return }
        catch {
            if owns(review) { note = "Couldn’t confirm that the network cache was cleared."; focus = .result }
        }
    }
}
