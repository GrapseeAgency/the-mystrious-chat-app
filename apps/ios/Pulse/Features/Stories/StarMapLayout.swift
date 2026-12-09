import Foundation

/// A projection of one authorized story page, not a source of permission or relationships.
enum StarMapLayout {
    struct Point: Equatable, Hashable {
        let x: Int, y: Int
        init(_ x: Int, _ y: Int) { self.x = x; self.y = y }
    }
    struct Stroke: Equatable { let from: String, to: String }
    struct Chart: Equatable { let points: [String: Point], strokes: [Stroke] }
    /// A shortest route on the shown page, never an assertion of access or an inferred edge.
    static func route(_ chart: Chart, from root: String, to target: String) -> [String] {
        guard chart.points[root] != nil, chart.points[target] != nil else { return [] }
        var neighbors = [String: [String]]()
        for stroke in chart.strokes {
            neighbors[stroke.from, default: []].append(stroke.to)
            neighbors[stroke.to, default: []].append(stroke.from)
        }
        var previous = [root: root], queue = [root], index = 0
        while index < queue.count && previous[target] == nil {
            let node = queue[index]
            index += 1
            for next in neighbors[node] ?? [] where previous[next] == nil {
                previous[next] = node
                queue.append(next)
            }
        }
        guard previous[target] != nil else { return [] }
        var reverse = [target]
        while let last = reverse.last, last != root {
            guard let parent = previous[last] else { return [] }
            reverse.append(parent)
        }
        return Array(reverse.reversed())
    }

    private static let empty = Chart(points: [:], strokes: [])
    private static let origin = Point(0, 0)
    // Same staggered sky plate, scoring and tie-breaking as Android.
    private static let seats = [
        Point(-632,-670), Point(-291,-810), Point(72,-846), Point(430,-746), Point(718,-556),
        Point(-835,-320), Point(-493,-371), Point(-153,-500), Point(192,-444), Point(514,-397),
        Point(856,-195), Point(-895,70), Point(-581,-44), Point(-275,-173), Point(118,-194),
        Point(459,-68), Point(713,112), Point(-780,436), Point(-470,284), Point(-170,193),
        Point(169,269), Point(484,302), Point(833,467), Point(-525,680), Point(-164,559),
        Point(195,625), Point(520,679), Point(-225,875), Point(132,905)
    ]

    private static func key(_ root: String, _ id: String) -> UInt32 {
        var hash: UInt32 = 2166136261
        for byte in (root + "\u{0}" + id).utf8 { hash = (hash ^ UInt32(byte)) &* 16777619 }
        return hash
    }

    private static func distance(_ a: Point, _ b: Point) -> Int {
        let dx = a.x - b.x, dy = a.y - b.y
        return dx * dx + dy * dy
    }

    private static func turn(_ a: Point, _ b: Point, _ p: Point) -> Int {
        (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)
    }

    private static func opposite(_ a: Int, _ b: Int) -> Bool { (a < 0 && b > 0) || (a > 0 && b < 0) }

    private static func crosses(_ a: Point, _ b: Point, _ c: Point, _ d: Point) -> Bool {
        opposite(turn(a, b, c), turn(a, b, d)) && opposite(turn(c, d, a), turn(c, d, b))
    }

    static func place(root: String, ids: [String], edges: [StarlinkEdge]) -> Chart {
        let visible = Set(ids)
        guard visible.contains(root), visible.count == ids.count, (1...24).contains(ids.count),
              edges.count <= 36 else { return empty }
        var neighbors = Dictionary(uniqueKeysWithValues: ids.map { ($0, Set<String>()) })
        for edge in edges where edge.lowId != edge.highId && visible.contains(edge.lowId) && visible.contains(edge.highId) {
            neighbors[edge.lowId, default: []].insert(edge.highId)
            neighbors[edge.highId, default: []].insert(edge.lowId)
        }
        var depth = [root: 0]
        var queue = [root]
        var head = 0
        while head < queue.count {
            let id = queue[head]
            head += 1
            for next in neighbors[id] ?? [] where depth[next] == nil {
                depth[next] = (depth[id] ?? 0) + 1
                queue.append(next)
            }
        }

        // Plot reachable stars first so pages of unlinked candidates don't shift connected stars.
        let keys = Dictionary(uniqueKeysWithValues: ids.map { ($0, key(root, $0)) })
        let order = [root] + ids.filter { $0 != root }.sorted { a, b in
            let da = depth[a] ?? 100, db = depth[b] ?? 100
            if da != db { return da < db }
            let ga = neighbors[a]?.count ?? 0, gb = neighbors[b]?.count ?? 0
            if ga != gb { return ga > gb }
            let ka = keys[a] ?? 0, kb = keys[b] ?? 0
            return ka == kb ? a.utf8.lexicographicallyPrecedes(b.utf8) : ka < kb
        }
        var used = Set<Int>()
        var points = [root: origin]
        var drawn = [(Point, Point)]()
        for id in order.dropFirst() {
            let near = (neighbors[id] ?? []).compactMap { points[$0] }
            let branch = near.filter { $0 != origin }
            let compass = seats[Int(keys[id] ?? 0) % seats.count]
            let radiusSquared = depth[id] == 1 ? 295_000 : depth[id] == nil ? 780_000 : 590_000
            var winner: Int?
            var best = Int.max
            for i in seats.indices where !used.contains(i) {
                let p = seats[i]
                let stretch = branch.isEmpty ? 0 : branch.reduce(0) { $0 + distance(p, $1) } / branch.count
                var crossings = 0
                for q in near { for (a, b) in drawn where crosses(p, q, a, b) { crossings += 1 } }
                let cost = 3 * abs(distance(origin, p) - radiusSquared) + distance(p, compass) +
                    3 * stretch + 2_800_000 * crossings
                if cost < best { best = cost; winner = i }
            }
            guard let winner else { return empty }
            used.insert(winner)
            let chosen = seats[winner]
            drawn.append(contentsOf: near.map { (chosen, $0) })
            points[id] = chosen
        }

        // Draw only real edges, from the center outward rather than in UUID order.
        let rank = Dictionary(uniqueKeysWithValues: order.enumerated().map { ($0.element, $0.offset) })
        var strokes = [Stroke]()
        for from in order {
            let later = (neighbors[from] ?? []).filter { (rank[$0] ?? -1) > (rank[from] ?? -1) }
            for to in later.sorted(by: { (rank[$0] ?? -1) < (rank[$1] ?? -1) }) {
                strokes.append(Stroke(from: from, to: to))
            }
        }
        let axis = Int(key(root, root) & 7)
        let framed = points.mapValues { p in
            let q = (axis & 4) != 0 ? Point(-p.x, p.y) : p
            switch axis & 3 {
            case 1: return Point(-q.y, q.x)
            case 2: return Point(-q.x, -q.y)
            case 3: return Point(q.y, -q.x)
            default: return q
            }
        }
        return Chart(points: framed, strokes: strokes)
    }
}
