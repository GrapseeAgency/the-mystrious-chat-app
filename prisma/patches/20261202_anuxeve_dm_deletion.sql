-- Preview-only room deletion receipt. Intentionally survives room removal.
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveDeletedDM(
 conversationId TEXT PRIMARY KEY,
 lowId TEXT NOT NULL,
 highId TEXT NOT NULL,
 actorId TEXT NOT NULL,
 deletedAtMs BIGINT NOT NULL,
 CHECK(lowId<highId),
 CHECK(actorId IN (lowId,highId))
);
CREATE TRIGGER IF NOT EXISTS anuxeve_deleted_dm_no_reuse
BEFORE INSERT ON Conversation WHEN EXISTS(SELECT 1 FROM AnuxeveDeletedDM WHERE conversationId=NEW.id)
BEGIN SELECT RAISE(ABORT,'Retired conversation identity'); END;
COMMIT;
