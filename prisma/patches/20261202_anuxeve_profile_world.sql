BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveProfileWorld(
 userId TEXT PRIMARY KEY REFERENCES User(id) ON DELETE CASCADE,
 treeOverride TEXT CHECK(treeOverride IN ('oak','willow','pine')),
 music TEXT NOT NULL CHECK(music IN ('none','dawn','tide','starlight')),
 musicVisibility TEXT NOT NULL CHECK(musicVisibility IN ('private','connections')),
 revision INTEGER NOT NULL CHECK(revision>=1)
);
COMMIT;
