package app.pulse.android.mirror

/** The arbitration runs once each time the native shell is mounted, not once per saved-state bundle. */
internal sealed interface RoomLayoutRestoreDecision {
    data object Wait : RoomLayoutRestoreDecision
    data object Discard : RoomLayoutRestoreDecision
    data class Open(val roomId: String, val messageId: String?) : RoomLayoutRestoreDecision
}

internal fun roomLayoutRestoreDecision(
    savedRoom: String?,
    savedMessage: String?,
    savedOwner: String?,
    viewer: String?,
    attachedViewer: String?,
    accountAttached: Boolean,
    readingEnabled: Boolean,
    foreground: Boolean,
    mountedRoom: String?,
    newerIntent: Boolean,
): RoomLayoutRestoreDecision {
    if (viewer.isNullOrBlank() || viewer != attachedViewer || !accountAttached || !readingEnabled || !foreground)
        return RoomLayoutRestoreDecision.Wait
    if (newerIntent || mountedRoom != null || savedOwner != viewer || savedRoom.isNullOrBlank())
        return RoomLayoutRestoreDecision.Discard
    return RoomLayoutRestoreDecision.Open(savedRoom, savedMessage?.takeIf(String::isNotBlank))
}

/** Use the tail if already at the end. Never persist a feed index, which shifts with Dynamic Type. */
internal fun roomVisibleReadingAnchor(tailReached: Boolean, visibleIds: List<String>, eligible: Set<String>): String? =
    if (tailReached) null else visibleIds.firstOrNull(eligible::contains)


/** Only independent top-level overlays; no saved subroute data, callback or edit. */
internal enum class SavedShellOverlay { Settings, Updates }

internal sealed interface ShellOverlayRestoreDecision {
    data object Wait : ShellOverlayRestoreDecision
    data object Discard : ShellOverlayRestoreDecision
    data class Open(val page: SavedShellOverlay) : ShellOverlayRestoreDecision
}

internal fun shellOverlayRestoreDecision(
    savedPage: String?,
    savedOwner: String?,
    viewer: String?,
    attachedViewer: String?,
    accountAttached: Boolean,
    readingEnabled: Boolean,
    foreground: Boolean,
    roomActive: Boolean,
    newerIntent: Boolean,
): ShellOverlayRestoreDecision {
    if (viewer.isNullOrBlank() || viewer != attachedViewer || !accountAttached || !readingEnabled || !foreground)
        return ShellOverlayRestoreDecision.Wait
    if (roomActive || newerIntent || savedOwner != viewer) return ShellOverlayRestoreDecision.Discard
    val page = SavedShellOverlay.entries.firstOrNull { it.name == savedPage } ?: return ShellOverlayRestoreDecision.Discard
    return ShellOverlayRestoreDecision.Open(page)
}
