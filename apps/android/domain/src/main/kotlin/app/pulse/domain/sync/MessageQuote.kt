package app.pulse.domain.sync

import app.pulse.domain.model.Message
import app.pulse.domain.model.QuoteBounds

data class QuotePreview(val senderName: String, val content: String)

private val approvedMaskAlias = Regex("^Mask [0-9a-f]{16}$")

private fun QuoteBounds.safeAuthor(author: String?): String {
    if (maskSessionId == null || maskRevealAppliedAt != null) return author ?: "Reply"
    return author?.takeIf(approvedMaskAlias::matches) ?: "Masked sender"
}

/** Legacy snippets have neither anonymous attribution nor an expiry witness. */
fun Message.visibleQuote(nowMillis: Long = System.currentTimeMillis()): QuotePreview? {
    if (replyToId == null || isDeleted) return null
    val bounds = quoteBounds
    if (bounds?.version != 1) return QuotePreview("Reply", "Quoted message unavailable")
    if (bounds.deleted || bounds.expiresAtEpochMs?.let { it <= nowMillis } == true)
        return QuotePreview("Unavailable message", "Quoted message unavailable")
    return QuotePreview(bounds.safeAuthor(replyToAuthor), if (bounds.viewOnce) "View-once message" else if (bounds.magicCovered) "Magic message" else replyToBody.orEmpty())
}

/** Clear sensitive derived fields, retaining the source id for navigation. */
fun Message.redactQuote(nowMillis: Long = System.currentTimeMillis()): Message {
    if (replyToId == null) return this
    val bounds = quoteBounds
    if (bounds?.version != 1) return copy(replyToBody = "", replyToAuthor = "Reply")
    if (bounds.deleted || bounds.expiresAtEpochMs?.let { it <= nowMillis } == true)
        return copy(replyToBody = "", replyToAuthor = "Unavailable message", quoteBounds = bounds.copy(deleted = true))
    val author = if (bounds.maskSessionId != null) bounds.safeAuthor(replyToAuthor) else replyToAuthor
    val body = when {
        bounds.viewOnce -> "View-once message"
        bounds.magicCovered -> "Magic message"
        else -> replyToBody
    }
    return if (replyToAuthor == author && replyToBody == body) this else copy(replyToAuthor = author, replyToBody = body)
}

/** A cached source may tighten a server quote, never certify a legacy snippet
 * or replace its text with a potentially older cached edit. Missing cache rows
 * are not proof of deletion; known tombstones/expiry/consumption are.
 * Section-5 "Cached quote edits": a source edit NEWER than the stamp the quote
 * body was last refreshed from propagates into the cached snippet (v2 bounds).
 * Older/equal stamps keep the server's own text; anonymous attribution still
 * wins over any cached real name. */
fun Message.restrictQuote(source: Message?, root: Message? = null, nowMillis: Long = System.currentTimeMillis()): Message {
    val bounds = quoteBounds ?: return redactQuote(nowMillis)
    if (bounds.version != 1 || source == null || source.id != replyToId) return redactQuote(nowMillis)
    val knownRoot = root?.takeIf { source.threadRootId == it.id }
    val invalid = source.id == id || source.conversationId != conversationId || source.isDeleted ||
        (knownRoot != null && (knownRoot.conversationId != conversationId || knownRoot.threadRootId != null || knownRoot.isDeleted))
    val expiry = listOfNotNull(bounds.expiresAtEpochMs, source.expiresAtEpochMs, knownRoot?.expiresAtEpochMs).minOrNull()
    // Provenance capture (v2): remember the child's thread root so a later
    // root-only revocation still reaches this quote when the child row is
    // no longer cached. Learned from the cache itself, never client input.
    val learnedRoot = knownRoot?.id ?: source.threadRootId ?: bounds.sourceRootId
    // Edit propagation: only a strictly newer source edit refreshes the body,
    // and never on view-once/deleted/expired quotes (they show fixed captions).
    val sourceEditedAt = source.editedAt?.let { runCatching { java.time.Instant.parse(it).toEpochMilli() }.getOrNull() }
    val refreshed = sourceEditedAt != null && (bounds.sourceEditedAtEpochMs == null || sourceEditedAt > bounds.sourceEditedAtEpochMs) &&
        source.body.isNotBlank() && !invalid
    val nextBody = source.interactionPreview ?: if (refreshed && !(bounds.viewOnce || source.viewOnce)) source.body else replyToBody
    val sourceMask = source.mask?.takeIf { it.isValid() }
    return copy(
        quoteBounds = bounds.copy(deleted = bounds.deleted || invalid,
            viewOnce = bounds.viewOnce || source.viewOnce || source.viewedAt != null, expiresAtEpochMs = expiry,
            sourceEditedAtEpochMs = maxOf(bounds.sourceEditedAtEpochMs ?: Long.MIN_VALUE, sourceEditedAt ?: Long.MIN_VALUE)
                .takeIf { it != Long.MIN_VALUE },
            sourceRootId = learnedRoot, maskSessionId = sourceMask?.id ?: bounds.maskSessionId,
            maskRevealAppliedAt = bounds.maskRevealAppliedAt.takeIf { sourceMask == null },
            magicCovered = bounds.magicCovered || source.magicGesturePreview != null),
        replyToBody = nextBody,
        // A partial/older source must not replace a server-provided anonymous alias with a real account name.
        replyToAuthor = if (sourceMask != null || (source.anon && bounds.maskRevealAppliedAt == null))
            source.displayAuthorName else replyToAuthor,
    ).redactQuote(nowMillis)
}
