-- Additive social-preview migration. Apply against a backed-up SQLite DB
-- before enabling ANUXEVE_SOCIAL_PREVIEW. No legacy rows or data are rewritten.
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveConnection (
  lowId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
  highId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
  requesterId TEXT,
  state TEXT NOT NULL DEFAULT 'none',
  revision INTEGER NOT NULL DEFAULT 0,
  updatedAtMs BIGINT NOT NULL,
  PRIMARY KEY (lowId,highId),
  CHECK (lowId < highId),
  CHECK (revision >= 0),
  CHECK ((state = 'none' AND requesterId IS NULL) OR
         (state IN ('pending','accepted') AND requesterId IS NOT NULL AND requesterId IN (lowId,highId)))
);
CREATE INDEX IF NOT EXISTS AnuxeveConnection_highId_state_idx ON AnuxeveConnection(highId,state);
CREATE INDEX IF NOT EXISTS AnuxeveConnection_lowId_state_idx ON AnuxeveConnection(lowId,state);
-- Blocking is authoritative and permanently retires the old relationship.
-- Preserve its revision tombstone so delayed accept/remove cannot revive it.
CREATE TRIGGER IF NOT EXISTS anuxeve_connection_block_insert
AFTER INSERT ON UserBlock
BEGIN
  UPDATE AnuxeveConnection SET state='none', requesterId=NULL, revision=revision+1
  WHERE state != 'none' AND
    ((lowId=NEW.blockerId AND highId=NEW.blockedId) OR (lowId=NEW.blockedId AND highId=NEW.blockerId));
END;
CREATE TRIGGER IF NOT EXISTS anuxeve_connection_block_update
AFTER UPDATE ON UserBlock
BEGIN
  UPDATE AnuxeveConnection SET state='none', requesterId=NULL, revision=revision+1
  WHERE state != 'none' AND
    ((lowId=NEW.blockerId AND highId=NEW.blockedId) OR (lowId=NEW.blockedId AND highId=NEW.blockerId));
END;
-- Also enforce the live block policy at the storage boundary, even if another
-- writer bypasses the route's own transaction checks.
CREATE TRIGGER IF NOT EXISTS anuxeve_connection_guard_insert
BEFORE INSERT ON AnuxeveConnection WHEN NEW.state != 'none'
BEGIN
  SELECT RAISE(ABORT,'connection unavailable') WHERE EXISTS (
    SELECT 1 FROM UserBlock WHERE
      (blockerId=NEW.lowId AND blockedId=NEW.highId) OR (blockerId=NEW.highId AND blockedId=NEW.lowId)
  );
END;
CREATE TRIGGER IF NOT EXISTS anuxeve_connection_guard_update
BEFORE UPDATE ON AnuxeveConnection WHEN NEW.state != 'none'
BEGIN
  SELECT RAISE(ABORT,'connection unavailable') WHERE EXISTS (
    SELECT 1 FROM UserBlock WHERE
      (blockerId=NEW.lowId AND blockedId=NEW.highId) OR (blockerId=NEW.highId AND blockedId=NEW.lowId)
  );
END;
COMMIT;
