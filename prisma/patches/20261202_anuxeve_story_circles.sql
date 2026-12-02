-- Apply after AnuxeveConnection. Restriction remains effective independently of preview flags.
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveStoryAudience (
 ownerId TEXT PRIMARY KEY REFERENCES User(id) ON DELETE CASCADE,
 mode TEXT NOT NULL CHECK(mode IN ('peers','close','private')),
 revision INTEGER NOT NULL CHECK(revision>=1)
);
CREATE TABLE IF NOT EXISTS AnuxeveCloseFriend (
 ownerId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
 peerId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
 PRIMARY KEY(ownerId,peerId), CHECK(ownerId<>peerId)
);
CREATE TABLE IF NOT EXISTS AnuxeveProtectedStoryMedia (name TEXT PRIMARY KEY);
CREATE TRIGGER IF NOT EXISTS anuxeve_circle_story_insert AFTER INSERT ON StatusStory
WHEN NEW.imagePath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveStoryAudience a WHERE a.ownerId=NEW.userId AND a.mode<>'peers')
BEGIN INSERT OR IGNORE INTO AnuxeveProtectedStoryMedia(name) VALUES(NEW.imagePath); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_circle_audience_insert AFTER INSERT ON AnuxeveStoryAudience WHEN NEW.mode<>'peers'
BEGIN INSERT OR IGNORE INTO AnuxeveProtectedStoryMedia(name) SELECT imagePath FROM StatusStory WHERE userId=NEW.ownerId AND imagePath IS NOT NULL; END;
CREATE TRIGGER IF NOT EXISTS anuxeve_circle_audience_update AFTER UPDATE OF mode ON AnuxeveStoryAudience WHEN NEW.mode<>'peers'
BEGIN INSERT OR IGNORE INTO AnuxeveProtectedStoryMedia(name) SELECT imagePath FROM StatusStory WHERE userId=NEW.ownerId AND imagePath IS NOT NULL; END;
CREATE TRIGGER IF NOT EXISTS anuxeve_circle_connection_revoked AFTER UPDATE OF state ON AnuxeveConnection WHEN OLD.state='accepted' AND NEW.state<>'accepted'
BEGIN
 UPDATE AnuxeveStoryAudience SET revision=revision+1 WHERE ownerId IN (SELECT ownerId FROM AnuxeveCloseFriend WHERE (ownerId=OLD.lowId AND peerId=OLD.highId) OR (ownerId=OLD.highId AND peerId=OLD.lowId));
 DELETE FROM AnuxeveCloseFriend WHERE (ownerId=OLD.lowId AND peerId=OLD.highId) OR (ownerId=OLD.highId AND peerId=OLD.lowId);
END;
CREATE TRIGGER IF NOT EXISTS anuxeve_circle_block AFTER INSERT ON UserBlock
BEGIN
 UPDATE AnuxeveStoryAudience SET revision=revision+1 WHERE ownerId IN (SELECT ownerId FROM AnuxeveCloseFriend WHERE (ownerId=NEW.blockerId AND peerId=NEW.blockedId) OR (ownerId=NEW.blockedId AND peerId=NEW.blockerId));
 DELETE FROM AnuxeveCloseFriend WHERE (ownerId=NEW.blockerId AND peerId=NEW.blockedId) OR (ownerId=NEW.blockedId AND peerId=NEW.blockerId);
END;
COMMIT;
