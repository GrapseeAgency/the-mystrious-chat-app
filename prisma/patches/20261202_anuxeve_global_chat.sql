BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveGlobalMember(
 userId TEXT PRIMARY KEY REFERENCES User(id) ON DELETE CASCADE,
 joinedAtMs BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS AnuxeveGlobalMessage(
 id TEXT PRIMARY KEY,
 userId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
 clientId TEXT NOT NULL,
 content TEXT NOT NULL CHECK(length(content) BETWEEN 1 AND 1000),
 createdAtMs BIGINT NOT NULL,
 UNIQUE(userId,clientId)
);
CREATE INDEX IF NOT EXISTS AnuxeveGlobalMessage_order ON AnuxeveGlobalMessage(createdAtMs,id);
CREATE INDEX IF NOT EXISTS AnuxeveGlobalMessage_author ON AnuxeveGlobalMessage(userId,createdAtMs);
CREATE TABLE IF NOT EXISTS AnuxeveGlobalReport(
 messageId TEXT NOT NULL REFERENCES AnuxeveGlobalMessage(id) ON DELETE CASCADE,
 reporterId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
 reason TEXT NOT NULL CHECK(reason IN ('spam','harassment','unsafe','other')),
 createdAtMs BIGINT NOT NULL,
 PRIMARY KEY(messageId,reporterId)
);
-- Operator moderation actions; never client-writable.
CREATE TABLE IF NOT EXISTS AnuxeveGlobalHidden(
 messageId TEXT PRIMARY KEY REFERENCES AnuxeveGlobalMessage(id) ON DELETE CASCADE,
 hiddenAtMs BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS AnuxeveGlobalSuspension(
 userId TEXT PRIMARY KEY REFERENCES User(id) ON DELETE CASCADE,
 untilMs BIGINT NOT NULL
);
COMMIT;
