package app.pulse.feature.stories

import app.pulse.protocol.StarlinkEdge
import kotlin.math.abs

/** The map projects one already-authorized page. Geometry is never evidence of access or a link. */
internal object StarMapLayout {
    data class Point(val x: Int, val y: Int)
    data class Stroke(val from: String, val to: String)
    data class Chart(val points: Map<String, Point>, val strokes: List<Stroke>)
    /** A shortest route of *shown strokes*. Isolated and unknown stars never acquire a guessed link. */
    fun route(chart: Chart, root: String, target: String): List<String> {
        if (root !in chart.points || target !in chart.points) return emptyList()
        val previous = mutableMapOf(root to root)
        val queue = ArrayDeque<String>().apply { addLast(root) }
        // Canonical chart-stroke order also breaks ties between equivalent shortest routes on iOS.
        val neighbors = chart.points.keys.associateWith { mutableListOf<String>() }
        for ((a, b) in chart.strokes) {
            neighbors.getValue(a).add(b)
            neighbors.getValue(b).add(a)
        }
        while (queue.isNotEmpty() && target !in previous) {
            val from = queue.removeFirst()
            for (next in neighbors.getValue(from)) if (next !in previous) {
                previous[next] = from
                queue.addLast(next)
            }
        }
        if (target !in previous) return emptyList()
        val reverse = mutableListOf(target)
        while (reverse.last() != root) reverse.add(previous.getValue(reverse.last()))
        return reverse.asReversed()
    }

    private val empty = Chart(emptyMap(), emptyList())
    private val origin = Point(0, 0)

    // A staggered sky plate leaves room around the anchor and between labels.
    // Constants are shared with Swift; never use the platform's randomized hash.
    private val seats = listOf(
        Point(-632,-670), Point(-291,-810), Point(72,-846), Point(430,-746), Point(718,-556),
        Point(-835,-320), Point(-493,-371), Point(-153,-500), Point(192,-444), Point(514,-397),
        Point(856,-195), Point(-895,70), Point(-581,-44), Point(-275,-173), Point(118,-194),
        Point(459,-68), Point(713,112), Point(-780,436), Point(-470,284), Point(-170,193),
        Point(169,269), Point(484,302), Point(833,467), Point(-525,680), Point(-164,559),
        Point(195,625), Point(520,679), Point(-225,875), Point(132,905),
    )

    private fun key(root: String, id: String): Long {
        var hash = 2166136261L
        for (byte in (root + "\u0000" + id).toByteArray(Charsets.UTF_8)) {
            hash = ((hash xor (byte.toInt() and 255).toLong()) * 16777619L) and 0xffffffffL
        }
        return hash
    }

    private fun distance(a: Point, b: Point): Int {
        val dx = a.x - b.x
        val dy = a.y - b.y
        return dx * dx + dy * dy
    }

    private fun turn(a: Point, b: Point, p: Point): Int =
        (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)

    private fun opposite(a: Int, b: Int) = (a < 0 && b > 0) || (a > 0 && b < 0)

    private fun crosses(a: Point, b: Point, c: Point, d: Point) =
        opposite(turn(a, b, c), turn(a, b, d)) && opposite(turn(c, d, a), turn(c, d, b))

    fun place(root: String, ids: List<String>, edges: List<StarlinkEdge>): Chart {
        val visible = ids.toSet()
        if (root !in visible || ids.size != visible.size || ids.size !in 1..24 || edges.size > 36) return empty
        val neighbors = visible.associateWith { mutableSetOf<String>() }
        for (edge in edges) {
            if (edge.lowId == edge.highId || edge.lowId !in visible || edge.highId !in visible) continue
            neighbors.getValue(edge.lowId).add(edge.highId)
            neighbors.getValue(edge.highId).add(edge.lowId)
        }
        val depth = mutableMapOf(root to 0)
        val queue = ArrayDeque<String>()
        queue.addLast(root)
        while (queue.isNotEmpty()) {
            val id = queue.removeFirst()
            for (next in neighbors.getValue(id)) {
                if (next in depth) continue
                depth[next] = depth.getValue(id) + 1
                queue.addLast(next)
            }
        }

        // Plot the reachable branch first. Paging unlinked candidates must not move that branch.
        val keys = visible.associateWith { key(root, it) }
        val order = listOf(root) + visible.filter { it != root }.sortedWith(
            compareBy<String>({ depth[it] ?: 100 }, { -neighbors.getValue(it).size }, { keys.getValue(it) }, { it })
        )
        val used = BooleanArray(seats.size)
        val points = linkedMapOf(root to origin)
        val drawn = mutableListOf<Pair<Point, Point>>()
        for (id in order.drop(1)) {
            val near = neighbors.getValue(id).mapNotNull { points[it] }
            val branch = near.filter { it != origin }
            val compass = seats[(keys.getValue(id) % seats.size).toInt()]
            val radiusSquared = when (depth[id]) {
                1 -> 295_000
                null -> 780_000
                else -> 590_000
            }
            var winner = -1
            var best = Long.MAX_VALUE
            for (i in seats.indices) {
                if (used[i]) continue
                val p = seats[i]
                // Keep linked branches near one another without forcing spokes through other branches.
                val stretch = if (branch.isEmpty()) 0L else branch.sumOf { distance(p, it).toLong() } / branch.size
                var crossings = 0
                for (q in near) for ((a, b) in drawn) if (crosses(p, q, a, b)) crossings++
                val cost = 3L * abs(distance(origin, p) - radiusSquared) + distance(p, compass) +
                    3L * stretch + 2_800_000L * crossings
                if (cost < best) { best = cost; winner = i }
            }
            if (winner < 0) return empty
            used[winner] = true
            val chosen = seats[winner]
            near.forEach { drawn.add(chosen to it) }
            points[id] = chosen
        }

        // Trace outward in graph order, not UUID order. No synthetic edge joins isolated candidates.
        val rank = order.withIndex().associate { it.value to it.index }
        val strokes = order.flatMap { from ->
            neighbors.getValue(from).filter { rank.getValue(it) > rank.getValue(from) }
                .sortedBy { rank.getValue(it) }.map { to -> Stroke(from, to) }
        }
        val axis = key(root, root).toInt() and 7
        val framed = points.mapValues { (_, p) ->
            val q = if ((axis and 4) != 0) Point(-p.x, p.y) else p
            when (axis and 3) {
                1 -> Point(-q.y, q.x)
                2 -> Point(-q.x, -q.y)
                3 -> Point(q.y, -q.x)
                else -> q
            }
        }
        return Chart(framed, strokes)
    }
}
