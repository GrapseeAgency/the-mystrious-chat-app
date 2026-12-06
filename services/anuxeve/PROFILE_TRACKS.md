# Profile track links

Android and iOS show one optional Spotify track or YouTube video beside
native profile audio. A current Pro, Elite or Legacy owner can add or replace
a link, and chooses
Only me or Connections. Editing a link resets the draft audience to Only me;
sharing the replacement is a separate, explicit choice. A revision prevents
a stale editor from restoring a removed link or sharing a newer one. On tier
loss, the link is no longer visible to connections. The owner can still
remove it.

The gateway stores only the provider and content ID. It does not fetch the
submitted URL, collect listening history, embed either player, proxy audio,
or require a provider login. Signed connections have to pass the same audience
and block checks as native profile audio. The apps recheck the exact track when
the user taps Open, then hand off a fixed HTTPS address to the operating system.
Local profile audio and the Now Playing display are independent.

Availability depends on the provider and listener's region. A valid link does
not prove the track still exists. Whether future provider streaming or catalog
search can be offered has to be assessed separately under the provider's terms.

Rollout: upgrade the API and apply the authorized additive
`native_profile_track_links` schema. Gateways without this table return 404, so
the new panel is absent until configured. This does not change paid checkout,
media permissions, or existing soundtrack storage.

## In-app ambient playback

For the original profile ambient tracks, Play once runs a single 15-second
pass. The listener can explicitly choose Loop before playback for at most
eight passes (two minutes). The loop choice is not shared, is cleared when
the profile leaves the foreground, and never applies to automatic starts.
Audio remains tied to the profile, route, app lifecycle and renewed access
lease just like one-pass playback. Now Playing progress resets per pass.
This does not loop external links or uploaded WAV clips.

In the owner editor, Hear draft renders the selected first-party ambient track
with the draft atmosphere and local-time setting, quietly and once. This
audition is local: no publication, playback activity signal, Now Playing
header, or external provider connection. Changing the draft, losing its
reviewed revision, closing the editor, starting a save, or losing audio output
stops it. Visitor playback still requires its server access lease.

Both apps normalize the provider link before saving and compare the exact
provider, content ID and audience in the response. If a response is lost,
a fresh signed profile read can confirm the requested state at the reviewed
or immediately succeeding revision. This does not resend or overwrite a
concurrent edit.

Shared profile tracks use a short display window capped by the sharer's
active entitlement. The visitor's read includes an opaque receipt tied to
the signed-in session, connection revision and exact sharing revision.
Android and iOS measure the window before fetching and clear the visiting
view at expiry. A tap requires a fresh read with the same receipt; removing
and re-sharing the same song does not retry the original tap. No provider
account, preview fetch, autoplay or streaming capability is created.

Recorded soundtracks use a separate playback proof. For visitors it binds
the recording's exact sharing revision and the current signed-in session;
a private-then-shared change cannot renew playback started under the old
share. Both native apps require a matching proof before playing or renewing
the bytes. Voice bios follow the same exact-publication rule with a separate
receipt scope and keep their existing Elite-or-Legacy entitlement. A playback
lease for either recording ends no later than the owner’s current entitlement
or the viewer’s signed-in session, whichever ends first.

Built-in ambient music stays local to the app. Playback now renews against
the exact profile sharing revision and signed-in session. Editing or
re-sharing a selection requires a new playback review, even if the song
name is unchanged. Ordinary ambient playback keeps its existing access
rules; adaptive music and paid atmospheres cannot outlast the Elite or
Legacy entitlement. Local draft previews still stay on the device.
