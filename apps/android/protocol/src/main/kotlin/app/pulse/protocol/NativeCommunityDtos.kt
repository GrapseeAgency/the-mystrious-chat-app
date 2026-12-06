package app.pulse.protocol

import kotlinx.serialization.Serializable

private val communityKey = Regex("[a-f0-9]{32}")
private val accountKey = Regex("[A-Za-z0-9_-]{1,128}")

@Serializable
data class NativeCommunity(
    val id: String, val name: String, val creatorId: String, val premium: Boolean,
    val role: String, val state: String, val revision: Long, val legacyOnly: Boolean = false,
) {
    fun confirmed(owner: String): Boolean =
        communityKey.matches(id) && accountKey.matches(creatorId) && name.isNotBlank() &&
            name.codePointCount(0, name.length) <= 60 && revision in 0L until Long.MAX_VALUE &&
            role in setOf("owner", "member") && state in setOf("joined", "invited") &&
            (!legacyOnly || !premium && state == "joined") && ((role == "owner") == (creatorId == owner)) && (role != "owner" || state == "joined")
}

@Serializable
data class NativeLegacyLounge(val id: String, val name: String, val joined: Boolean, val reviewForMillis: Long? = null) {
    fun valid() = communityKey.matches(id) && name.isNotBlank() && name.codePointCount(0, name.length) <= 60 &&
        (reviewForMillis == null || reviewForMillis in 1L..25_000L)
}

@Serializable
data class NativeLegacyLoungeJoin(
    val version: Int, val ownerId: String, val communityId: String, val joined: Boolean, val nonce: String,
)

@Serializable
data class NativeCommunityIndex(
    val ownerId: String, val communities: List<NativeCommunity>, val nextCursor: String? = null,
    val canCreatePremium: Boolean, val premiumOwned: Int, val premiumLimit: Int, val legacyLounge: NativeLegacyLounge? = null,
) {
    fun confirmed(owner: String, after: String): NativeCommunityIndex {
        val ids = communities.map { it.id }
        require(ownerId == owner && ids.size <= 50 && ids == ids.distinct().sorted() && ids.all { it > after } &&
            communities.all { it.confirmed(owner) && !it.legacyOnly })
        require(legacyLounge == null || (after.isEmpty() && legacyLounge.valid() && legacyLounge.id !in ids))
        require(premiumOwned >= 0 && premiumLimit == 5 && (!canCreatePremium || premiumOwned < premiumLimit))
        require(nextCursor == null || (ids.size == 50 && nextCursor == ids.last()))
        return this
    }
}

@Serializable
data class NativeCommunityReview(
    val reviewVersion: Int, val ownerId: String, val community: NativeCommunity,
    val canParticipate: Boolean, val canAccept: Boolean, val canManage: Boolean, val mentionsAvailable: Boolean = false,
    val reportsAvailable: Boolean = false, val reviewRole: String = "",
    val reviewForMillis: Long? = null,
) {
    fun confirmed(owner: String, room: String): NativeCommunityReview {
        require(reviewVersion == 1 && ownerId == owner && community.id == room && community.confirmed(owner) &&
            (reviewForMillis == null || reviewForMillis in 1L..30_000L) &&
            (!mentionsAvailable || canParticipate) && (!reportsAvailable || canParticipate) &&
            reviewRole in setOf("", "owner", "reviewer") && (reviewRole.isEmpty() || reportsAvailable) &&
            (reviewRole != "owner" || canManage) && (!canParticipate || community.state == "joined") &&
            (!canAccept || community.state == "invited" && community.role == "member") &&
            canManage == (community.role == "owner" && community.state == "joined"))
        return this
    }
}

@Serializable
data class NativeCommunityPerson(val id: String, val name: String, val username: String, val role: String? = null, val state: String? = null) {
    fun confirmed(): Boolean = accountKey.matches(id) && name.isNotBlank() && name.length <= 150 &&
        username.matches(Regex("[A-Za-z0-9_.-]{1,80}"))
}

@Serializable
data class NativeCommunityRoster(val ownerId: String, val communityId: String, val members: List<NativeCommunityPerson>) {
    fun confirmed(owner: String, room: String): NativeCommunityRoster {
        require(ownerId == owner && communityId == room && members.size <= 250 &&
            members.map { it.id }.distinct().size == members.size && members.all {
                it.confirmed() && it.role in setOf("owner", "member") && it.state in setOf("joined", "invited")
            })
        return this
    }
}

@Serializable
data class NativeCommunityInvitePage(
    val candidateVersion: Int, val ownerId: String, val communityId: String,
    val query: String, val after: String, val candidates: List<NativeCommunityPerson>, val nextCursor: String? = null,
) {
    fun confirmed(owner: String, room: String, expectedQuery: String, cursor: String): NativeCommunityInvitePage {
        val ids = candidates.map { it.id }
        require(candidateVersion == 1 && ownerId == owner && communityId == room && query == expectedQuery && after == cursor &&
            ids.size <= 50 && ids == ids.distinct().sorted() && ids.all { it != owner && it > cursor } &&
            candidates.all { it.confirmed() && it.role == null && it.state == null })
        require(nextCursor == null || (ids.size == 50 && nextCursor == ids.last()))
        return this
    }
}

@Serializable
data class NativeCommunityCreateReceipt(val ownerId: String, val community: NativeCommunity, val clientId: String)

@Serializable
data class NativeCommunityActionReceipt(
    val actionVersion: Int, val ownerId: String, val communityId: String, val action: String,
    val reviewedRevision: Long, val peerId: String, val nonce: String,
)

