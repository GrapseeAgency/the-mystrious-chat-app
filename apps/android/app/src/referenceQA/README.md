# Local native reference review

Only `-PpulseReferenceQA=true -PpulseOfflineDemo=true :app:assembleDebug` opts in.
Debug demo package has no INTERNET permission. The app seeds a real multi-person group with a received three-photo album, two interactive DM
threads, a shared space and five additional inbox rows in its ordinary account-scoped Room database.
A small offline data source answers approved reads of four fixed, app-generated gallery scenes and five original portrait illustrations
and synthetic subjects; no arbitrary path or connected account is supported.

The fixture creates four different original, deterministic JPEG scenes: a mountain
lake, a portrait, a rainy street and a dune field. They are drawn at runtime in
the no-network debug package. No external photographs, reference screenshots,
personal images or downloaded binaries are included. All participants are fictional.
The five fictional portrait designs vary silhouettes, colors and eyewear; two rows retain the real initials fallback.
The reference QA build navigates the production Compose account Profile and story
composer, not the alternative offline studio. The profile reads the seeded account;
unavailable remote operations are not simulated. Real network delivery, calls,
server moderation and production builds require separate verification.

## Isolated large-type smoke check

On the same disposable Actions emulator after installing the QA APK:
`python3 apps/android/ci/reference_large_type.py --output android-narrow-evidence`
(from repository root). It temporarily sets the display to 340dp wide, scales
text to 120%, visits the actual account profile, opens a DM, opens and closes
the tool tray, and measures all five dock and three composer hit regions. It
restores the prior display and text settings in a finally block. This is a
single narrow/large-type probe, not an accessibility certification.
