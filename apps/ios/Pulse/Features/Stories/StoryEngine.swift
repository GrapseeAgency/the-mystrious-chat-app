import SwiftUI

// MARK: - Story palette (web AVATAR_GRADIENTS parity)

/// The 8 story gradient stages - Tailwind palette values matching the web
/// (from-*-400 to-*-600). Unknown keys degrade to emerald (server default).
enum StoryPalette {
    static let keys = ["emerald", "rose", "amber", "violet", "teal", "orange", "pink", "cyan"]
    static let defaultKey = "emerald"

    /// from → to color pair per key (hex values are the Tailwind 400/600 stops).
    private static let stages: [String: (Color, Color)] = [
        "emerald": (Color(red: 0x34 / 255, green: 0xD3 / 255, blue: 0x99 / 255), Color(red: 0x05 / 255, green: 0x96 / 255, blue: 0x69 / 255)),
        "rose": (Color(red: 0xFB / 255, green: 0x71 / 255, blue: 0x85 / 255), Color(red: 0xE1 / 255, green: 0x1D / 255, blue: 0x48 / 255)),
        "amber": (Color(red: 0xFB / 255, green: 0xBF / 255, blue: 0x24 / 255), Color(red: 0xD9 / 255, green: 0x77 / 255, blue: 0x06 / 255)),
        "violet": (Color(red: 0xA7 / 255, green: 0x8B / 255, blue: 0xFA / 255), Color(red: 0x7C / 255, green: 0x3A / 255, blue: 0xED / 255)),
        "teal": (Color(red: 0x2D / 255, green: 0xD4 / 255, blue: 0xBF / 255), Color(red: 0x0D / 255, green: 0x94 / 255, blue: 0x88 / 255)),
        "orange": (Color(red: 0xFB / 255, green: 0x92 / 255, blue: 0x3C / 255), Color(red: 0xEA / 255, green: 0x58 / 255, blue: 0x0C / 255)),
        "pink": (Color(red: 0xF4 / 255, green: 0x72 / 255, blue: 0xB6 / 255), Color(red: 0xDB / 255, green: 0x27 / 255, blue: 0x77 / 255)),
        "cyan": (Color(red: 0x22 / 255, green: 0xD3 / 255, blue: 0xEE / 255), Color(red: 0x08 / 255, green: 0x91 / 255, blue: 0xB2 / 255)),
    ]

    static func pair(for key: String?) -> (Color, Color) {
        stages[key ?? ""] ?? stages[defaultKey]!
    }

    static func gradient(for key: String?) -> LinearGradient {
        let (from, to) = pair(for: key)
        return LinearGradient(colors: [from, to], startPoint: .topLeading, endPoint: .bottomTrailing)
    }

    static func isValid(_ key: String) -> Bool { keys.contains(key) }
}

// MARK: - Relative time (web storyRelativeTime parity)

/// "now" / "Xm" / "Xh" / "Xd" - the day branch is unreachable for live
/// stories (24h TTL) but kept for the owner viewers list.
func storyRelativeTime(_ epochMs: Int64, now: Int64) -> String {
    guard epochMs > 0 else { return "" }
    let mins = max(0, (now - epochMs) / 60_000)
    if mins < 1 { return "now" }
    if mins < 60 { return "\(mins)m" }
    if mins < 60 * 24 { return "\(mins / 60)h" }
    return "\(mins / (60 * 24))d"
}

/// ISO-8601 UTC wire stamp → epoch ms (0 when unparseable).
func storyEpochMs(_ iso: String?) -> Int64 {
    guard let iso else { return 0 }
    let formats = ["yyyy-MM-dd'T'HH:mm:ss.SSSXXXX", "yyyy-MM-dd'T'HH:mm:ssXXXX"]
    for f in formats {
        let df = DateFormatter()
        df.dateFormat = f
        df.locale = Locale(identifier: "en_US_POSIX")
        df.timeZone = TimeZone(identifier: "UTC")
        if let date = df.date(from: iso) {
            return Int64(date.timeIntervalSince1970 * 1000)
        }
    }
    return 0
}

// MARK: - Tray ring partition (R1-W2G - pulled out of ChatsView's private
// StoriesRowView so the CI target can pin it; the audit's story-ring gap)

