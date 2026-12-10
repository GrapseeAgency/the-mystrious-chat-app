import Foundation

/// Memory only. The signed gateway, not this navigation trail, decides whether a cursor works.
struct ExplorePageTrail<Key: Equatable> {
    private struct Mark {
        let value: String
        let forgetAt: ContinuousClock.Instant?
        func live(_ now: ContinuousClock.Instant) -> Bool { forgetAt.map { now < $0 } ?? true }
    }
    private let scope: Key
    private let here: Mark
    private let parents: [Mark]
    var cursor: String { here.value }
    var deadlines: [ContinuousClock.Instant] { (parents + [here]).compactMap(\.forgetAt) }

    func pruned(_ now: ContinuousClock.Instant) -> Self? {
        guard here.live(now) else { return nil }
        guard let expired = parents.lastIndex(where: { !$0.live(now) }) else { return self }
        return Self(scope: scope, here: here, parents: Array(parents.dropFirst(expired+1)))
    }

    func previous(key: Key, current: String, at now: ContinuousClock.Instant) -> Self? {
        guard key == scope, current == here.value, here.live(now), let last = parents.last, last.live(now) else { return nil }
        return Self(scope: key, here: last, parents: Array(parents.dropLast()))
    }

    static func advance(_ prior: Self?, key: Key, current: String, next: String, at now: ContinuousClock.Instant) -> Self {
        let live = prior?.pruned(now)
        let parents: [Mark]
        if current.isEmpty {
            parents = [Mark(value: "", forgetAt: nil)]
        } else if let live, live.scope == key, live.here.value == current {
            parents = Array((live.parents + [live.here]).suffix(32))
        } else {
            parents = [] // A new forward page is usable without fabricating its parent's history.
        }
        return Self(scope: key, here: Mark(value: next, forgetAt: now.advanced(by: .seconds(300))), parents: parents)
    }
}
