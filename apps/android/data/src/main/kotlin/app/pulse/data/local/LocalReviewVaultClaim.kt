package app.pulse.data.local

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit

/** QA enrollment only. Existing opaque bytes are never decrypted or replaced.
 * DataStore serializes both occupancy checks and the single encrypted write. */
internal suspend fun claimLocalReviewVault(
    storage: DataStore<Preferences>, vaultKey: Preferences.Key<String>,
    viewerKey: Preferences.Key<String>, encrypted: () -> String,
): Boolean {
    var won = false
    storage.edit { prefs ->
        if (prefs[vaultKey] != null || prefs[viewerKey] != null) return@edit
        prefs[vaultKey] = encrypted()
        won = true
    }
    return won
}