/// The chats-tray story ring feed: the viewer's OWN group drives the "My
/// status" cell (nil = no live story → the "+" composer affordance, D1);
/// everyone else's groups render after it in feed order, each ring tinted
/// by the group's allSeen flag.
public enum PulseStoryRing {
    /// The viewer's own live group, if any.
    public static func mine(_ groups: [WireStoryGroup]) -> WireStoryGroup? {
        groups.first { $0.mine == true }
    }

    /// Everyone else's groups, feed order preserved (the ring row order).
    public static func others(_ groups: [WireStoryGroup]) -> [WireStoryGroup] {
        groups.filter { !($0.mine == true) }
    }
}

// MARK: - Composer state (web composer parity, pure)

/// Pure composer state - Text/Photo/Video modes, 280 UTF-16-unit publication cap,
/// the 8 gradient keys, upload/post flags and the common publication budget.
struct StoryComposerState: Equatable {
    enum Mode: Equatable { case text, photo, video }

    static let captionMax = 280

    var mode: Mode = .text
    var caption: String = ""
    var background: String = StoryPalette.defaultKey
    /// Uploaded gateway filename (from POST /api/uploads) - non-nil ⇒ photo content.
    var imagePath: String?
    var videoPath: String?
    var uploading = false
    var posting = false
    /// User-visible failure copy.
    var error: String?

    /// Both gateways accept this budget; the Go gateway counts Unicode scalars, not UTF-16 units.
    var canPost: Bool {
        guard !uploading, !posting, captionRemaining >= 0 else { return false }
        switch mode {
        case .text: return !caption.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        case .photo: return !(imagePath ?? "").trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        case .video: return !(videoPath ?? "").trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        }
    }

    var captionRemaining: Int { Self.captionMax - caption.utf16.count }

    /// The field owns its text and marked ranges. Never normalize or trim a live edit.
    func withEditorCaption(_ raw: String) -> StoryComposerState {
        var next = self; next.caption = raw; next.error = nil
        return next
    }

    /// Bounded import compatibility, not the native editor binding.
    func withCaption(_ raw: String) -> StoryComposerState {
        var next = self
        var units = 0
        var scalars = String.UnicodeScalarView()
        for scalar in raw.unicodeScalars {
            let width = scalar.value > 0xFFFF ? 2 : 1
            guard units + width <= Self.captionMax else { break }
            scalars.append(scalar); units += width
        }
        next.caption = String(scalars)
        next.error = nil
        return next
    }

    func withMode(_ mode: Mode) -> StoryComposerState {
        var next = self
        next.mode = mode
        next.error = nil
        return next
    }

    /// Swatch select - TEXT mode only (ignored in photo mode, wire rule).
    func withBackground(_ key: String) -> StoryComposerState {
        guard mode == .text, StoryPalette.isValid(key) else { return self }
        var next = self
        next.background = key
        next.error = nil
        return next
    }

    /// An uploaded photo flips the composer into photo mode; nil clears it.
    func withImage(_ path: String?) -> StoryComposerState {
        var next = self
        next.imagePath = path
        next.mode = path == nil ? .text : .photo
        next.error = nil
        return next
    }

    func withVideo(_ path: String?) -> StoryComposerState {
        mutating { $0.videoPath = path; $0.mode = .video; $0.error = nil }
    }

    func withUploading(_ flag: Bool) -> StoryComposerState { mutating { $0.uploading = flag } }
    func withPosting(_ flag: Bool) -> StoryComposerState { mutating { $0.posting = flag } }
    func withError(_ message: String) -> StoryComposerState { mutating { $0.error = message } }

    private func mutating(_ body: (inout StoryComposerState) -> Void) -> StoryComposerState {
        var next = self
        body(&next)
        return next
    }
}

// MARK: - Viewer state machine (web stories-sheet.tsx parity, pure)

/// Pure, testable state machine behind the full-screen story viewer.
/// Web-truth semantics preserved as behavior:
///  - 5000ms per story; pause RESUMES from elapsed (never restarts).
///  - advance crosses groups; closes after the last story; prev no-ops at first.
///  - D2 (web defect fixed): expired stories are dropped BEFORE flattening.
///  - D3 (web defect fixed): a vanished displayed story auto-advances to the
///    nearest survivor, or closes when nothing survives.
///  - D6 (web defect fixed): optimistic seen-marking with exactly one retry.
final class StoryViewerMachine: ObservableObject {
    struct FlatStory: Identifiable, Equatable {
        let userId: String
        let userName: String
        let userColor: String?
        let mine: Bool
        let groupIndex: Int
        let storyIndexInGroup: Int
        let story: WireStoryItem