@Serializable
data class NativeCommunityMessage(
    val id: String, val senderId: String, val name: String, val clientId: String, val body: String, val createdAt: String,
) {
    fun confirmed(): Boolean = communityKey.matches(id) && accountKey.matches(senderId) && name.isNotBlank() &&
        clientId.isNotBlank() && body.isNotBlank() && body.codePointCount(0, body.length) <= 8000 &&
        runCatching { java.time.Instant.parse(createdAt) }.isSuccess
}

@Serializable
data class NativeCommunityMessages(
    val ownerId: String, val communityId: String, val messages: List<NativeCommunityMessage>, val nextCursor: String? = null,
) {
    fun confirmed(owner: String, room: String): NativeCommunityMessages {
        require(ownerId == owner && communityId == room && messages.size <= 50 &&
            messages.map { it.id }.distinct().size == messages.size && messages.all { it.confirmed() })
        require(nextCursor == null || (messages.size == 50 &&
            nextCursor == messages.last().createdAt + "|" + messages.last().id))
        return this
    }
}

@Serializable
data class NativeCommunityMention(val id: String, val name: String, val body: String, val createdAt: String, val priority: Boolean)

@Serializable
data class NativeCommunityMentions(
    val version: Int, val ownerId: String, val communityId: String, val before: String,
    val next: String, val mentions: List<NativeCommunityMention>, val displayForMillis: Long = 25_000,
) {
    fun confirmed(owner: String, room: String, cursor: String): NativeCommunityMentions {
        require(version == 1 && ownerId == owner && communityId == room && before == cursor && displayForMillis in 1L..25_000L &&
            mentions.size <= 40 && mentions.map { it.id }.distinct().size == mentions.size)
        require(next.isEmpty() || (next != before && mentions.size == 40 && next.length <= 1400 &&
            next.matches(Regex("[A-Za-z0-9_-]+[.][A-Za-z0-9_-]+"))))
        require(mentions.takeWhile { it.priority }.size == mentions.count { it.priority } &&
            mentions.count { it.priority } <= 8 && mentions.all {
                communityKey.matches(it.id) && it.name.isNotBlank() && it.body.isNotBlank() &&
                    it.body.codePointCount(0, it.body.length) <= 8000 &&
                    runCatching { java.time.Instant.parse(it.createdAt) }.isSuccess
            })
        return this
    }
}

@Serializable
data class NativeCommunitySendReceipt(val ownerId: String, val communityId: String, val message: NativeCommunityMessage)

@Serializable
data class NativeCommunityReportReceipt(
    val version: Int, val ownerId: String, val communityId: String, val messageId: String,
    val reason: String, val accepted: Boolean,
)

@Serializable
data class NativeCommunityReviewCase(
    val messageId: String, val body: String, val name: String, val revision: Long,
    val recommendation: String, val canRecommend: Boolean, val reports: Int, val reasons: List<String>,
) {
    fun valid() = communityKey.matches(messageId) && revision in 1L until Long.MAX_VALUE && body.isNotBlank() &&
        body.codePointCount(0, body.length) <= 8000 && name.isNotBlank() && reports > 0 &&
        recommendation in setOf("", "recommend-keep", "recommend-remove") &&
        (!canRecommend || recommendation.isEmpty()) && reasons.size in 1..4 && reasons.distinct().size == reasons.size &&
        reasons.all { it in setOf("spam", "harassment", "unsafe", "other") }
}

@Serializable
data class NativeCommunityReviewQueue(
    val version: Int, val ownerId: String, val communityId: String, val role: String,
    val cases: List<NativeCommunityReviewCase>,
) {
    fun confirmed(owner: String, room: String): NativeCommunityReviewQueue {
        require(version == 1 && ownerId == owner && communityId == room && role in setOf("owner", "reviewer") &&
            cases.size <= 25 && cases.map { it.messageId }.distinct().size == cases.size && cases.all { it.valid() })
        return this
    }
}

@Serializable
data class NativeCommunityDecisionReceipt(
    val version: Int, val ownerId: String, val communityId: String,
    val messageId: String, val action: String, val revision: Long,
)

@Serializable
data class NativeFeaturePreview(
    val version: Int, val ownerId: String, val feature: String? = null, val stage: String? = null,
    val stageRevision: Long = 0, val eligible: Boolean, val enabled: Boolean,
    val revision: Long, val displayForMillis: Long = 0,
) {
    fun confirmed(owner: String): NativeFeaturePreview {
        require(version == 1 && ownerId == owner && revision in 0L until Long.MAX_VALUE)
        if (feature == null) require(stage == null && stageRevision == 0L && revision == 0L &&
            displayForMillis == 0L && !eligible && !enabled)
        else require(feature == "community-mentions" && stage != null && stage in setOf("early", "alpha") &&
            stageRevision in 1L until Long.MAX_VALUE && displayForMillis in 1L..25_000L)
        return this
    }
}

@Serializable
data class NativeLegacyInvitation(val id: String, val revision: Long, val displayForMillis: Long) {
    fun valid() = communityKey.matches(id) && revision in 1L until Long.MAX_VALUE && displayForMillis in 1L..25_000L
}

@Serializable
data class NativeLegacyInvitationView(val version: Int, val ownerId: String, val invitation: NativeLegacyInvitation?) {
    fun confirmed(owner: String): NativeLegacyInvitationView {
        require(version == 1 && ownerId == owner && invitation?.valid() != false)
        return this
    }
}

@Serializable
data class NativeLegacyInvitationReceipt(
    val version: Int, val ownerId: String, val invitationId: String, val action: String,
    val nonce: String, val revision: Long,
)
