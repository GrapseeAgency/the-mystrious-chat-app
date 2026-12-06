# Native live-room transport

The Android and iOS apps use the signed native gateway for Voice Rooms, Stage,
and Spatial Spaces once that gateway is selected. Legacy sessions still use
their existing relay. The native bridge never tries the legacy relay after a
native request fails.

A native lease identifies one authorized account/session, room and client
attempt. Playback and board state come from confirmed current participants.
Speaking requires a separate explicit foreground push-to-talk intent. Stage
listeners can receive audio but cannot send until approved by the current
host. Demotion closes a speaker's transmit gate and retires buffered media
from that speaker generation, even if the same seat is promoted again. The receiving roster and
audio frames are scoped to the exact participant incarnation. Expiry,
authorization failure, network loss and process restart do not re-arm a mic.
Rejoining fetches a fresh roster rather than playing missed audio. Restoring a native Stage retains only an already
owned seat. Claim host is an explicit action bound to the vacancy and the
requester's current Stage admission; a reconnect does not fill a vacancy.
A signed restore receipt can retire only Stage attendance on a seat that
still owns a different room mode. Loss of the shared admission does not
recreate Stage or replay stage audio; independently requested modes can
recover through their own joins. Ordinary
voice and stage audio are different planes: crossing the stage boundary first
retires the current audio generation, and a separate join must name the new
plane once the signed relay acknowledges support. Leaving a stage cannot
silently grant a normal voice seat on the upgraded gateway.

Only the current host receives review tokens for raised hands and current
speakers. Approve, dismiss, and demote must carry the token from the visible
row. Ending the stage also requires the host's current review; the apps keep
the stage open until the feed confirms it ended. Rejoining, changing a hand,
or changing a role retires the corresponding review;
rejecting a stale review does not disconnect the stage or change any role.
Native Stage moderation requires a client and gateway that both support
review tokens. Older native versions can still join and listen; do not
fall back to an unreviewed command. The legacy relay is unchanged.

The relay keeps only short-lived working state in the gateway process. PCM,
captions, stage roles and positions are not written to the database or logs.
Database access proves the current credential, room visibility and the
gateway's exclusive relay lease. The existing single-gateway deployment
requires no new schema, service, or credential for room transport. Additional
gateway replicas reject live-room traffic unless they own the lease; do not
split these endpoints across replicas without routing them to the lease owner.
An ownership change retires previous admissions. Admission, polls, PCM sizes,
buffer lifetimes, and database concurrency are bounded independently.

On iOS, caption creation on the native gateway uses only the device's
on-device speech recognizer, with an explicit captions opt-in and the system
speech permission. The recognizer consumes PCM from the existing push-to-talk
capture and cannot open the microphone itself. Unsupported iPhones and Android
clients can display captions shared by other speakers. No new remote
recognizer is configured for the native gateway, and the clients do not send
caption audio to the legacy service from a native room.
