BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveProfileScene(
 userId TEXT PRIMARY KEY REFERENCES User(id) ON DELETE CASCADE,
 theme TEXT NOT NULL CHECK(theme IN ('classic','forest','ocean','city')),
 visibility TEXT NOT NULL CHECK(visibility IN ('private','connections'))
);
COMMIT;
