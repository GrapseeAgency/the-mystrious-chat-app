-- Operator-issued entitlements; no client-writable membership or identity flag.
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveMembershipGrant(
 id TEXT PRIMARY KEY,
 userId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
 kind TEXT NOT NULL CHECK(kind IN ('pro','elite','legacy','identity','community')),
 issuedAtMs BIGINT NOT NULL,
 expiresAtMs BIGINT,
 source TEXT NOT NULL CHECK(source IN ('billing','invitation','identity-review','community-review')),
 evidenceRef TEXT NOT NULL CHECK(length(evidenceRef) BETWEEN 1 AND 200),
 UNIQUE(source,evidenceRef,kind),
 CHECK(expiresAtMs IS NULL OR expiresAtMs>issuedAtMs),
 CHECK((kind IN ('pro','elite') AND source='billing' AND expiresAtMs IS NOT NULL)
 OR (kind='legacy' AND source='invitation' AND expiresAtMs IS NULL)
 OR (kind='identity' AND source='identity-review')
 OR (kind='community' AND source='community-review'))
);
CREATE INDEX IF NOT EXISTS AnuxeveMembershipGrant_user_idx ON AnuxeveMembershipGrant(userId,kind,expiresAtMs);
CREATE TABLE IF NOT EXISTS AnuxeveMembershipRevocation(
 grantId TEXT PRIMARY KEY REFERENCES AnuxeveMembershipGrant(id) ON DELETE CASCADE,
 revokedAtMs BIGINT NOT NULL,
 reasonCode TEXT NOT NULL CHECK(length(reasonCode) BETWEEN 1 AND 64)
);
CREATE TRIGGER IF NOT EXISTS anuxeve_grant_immutable BEFORE UPDATE ON AnuxeveMembershipGrant
BEGIN SELECT RAISE(ABORT,'Revoke or issue a new grant'); END;
CREATE TRIGGER IF NOT EXISTS anuxeve_grant_revoke_immutable BEFORE UPDATE ON AnuxeveMembershipRevocation
BEGIN SELECT RAISE(ABORT,'Revocation is immutable'); END;
CREATE TABLE IF NOT EXISTS AnuxeveCollectible(
 userId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,
 kind TEXT NOT NULL CHECK(kind IN ('connections-100','loyalty-6-months')),
 earnedAtMs BIGINT NOT NULL,
 PRIMARY KEY(userId,kind)
);
COMMIT;
