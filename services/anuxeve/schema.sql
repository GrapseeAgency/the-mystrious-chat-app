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
CREATE TABLE IF NOT EXISTS global_members(
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 joined_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS global_messages(
 id text PRIMARY KEY,author_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,body text NOT NULL CHECK(char_length(body) BETWEEN 1 AND 1000),
 created_at timestamptz NOT NULL DEFAULT now(),hidden_at timestamptz,
 UNIQUE(author_id,client_id)
);
CREATE INDEX IF NOT EXISTS global_messages_page_idx ON global_messages(created_at DESC,id DESC);
CREATE INDEX IF NOT EXISTS global_messages_rate_idx ON global_messages(author_id,created_at);
CREATE TABLE IF NOT EXISTS global_reports(
 message_id text NOT NULL REFERENCES global_messages(id) ON DELETE CASCADE,
 reporter_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 reason text NOT NULL CHECK(reason IN ('spam','harassment','unsafe','other')),
 created_at timestamptz NOT NULL DEFAULT now(),PRIMARY KEY(message_id,reporter_id)
);
CREATE INDEX IF NOT EXISTS global_reports_rate_idx ON global_reports(reporter_id,created_at);
CREATE TABLE IF NOT EXISTS global_suspensions(
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 until_at timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS story_links(
 low_id text NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
 high_id text NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
 PRIMARY KEY(low_id,high_id),CHECK(low_id COLLATE "C" < high_id COLLATE "C")
);
CREATE TABLE IF NOT EXISTS membership_grants(
 id text PRIMARY KEY,account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 kind text NOT NULL CHECK(kind IN ('pro','elite','legacy','identity','community')),
 source text NOT NULL,evidence_ref text NOT NULL,
 issued_at timestamptz NOT NULL DEFAULT now(),expires_at timestamptz,revoked_at timestamptz,
 UNIQUE(source,evidence_ref,kind),
 CHECK(expires_at IS NULL OR expires_at>issued_at),
 CHECK((kind IN ('pro','elite') AND source='billing' AND expires_at IS NOT NULL)
 OR (kind='legacy' AND source='invitation' AND expires_at IS NULL)
 OR (kind='identity' AND source='identity-review')
 OR (kind='community' AND source='community-review'))
);
CREATE INDEX IF NOT EXISTS membership_grants_owner_idx ON membership_grants(account_id,kind);
CREATE TABLE IF NOT EXISTS profile_expression(
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 theme text NOT NULL DEFAULT 'classic' CHECK(theme IN ('classic','forest','ocean','city')),
 aura text NOT NULL DEFAULT 'amber' CHECK(aura IN ('amber','jade','moon','pulse','diamond')),
 mood text NOT NULL DEFAULT 'calm' CHECK(mood IN ('calm','vibrant','dark','dreamcore')),
 bio_style text NOT NULL DEFAULT 'plain' CHECK(bio_style IN ('plain','serif','mono','gradient')),
 layout text NOT NULL DEFAULT 'classic' CHECK(layout IN ('classic','dynamic','immersive')),
 music text NOT NULL DEFAULT 'none' CHECK(music IN ('none','dawn','tide','starlight')),
 visibility text NOT NULL DEFAULT 'private' CHECK(visibility IN ('private','connections')),
 revision bigint NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS communities(
 id text PRIMARY KEY,creator_id text NOT NULL REFERENCES accounts(id),
 client_id text NOT NULL,name text NOT NULL CHECK(char_length(name) BETWEEN 1 AND 60),
 premium boolean NOT NULL DEFAULT false,created_at timestamptz NOT NULL DEFAULT now(),closed_at timestamptz,
 UNIQUE(creator_id,client_id)
);
CREATE TABLE IF NOT EXISTS community_members(
 community_id text NOT NULL REFERENCES communities(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 role text NOT NULL CHECK(role IN ('owner','member')),
 state text NOT NULL CHECK(state IN ('invited','joined','left')),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 joined_at timestamptz,PRIMARY KEY(community_id,account_id)
);
CREATE INDEX IF NOT EXISTS community_member_account_idx ON community_members(account_id,state);
CREATE TABLE IF NOT EXISTS community_messages(
 id text PRIMARY KEY,community_id text NOT NULL REFERENCES communities(id),
 sender_id text NOT NULL REFERENCES accounts(id),client_id text NOT NULL,
 body text NOT NULL CHECK(char_length(body) BETWEEN 1 AND 8000),
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(community_id,sender_id,client_id)
);
CREATE INDEX IF NOT EXISTS community_messages_page_idx ON community_messages(community_id,created_at DESC,id DESC);
ALTER TABLE messages ADD COLUMN IF NOT EXISTS file_name text;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS media_type text;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS media_size bigint;
CREATE TABLE IF NOT EXISTS message_media(
 message_id text PRIMARY KEY REFERENCES messages(id) ON DELETE CASCADE,
 payload bytea NOT NULL CHECK(octet_length(payload) BETWEEN 1 AND 10485760),
 digest text NOT NULL
);
CREATE TABLE IF NOT EXISTS upload_accounting(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 day_utc date NOT NULL,bytes bigint NOT NULL CHECK(bytes>=0),
 PRIMARY KEY(account_id,day_utc)
);
ALTER TABLE messages ADD COLUMN IF NOT EXISTS revision bigint NOT NULL DEFAULT 0;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS edited_at timestamptz;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS deleted_at timestamptz;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS expires_at timestamptz;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS expiry_seconds integer NOT NULL DEFAULT 0 CHECK(expiry_seconds IN (0,3600,86400,604800));
ALTER TABLE messages ADD COLUMN IF NOT EXISTS request_digest text;
CREATE INDEX IF NOT EXISTS messages_expiry_idx ON messages(expires_at) WHERE expires_at IS NOT NULL AND deleted_at IS NULL;
CREATE TABLE IF NOT EXISTS chat_preferences(
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 expiry_seconds integer NOT NULL DEFAULT 0 CHECK(expiry_seconds IN (0,3600,86400,604800)),
 read_receipts boolean NOT NULL DEFAULT true,
 typing_visible boolean NOT NULL DEFAULT true,
 reduced_motion boolean NOT NULL DEFAULT false,
 theme text NOT NULL DEFAULT 'standard' CHECK(theme IN ('standard','aurora','neon','ember')),
 revision bigint NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS room_typing(
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 expires_at timestamptz NOT NULL,PRIMARY KEY(room_id,account_id)
);
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS discovery_revision bigint NOT NULL DEFAULT 0;
CREATE TABLE IF NOT EXISTS collectibles(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 kind text NOT NULL CHECK(kind IN ('connections-100','loyalty-6-months')),
 earned_at timestamptz NOT NULL DEFAULT now(),PRIMARY KEY(account_id,kind)
);
COMMIT;
