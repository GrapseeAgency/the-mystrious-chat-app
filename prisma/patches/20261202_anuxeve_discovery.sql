BEGIN IMMEDIATE;
-- Explicit opt-in. No GPS coordinates, addresses, distance, or background tracking.
CREATE TABLE IF NOT EXISTS AnuxeveDiscovery (
  userId TEXT PRIMARY KEY REFERENCES AnuxeveCredential(userId) ON DELETE CASCADE,
  visibility TEXT NOT NULL CHECK(visibility IN ('off','region','global')),
  region TEXT,
  revision INTEGER NOT NULL CHECK(revision>=1),
  updatedAtMs BIGINT NOT NULL,
  CHECK((visibility='region' AND region IS NOT NULL AND length(region) BETWEEN 2 AND 64) OR
    (visibility IN ('off','global') AND region IS NULL))
);
CREATE INDEX IF NOT EXISTS AnuxeveDiscovery_visibility_region_user_idx ON AnuxeveDiscovery(visibility,region,userId);
COMMIT;