        var id: String { story.id ?? "" }
        var isImage: Bool { story.imagePath != nil }
    }

    struct PendingMark: Equatable {
        let storyId: String
        var attempt: Int = 0
    }

    enum StarlinkPlayback: Equatable { case feed, playingLink, linkFinished, linkUnavailable }

    struct StarlinkLoss: Equatable {
        let id: String
        let author: String
        let revision: Int
    }

    struct StarlinkOrigin: Equatable {
        let id: String
        let author: String
    }

    /// The edge used to enter the current Story, not the original return point.
    struct StarlinkHop: Hashable {
        let source: String, target: String, author: String
        let sourceExpiresAtMs: Int64
        let visit: Int
        var crossPair: CrossStarlinkPair? = nil
    }

    struct State: Equatable {
        var flat: [FlatStory] = []
        var index = 0
        var elapsedMs: Int64 = 0
        var paused = false
        /// drag-down dismiss OR finished the last story - the view closes on this.
        var dismissed = false
        var pendingMark: PendingMark?
        var revision = 0

        var linkedOnly: FlatStory?
        var starlinkOrigin: StarlinkOrigin?
        var starlinkHop: StarlinkHop?
        var starlinkPlayback: StarlinkPlayback = .feed
        var linkFinished: Bool { starlinkPlayback == .linkFinished }
        var starlinkLoss: StarlinkLoss?
        var inLinkedVisit: Bool { starlinkPlayback == .playingLink || linkFinished }
        var current: FlatStory? { starlinkLoss == nil ? (linkedOnly ?? (flat.indices.contains(index) ? flat[index] : nil)) : nil }
        var canRecoverStarlinkStart: Bool {
            guard starlinkLoss != nil, let origin = starlinkOrigin else { return false }
            return flat.contains { $0.id == origin.id && $0.userId == origin.author }
        }
        var canContinueAfterStarlink: Bool {
            guard let loss = starlinkLoss else { return false }
            return flat.contains { $0.id != loss.id || $0.userId != loss.author }
        }
        var canReturnFromStarlink: Bool {
            guard !dismissed, let origin = starlinkOrigin, let current,
                  current.id != origin.id,
                  starlinkHop?.crossPair != nil || current.userId == origin.author else { return false }
            return flat.contains { $0.id == origin.id && $0.userId == origin.author }
        }
        /// 0...1 of the CURRENT story's progress bar.
        var progress: Double { min(1, max(0, Double(elapsedMs) / Double(StoryViewerMachine.durationMs))) }
    }

    static let durationMs: Int64 = 5_000
    /// press-and-hold ≥240ms = pause (web hold timer).
    static let holdThresholdMs: Int64 = 240
    /// vertical drag-down dismiss thresholds (web touch values).
    static let dismissDistancePx: CGFloat = 110
    static let dismissVelocityPxPerS: CGFloat = 550

    @Published private(set) var state = State()

    private let startUserId: String?
    private var started = false
    /// Timestamp of the last tick while unpaused - nil = clock not armed.
    private var lastTickAt: Int64?
    private var held = false
    private var playbackBlocked = false

    init(startUserId: String? = nil) {
        self.startUserId = startUserId
    }

    // inputs

    func tick(nowMs: Int64) {
        var next = bump()
        if next.paused || next.dismissed || next.current == nil { return }
        guard let last = lastTickAt else {
            lastTickAt = nowMs // arm the clock; the first frame counts 0
            return
        }
        lastTickAt = nowMs
        let elapsed = next.elapsedMs + max(0, nowMs - last)
        if elapsed >= Self.durationMs {
            apply(finished(next))
        } else {
            next.elapsedMs = elapsed
            state = next
        }
    }

    func videoCompleted(id: String, author: String) {
        let next = bump()
        guard let current = next.current, current.id == id, current.userId == author,
              current.story.kind == "video" else { return }
        apply(finished(next))
    }

