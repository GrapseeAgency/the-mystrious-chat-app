package app.pulse.feature.stories

import app.pulse.protocol.StarlinkEdge
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class StarMapLayoutTest {
    private val chain = listOf(StarlinkEdge("a", "b"), StarlinkEdge("b", "root"))

    @Test fun traceFollowsConnectionsRatherThanLexicalOrResponseOrder() {
        val ids = listOf("root", "a", "b", "candidate")
        val chart = StarMapLayout.place("root", ids, chain)
        assertEquals(StarMapLayout.Point(0, 0), chart.points["root"])
        assertEquals(listOf(StarMapLayout.Stroke("root", "b"), StarMapLayout.Stroke("b", "a")), chart.strokes)
        assertEquals(chart, StarMapLayout.place("root", ids.reversed(), chain.reversed()))
    }

    @Test fun unlinkedCandidatesDoNotShiftTheReachableBranchOrAcquireAStroke() {
        val ids = listOf("a", "b", "root")
        val current = StarMapLayout.place("root", ids, chain)
        val nextPage = StarMapLayout.place("root", ids + listOf("older", "new"), chain)
        assertEquals(current.points, nextPage.points.filterKeys { it in ids })
        assertEquals(current.strokes, nextPage.strokes)
    }

    @Test fun invisibleOrRemovedEndpointsNeverMakeItOntoTheMap() {
        val chart = StarMapLayout.place("root", listOf("root", "b"), chain + StarlinkEdge("b", "b"))
        assertEquals(setOf("root", "b"), chart.points.keys)
        assertEquals(listOf(StarMapLayout.Stroke("root", "b")), chart.strokes)
        val unlinked = StarMapLayout.place("root", listOf("root", "b"), emptyList())
        assertTrue(unlinked.strokes.isEmpty())
    }

    @Test fun fullPageHasDistinctBoundedSeatsAndInvalidPagesFailClosed() {
        val ids = List(24) { "story-$it" }
        val chart = StarMapLayout.place(ids[0], ids, ids.zipWithNext { a, b -> StarlinkEdge(a, b) })
        assertEquals(24, chart.points.values.toSet().size)
        assertEquals(23, chart.strokes.size)
        assertTrue(chart.points.values.all { it.x in -1000..1000 && it.y in -1000..1000 })
        assertTrue(StarMapLayout.place("missing", ids, emptyList()).points.isEmpty())
        assertTrue(StarMapLayout.place(ids[0], listOf(ids[0], ids[0]), emptyList()).points.isEmpty())
        assertTrue(StarMapLayout.place(ids[0], ids + "extra", emptyList()).points.isEmpty())
        assertTrue(StarMapLayout.place(ids[0], ids, List(37) { StarlinkEdge(ids[0], ids[1]) }).points.isEmpty())
    }
}
