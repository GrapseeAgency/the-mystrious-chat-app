-- Additive Starlink story graph. Apply to a backed-up preview SQLite database.
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveStarlink(
  lowId TEXT NOT NULL REFERENCES StatusStory(id) ON DELETE CASCADE,
  highId TEXT NOT NULL REFERENCES StatusStory(id) ON DELETE CASCADE,
  ownerId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
  createdAtMs BIGINT NOT NULL,
  PRIMARY KEY(lowId,highId),
  CHECK(lowId<highId)
);
CREATE INDEX IF NOT EXISTS AnuxeveStarlink_owner_idx ON AnuxeveStarlink(ownerId);
CREATE INDEX IF NOT EXISTS AnuxeveStarlink_high_idx ON AnuxeveStarlink(highId);
CREATE TRIGGER IF NOT EXISTS anuxeve_starlink_owner_insert
BEFORE INSERT ON AnuxeveStarlink
WHEN NOT EXISTS(SELECT 1 FROM StatusStory a JOIN StatusStory b ON a.userId=b.userId
  WHERE a.id=NEW.lowId AND b.id=NEW.highId AND a.userId=NEW.ownerId)
BEGIN SELECT RAISE(ABORT,'Starlink endpoints must have the same author'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_starlink_immutable
BEFORE UPDATE ON AnuxeveStarlink
BEGIN SELECT RAISE(ABORT,'Replace an edge instead of mutating it'); END;
COMMIT;
