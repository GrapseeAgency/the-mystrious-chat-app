-- Additive protected-account preview. Apply on an isolated backed-up SQLite DB.
-- Existing legacy accounts are NOT upgraded using their insecure bearer token.
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveCredential (
  userId TEXT PRIMARY KEY REFERENCES User(id) ON DELETE CASCADE,
  email TEXT NOT NULL UNIQUE,
  passwordHash TEXT NOT NULL,
  birthDate TEXT NOT NULL,
  treeStyle TEXT NOT NULL CHECK(treeStyle IN ('oak','willow','pine')),
  verifiedAtMs BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS AnuxeveAuthChallenge (
  id TEXT PRIMARY KEY,
  purpose TEXT NOT NULL CHECK(purpose IN ('signup','reset')),
  email TEXT NOT NULL,
  otpHash TEXT NOT NULL,
  expiresAtMs BIGINT NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts>=0 AND attempts<=5),
  payload TEXT,
  accountId TEXT REFERENCES User(id) ON DELETE CASCADE,
  issuedAtMs BIGINT NOT NULL
);
CREATE INDEX IF NOT EXISTS AnuxeveAuthChallenge_email_purpose_idx ON AnuxeveAuthChallenge(email,purpose);
CREATE INDEX IF NOT EXISTS AnuxeveAuthChallenge_expiry_idx ON AnuxeveAuthChallenge(expiresAtMs);
CREATE TABLE IF NOT EXISTS AnuxeveAuthThrottle (
  scope TEXT PRIMARY KEY,
  windowStartMs BIGINT NOT NULL,
  count INTEGER NOT NULL CHECK(count>=0)
);
COMMIT;