    private func finished(_ next: State) -> State {
        if next.dismissed || next.current == nil || next.linkFinished { return next }
        if next.starlinkPlayback == .playingLink {
            lastTickAt = nil
            var out = next
            out.elapsedMs = Self.durationMs
            out.paused = true
            out.starlinkPlayback = .linkFinished
            return out
        }
        return go(to: next.index + 1, from: next)
    }

    func tapNext() {
        let next = bump()
        guard next.starlinkLoss == nil else { return }
        apply(go(to: next.index + 1, from: next))
    }

    func tapPrev() {
        let next = bump()
        guard next.starlinkLoss == nil else { return }
        if next.linkedOnly != nil { apply(go(to: next.index, from: next)); return }
        guard next.index > 0 else { return } // no-op at the very first story
        apply(go(to: next.index - 1, from: next))
    }

    func jump(to storyId:String){
        let next=bump()
        guard !next.dismissed,let author=next.current?.userId,let index=next.flat.firstIndex(where:{$0.id==storyId && $0.userId==author}) else{return}
        apply(go(to:index,from:next))
    }

    func openLinked(root: String, author: String, item: WireStoryItem, nowMs: Int64) {
        var next = bump()
        guard !next.dismissed, let current = next.current, current.id == root, current.userId == author,
              storyEpochMs(current.story.expiresAt) > nowMs,
              let id = item.id, id != root, storyEpochMs(item.expiresAt) > nowMs else { return }
        let prior: StarlinkOrigin? = next.starlinkOrigin.flatMap { origin in
            next.flat.contains { $0.id == origin.id && $0.userId == origin.author && storyEpochMs($0.story.expiresAt) > nowMs }
                ? origin : nil
        }
        let feed = next.flat.indices.contains(next.index) ? next.flat[next.index] : nil
        let origin: StarlinkOrigin? = prior ?? feed.flatMap { entry in
            entry.userId == author && storyEpochMs(entry.story.expiresAt) > nowMs
                ? StarlinkOrigin(id: entry.id, author: author) : nil
        }
        let entry = origin?.id == id ? nil : origin
        let hop = StarlinkHop(source: root, target: id, author: author,
                              sourceExpiresAtMs: storyEpochMs(current.story.expiresAt), visit: next.revision)
        if let index = next.flat.firstIndex(where: { $0.id == id && $0.userId == author }) {
            next.flat[index] = replacingStory(of: next.flat[index], with: item)
            var linked = go(to: index, from: next)
            linked.starlinkOrigin = entry
            linked.starlinkHop = hop
            linked.starlinkPlayback = .playingLink
            apply(linked)
        } else {
            lastTickAt = nil
            next.linkedOnly = replacingStory(of: current, with: item)
            next.starlinkOrigin = entry
            next.starlinkHop = hop
            next.starlinkPlayback = .playingLink
            next.elapsedMs = 0
            next.paused = held || playbackBlocked
            next.pendingMark = pendingMark(for: next)
            state = next
        }
    }

    // A consented foreign Story is only a live, read-only linked visit. It
    // never enters or borrows identity from the presenting author's feed.
    func openCrossStarlink(_ pair:CrossStarlinkPair, proof:CrossStarlinkOpen, viewer:String, nowMs:Int64) {
        var next = bump()
        guard !next.dismissed, !next.inLinkedVisit, let source = next.current,
              source.id == pair.source.story, source.userId == pair.source.author,
              storyEpochMs(source.story.expiresAt) > nowMs, proof.valid(viewer:viewer,pair:pair),
              storyEpochMs(proof.story.expiresAt) > nowMs else { return }
        let destination = FlatStory(userId:proof.targetAuthor.id,userName:proof.targetAuthor.name,
            userColor:proof.targetAuthor.color,mine:proof.targetAuthor.id == viewer,
            groupIndex:source.groupIndex,storyIndexInGroup:source.storyIndexInGroup,story:proof.story)
        lastTickAt = nil
        next.linkedOnly = destination
        next.starlinkOrigin = StarlinkOrigin(id:source.id,author:source.userId)
        next.starlinkHop = StarlinkHop(source:source.id,target:destination.id,author:destination.userId,
            sourceExpiresAtMs:storyEpochMs(source.story.expiresAt),visit:next.revision,crossPair:pair)
        next.starlinkPlayback = .playingLink
        next.elapsedMs = 0
        next.paused = held || playbackBlocked
        next.pendingMark = pendingMark(for:next)
        apply(next)
    }

