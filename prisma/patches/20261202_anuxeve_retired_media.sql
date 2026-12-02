-- Permanent media access retirement, independent of preview flags.
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveRetiredMedia(
  name TEXT PRIMARY KEY,
  conversationId TEXT NOT NULL REFERENCES AnuxeveDeletedDM(conversationId),
  retiredAtMs BIGINT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_media_immutable_update
BEFORE UPDATE ON AnuxeveRetiredMedia BEGIN SELECT RAISE(ABORT,'Immutable media retirement'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_media_immutable_delete
BEFORE DELETE ON AnuxeveRetiredMedia BEGIN SELECT RAISE(ABORT,'Immutable media retirement'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_message_insert
BEFORE INSERT ON Message
WHEN (NEW.imagePath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.imagePath,-length(r.name))=r.name)) OR (NEW.audioPath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.audioPath,-length(r.name))=r.name)) OR (NEW.filePath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.filePath,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_message_update
BEFORE UPDATE OF imagePath,audioPath,filePath ON Message
WHEN (NEW.imagePath IS NOT OLD.imagePath AND NEW.imagePath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.imagePath,-length(r.name))=r.name)) OR (NEW.audioPath IS NOT OLD.audioPath AND NEW.audioPath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.audioPath,-length(r.name))=r.name)) OR (NEW.filePath IS NOT OLD.filePath AND NEW.filePath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.filePath,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_user_insert
BEFORE INSERT ON User
WHEN (NEW.avatar IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.avatar,-length(r.name))=r.name)) OR (NEW.coverImage IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.coverImage,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_user_update
BEFORE UPDATE OF avatar,coverImage ON User
WHEN (NEW.avatar IS NOT OLD.avatar AND NEW.avatar IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.avatar,-length(r.name))=r.name)) OR (NEW.coverImage IS NOT OLD.coverImage AND NEW.coverImage IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.coverImage,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_conversation_insert
BEFORE INSERT ON Conversation
WHEN (NEW.photo IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.photo,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_conversation_update
BEFORE UPDATE OF photo ON Conversation
WHEN (NEW.photo IS NOT OLD.photo AND NEW.photo IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.photo,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_statusstory_insert
BEFORE INSERT ON StatusStory
WHEN (NEW.imagePath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.imagePath,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_statusstory_update
BEFORE UPDATE OF imagePath ON StatusStory
WHEN (NEW.imagePath IS NOT OLD.imagePath AND NEW.imagePath IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.imagePath,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_linkpreview_insert
BEFORE INSERT ON LinkPreview
WHEN (NEW.imageUrl IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.imageUrl,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_retired_linkpreview_update
BEFORE UPDATE OF imageUrl ON LinkPreview
WHEN (NEW.imageUrl IS NOT OLD.imageUrl AND NEW.imageUrl IS NOT NULL AND EXISTS(SELECT 1 FROM AnuxeveRetiredMedia r WHERE substr(NEW.imageUrl,-length(r.name))=r.name))
BEGIN SELECT RAISE(ABORT,'Retired media cannot be attached again'); END;
COMMIT;
