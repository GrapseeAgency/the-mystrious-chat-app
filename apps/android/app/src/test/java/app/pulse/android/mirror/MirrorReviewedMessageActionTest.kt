package app.pulse.android.mirror

import app.pulse.domain.model.Message
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class MirrorReviewedMessageActionTest {
    private val original = Message("m1", "room", "owner", "Owner", Message.Kind.TEXT, "example", "created")

    @Test fun exactOwnedMessageSurvivesUnrelatedPresentationUpdates() {
        assertTrue(original.copy(authorName = "Updated display", pinnedAt = "later")
            .matchesReviewedDeletion(original, "owner", "room", 100))
    }

    @Test fun unavailableOrChangedMessageRequiresAnotherReview() {
        for (changed in listOf(original.copy(id = "m2"), original.copy(conversationId = "other"),
            original.copy(authorId = "other"), original.copy(editedAt = "later"), original.copy(body = "changed"),
            original.copy(threadRootId = "different"), original.copy(topicId = "different"),
            original.copy(deletedAt = "gone"), original.copy(viewOnce = true), original.copy(payload = "changed"))) {
            assertFalse(changed.matchesReviewedDeletion(original, "owner", "room", 100))
        }
        assertFalse(original.matchesReviewedDeletion(original, "someone", "room", 100))
        assertFalse(original.matchesReviewedDeletion(original, "owner", "different", 100))
    }

    @Test fun expiryRemainsEnforcedWhenConfirmationWaits() {
        val expiring = original.copy(expiresAtEpochMs = 100, expiresAtRaw = "set")
        assertTrue(expiring.matchesReviewedDeletion(expiring, "owner", "room", 99))
        assertFalse(expiring.matchesReviewedDeletion(expiring, "owner", "room", 100))
        val unknown = original.copy(expiresAtRaw = "unknown")
        assertFalse(unknown.matchesReviewedDeletion(unknown, "owner", "room", 100))
    }
}
