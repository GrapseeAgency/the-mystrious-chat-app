-- Apply before enabling soundtrack publication. No existing story data is changed.
CREATE TABLE IF NOT EXISTS AnuxeveStoryMusic (
 storyId TEXT PRIMARY KEY NOT NULL REFERENCES StatusStory(id) ON DELETE CASCADE,
 track TEXT NOT NULL CHECK(track IN ('dawn','tide','starlight'))
);
CREATE TRIGGER IF NOT EXISTS anuxeve_story_music_cleanup
AFTER DELETE ON StatusStory BEGIN DELETE FROM AnuxeveStoryMusic WHERE storyId=OLD.id; END;
