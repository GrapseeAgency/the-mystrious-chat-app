BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS AnuxeveSupportStaff(userId TEXT PRIMARY KEY REFERENCES User(id) ON DELETE CASCADE,enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0,1)));
CREATE TABLE IF NOT EXISTS AnuxeveSupportTicket(id TEXT PRIMARY KEY,ownerId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,clientId TEXT NOT NULL,subject TEXT NOT NULL CHECK(length(subject) BETWEEN 1 AND 120),category TEXT NOT NULL CHECK(category IN ('help','issue','account','billing')),priority INTEGER NOT NULL CHECK(priority BETWEEN 0 AND 2),state TEXT NOT NULL DEFAULT 'open' CHECK(state IN ('open','closed')),createdAtMs BIGINT NOT NULL,updatedAtMs BIGINT NOT NULL,UNIQUE(ownerId,clientId));
CREATE TABLE IF NOT EXISTS AnuxeveSupportMessage(id TEXT PRIMARY KEY,ticketId TEXT NOT NULL REFERENCES AnuxeveSupportTicket(id) ON DELETE CASCADE,authorId TEXT NOT NULL REFERENCES User(id) ON DELETE CASCADE,role TEXT NOT NULL CHECK(role IN ('user','staff')),clientId TEXT NOT NULL,body TEXT NOT NULL CHECK(length(body) BETWEEN 1 AND 2000),createdAtMs BIGINT NOT NULL,UNIQUE(ticketId,authorId,clientId));
CREATE INDEX IF NOT EXISTS anuxeve_support_owner ON AnuxeveSupportTicket(ownerId,updatedAtMs DESC);
CREATE INDEX IF NOT EXISTS anuxeve_support_queue ON AnuxeveSupportTicket(state,priority DESC,updatedAtMs);
COMMIT;