    func returnFromStarlink(visibleID: String, author: String, nowMs: Int64) {
        var next = bump()
        guard next.canReturnFromStarlink, let current = next.current, current.id == visibleID, current.userId == author,
              storyEpochMs(current.story.expiresAt) > nowMs, let origin = next.starlinkOrigin else { return }
        guard let destination = next.flat.firstIndex(where: {
            $0.id == origin.id && $0.userId == origin.author && storyEpochMs($0.story.expiresAt) > nowMs
        }) else { next.starlinkOrigin = nil; apply(next); return }
        apply(go(to: destination, from: next))
    }

    func linkedPresentationUnavailable(id: String, author: String) {
        let next = bump()
        guard !next.dismissed, next.inLinkedVisit, let shown = next.current,
              shown.id == id, shown.userId == author else { return }
        apply(stopLinkedVisit(next, lost: shown, fallback: next.index))
    }

    func recoverInterruptedStarlink(_ loss: StarlinkLoss, returnToStart: Bool, nowMs: Int64) {
        var next = bump()
        guard !next.dismissed, next.starlinkLoss == loss else { return }
        func eligible(_ story: FlatStory) -> Bool {
            storyEpochMs(story.story.expiresAt) > nowMs && (story.id != loss.id || story.userId != loss.author)
        }
        if returnToStart {
            guard let start = next.starlinkOrigin else { return }
            guard let destination = next.flat.firstIndex(where: { $0.id == start.id && $0.userId == start.author && eligible($0) }) else {
                next.starlinkOrigin = nil
                apply(next)
                return
            }
            apply(go(to: destination, from: next))
            return
        }
        let preferred = next.flat.indices.first { $0 >= next.index && eligible(next.flat[$0]) }
            ?? next.flat.indices.first { eligible(next.flat[$0]) }
        apply(go(to: preferred ?? next.flat.count, from: next))
    }

    private func stopLinkedVisit(_ next: State, lost: FlatStory, fallback: Int) -> State {
        lastTickAt = nil
        held = false
        var out = next
        out.index = max(0, min(fallback, next.flat.count - 1))
        out.elapsedMs = 0
        out.paused = true
        out.linkedOnly = nil
        if let origin = out.starlinkOrigin, !out.flat.contains(where: { $0.id == origin.id && $0.userId == origin.author }) {
            out.starlinkOrigin = nil
        }
        out.starlinkPlayback = .linkUnavailable
        out.starlinkHop = nil
        out.starlinkLoss = StarlinkLoss(id: lost.id, author: lost.userId, revision: next.revision)
        out.pendingMark = nil
        return out
    }

    func leaveOffFeedStory() {
        var next = bump()
        guard next.starlinkLoss == nil else { return }
        if next.starlinkHop?.crossPair != nil {
            lastTickAt = nil
            next.paused = true
            apply(next)
        } else if next.linkedOnly != nil { apply(go(to: next.index, from: next)) }
        else if next.inLinkedVisit, next.starlinkHop != nil {
            // An in-feed node still needs its edge checked on foreground return.
            // Do not turn it into an ordinary feed visit behind the reader's back.
            lastTickAt = nil
            next.paused = true
            apply(next)
        } else if next.starlinkPlayback != .feed || next.starlinkOrigin != nil {
            next.starlinkOrigin = nil
            next.starlinkHop = nil
            next.starlinkPlayback = .feed
            next.paused = held || playbackBlocked
            apply(next)
        }
    }

    private func replacingStory(of existing: FlatStory, with story: WireStoryItem) -> FlatStory {
        FlatStory(userId: existing.userId, userName: existing.userName, userColor: existing.userColor,
                  mine: existing.mine, groupIndex: existing.groupIndex, storyIndexInGroup: existing.storyIndexInGroup, story: story)
    }

