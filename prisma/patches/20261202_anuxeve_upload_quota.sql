BEGIN IMMEDIATE;
-- Keep immutable accounting even if an upload is swept or retired.
CREATE TABLE IF NOT EXISTS AnuxeveUploadLedger(
 name TEXT PRIMARY KEY,
 userId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
 clientKey TEXT,
 contentHash TEXT,
 dayUtc TEXT NOT NULL CHECK(length(dayUtc)=10),
 sizeBytes INTEGER NOT NULL CHECK(sizeBytes>0),
 createdAtMs BIGINT NOT NULL,
 UNIQUE(userId,clientKey),
 CHECK((clientKey IS NULL AND contentHash IS NULL) OR (clientKey IS NOT NULL AND contentHash IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS AnuxeveUploadLedger_user_day_idx ON AnuxeveUploadLedger(userId,dayUtc);
COMMIT;
