package app.pulse.android.mirror

/** Only two settled, explicit off states may release the gallery lease.
 * Pending on may tighten immediately; pending off and unknown never loosen. */
internal fun mirrorGalleryProtectionRequired(
    confirmedEveryone: Boolean?,
    confirmedPersonal: Boolean?,
    writeBusy: Boolean,
    unconfirmed: Boolean,
): Boolean = writeBusy || unconfirmed || confirmedEveryone != false || confirmedPersonal != false
