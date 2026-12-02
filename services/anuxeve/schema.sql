-- Isolated PostgreSQL migration target. Never point at the existing SQLite database.
BEGIN;
CREATE TABLE IF NOT EXISTS accounts (
 id text PRIMARY KEY,
 name text NOT NULL CHECK(char_length(name) BETWEEN 1 AND 60),
 username text NOT NULL UNIQUE CHECK(username ~ '^[a-z0-9_]{3,32}$'),
 email text NOT NULL UNIQUE,
 password_hash text NOT NULL,
 birth_date date NOT NULL,
 tree_style text NOT NULL CHECK(tree_style IN ('oak','willow','pine')),
 color text NOT NULL DEFAULT '#b98764',
 about text NOT NULL DEFAULT '' CHECK(char_length(about)<=280),
 private_account boolean NOT NULL DEFAULT false,
 presence text NOT NULL DEFAULT 'available' CHECK(presence IN ('available','away','dnd','invisible')),
 discovery text NOT NULL DEFAULT 'off' CHECK(discovery IN ('off','region','global')),
 region text,
 revision bigint NOT NULL DEFAULT 0,
 created_at timestamptz NOT NULL DEFAULT now(),
 CHECK((discovery='region')=(region IS NOT NULL))
);
CREATE TABLE IF NOT EXISTS sessions (
 token_hash text PRIMARY KEY,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,
 revoked_at timestamptz
);
CREATE INDEX IF NOT EXISTS sessions_account_idx ON sessions(account_id,expires_at);
CREATE TABLE IF NOT EXISTS auth_challenges(
 id text PRIMARY KEY,
 purpose text NOT NULL CHECK(purpose IN ('signup','reset')),
 email text NOT NULL,
 digest text NOT NULL,
 payload jsonb,
 expires_at timestamptz NOT NULL,
 attempts integer NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 5)
);
CREATE INDEX IF NOT EXISTS challenges_expiry_idx ON auth_challenges(expires_at);
CREATE TABLE IF NOT EXISTS auth_throttle(
 scope text NOT NULL,
 bucket bigint NOT NULL,
 count integer NOT NULL CHECK(count>0),
 PRIMARY KEY(scope,bucket)
);
CREATE TABLE IF NOT EXISTS blocks(
 blocker text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 blocked text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 PRIMARY KEY(blocker,blocked),
 CHECK(blocker<>blocked)
);
CREATE TABLE IF NOT EXISTS connections(
 low_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 high_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 state text NOT NULL CHECK(state IN ('none','pending','accepted')),
 requester text,
 revision bigint NOT NULL CHECK(revision>0),
 PRIMARY KEY(low_id,high_id),
 CHECK(low_id COLLATE "C" < high_id COLLATE "C"),
 CHECK((state='none' AND requester IS NULL) OR (state<>'none' AND requester IS NOT NULL AND requester IN (low_id,high_id)))
);
CREATE TABLE IF NOT EXISTS rooms(
 id text PRIMARY KEY,
 low_id text NOT NULL REFERENCES accounts(id),
 high_id text NOT NULL REFERENCES accounts(id),
 created_at timestamptz NOT NULL DEFAULT now(),
 retired_at timestamptz,
 CHECK(low_id COLLATE "C" < high_id COLLATE "C")
);
CREATE UNIQUE INDEX IF NOT EXISTS active_dm_pair ON rooms(low_id,high_id) WHERE retired_at IS NULL;
CREATE TABLE IF NOT EXISTS messages(
 id text PRIMARY KEY,
 room_id text NOT NULL REFERENCES rooms(id),
 sender_id text NOT NULL REFERENCES accounts(id),
 client_id text NOT NULL,
 body text NOT NULL CHECK(char_length(body) BETWEEN 1 AND 8000),
 effect text NOT NULL DEFAULT 'none' CHECK(effect IN ('none','explosive','magic')),
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(room_id,sender_id,client_id)
);
CREATE INDEX IF NOT EXISTS messages_room_idx ON messages(room_id,created_at DESC,id DESC);
CREATE TABLE IF NOT EXISTS room_reads(
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 read_at timestamptz NOT NULL,
 PRIMARY KEY(room_id,account_id)
);
CREATE TABLE IF NOT EXISTS stories(
 id text PRIMARY KEY,
 author_id text NOT NULL REFERENCES accounts(id),
 client_id text NOT NULL,
 caption text NOT NULL CHECK(char_length(caption) BETWEEN 1 AND 280),
 background text NOT NULL CHECK(background IN ('dawn','forest','ocean','night')),
 music text NOT NULL DEFAULT 'none' CHECK(music IN ('none','dawn','tide','starlight')),
 visibility text NOT NULL CHECK(visibility IN ('private','connections')),
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL DEFAULT now()+interval '24 hours',
 UNIQUE(author_id,client_id)
);
CREATE INDEX IF NOT EXISTS stories_author_idx ON stories(author_id,expires_at);
COMMIT;
