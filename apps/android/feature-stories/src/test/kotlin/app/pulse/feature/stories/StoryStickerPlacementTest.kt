package app.pulse.feature.stories

import org.junit.Assert.assertEquals
import org.junit.Test

class StoryStickerPlacementTest {
    @Test fun dragAndExportShareAnInverseForPortraitLandscapeAndSquarePhotos() {
        for ((width, height) in listOf(256f to 1024f, 1152f to 192f, 640f to 640f)) {
            for (size in listOf(.04f, .09f, .18f)) {
                val value = StickerPlacement(.23f, .74f, size)
                val mark = value.project(width, height)
                val returned = value.moveTo(mark.x, mark.y, width, height)
                assertEquals(value.x, returned.x, .00001f)
                assertEquals(value.y, returned.y, .00001f)
                assertEquals(size * minOf(width, height), mark.radius, .0001f)
                val smaller = value.project(width / 3, height / 3)
                assertEquals(mark.x / 3, smaller.x, .0001f)
                assertEquals(mark.y / 3, smaller.y, .0001f)
            }
        }
    }

    @Test fun dragsOutsideThePhotoClampSafelyWithoutMovingALayoutDuringZeroSize() {
        val value = StickerPlacement(.45f, .65f, .18f)
        val clamped = value.moveTo(-500f, 4000f, 320f, 240f)
        assertEquals(0f, clamped.x, 0f)
        assertEquals(1f, clamped.y, 0f)
        val mark = clamped.project(320f, 240f)
        assertEquals(mark.radius * 1.35f, mark.x, .0001f)
        assertEquals(240f - mark.radius * 1.35f, mark.y, .0001f)
        assertEquals(value, value.moveTo(10f, 10f, 0f, 240f))
        assertEquals(value, value.moveTo(Float.NaN, 10f, 320f, 240f))
    }
}
