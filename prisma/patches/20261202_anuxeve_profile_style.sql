BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveProfileStyle(
 userId TEXT PRIMARY KEY REFERENCES User(id) ON DELETE CASCADE,
 mood TEXT NOT NULL CHECK(mood IN ('none','calm','joyful','reflective','focused','dreamy')),
 aura TEXT NOT NULL CHECK(aura IN ('none','amber','jade','moon','rose')),
 bioStyle TEXT NOT NULL CHECK(bioStyle IN ('plain','serif','mono')),
 visibility TEXT NOT NULL CHECK(visibility IN ('private','connections')),
 revision INTEGER NOT NULL CHECK(revision>=1),
 updatedAtMs BIGINT NOT NULL
);
COMMIT;
