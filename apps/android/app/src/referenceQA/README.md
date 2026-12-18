# Local native reference review

Only `-PpulseReferenceQA=true -PpulseOfflineDemo=true :app:assembleDebug` opts in.
Debug demo package has no INTERNET permission. The app seeds two interactive DM
threads and five inbox rows in its ordinary account-scoped Room database.
A small offline data source answers approved reads of four fixed public images
and synthetic subjects; no arbitrary path or connected account is supported.

The fixture creates four different original, deterministic JPEG scenes: a mountain
lake, a portrait, a rainy street and a dune field. They are drawn at runtime in
the no-network debug package. No external photographs, reference screenshots,
personal images or downloaded binaries are included. All participants are fictional.
Where no avatar exists, the native initials fallback is intentionally exercised.
The reference QA build navigates the production Compose account Profile and story
composer, not the alternative offline studio. The profile reads the seeded account;
unavailable remote operations are not simulated. Real network delivery, calls,
server moderation and production builds require separate verification.
