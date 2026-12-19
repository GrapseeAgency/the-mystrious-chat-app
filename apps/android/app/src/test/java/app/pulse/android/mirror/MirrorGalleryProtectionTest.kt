package app.pulse.android.mirror

import org.junit.Assert.assertEquals
import org.junit.Test

class MirrorGalleryProtectionTest {
    @Test fun onlyTwoSettledExplicitOffValuesCanReleaseTheGalleryLease() {
        for (everyone in listOf(null, false, true)) {
            for (personal in listOf(null, false, true)) {
                for (writing in listOf(false, true)) {
                    for (unconfirmed in listOf(false, true)) {
                        val mayRelease = everyone == false && personal == false && !writing && !unconfirmed
                        assertEquals(
                            "everyone=$everyone personal=$personal writing=$writing unconfirmed=$unconfirmed",
                            !mayRelease,
                            mirrorGalleryProtectionRequired(everyone, personal, writing, unconfirmed),
                        )
                    }
                }
            }
        }
    }
}