    func holdStart(nowMs: Int64) {
        held = true
        updatePause(nowMs: nowMs)
    }
    func holdEnd(nowMs: Int64) {
        held = false
        updatePause(nowMs: nowMs)
    }
    func setPlaybackBlocked(_ blocked: Bool, nowMs: Int64) {
        playbackBlocked = blocked
        updatePause(nowMs: nowMs)
    }
    private func updatePause(nowMs: Int64) {
        var next = bump()
        next.paused = held || playbackBlocked || next.linkFinished || next.starlinkLoss != nil
        lastTickAt = nowMs
        state = next
    }

    func dragDismiss() {
        var next = bump()
        guard next.starlinkLoss == nil else { return }
        next.dismissed = true; next.linkedOnly = nil; next.starlinkOrigin = nil
        next.starlinkHop = nil; next.starlinkPlayback = .feed; next.pendingMark = nil; state = next
    }

    /// Feed update - start-position pick, D2 expiry re-filter and D3 vanish
    /// reconciliation all flow through this one door.
    func groupsUpdated(_ groups: [WireStoryGroup], nowMs: Int64) {
        var next = bump()
        // D2: drop expired BEFORE flattening (offline arithmetic, no network).
        var flat: [FlatStory] = []
        for (gi, g) in groups.enumerated() {
            guard let user = g.user else { continue }
            let stories = (g.stories ?? []).filter { item in
                let exp = storyEpochMs(item.expiresAt)
                return exp > nowMs
            }
            for (si, s) in stories.enumerated() {
                flat.append(FlatStory(
                    userId: user.id ?? "",
                    userName: user.name ?? "",
                    userColor: user.color,
                    mine: g.mine ?? false,
                    groupIndex: gi,
                    storyIndexInGroup: si,
                    story: s,
                ))
            }
        }

        if !started {
            if flat.isEmpty { next.dismissed = true; state = next; return }
            started = true
            let target = startUserId.flatMap { id in flat.firstIndex { $0.userId == id } } ?? -1
            lastTickAt = nil
            next.flat = flat
            next.index = target >= 0 ? target : 0
            next.elapsedMs = 0
            next.pendingMark = pendingMark(for: next)
            state = next
            return
        }

        if let origin = next.starlinkOrigin, !flat.contains(where: { $0.id == origin.id && $0.userId == origin.author }) {
            next.starlinkOrigin = nil
        }
        if next.starlinkLoss != nil {
            next.flat = flat
            next.index = max(0, min(next.index, flat.count - 1))
            state = next
            return
        }
        if let linked = next.linkedOnly {
            if let pair = next.starlinkHop?.crossPair {
                // Keep the foreign item off-feed even when the same item is
                // separately present in a later ordinary feed response.
                let base = flat.firstIndex { $0.id == pair.source.story && $0.userId == pair.source.author }
                next.flat = flat
                if let base,storyEpochMs(linked.story.expiresAt) > nowMs {
                    next.index = base
                    apply(next)
                } else { apply(stopLinkedVisit(next,lost:linked,fallback:base ?? next.index)) }
                return
            }
            let baseId = next.flat.indices.contains(next.index) ? next.flat[next.index].id : ""
            let baseIndex = flat.firstIndex { $0.id == baseId && $0.userId == linked.userId }
            next.flat = flat
            if storyEpochMs(linked.story.expiresAt) > nowMs {
                // Keep an exact canonical story when it is newly included in the reviewed feed.
                if let canonical = flat.firstIndex(where: { $0.id == linked.id && $0.userId == linked.userId }) {
                    next.index = canonical
                    next.linkedOnly = nil
                    if flat[canonical].story.viewedByMe == true { next.pendingMark = nil }
                    state = next
                    return
                }
                if let baseIndex {
                    next.index = baseIndex
                    state = next
                    return
                }
            }
            apply(stopLinkedVisit(next, lost: linked, fallback: baseIndex ?? next.index))
            return
        }

        let current = next.current
        let currentId = current?.id
        let found = current.flatMap { visible in flat.firstIndex { $0.id == visible.id && $0.userId == visible.userId } } ?? -1
        if found < 0, let current, next.inLinkedVisit {
            next.flat = flat
            apply(stopLinkedVisit(next, lost: current, fallback: next.index))
            return
        }
        if found < 0 {
            // D3: nearest survivor (position clamped), or close when empty.
            next.starlinkOrigin = nil
            next.starlinkHop = nil
            next.starlinkPlayback = .feed
            next.paused = held || playbackBlocked
            if flat.isEmpty {
                next.flat = flat
                next.pendingMark = nil
                next.dismissed = true
            } else {
                lastTickAt = nil
                next.flat = flat
                next.index = min(next.index, flat.count - 1)
                next.elapsedMs = 0
                next.pendingMark = pendingMark(for: next)
            }
        } else {
            // Same story still live - keep position AND elapsed (no restart).
            let hadMark = next.pendingMark?.storyId == currentId
            next.flat = flat
            next.index = found
            if hadMark, next.current?.story.viewedByMe == true {
                next.pendingMark = nil
            }
        }
        state = next
    }

