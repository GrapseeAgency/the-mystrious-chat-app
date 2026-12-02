BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxevePrivateCover(name TEXT PRIMARY KEY);
INSERT OR IGNORE INTO AnuxevePrivateCover(name) SELECT CASE WHEN substr(coverImage,1,13)='/api/uploads/' THEN substr(coverImage,14) ELSE coverImage END FROM User WHERE coverImage IS NOT NULL AND (CASE WHEN preferences IS NULL THEN 0 WHEN json_valid(preferences)=0 THEN 1 WHEN json_type(preferences)<>'object' THEN 1 WHEN json_type(preferences,'$.privateAccount') IS NULL THEN 0 WHEN json_type(preferences,'$.privateAccount')='false' THEN 0 ELSE 1 END)=1;
CREATE TRIGGER IF NOT EXISTS anuxeve_private_cover_update AFTER UPDATE OF preferences,coverImage ON User
BEGIN
 INSERT OR IGNORE INTO AnuxevePrivateCover(name) SELECT CASE WHEN substr(NEW.coverImage,1,13)='/api/uploads/' THEN substr(NEW.coverImage,14) ELSE NEW.coverImage END WHERE NEW.coverImage IS NOT NULL AND (CASE WHEN NEW.preferences IS NULL THEN 0 WHEN json_valid(NEW.preferences)=0 THEN 1 WHEN json_type(NEW.preferences)<>'object' THEN 1 WHEN json_type(NEW.preferences,'$.privateAccount') IS NULL THEN 0 WHEN json_type(NEW.preferences,'$.privateAccount')='false' THEN 0 ELSE 1 END)=1;
END;
CREATE TRIGGER IF NOT EXISTS anuxeve_private_cover_insert AFTER INSERT ON User
BEGIN
 INSERT OR IGNORE INTO AnuxevePrivateCover(name) SELECT CASE WHEN substr(NEW.coverImage,1,13)='/api/uploads/' THEN substr(NEW.coverImage,14) ELSE NEW.coverImage END WHERE NEW.coverImage IS NOT NULL AND (CASE WHEN NEW.preferences IS NULL THEN 0 WHEN json_valid(NEW.preferences)=0 THEN 1 WHEN json_type(NEW.preferences)<>'object' THEN 1 WHEN json_type(NEW.preferences,'$.privateAccount') IS NULL THEN 0 WHEN json_type(NEW.preferences,'$.privateAccount')='false' THEN 0 ELSE 1 END)=1;
END;
COMMIT;
