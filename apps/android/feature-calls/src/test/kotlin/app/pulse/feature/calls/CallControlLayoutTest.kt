package app.pulse.feature.calls

import org.junit.Assert.assertEquals
import org.junit.Test

class CallControlLayoutTest {
    @Test fun narrowSurfaceCannotForceThreeControlsInOneRow() {
        assertEquals(1, callControlsPerRow(160f, 1f))
        assertEquals(2, callControlsPerRow(240f, 1f))
    }

    @Test fun largerTypeReducesTheMaximumColumnsOnARegularPhone() {
        assertEquals(3, callControlsPerRow(320f, 1f))
        assertEquals(2, callControlsPerRow(320f, 1.3f))
        assertEquals(2, callControlsPerRow(480f, 2f))
    }
}