    /// D6: a successful view POST settles the optimistic mark.
    func viewMarkOk(storyId: String, viewCount: Int) {
        var next = bump()
        next.flat = next.flat.map { item in
            guard item.id == storyId else { return item }
            var s = item.story
            s = WireStoryItemCopy(s, viewedByMe: true, viewCount: viewCount)
            return FlatStory(userId: item.userId, userName: item.userName, userColor: item.userColor,
                             mine: item.mine, groupIndex: item.groupIndex,
                             storyIndexInGroup: item.storyIndexInGroup, story: s)
        }
        if let linked = next.linkedOnly, linked.id == storyId {
            next.linkedOnly = replacingStory(of: linked, with: WireStoryItemCopy(linked.story, viewedByMe: true, viewCount: viewCount))
        }
        next.pendingMark = next.pendingMark?.storyId == storyId ? nil : next.pendingMark
        state = next
    }

    /// D6: ONE retry - the first failure re-queues, the second gives up.
    func viewMarkFailed(storyId: String) {
        var next = bump()
        if let mark = next.pendingMark, mark.storyId == storyId {
            next.pendingMark = mark.attempt == 0 ? PendingMark(storyId: storyId, attempt: 1) : nil
        }
        state = next
    }

    // internals

    private func bump() -> State {
        var next = state
        next.revision += 1
        return next
    }

    private func apply(_ next: State) { state = next }

    private func go(to target: Int, from next: State) -> State {
        var out = next
        if out.dismissed { return out }
        if target >= out.flat.count {
            out.dismissed = true; out.linkedOnly = nil; out.starlinkOrigin = nil
            out.starlinkHop = nil; out.starlinkPlayback = .feed; out.starlinkLoss = nil; out.pendingMark = nil; return out
        }
        guard target >= 0 else { return out }
        lastTickAt = nil
        out.linkedOnly = nil
        out.starlinkOrigin = nil
        out.starlinkHop = nil
        out.starlinkPlayback = .feed
        out.starlinkLoss = nil
        out.paused = held || playbackBlocked
        out.index = target
        out.elapsedMs = 0
        out.pendingMark = pendingMark(for: out)
        return out
    }

    private func pendingMark(for state: State) -> PendingMark? {
        guard let cur = state.current, !cur.mine, cur.story.viewedByMe != true, let id = cur.story.id, !id.isEmpty else {
            return nil
        }
        return PendingMark(storyId: id, attempt: 0)
    }
}

/// Wire groups are structs with let fields - build the mutated copy.
func WireStoryGroupCopy(
    _ group: WireStoryGroup,
    allSeen: Bool?? = nil,
    stories: [WireStoryItem]? = nil,
) -> WireStoryGroup {
    WireStoryGroup(
        user: group.user,
        mine: group.mine,
        allSeen: allSeen ?? group.allSeen,
        stories: stories ?? group.stories,
    )
}

/// Wire items are structs with let fields - build the seen/count-updated copy.
func WireStoryItemCopy(_ item: WireStoryItem, viewedByMe: Bool, viewCount: Int) -> WireStoryItem {
    WireStoryItem(
        id: item.id,
        kind: item.kind,
        imagePath: item.imagePath,
        caption: item.caption,
        background: item.background,
        createdAt: item.createdAt,
        expiresAt: item.expiresAt,
        viewCount: viewCount,
        viewedByMe: viewedByMe,
        music: item.music,
        videoPath: item.videoPath,
        videoSticker: item.videoSticker,
        videoFilter: item.videoFilter,
        videoStickerAnchor: item.videoStickerAnchor
    )
}
