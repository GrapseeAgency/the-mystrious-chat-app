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
-- Worldwide discovery may separately opt in to a broad published region.
-- Never populate this from the older region-only preference.
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS worldwide_region text;
CREATE INDEX IF NOT EXISTS accounts_worldwide_region_idx
 ON accounts(worldwide_region,id COLLATE "C") WHERE discovery='global' AND NOT private_account;
CREATE OR REPLACE FUNCTION anuxeve_clear_worldwide_region() RETURNS trigger LANGUAGE plpgsql AS $region$
BEGIN
 IF NEW.discovery<>'global' OR NEW.private_account THEN NEW.worldwide_region=NULL; END IF;
 RETURN NEW;
END $region$;
DROP TRIGGER IF EXISTS anuxeve_clear_worldwide_region ON accounts;
CREATE TRIGGER anuxeve_clear_worldwide_region BEFORE INSERT OR UPDATE OF discovery,private_account,worldwide_region ON accounts
 FOR EACH ROW EXECUTE FUNCTION anuxeve_clear_worldwide_region();
CREATE TABLE IF NOT EXISTS native_discovery_boosts (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 active_until timestamptz,
 cooldown_until timestamptz,
 revision bigint NOT NULL CHECK(revision > 0),
 client_id text,
 desired boolean,
 CHECK((client_id IS NULL)=(desired IS NULL))
);
CREATE INDEX IF NOT EXISTS native_discovery_boost_until_idx
 ON native_discovery_boosts(active_until DESC,account_id);
CREATE OR REPLACE FUNCTION anuxeve_end_ineligible_discovery_boost() RETURNS trigger LANGUAGE plpgsql AS $boost$
BEGIN
 IF NEW.discovery<>'global' OR NEW.private_account THEN
  UPDATE native_discovery_boosts SET active_until=clock_timestamp(),revision=revision+1,client_id=NULL,desired=NULL
   WHERE account_id=NEW.id AND active_until>clock_timestamp();
 END IF;
 RETURN NULL;
END $boost$;
DROP TRIGGER IF EXISTS anuxeve_end_ineligible_discovery_boost ON accounts;
CREATE TRIGGER anuxeve_end_ineligible_discovery_boost AFTER UPDATE OF discovery,private_account ON accounts
 FOR EACH ROW EXECUTE FUNCTION anuxeve_end_ineligible_discovery_boost();
CREATE TABLE IF NOT EXISTS sessions (
 token_hash text PRIMARY KEY,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,
 revoked_at timestamptz
);
CREATE INDEX IF NOT EXISTS sessions_account_idx ON sessions(account_id,expires_at);

-- Optional Nearby v1. Only a monotonic race fence and a coarse-use cooldown
-- survive stopping. Cell digests and signed session bindings are ephemeral.
CREATE TABLE IF NOT EXISTS native_nearby_fences (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 generation bigint NOT NULL CHECK(generation>=0),
 cooldown_until timestamptz NOT NULL
);
CREATE UNLOGGED TABLE IF NOT EXISTS native_nearby_leases (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 generation bigint NOT NULL CHECK(generation>0),
 lease_id text NOT NULL CHECK(lease_id ~ '^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$'),
 session_hash text NOT NULL CHECK(session_hash ~ '^[a-f0-9]{64}$'),
 discovery_revision bigint NOT NULL CHECK(discovery_revision>=0),
 cell_key text NOT NULL CHECK(cell_key ~ '^[a-f0-9]{64}$'),
 created_at timestamptz NOT NULL,
 expires_at timestamptz NOT NULL,
 CHECK(expires_at>created_at AND expires_at<=created_at+interval '90 seconds')
);
CREATE INDEX IF NOT EXISTS native_nearby_leases_cell_idx ON native_nearby_leases(cell_key,account_id);
CREATE INDEX IF NOT EXISTS native_nearby_leases_expiry_idx ON native_nearby_leases(expires_at);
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
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS preferred_connection_signal text NOT NULL DEFAULT 'spark'
 CHECK (preferred_connection_signal IN ('spark','flare'));
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS connection_signal_revision bigint NOT NULL DEFAULT 0
 CHECK (connection_signal_revision>=0);
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS accepts_spark_requests boolean NOT NULL DEFAULT true;
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS accepts_flare_requests boolean NOT NULL DEFAULT true;
-- Zero means unlimited. Changing the setting never deletes connections.
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS connection_limit integer NOT NULL DEFAULT 0
 CHECK(connection_limit >= 0);
CREATE INDEX IF NOT EXISTS connections_accepted_low_idx ON connections(low_id,high_id) WHERE state='accepted';
CREATE INDEX IF NOT EXISTS connections_accepted_high_idx ON connections(high_id,low_id) WHERE state='accepted';
ALTER TABLE connections ADD COLUMN IF NOT EXISTS signal_kind text NOT NULL DEFAULT 'spark'
 CHECK (signal_kind IN ('spark','flare'));
CREATE TABLE IF NOT EXISTS connection_accept_rules(
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 peer_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 signal text NOT NULL CHECK(signal IN ('off','spark','flare')),
 revision bigint NOT NULL CHECK(revision>0),
 PRIMARY KEY(owner_id,peer_id),
 CHECK(owner_id<>peer_id)
);
CREATE INDEX IF NOT EXISTS connection_accept_rules_active_idx
 ON connection_accept_rules(owner_id,peer_id COLLATE "C") WHERE signal<>'off';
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
 effect text NOT NULL DEFAULT 'none' CHECK(effect IN ('none','explosive','magic','emoji_burst','whisperline','soundword','emoji_pop','confetti','lasers','echo','sparkles')),
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(room_id,sender_id,client_id)
);
CREATE INDEX IF NOT EXISTS messages_room_idx ON messages(room_id,created_at DESC,id DESC);
CREATE INDEX IF NOT EXISTS messages_native_history_idx ON messages(room_id,created_at DESC,id COLLATE "C" DESC);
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
-- Prior Global Chat memberships were all granted under global-v1.
ALTER TABLE global_members ADD COLUMN IF NOT EXISTS rules_version text NOT NULL DEFAULT 'global-v1';
CREATE TABLE IF NOT EXISTS global_messages(
 id text PRIMARY KEY,author_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,body text NOT NULL CHECK(char_length(body) BETWEEN 1 AND 1000),
 created_at timestamptz NOT NULL DEFAULT now(),hidden_at timestamptz,
 UNIQUE(author_id,client_id)
);
CREATE INDEX IF NOT EXISTS global_messages_page_idx ON global_messages(created_at DESC,id DESC);
CREATE INDEX IF NOT EXISTS global_messages_visible_history_idx ON global_messages(created_at DESC,id COLLATE "C" DESC)
 WHERE hidden_at IS NULL;
CREATE INDEX IF NOT EXISTS global_messages_rate_idx ON global_messages(author_id,created_at);
-- Keep a small, content-free decision for each new public-send identity.
-- A unique reservation also fences an older gateway or concurrently retried
-- SQL writer; even a stale-snapshot write cannot pass a cancellation.
CREATE TABLE IF NOT EXISTS global_send_operations(
 author_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 state text NOT NULL CHECK(state IN ('published','cancelled')),
 settled_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(author_id,client_id),
 CHECK(state<>'cancelled' OR client_id ~ '^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$')
);
CREATE INDEX IF NOT EXISTS global_send_operations_cancel_rate_idx ON global_send_operations(author_id,settled_at)
 WHERE state='cancelled';
CREATE OR REPLACE FUNCTION anuxeve_guard_cancelled_global_send() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 PERFORM 1 FROM accounts WHERE id=NEW.author_id FOR UPDATE;
 INSERT INTO global_send_operations(author_id,client_id,state) VALUES(NEW.author_id,NEW.client_id,'published')
  ON CONFLICT(author_id,client_id) DO NOTHING;
 IF NOT FOUND THEN
  IF EXISTS(SELECT 1 FROM global_send_operations WHERE author_id=NEW.author_id
      AND client_id=NEW.client_id AND state='cancelled') THEN
   RAISE EXCEPTION USING ERRCODE='PGC01',MESSAGE='Global Chat send cancelled';
  END IF;
  RAISE unique_violation USING MESSAGE='Public send identity already used';
 END IF;
 RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS anuxeve_guard_cancelled_global_send ON global_messages;
CREATE TRIGGER anuxeve_guard_cancelled_global_send BEFORE INSERT ON global_messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_guard_cancelled_global_send();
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
-- Versioned native mutual Story associations. Legacy story_links stays
-- same-author. Foreign keys remove the association on actual Story/account
-- removal; current visibility, expiry and blocks are checked on every read.
CREATE TABLE IF NOT EXISTS native_story_cross_links (
 low_id text NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
 high_id text NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
 low_author_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 high_author_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 proposer_id text NOT NULL,
 state text NOT NULL,
 revision bigint NOT NULL,
 last_actor text NOT NULL,
 last_operation text NOT NULL CHECK(last_operation ~ '^[a-f0-9-]{36}$'),
 last_action text NOT NULL,
 PRIMARY KEY(low_id,high_id),
 CHECK(low_id COLLATE "C" < high_id COLLATE "C"),
 CHECK(low_author_id<>high_author_id),
 CHECK(proposer_id IN (low_author_id,high_author_id)),
 CHECK(last_actor IN (low_author_id,high_author_id)),
 CHECK((state='pending' AND revision=1 AND last_action='offer' AND last_actor=proposer_id)
    OR (state='active' AND revision=2 AND last_action='accept' AND last_actor<>proposer_id)
    OR (state='revoked' AND revision IN (2,3) AND last_action='revoke'))
);
CREATE INDEX IF NOT EXISTS native_story_cross_links_high_idx ON native_story_cross_links(high_id);
CREATE INDEX IF NOT EXISTS native_story_cross_links_low_author_idx ON native_story_cross_links(low_author_id);
CREATE INDEX IF NOT EXISTS native_story_cross_links_high_author_idx ON native_story_cross_links(high_author_id);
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
CREATE TABLE IF NOT EXISTS native_legacy_invitations(
 id text PRIMARY KEY CHECK(id ~ '^[a-f0-9]{32}$'),
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 authorized_by text NOT NULL CHECK(char_length(authorized_by) BETWEEN 1 AND 128),
 state text NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','accepted','declined','revoked')),
 issued_at timestamptz NOT NULL DEFAULT now(), expires_at timestamptz NOT NULL,
 decided_at timestamptz, decision_nonce text,
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 CHECK(expires_at > issued_at AND expires_at <= issued_at + interval '90 days'),
 CHECK((state='pending' AND decided_at IS NULL AND decision_nonce IS NULL) OR
       (state IN ('accepted','declined') AND decided_at IS NOT NULL AND decision_nonce IS NOT NULL) OR state='revoked')
);
CREATE UNIQUE INDEX IF NOT EXISTS one_pending_native_legacy_invitation
 ON native_legacy_invitations(account_id) WHERE state='pending';

-- Private store evidence. No device or app-facing query returns a provider
-- reference, raw store token, receipt, or original subscription identifier.
CREATE TABLE IF NOT EXISTS native_store_memberships(
 provider text NOT NULL CHECK(provider IN ('apple','play')),
 evidence_key text NOT NULL CHECK(evidence_key ~ '^[a-f0-9]{64}$'),
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 predecessor_key text CHECK(predecessor_key IS NULL OR (predecessor_key ~ '^[a-f0-9]{64}$' AND predecessor_key<>evidence_key)),
 sealed_reference bytea NOT NULL CHECK(octet_length(sealed_reference) BETWEEN 29 AND 4096),
 tier text CHECK(tier IN ('pro','elite')),
 eligible_once boolean NOT NULL DEFAULT false,
 provider_status text NOT NULL CHECK(provider_status ~ '^[A-Z0-9_]{1,64}$'),
 provider_expires_at timestamptz,
 verification_began_at timestamptz NOT NULL,
 verified_at timestamptz NOT NULL,
 verify_after timestamptz NOT NULL,
 PRIMARY KEY(provider,evidence_key),
 CHECK(verified_at>=verification_began_at AND verify_after>=verified_at),
 CHECK(tier IS NULL OR provider_expires_at IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS native_store_memberships_verify_idx ON native_store_memberships(verify_after,provider,evidence_key);
CREATE INDEX IF NOT EXISTS native_store_memberships_owner_idx ON native_store_memberships(account_id,provider);
CREATE INDEX IF NOT EXISTS native_store_memberships_predecessor_idx ON native_store_memberships(provider,predecessor_key)
 WHERE predecessor_key IS NOT NULL;
-- Notices only wake an already-owned subscription. The provider API, not
-- a delivery envelope, remains the authoritative source of entitlement.
ALTER TABLE native_store_memberships ADD COLUMN IF NOT EXISTS provider_notice_at timestamptz;
ALTER TABLE native_store_memberships ADD COLUMN IF NOT EXISTS verify_claimed_until timestamptz;
CREATE INDEX IF NOT EXISTS native_store_memberships_notice_idx ON native_store_memberships(provider_notice_at,provider,evidence_key)
 WHERE provider_notice_at IS NOT NULL;
CREATE TABLE IF NOT EXISTS native_store_billing_events(
 provider text NOT NULL,evidence_key text NOT NULL,
 event_key text NOT NULL CHECK(event_key ~ '^[a-f0-9]{64}$'),
 received_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(provider,evidence_key,event_key),
 FOREIGN KEY(provider,evidence_key) REFERENCES native_store_memberships(provider,evidence_key) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS native_store_billing_events_age_idx ON native_store_billing_events(received_at);
-- Operators may mark a physically separate review database. An empty table
-- is production-compatible and never enables review. This schema does not
-- insert an installation role or enable a store.
CREATE TABLE IF NOT EXISTS native_store_installation(
 singleton boolean PRIMARY KEY CHECK(singleton),
 mode text NOT NULL CHECK(mode IN ('production','review'))
);
CREATE TABLE IF NOT EXISTS native_store_review_memberships(
 evidence_key text PRIMARY KEY CHECK(evidence_key ~ '^[a-f0-9]{64}$'),
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 tier text CHECK(tier IN ('pro','elite')),
 expires_at timestamptz,
 verification_began_at timestamptz NOT NULL,
 CHECK((tier IS NULL)=(expires_at IS NULL))
);
CREATE INDEX IF NOT EXISTS native_store_review_memberships_owner_idx ON native_store_review_memberships(account_id,tier);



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
ALTER TABLE communities ADD COLUMN IF NOT EXISTS legacy_only boolean NOT NULL DEFAULT false
     CHECK (NOT legacy_only OR NOT premium);
CREATE UNIQUE INDEX IF NOT EXISTS one_open_legacy_lounge_idx ON communities(legacy_only)
 WHERE legacy_only AND closed_at IS NULL;
CREATE TABLE IF NOT EXISTS native_legacy_lounge_exclusions(
 community_id text NOT NULL REFERENCES communities(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 excluded_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(community_id,account_id)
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
ALTER TABLE community_messages ADD COLUMN IF NOT EXISTS moderated_at timestamptz;
CREATE TABLE IF NOT EXISTS native_community_moderation_cases(
 message_id text PRIMARY KEY REFERENCES community_messages(id) ON DELETE CASCADE,
 community_id text NOT NULL REFERENCES communities(id) ON DELETE CASCADE,
 state text NOT NULL DEFAULT 'open' CHECK (state IN ('open','kept','removed')),
 revision bigint NOT NULL DEFAULT 1 CHECK (revision > 0),
 recommendation text NOT NULL DEFAULT '' CHECK (recommendation IN ('','recommend-keep','recommend-remove')),
 reviewer_id text REFERENCES accounts(id) ON DELETE SET NULL,
 decider_id text REFERENCES accounts(id) ON DELETE SET NULL,
 created_at timestamptz NOT NULL DEFAULT now(), closed_at timestamptz
);
CREATE INDEX IF NOT EXISTS community_cases_open_idx ON native_community_moderation_cases(community_id,created_at,message_id)
 WHERE state='open';
CREATE INDEX IF NOT EXISTS community_cases_retention_idx ON native_community_moderation_cases(created_at,closed_at);
CREATE TABLE IF NOT EXISTS native_community_report_signals(
 message_id text NOT NULL REFERENCES native_community_moderation_cases(message_id) ON DELETE CASCADE,
 reporter_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 reason text NOT NULL CHECK (reason IN ('spam','harassment','unsafe','other')),
 created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(message_id,reporter_id)
);
CREATE INDEX IF NOT EXISTS community_report_rate_idx ON native_community_report_signals(reporter_id,created_at);
CREATE TABLE IF NOT EXISTS native_community_review_assignments(
 community_id text NOT NULL, reviewer_id text NOT NULL, member_joined_at timestamptz NOT NULL,
 enabled boolean NOT NULL DEFAULT false, PRIMARY KEY(community_id,reviewer_id),
 FOREIGN KEY(community_id,reviewer_id) REFERENCES community_members(community_id,account_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS native_community_mentions(
 message_id text NOT NULL REFERENCES community_messages(id) ON DELETE CASCADE,
 recipient_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 community_id text NOT NULL REFERENCES communities(id) ON DELETE CASCADE,
 created_at timestamptz NOT NULL, recipient_joined_at timestamptz NOT NULL,
 PRIMARY KEY(message_id,recipient_id)
);
CREATE INDEX IF NOT EXISTS community_mentions_recipient_page_idx
 ON native_community_mentions(recipient_id,community_id,created_at DESC,message_id DESC);
CREATE INDEX IF NOT EXISTS community_mentions_expiry_idx ON native_community_mentions(created_at);
CREATE TABLE IF NOT EXISTS native_release_stages(
 feature text PRIMARY KEY CHECK(feature='community-mentions'),
 stage text NOT NULL CHECK(stage IN ('stable','early','alpha','off')),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0)
);
CREATE OR REPLACE FUNCTION anuxeve_revision_native_preview_stage() RETURNS trigger AS $$
BEGIN
 IF NEW.stage IS DISTINCT FROM OLD.stage THEN NEW.revision := OLD.revision+1;
 ELSE NEW.revision := OLD.revision; END IF;
 RETURN NEW;
END; $$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS native_preview_stage_revision ON native_release_stages;
CREATE TRIGGER native_preview_stage_revision BEFORE UPDATE ON native_release_stages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_revision_native_preview_stage();
CREATE TABLE IF NOT EXISTS native_preview_enrollments(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 feature text NOT NULL REFERENCES native_release_stages(feature) ON DELETE CASCADE,
 stage text NOT NULL CHECK(stage IN ('early','alpha')),
 stage_revision bigint NOT NULL CHECK(stage_revision>0),
 enabled boolean NOT NULL DEFAULT false,
 revision bigint NOT NULL CHECK(revision>0),
 PRIMARY KEY(account_id,feature,stage,stage_revision)
);
-- Non-transferable community participation, never wallet currency.
CREATE TABLE IF NOT EXISTS native_community_participation(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 community_id text NOT NULL REFERENCES communities(id) ON DELETE CASCADE,
 earning_day date NOT NULL,
 message_id text NOT NULL UNIQUE REFERENCES community_messages(id) ON DELETE CASCADE,
 units smallint NOT NULL CHECK(units IN (1,2)),
 PRIMARY KEY(account_id,community_id,earning_day)
);
CREATE INDEX IF NOT EXISTS native_community_participation_day_idx ON native_community_participation(account_id,earning_day);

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
-- Duration saved on a message is effective; retry identity still uses the
-- supplied duration. Existing rows need neither rewriting nor backfill.
ALTER TABLE messages ADD COLUMN IF NOT EXISTS requested_expiry_seconds integer;
ALTER TABLE messages DROP CONSTRAINT IF EXISTS messages_expiry_seconds_check;
ALTER TABLE messages ADD CONSTRAINT messages_expiry_seconds_check CHECK(expiry_seconds IN (0,3600,86400,604800,2592000));
ALTER TABLE rooms ADD COLUMN IF NOT EXISTS native_expiry_seconds integer NOT NULL DEFAULT 0
 CHECK(native_expiry_seconds IN (0,86400,604800,2592000));
ALTER TABLE rooms ADD COLUMN IF NOT EXISTS native_expiry_revision bigint NOT NULL DEFAULT 0
 CHECK(native_expiry_revision>=0);
-- Keep versioning correct even while older compatible gateways still write.
CREATE OR REPLACE FUNCTION anuxeve_version_room_expiry() RETURNS trigger LANGUAGE plpgsql AS $timer$
BEGIN
 IF NEW.native_expiry_seconds IS DISTINCT FROM OLD.native_expiry_seconds THEN
  NEW.native_expiry_revision:=OLD.native_expiry_revision+1;
 END IF;
 RETURN NEW;
END $timer$;
DROP TRIGGER IF EXISTS anuxeve_room_expiry_revision ON rooms;
CREATE TRIGGER anuxeve_room_expiry_revision BEFORE UPDATE OF native_expiry_seconds
 ON rooms FOR EACH ROW EXECUTE FUNCTION anuxeve_version_room_expiry();
CREATE OR REPLACE FUNCTION anuxeve_apply_room_expiry() RETURNS trigger LANGUAGE plpgsql AS $expiry$
DECLARE room_ttl integer;
BEGIN
 SELECT native_expiry_seconds INTO room_ttl FROM rooms WHERE id=NEW.room_id;
 IF room_ttl>0 AND (NEW.expiry_seconds=0 OR room_ttl<NEW.expiry_seconds) THEN
  NEW.requested_expiry_seconds:=NEW.expiry_seconds;
  NEW.expiry_seconds:=room_ttl;
  NEW.expires_at:=NEW.created_at+make_interval(secs=>room_ttl);
 END IF;
 RETURN NEW;
END $expiry$;
DROP TRIGGER IF EXISTS anuxeve_room_message_expiry ON messages;
CREATE TRIGGER anuxeve_room_message_expiry BEFORE INSERT ON messages FOR EACH ROW EXECUTE FUNCTION anuxeve_apply_room_expiry();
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
-- Scoped durable invalidation events: never put message content or tokens here.
CREATE TABLE IF NOT EXISTS account_events(
 seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 created_at timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE account_events DROP CONSTRAINT IF EXISTS account_events_account_id_fkey;
CREATE INDEX IF NOT EXISTS account_events_owner_seq_idx ON account_events(account_id,seq DESC);
CREATE INDEX IF NOT EXISTS account_events_created_idx ON account_events(created_at);

-- Invalidation is delivered only after commit. The stable digest is for
-- internal fanout, never an authorization token; clients receive no payload data.
CREATE OR REPLACE FUNCTION anuxeve_notify_account_refresh() RETURNS trigger LANGUAGE plpgsql AS $refresh$
BEGIN
 PERFORM pg_notify('anuxeve_account_refresh_v1', encode(sha256(convert_to(NEW.account_id, 'UTF8')), 'hex'));
 RETURN NULL;
END $refresh$;
DROP TRIGGER IF EXISTS anuxeve_account_refresh_notify ON account_events;
CREATE TRIGGER anuxeve_account_refresh_notify AFTER INSERT ON account_events
 FOR EACH ROW EXECUTE FUNCTION anuxeve_notify_account_refresh();
CREATE OR REPLACE FUNCTION anuxeve_room_event() RETURNS trigger LANGUAGE plpgsql AS $anuxeve$
DECLARE room_key text;
BEGIN
 IF TG_TABLE_NAME='rooms' THEN
  IF TG_OP='DELETE' THEN room_key=OLD.id; ELSE room_key=NEW.id; END IF;
 ELSE
  IF TG_OP='DELETE' THEN room_key=OLD.room_id; ELSE room_key=NEW.room_id; END IF;
 END IF;
 IF TG_TABLE_NAME='room_reads' THEN
  IF NOT coalesce((SELECT read_receipts FROM chat_preferences WHERE account_id=NEW.account_id),true) THEN RETURN NULL; END IF;
 END IF;
 INSERT INTO account_events(account_id)
 SELECT low_id FROM rooms WHERE id=room_key UNION SELECT high_id FROM rooms WHERE id=room_key;
 RETURN NULL;
END $anuxeve$;
DROP TRIGGER IF EXISTS anuxeve_room_events ON rooms;
CREATE TRIGGER anuxeve_room_events AFTER INSERT OR UPDATE ON rooms FOR EACH ROW EXECUTE FUNCTION anuxeve_room_event();
DROP TRIGGER IF EXISTS anuxeve_message_events ON messages;
CREATE TRIGGER anuxeve_message_events AFTER INSERT OR UPDATE OR DELETE ON messages FOR EACH ROW EXECUTE FUNCTION anuxeve_room_event();
DROP TRIGGER IF EXISTS anuxeve_read_events ON room_reads;
CREATE TRIGGER anuxeve_read_events AFTER INSERT OR UPDATE ON room_reads FOR EACH ROW EXECUTE FUNCTION anuxeve_room_event();
DROP TRIGGER IF EXISTS anuxeve_typing_events ON room_typing;
CREATE TRIGGER anuxeve_typing_events AFTER INSERT OR UPDATE OR DELETE ON room_typing FOR EACH ROW EXECUTE FUNCTION anuxeve_room_event();
CREATE OR REPLACE FUNCTION anuxeve_connection_event() RETURNS trigger LANGUAGE plpgsql AS $anuxeve$
BEGIN
 IF TG_TABLE_NAME='blocks' THEN
  IF TG_OP='DELETE' THEN INSERT INTO account_events(account_id) VALUES(OLD.blocker),(OLD.blocked);
  ELSE INSERT INTO account_events(account_id) VALUES(NEW.blocker),(NEW.blocked); END IF;
 ELSE INSERT INTO account_events(account_id) VALUES(NEW.low_id),(NEW.high_id);
 END IF;
 RETURN NULL;
END $anuxeve$;
DROP TRIGGER IF EXISTS anuxeve_connection_events ON connections;
CREATE TRIGGER anuxeve_connection_events AFTER INSERT OR UPDATE ON connections FOR EACH ROW EXECUTE FUNCTION anuxeve_connection_event();
DROP TRIGGER IF EXISTS anuxeve_block_events ON blocks;
CREATE TRIGGER anuxeve_block_events AFTER INSERT OR DELETE ON blocks FOR EACH ROW EXECUTE FUNCTION anuxeve_connection_event();
CREATE OR REPLACE FUNCTION anuxeve_community_event() RETURNS trigger LANGUAGE plpgsql AS $anuxeve$
DECLARE community_key text;
BEGIN
 IF TG_TABLE_NAME='communities' THEN community_key=NEW.id;
 ELSE community_key=NEW.community_id; END IF;
 INSERT INTO account_events(account_id)
 SELECT account_id FROM community_members WHERE community_id=community_key AND (state='joined' OR (TG_TABLE_NAME<>'community_messages' AND state='invited'));
 IF TG_TABLE_NAME='community_members' THEN
  IF NEW.state='left' THEN INSERT INTO account_events(account_id) VALUES(NEW.account_id); END IF;
 END IF;
 RETURN NULL;
END $anuxeve$;
DROP TRIGGER IF EXISTS anuxeve_community_events ON communities;
CREATE TRIGGER anuxeve_community_events AFTER UPDATE ON communities FOR EACH ROW EXECUTE FUNCTION anuxeve_community_event();
DROP TRIGGER IF EXISTS anuxeve_community_member_events ON community_members;
CREATE TRIGGER anuxeve_community_member_events AFTER INSERT OR UPDATE ON community_members FOR EACH ROW EXECUTE FUNCTION anuxeve_community_event();
DROP TRIGGER IF EXISTS anuxeve_community_message_events ON community_messages;
CREATE TRIGGER anuxeve_community_message_events AFTER INSERT ON community_messages FOR EACH ROW EXECUTE FUNCTION anuxeve_community_event();
CREATE OR REPLACE FUNCTION anuxeve_story_event() RETURNS trigger LANGUAGE plpgsql AS $anuxeve$
BEGIN
 INSERT INTO account_events(account_id) VALUES(NEW.author_id);
 IF NEW.visibility IN ('connections','close') THEN
  INSERT INTO account_events(account_id)
  SELECT CASE WHEN c.low_id=NEW.author_id THEN c.high_id ELSE c.low_id END
  FROM connections c WHERE c.state='accepted' AND NEW.author_id IN (c.low_id,c.high_id)
  AND (NEW.visibility='connections' OR EXISTS(SELECT 1 FROM close_friends f WHERE f.owner_id=NEW.author_id AND f.peer_id=CASE WHEN c.low_id=NEW.author_id THEN c.high_id ELSE c.low_id END))
  AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=c.low_id AND b.blocked=c.high_id) OR (b.blocker=c.high_id AND b.blocked=c.low_id));
 END IF;
 RETURN NULL;
END $anuxeve$;
DROP TRIGGER IF EXISTS anuxeve_story_events ON stories;
CREATE TRIGGER anuxeve_story_events AFTER INSERT OR UPDATE ON stories FOR EACH ROW EXECUTE FUNCTION anuxeve_story_event();
ALTER TABLE stories DROP CONSTRAINT IF EXISTS stories_visibility_check;
ALTER TABLE stories ADD CONSTRAINT stories_visibility_check CHECK(visibility IN ('private','connections','close'));
CREATE TABLE IF NOT EXISTS close_friends(
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 peer_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 PRIMARY KEY(owner_id,peer_id),CHECK(owner_id<>peer_id)
);
CREATE TABLE IF NOT EXISTS circle_revisions(
 owner_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 revision bigint NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS story_media(
 story_id text PRIMARY KEY REFERENCES stories(id) ON DELETE CASCADE,
 media_type text NOT NULL CHECK(media_type IN ('image/jpeg','image/png','image/webp','video/mp4','video/webm')),
 payload bytea NOT NULL CHECK(octet_length(payload) BETWEEN 1 AND 10485760),
 digest text NOT NULL
);
ALTER TABLE stories ADD COLUMN IF NOT EXISTS media_type text;
ALTER TABLE stories ADD COLUMN IF NOT EXISTS media_size bigint;
ALTER TABLE stories ADD COLUMN IF NOT EXISTS visual_filter text NOT NULL DEFAULT 'original' CHECK(visual_filter IN ('original','warm','cool','mono'));
ALTER TABLE stories ADD COLUMN IF NOT EXISTS sticker text NOT NULL DEFAULT 'none' CHECK(sticker IN ('none','star','heart','moon'));
-- Optional video sticker placement. NULL is the original top-right layout.
ALTER TABLE stories ADD COLUMN IF NOT EXISTS video_sticker_anchor text
 CHECK (video_sticker_anchor IS NULL OR
        (media_type IS NOT DISTINCT FROM 'video/mp4' AND sticker <> 'none' AND
         video_sticker_anchor IN ('top-left','center','bottom-left','bottom-right')));
CREATE TABLE IF NOT EXISTS story_views(
 story_id text NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
 viewer_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 viewed_at timestamptz NOT NULL DEFAULT now(),PRIMARY KEY(story_id,viewer_id)
);
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS story_receipts boolean NOT NULL DEFAULT true;
-- Personal seen-state is never joined into an owner's receipt audience.
CREATE TABLE IF NOT EXISTS native_story_personal_seen(
 story_id text NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
 viewer_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 PRIMARY KEY(story_id,viewer_id)
);
CREATE INDEX IF NOT EXISTS native_story_personal_seen_owner_idx ON native_story_personal_seen(viewer_id,story_id);
CREATE OR REPLACE FUNCTION anuxeve_clear_retired_story_seen() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.expires_at<=clock_timestamp() AND NEW.expires_at IS DISTINCT FROM OLD.expires_at THEN
  DELETE FROM native_story_personal_seen WHERE story_id=NEW.id;
 END IF;
 RETURN NULL;
END;
$$;
DROP TRIGGER IF EXISTS anuxeve_clear_retired_story_seen ON stories;
CREATE TRIGGER anuxeve_clear_retired_story_seen AFTER UPDATE OF expires_at ON stories
 FOR EACH ROW EXECUTE FUNCTION anuxeve_clear_retired_story_seen();
-- Keep circle membership changes private; only the owner receives this event.
CREATE OR REPLACE FUNCTION anuxeve_circle_event() RETURNS trigger LANGUAGE plpgsql AS $anuxeve$
BEGIN
 IF TG_OP='DELETE' THEN INSERT INTO account_events(account_id) VALUES(OLD.owner_id);
 ELSE INSERT INTO account_events(account_id) VALUES(NEW.owner_id); END IF;
 RETURN NULL;
END $anuxeve$;
DROP TRIGGER IF EXISTS anuxeve_circle_events ON close_friends;
CREATE TRIGGER anuxeve_circle_events AFTER INSERT OR DELETE ON close_friends FOR EACH ROW EXECUTE FUNCTION anuxeve_circle_event();
-- An explicit disconnect revokes both directional grants. Re-acceptance also
-- clears stranded grants from older servers; it never restores story access.
CREATE OR REPLACE FUNCTION anuxeve_retire_pair_circles() RETURNS trigger LANGUAGE plpgsql AS $anuxeve$
BEGIN
 IF TG_OP='INSERT' THEN
  IF NEW.state<>'accepted' THEN RETURN NULL; END IF;
 ELSIF (OLD.state='accepted') = (NEW.state='accepted') THEN
  RETURN NULL;
 END IF;
 WITH retired AS (
  DELETE FROM close_friends
  WHERE (owner_id=NEW.low_id AND peer_id=NEW.high_id)
     OR (owner_id=NEW.high_id AND peer_id=NEW.low_id)
  RETURNING owner_id
 )
 INSERT INTO circle_revisions(owner_id,revision)
 SELECT owner_id,1 FROM retired ORDER BY owner_id COLLATE "C"
 ON CONFLICT(owner_id) DO UPDATE SET revision=circle_revisions.revision+1
 WHERE circle_revisions.revision<9223372036854775807;
 RETURN NULL;
END $anuxeve$;
DROP TRIGGER IF EXISTS anuxeve_retire_pair_circles ON connections;
CREATE TRIGGER anuxeve_retire_pair_circles AFTER INSERT OR UPDATE OF state ON connections
FOR EACH ROW EXECUTE FUNCTION anuxeve_retire_pair_circles();
CREATE TABLE IF NOT EXISTS direct_calls(
 id text PRIMARY KEY,
 room_id text NOT NULL REFERENCES rooms(id),
 caller_id text NOT NULL REFERENCES accounts(id),
 callee_id text NOT NULL REFERENCES accounts(id),
 client_id text NOT NULL,
 mode text NOT NULL CHECK(mode IN ('voice','video')),
 state text NOT NULL CHECK(state IN ('ringing','active','ended','declined','expired')),
 offer text,answer text,
 revision bigint NOT NULL DEFAULT 0,
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,
 ended_at timestamptz,
 CHECK(caller_id<>callee_id),
 UNIQUE(caller_id,client_id)
);
ALTER TABLE direct_calls ADD COLUMN IF NOT EXISTS caller_seen_at timestamptz NOT NULL DEFAULT now();
ALTER TABLE direct_calls ADD COLUMN IF NOT EXISTS callee_seen_at timestamptz NOT NULL DEFAULT now();
CREATE INDEX IF NOT EXISTS direct_calls_caller_idx ON direct_calls(caller_id,state,expires_at);
CREATE INDEX IF NOT EXISTS direct_calls_callee_idx ON direct_calls(callee_id,state,expires_at);
CREATE OR REPLACE FUNCTION anuxeve_call_event() RETURNS trigger LANGUAGE plpgsql AS $anuxeve$
BEGIN
 INSERT INTO account_events(account_id) VALUES(NEW.caller_id),(NEW.callee_id);
 RETURN NULL;
END $anuxeve$;
DROP TRIGGER IF EXISTS anuxeve_call_events ON direct_calls;
CREATE TRIGGER anuxeve_call_events AFTER INSERT OR UPDATE OF state ON direct_calls FOR EACH ROW EXECUTE FUNCTION anuxeve_call_event();
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS story_default_visibility text NOT NULL DEFAULT 'connections' CHECK(story_default_visibility IN ('connections','close','private'));
ALTER TABLE stories DROP CONSTRAINT IF EXISTS stories_background_check;
ALTER TABLE stories ADD CONSTRAINT stories_background_check CHECK(background IN ('dawn','forest','ocean','night','emerald','rose','amber','violet','teal','orange','pink','cyan'));
CREATE TABLE IF NOT EXISTS native_story_uploads(
 id text PRIMARY KEY,owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_key text NOT NULL,digest text NOT NULL,
 media_type text NOT NULL CHECK(media_type IN ('image/jpeg','image/png','image/webp')),
 payload bytea CHECK(payload IS NULL OR octet_length(payload) BETWEEN 1 AND 10485760),
 size_bytes bigint NOT NULL CHECK(size_bytes BETWEEN 1 AND 10485760),
 story_id text UNIQUE REFERENCES stories(id) ON DELETE CASCADE,
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL DEFAULT now()+interval '1 day',
 UNIQUE(owner_id,client_key)
);
CREATE INDEX IF NOT EXISTS native_story_uploads_expiry_idx ON native_story_uploads(expires_at);
CREATE TABLE IF NOT EXISTS room_attention(
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 revision text NOT NULL,
 manual_unread boolean NOT NULL DEFAULT false,
 PRIMARY KEY(room_id,account_id)
);
CREATE TABLE IF NOT EXISTS message_observations(
 message_id text NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 observed_at timestamptz NOT NULL DEFAULT now(),
 source text NOT NULL CHECK(source IN ('visible','all','migrated')),
 PRIMARY KEY(message_id,account_id)
);
-- NULL marks an observation written before the consent flag existed.
-- Apply the default after adding the column: old writers cannot publish new
-- receipts during a mixed-version rollout, and existing rows are not rewritten.
ALTER TABLE message_observations ADD COLUMN IF NOT EXISTS receipt_shared boolean;
ALTER TABLE message_observations ALTER COLUMN receipt_shared SET DEFAULT false;
CREATE INDEX IF NOT EXISTS message_observations_owner_idx ON message_observations(account_id,message_id);
CREATE TABLE IF NOT EXISTS migration_markers(name text PRIMARY KEY);
-- Preserve existing unread exclusions once; historical timestamps are not
-- evidence that the recipient actually saw a particular message.
DO $anuxeve$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM migration_markers WHERE name='exact-observations-v1') THEN
  INSERT INTO message_observations(message_id,account_id,source)
  SELECT m.id,r.account_id,'migrated' FROM messages m JOIN room_reads r ON r.room_id=m.room_id AND m.created_at<=r.read_at
  ON CONFLICT DO NOTHING;
  INSERT INTO migration_markers(name) VALUES('exact-observations-v1');
 END IF;
END $anuxeve$;
CREATE TABLE IF NOT EXISTS native_settings (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 revision bigint NOT NULL DEFAULT 0,
 extras jsonb NOT NULL DEFAULT '{}'::jsonb
);
CREATE TABLE IF NOT EXISTS native_settings_stamps (
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 field text NOT NULL, intent_at timestamptz NOT NULL, revision bigint NOT NULL, writer text NOT NULL,
 PRIMARY KEY(account_id,field)
);
CREATE TABLE IF NOT EXISTS native_settings_operations (
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL, digest text NOT NULL, receipt jsonb NOT NULL,
 PRIMARY KEY(account_id,client_id)
);
ALTER TABLE blocks ADD COLUMN IF NOT EXISTS created_at timestamptz NOT NULL DEFAULT now();
CREATE TABLE IF NOT EXISTS block_watermarks(
 blocker text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 blocked text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 intent_at timestamptz NOT NULL,
 PRIMARY KEY(blocker,blocked)
);
CREATE TABLE IF NOT EXISTS block_operations(
 blocker text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 blocked text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL, desired boolean NOT NULL, intent_at timestamptz NOT NULL,
 PRIMARY KEY(blocker,blocked,client_id)
);
CREATE INDEX IF NOT EXISTS blocks_page_idx ON blocks(blocker,created_at DESC,blocked DESC);
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS avatar_path text;
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS cover_path text;
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS status_icon text;
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS status_text text;
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS last_active_at timestamptz;
CREATE TABLE IF NOT EXISTS profile_media(
 id text PRIMARY KEY,owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 media_type text NOT NULL CHECK(media_type IN ('image/jpeg','image/png','image/webp')),
 payload bytea NOT NULL CHECK(octet_length(payload) BETWEEN 1 AND 10485760)
);
CREATE TABLE IF NOT EXISTS native_group_photos(
 room_id text PRIMARY KEY REFERENCES rooms(id) ON DELETE CASCADE,
 id text NOT NULL UNIQUE,
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 media_type text NOT NULL CHECK(media_type IN ('image/jpeg','image/png','image/webp')),
 payload bytea NOT NULL CHECK(octet_length(payload) BETWEEN 1 AND 10485760)
);
CREATE TABLE IF NOT EXISTS native_profile_operations(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,digest text NOT NULL,receipt jsonb NOT NULL,
 PRIMARY KEY(account_id,client_id)
);
ALTER TABLE messages ADD COLUMN IF NOT EXISTS pinned_at timestamptz;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS pinned_by text REFERENCES accounts(id);
CREATE TABLE IF NOT EXISTS room_pins(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 pinned_at timestamptz NOT NULL DEFAULT now(),PRIMARY KEY(account_id,room_id)
);
CREATE INDEX IF NOT EXISTS pinned_messages_idx ON messages(room_id,pinned_at) WHERE pinned_at IS NOT NULL;
CREATE TABLE IF NOT EXISTS support_staff(
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 enabled boolean NOT NULL DEFAULT true
);
CREATE TABLE IF NOT EXISTS support_tickets(
 id text PRIMARY KEY, owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL, subject text NOT NULL CHECK(char_length(subject) BETWEEN 1 AND 120),
 category text NOT NULL CHECK(category IN ('help','issue','account','billing')),
 priority int NOT NULL CHECK(priority BETWEEN 0 AND 2),
 state text NOT NULL DEFAULT 'open' CHECK(state IN ('open','closed')),
 created_at timestamptz NOT NULL DEFAULT now(),updated_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(owner_id,client_id)
);
CREATE TABLE IF NOT EXISTS support_messages(
 id text PRIMARY KEY,ticket_id text NOT NULL REFERENCES support_tickets(id) ON DELETE CASCADE,
 author_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 author_role text NOT NULL CHECK(author_role IN ('user','staff')),
 client_id text NOT NULL,body text NOT NULL CHECK(char_length(body) BETWEEN 1 AND 2000),
 created_at timestamptz NOT NULL DEFAULT now(),UNIQUE(ticket_id,author_id,client_id)
);
ALTER TABLE support_staff ADD COLUMN IF NOT EXISTS membership_support boolean NOT NULL DEFAULT false;
ALTER TABLE support_tickets ADD COLUMN IF NOT EXISTS membership_lane boolean NOT NULL DEFAULT false;
ALTER TABLE support_staff ADD COLUMN IF NOT EXISTS legacy_team_support boolean NOT NULL DEFAULT false;
ALTER TABLE support_tickets ADD COLUMN IF NOT EXISTS legacy_team_lane boolean NOT NULL DEFAULT false
 CHECK (NOT legacy_team_lane OR (NOT membership_lane AND priority=2));
CREATE INDEX IF NOT EXISTS support_legacy_team_queue_idx ON support_tickets(updated_at,id)
 WHERE state='open' AND legacy_team_lane;
CREATE INDEX IF NOT EXISTS support_membership_queue_idx ON support_tickets(priority DESC,updated_at,id)
 WHERE state='open' AND membership_lane;
CREATE INDEX IF NOT EXISTS support_owner_idx ON support_tickets(owner_id,updated_at DESC);
CREATE INDEX IF NOT EXISTS support_queue_idx ON support_tickets(state,priority DESC,updated_at);
ALTER TABLE rooms ADD COLUMN IF NOT EXISTS retirement_revision bigint NOT NULL DEFAULT 0;
ALTER TABLE rooms ADD COLUMN IF NOT EXISTS changed_at timestamptz NOT NULL DEFAULT now();
CREATE OR REPLACE FUNCTION anuxeve_retirement_version() RETURNS trigger LANGUAGE plpgsql AS $version$
BEGIN
 UPDATE rooms SET retirement_revision=retirement_revision+1,changed_at=now() WHERE id=CASE WHEN TG_OP='DELETE' THEN OLD.room_id ELSE NEW.room_id END;
 RETURN NULL;
END $version$;
DROP TRIGGER IF EXISTS anuxeve_retirement_version_trigger ON messages;
CREATE TRIGGER anuxeve_retirement_version_trigger AFTER INSERT OR UPDATE OR DELETE ON messages FOR EACH ROW EXECUTE FUNCTION anuxeve_retirement_version();
ALTER TABLE native_story_uploads DROP CONSTRAINT IF EXISTS native_story_uploads_media_type_check;
ALTER TABLE native_story_uploads ADD CONSTRAINT native_story_uploads_media_type_check CHECK(media_type IN ('image/jpeg','image/png','image/webp','video/mp4','audio/mp4','audio/aac','audio/webm','audio/mpeg','audio/ogg','audio/wav','application/pdf','application/zip','text/plain','text/csv'));
ALTER TABLE native_story_uploads ADD COLUMN IF NOT EXISTS message_id text UNIQUE REFERENCES messages(id) ON DELETE SET NULL;
-- Set only when expiry atomically removes still-unclaimed WAV bytes. NULL
-- payload alone is not evidence: claims (and older sweepers) also clear it.
ALTER TABLE native_story_uploads ADD COLUMN IF NOT EXISTS wav_expired_unused boolean NOT NULL DEFAULT false;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_kind text;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_rich_payload jsonb CHECK(
 native_rich_payload IS NULL OR (native_kind IS NOT NULL AND native_kind IN ('sticker','location') AND jsonb_typeof(native_rich_payload)='object')
);
-- Keep the explicit emoji style separate from movable-letter effects.
DO $emoji_burst$
BEGIN
 IF NOT EXISTS (
  SELECT 1 FROM pg_constraint WHERE conrelid='messages'::regclass
   AND conname='messages_effect_check'
   AND position('soundword' in pg_get_constraintdef(oid)) > 0
   AND position('emoji_pop' in pg_get_constraintdef(oid)) > 0
   AND position('sparkles' in pg_get_constraintdef(oid)) > 0
 ) THEN
  ALTER TABLE messages DROP CONSTRAINT IF EXISTS messages_effect_check;
  ALTER TABLE messages ADD CONSTRAINT messages_effect_check
   CHECK(effect IN ('none','explosive','magic','emoji_burst','whisperline','soundword','emoji_pop','confetti','lasers','echo','sparkles'));
 END IF;
END $emoji_burst$;
-- Do not retain precise coordinates or sticker payloads in soft-deleted rows.
CREATE OR REPLACE FUNCTION anuxeve_redact_deleted_message_payload() RETURNS trigger LANGUAGE plpgsql AS $redact$
BEGIN
 IF NEW.deleted_at IS NOT NULL THEN NEW.native_rich_payload:=NULL; END IF;
 RETURN NEW;
END $redact$;
DROP TRIGGER IF EXISTS anuxeve_redact_deleted_payload ON messages;
CREATE TRIGGER anuxeve_redact_deleted_payload BEFORE UPDATE OF deleted_at ON messages FOR EACH ROW EXECUTE FUNCTION anuxeve_redact_deleted_message_payload();
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_request_digest text;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS duration_ms bigint;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS reply_to_id text REFERENCES messages(id) ON DELETE SET NULL;
ALTER TABLE profile_expression DROP CONSTRAINT IF EXISTS profile_expression_aura_check;
ALTER TABLE profile_expression ADD CONSTRAINT profile_expression_aura_check CHECK(aura IN ('none','amber','jade','moon','rose','pulse','diamond'));
ALTER TABLE profile_expression DROP CONSTRAINT IF EXISTS profile_expression_mood_check;
ALTER TABLE profile_expression ADD CONSTRAINT profile_expression_mood_check CHECK(mood IN ('none','calm','joyful','reflective','focused','dreamy','vibrant','dark','dreamcore'));
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS music_visibility text CHECK(music_visibility IN ('private','connections'));
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS scene_visibility text CHECK(scene_visibility IN ('private','connections'));
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS tree_override text CHECK(tree_override IN ('oak','willow','pine'));
-- Native conversation groups share the existing message/history/outbox
-- contract. DMs retain their ordered pair, groups have no synthetic peer.
ALTER TABLE rooms ALTER COLUMN low_id DROP NOT NULL;
ALTER TABLE rooms ALTER COLUMN high_id DROP NOT NULL;
ALTER TABLE rooms ADD COLUMN IF NOT EXISTS group_name text;
ALTER TABLE rooms DROP CONSTRAINT IF EXISTS native_room_shape;
ALTER TABLE rooms ADD CONSTRAINT native_room_shape CHECK(
 (group_name IS NULL AND low_id IS NOT NULL AND high_id IS NOT NULL) OR
 (group_name IS NOT NULL AND char_length(group_name) BETWEEN 1 AND 60 AND low_id IS NULL AND high_id IS NULL));
CREATE TABLE IF NOT EXISTS native_group_members(
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id),
 role text NOT NULL CHECK(role IN ('admin','member')),
 joined_at timestamptz NOT NULL DEFAULT now(),
 left_at timestamptz,
 PRIMARY KEY(room_id,account_id)
);
CREATE INDEX IF NOT EXISTS native_group_member_account ON native_group_members(account_id,room_id) WHERE left_at IS NULL;
-- One expiring native link; only its HMAC-derived code's digest is stored.
CREATE TABLE IF NOT EXISTS native_group_invites(
 room_id text PRIMARY KEY REFERENCES rooms(id) ON DELETE CASCADE,
 issued_by text NOT NULL REFERENCES accounts(id),
 nonce text NOT NULL CHECK(nonce ~ '^[a-f0-9]{40}$'),
 code_hash text NOT NULL UNIQUE CHECK(code_hash ~ '^[a-f0-9]{64}$'),
 expires_at timestamptz NOT NULL,
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>=1)
);

ALTER TABLE rooms ADD COLUMN IF NOT EXISTS group_broadcast boolean NOT NULL DEFAULT false;
ALTER TABLE rooms ADD COLUMN IF NOT EXISTS group_slow_mode_seconds integer NOT NULL DEFAULT 0
 CHECK(group_slow_mode_seconds IN (0,5,10,30,60,300));
CREATE TABLE IF NOT EXISTS native_message_polls(
 message_id text PRIMARY KEY REFERENCES messages(id) ON DELETE CASCADE,
 closed_at timestamptz
);
CREATE TABLE IF NOT EXISTS native_poll_options(
 message_id text NOT NULL REFERENCES native_message_polls(message_id) ON DELETE CASCADE,
 id text NOT NULL,
 label text NOT NULL CHECK(char_length(label) BETWEEN 1 AND 80),
 position int NOT NULL CHECK(position BETWEEN 0 AND 5),
 PRIMARY KEY(message_id,id),
 UNIQUE(message_id,position)
);
CREATE TABLE IF NOT EXISTS native_poll_votes(
 message_id text NOT NULL,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 option_id text NOT NULL,
 PRIMARY KEY(message_id,account_id),
 FOREIGN KEY(message_id,option_id) REFERENCES native_poll_options(message_id,id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS native_poll_votes_by_option ON native_poll_votes(message_id,option_id,account_id);
CREATE TABLE IF NOT EXISTS native_group_topics(
 id text PRIMARY KEY,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 created_by text REFERENCES accounts(id) ON DELETE SET NULL,
 name text NOT NULL CHECK(char_length(name) BETWEEN 1 AND 32),
 emoji text NOT NULL CHECK(emoji IN ('chat','palette','rocket','brain','confetti','wrench','pin','coffee')),
 created_at timestamptz NOT NULL DEFAULT now(),
 retired_at timestamptz
);
CREATE UNIQUE INDEX IF NOT EXISTS native_group_unique_live_topics ON native_group_topics(room_id,lower(name)) WHERE retired_at IS NULL;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_topic_id text REFERENCES native_group_topics(id) ON DELETE SET NULL;
CREATE INDEX IF NOT EXISTS messages_native_topic_order ON messages(room_id,native_topic_id,created_at DESC,id DESC) WHERE native_topic_id IS NOT NULL;

-- Keep owner-scoped revisions across message retirement so a stale
-- device cannot revive a bookmark. Library reads still require live access.
CREATE TABLE IF NOT EXISTS native_saved_state(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 message_id text NOT NULL,
 revision bigint NOT NULL CHECK(revision>0),
 saved_at timestamptz,
 PRIMARY KEY(account_id,message_id)
);
CREATE INDEX IF NOT EXISTS native_saved_page_idx ON native_saved_state(account_id,saved_at DESC,message_id COLLATE "C" DESC) WHERE saved_at IS NOT NULL;
CREATE TABLE IF NOT EXISTS native_saved_operations(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 message_id text NOT NULL,
 digest text NOT NULL,
 revision bigint NOT NULL CHECK(revision>=0),
 outcome text NOT NULL CHECK(outcome IN ('applied','conflict','rejected')),
 PRIMARY KEY(account_id,client_id)
);
CREATE TABLE IF NOT EXISTS native_message_reactions(
 message_id text NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 emoji text NOT NULL CHECK(emoji IN ('heart','fire','laugh','wow','sad','celebrate','thumbsup')),
 PRIMARY KEY(message_id,account_id,emoji)
);
-- Account footprint begins with the owner's reactions rather than scanning
-- every message in their rooms.
CREATE INDEX IF NOT EXISTS native_message_reactions_owner_msg_idx ON native_message_reactions(account_id,message_id);
CREATE TABLE IF NOT EXISTS native_group_send_times(
 room_id text NOT NULL,
 account_id text NOT NULL,
 last_sent_at timestamptz NOT NULL,
 PRIMARY KEY(room_id,account_id),
 FOREIGN KEY(room_id,account_id) REFERENCES native_group_members(room_id,account_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS messages_room_sender_created_idx ON messages(room_id,sender_id,created_at DESC);
ALTER TABLE rooms ADD COLUMN IF NOT EXISTS group_screen_privacy boolean NOT NULL DEFAULT false;
CREATE TABLE IF NOT EXISTS native_room_screen_privacy(
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 enabled boolean NOT NULL,
 PRIMARY KEY(room_id, account_id)
);

-- Enforce announcement mode for every new message, including attachments,
-- without changing replay receipts for messages accepted before the toggle.
CREATE OR REPLACE FUNCTION anuxeve_group_broadcast_guard() RETURNS trigger LANGUAGE plpgsql AS $broadcast$
DECLARE announcement_only boolean;
BEGIN
 SELECT group_broadcast INTO announcement_only FROM rooms
 WHERE id=NEW.room_id AND group_name IS NOT NULL FOR NO KEY UPDATE;
 IF announcement_only IS TRUE AND NOT EXISTS (
  SELECT 1 FROM native_group_members WHERE room_id=NEW.room_id
   AND account_id=NEW.sender_id AND left_at IS NULL AND role='admin'
 ) THEN
  RAISE EXCEPTION USING ERRCODE='PAB01', MESSAGE='Only admins can post in this group.';
 END IF;
 RETURN NEW;
END;
$broadcast$;
DROP TRIGGER IF EXISTS anuxeve_group_broadcast_guard ON messages;
CREATE TRIGGER anuxeve_group_broadcast_guard BEFORE INSERT ON messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_group_broadcast_guard();
CREATE TABLE IF NOT EXISTS native_group_creations(
 owner_id text NOT NULL REFERENCES accounts(id),client_id text NOT NULL,
 room_id text NOT NULL UNIQUE REFERENCES rooms(id),digest text NOT NULL,
 PRIMARY KEY(owner_id,client_id)
);
CREATE OR REPLACE FUNCTION anuxeve_room_event() RETURNS trigger LANGUAGE plpgsql AS $anuxeve$
DECLARE room_key text;
BEGIN
 IF TG_TABLE_NAME='rooms' THEN
  IF TG_OP='DELETE' THEN room_key=OLD.id; ELSE room_key=NEW.id; END IF;
 ELSE
  IF TG_OP='DELETE' THEN room_key=OLD.room_id; ELSE room_key=NEW.room_id; END IF;
 END IF;
 IF TG_TABLE_NAME='room_reads' THEN
  IF NOT coalesce((SELECT read_receipts FROM chat_preferences WHERE account_id=NEW.account_id),true) THEN RETURN NULL; END IF;
 END IF;
 INSERT INTO account_events(account_id)
 SELECT low_id FROM rooms WHERE id=room_key AND low_id IS NOT NULL
 UNION SELECT high_id FROM rooms WHERE id=room_key AND high_id IS NOT NULL
 UNION SELECT account_id FROM native_group_members WHERE room_id=room_key AND left_at IS NULL;
 RETURN NULL;
END $anuxeve$;
CREATE OR REPLACE FUNCTION native_group_member_event() RETURNS trigger LANGUAGE plpgsql AS $member$
BEGIN
 INSERT INTO account_events(account_id)
 SELECT account_id FROM native_group_members WHERE room_id=NEW.room_id AND left_at IS NULL
 UNION SELECT NEW.account_id;
 RETURN NULL;
END $member$;
DROP TRIGGER IF EXISTS native_group_member_events ON native_group_members;
CREATE TRIGGER native_group_member_events AFTER INSERT OR UPDATE ON native_group_members FOR EACH ROW EXECUTE FUNCTION native_group_member_event();
ALTER TABLE direct_calls ADD COLUMN IF NOT EXISTS answered_at timestamptz;
ALTER TABLE direct_calls ADD COLUMN IF NOT EXISTS native_caller_session text;
ALTER TABLE direct_calls ADD COLUMN IF NOT EXISTS native_callee_session text;
CREATE INDEX IF NOT EXISTS native_direct_calls_live_expiry_idx ON direct_calls(expires_at,id)
 WHERE native_caller_session IS NOT NULL AND state IN ('ringing','active');
CREATE TABLE IF NOT EXISTS native_call_signals(
 seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 call_id text NOT NULL REFERENCES direct_calls(id) ON DELETE CASCADE,
 sender_id text NOT NULL REFERENCES accounts(id),
 recipient_id text NOT NULL REFERENCES accounts(id),
 event text NOT NULL CHECK(event IN ('call:offer','call:answer','call:ice','call:reject','call:cancel','call:hangup')),
 digest text NOT NULL,
 payload jsonb NOT NULL,
 expires_at timestamptz NOT NULL DEFAULT now()+interval '10 minutes',
 UNIQUE(call_id,sender_id,digest)
);
CREATE INDEX IF NOT EXISTS native_call_signal_feed ON native_call_signals(recipient_id,seq);
CREATE INDEX IF NOT EXISTS native_call_signal_expiry ON native_call_signals(expires_at);
COMMIT;

-- Thread replies share the room of a top-level root. The root's earlier
-- deadline bounds every reply, including attachment and search visibility.
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_parent_id text REFERENCES messages(id) ON DELETE CASCADE;
CREATE INDEX IF NOT EXISTS messages_native_thread_order ON messages(room_id,native_parent_id,created_at,id COLLATE "C") WHERE native_parent_id IS NOT NULL;

CREATE OR REPLACE FUNCTION anuxeve_guard_thread_reply() RETURNS trigger LANGUAGE plpgsql AS $thread$
DECLARE root messages%ROWTYPE;
BEGIN
 IF NEW.native_parent_id IS NULL THEN RETURN NEW; END IF;
 SELECT * INTO root FROM messages
 WHERE id=NEW.native_parent_id AND room_id=NEW.room_id AND native_parent_id IS NULL
 FOR SHARE;
 IF NOT FOUND OR root.deleted_at IS NOT NULL OR (root.expires_at IS NOT NULL AND root.expires_at<=clock_timestamp()) THEN
  RAISE EXCEPTION 'Thread root unavailable' USING ERRCODE='PTG01';
 END IF;
 NEW.native_topic_id := root.native_topic_id;
 NEW.expires_at := least(NEW.expires_at,root.expires_at);
 RETURN NEW;
END $thread$;
DROP TRIGGER IF EXISTS anuxeve_thread_reply_guard ON messages;
-- Sort after the room expiry trigger, which may set a stricter per-room TTL.
CREATE TRIGGER anuxeve_thread_reply_guard BEFORE INSERT ON messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_guard_thread_reply();

-- Explicit, separately reviewed account-erasure markers are not ordinary
-- message deletes. Only the guarded transition below can create one.
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_retained_thread_operation text;
CREATE OR REPLACE FUNCTION anuxeve_retire_thread_replies() RETURNS trigger LANGUAGE plpgsql AS $thread$
BEGIN
 IF NEW.native_parent_id IS NULL AND OLD.deleted_at IS NULL AND NEW.deleted_at IS NOT NULL
    AND NEW.native_retained_thread_operation IS NULL
    AND (NEW.expires_at IS NULL OR NEW.expires_at>NEW.deleted_at) THEN
  WITH gone AS (
   UPDATE messages SET body='Deleted message',effect='none', deleted_at=NEW.deleted_at,
    edited_at=NEW.deleted_at,revision=revision+1,file_name=NULL,media_type=NULL,media_size=NULL,
    pinned_at=NULL,pinned_by=NULL
   WHERE native_parent_id=NEW.id AND room_id=NEW.room_id AND deleted_at IS NULL
   RETURNING id
  )
  DELETE FROM message_media USING gone WHERE message_media.message_id=gone.id;
 END IF;
 RETURN NEW;
END $thread$;
DROP TRIGGER IF EXISTS anuxeve_thread_reply_retirement ON messages;
CREATE TRIGGER anuxeve_thread_reply_retirement AFTER UPDATE OF deleted_at ON messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_retire_thread_replies();

-- Native device registration; delivery must join an active session and match
-- the registration id/revision before removing a provider-rejected token.
CREATE TABLE IF NOT EXISTS native_push_devices (
 id text PRIMARY KEY,
 token_id text NOT NULL UNIQUE,
 token_ciphertext bytea NOT NULL CHECK(octet_length(token_ciphertext) BETWEEN 44 AND 4124),
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 session_hash text NOT NULL REFERENCES sessions(token_hash) ON DELETE CASCADE,
 platform text NOT NULL CHECK(platform IN ('android','ios')),
 apns_environment text,
 read_state_hints int NOT NULL CHECK(read_state_hints IN (0,1)),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 updated_at timestamptz NOT NULL DEFAULT now()
);
-- The former unnamed cross-column check rejected Android rows even when
-- the APNs environment was NULL. Only iOS can set a nonnull APNs environment.
ALTER TABLE native_push_devices DROP CONSTRAINT IF EXISTS native_push_devices_check;
ALTER TABLE native_push_devices DROP CONSTRAINT IF EXISTS native_push_devices_apns_platform_check;
ALTER TABLE native_push_devices ADD CONSTRAINT native_push_devices_apns_platform_check
 CHECK(apns_environment IS NULL OR (platform='ios' AND apns_environment IN ('sandbox','production')));
CREATE INDEX IF NOT EXISTS native_push_devices_session_idx ON native_push_devices(session_hash);
CREATE INDEX IF NOT EXISTS native_push_devices_account_idx ON native_push_devices(account_id);

CREATE OR REPLACE FUNCTION anuxeve_unbind_revoked_push() RETURNS trigger LANGUAGE plpgsql AS $push$
BEGIN
 IF OLD.revoked_at IS NULL AND NEW.revoked_at IS NOT NULL THEN
  DELETE FROM native_push_devices WHERE session_hash=NEW.token_hash;
 END IF;
 RETURN NEW;
END $push$;
DROP TRIGGER IF EXISTS anuxeve_unbind_revoked_push ON sessions;
CREATE TRIGGER anuxeve_unbind_revoked_push AFTER UPDATE OF revoked_at ON sessions
 FOR EACH ROW EXECUTE FUNCTION anuxeve_unbind_revoked_push();

CREATE TABLE IF NOT EXISTS native_room_mutes (
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 muted_until timestamptz NOT NULL,
 PRIMARY KEY(room_id,account_id)
);

CREATE TABLE IF NOT EXISTS native_push_outbox (
 message_id text NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
 device_id text NOT NULL REFERENCES native_push_devices(id) ON DELETE CASCADE,
 device_revision bigint NOT NULL,
 expires_at timestamptz NOT NULL,
 next_attempt_at timestamptz NOT NULL DEFAULT now(),
 attempts int NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 5),
 PRIMARY KEY(message_id,device_id)
);
CREATE INDEX IF NOT EXISTS native_push_outbox_ready_idx ON native_push_outbox(next_attempt_at,message_id,device_id);
CREATE INDEX IF NOT EXISTS native_push_outbox_device_idx ON native_push_outbox(device_id);
CREATE INDEX IF NOT EXISTS native_push_outbox_expiry_idx ON native_push_outbox(expires_at);

-- Local device wall-clock schedule, not a UTC offset or an account-wide mute.
ALTER TABLE native_push_devices ADD COLUMN IF NOT EXISTS quiet_start int CHECK(quiet_start BETWEEN 0 AND 1439);
ALTER TABLE native_push_devices ADD COLUMN IF NOT EXISTS quiet_end int CHECK(quiet_end BETWEEN 0 AND 1439);
ALTER TABLE native_push_devices ADD COLUMN IF NOT EXISTS quiet_timezone text CHECK(length(quiet_timezone) BETWEEN 1 AND 128);
ALTER TABLE native_push_devices ADD COLUMN IF NOT EXISTS message_sound_enabled boolean NOT NULL DEFAULT true;
ALTER TABLE native_push_devices ADD COLUMN IF NOT EXISTS message_sound_pack text NOT NULL DEFAULT 'system'
 CHECK(message_sound_pack IN ('system','woodland','raindrop'));

-- Archive state belongs to one room participant.
CREATE TABLE IF NOT EXISTS native_room_archives (
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 archived_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(room_id,account_id)
);

-- Read-state broadcasts are control messages, never notification banners.
CREATE TABLE IF NOT EXISTS native_push_read_outbox (
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 device_id text NOT NULL REFERENCES native_push_devices(id) ON DELETE CASCADE,
 device_revision bigint NOT NULL,
 generation text NOT NULL,
 expires_at timestamptz NOT NULL,
 next_attempt_at timestamptz NOT NULL DEFAULT (now()+interval '1 second'),
 attempts int NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 4),
 PRIMARY KEY(room_id,device_id)
);
CREATE INDEX IF NOT EXISTS native_push_read_outbox_ready_idx ON native_push_read_outbox(next_attempt_at,room_id,device_id);
CREATE INDEX IF NOT EXISTS native_push_read_outbox_device_idx ON native_push_read_outbox(device_id);
CREATE INDEX IF NOT EXISTS native_push_read_outbox_expiry_idx ON native_push_read_outbox(expires_at);

-- Owner-scoped composer state. Empty drafts keep their revision to prevent
-- an offline edit from overwriting a later clear.
CREATE TABLE IF NOT EXISTS native_composer_drafts(
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 root_id text NOT NULL DEFAULT '',
 joined_at timestamptz NOT NULL,
 draft text NOT NULL CHECK(octet_length(draft)<=8000),
 revision bigint NOT NULL CHECK(revision>0),
 PRIMARY KEY(room_id,account_id,root_id)
);
CREATE INDEX IF NOT EXISTS native_composer_drafts_root_idx ON native_composer_drafts(root_id) WHERE root_id<>'';
CREATE TABLE IF NOT EXISTS native_composer_operations(
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 kind text NOT NULL CHECK(kind IN ('draft','edit')),
 target_id text NOT NULL,
 root_id text NOT NULL,
 request_digest text NOT NULL,
 revision text NOT NULL,
 outcome text NOT NULL CHECK(outcome IN ('applied','conflict')),
 PRIMARY KEY(account_id,client_id)
);
CREATE OR REPLACE FUNCTION native_clear_retired_composers() RETURNS trigger LANGUAGE plpgsql AS $composer$
BEGIN
 IF TG_TABLE_NAME='messages' THEN
  IF NEW.deleted_at IS NOT NULL AND OLD.deleted_at IS NULL THEN
   DELETE FROM native_composer_drafts WHERE room_id=NEW.room_id AND root_id=NEW.id;
  END IF;
 ELSE
  IF NEW.left_at IS NOT NULL AND OLD.left_at IS NULL THEN
   DELETE FROM native_composer_drafts WHERE room_id=NEW.room_id AND account_id=NEW.account_id;
  END IF;
 END IF;
 RETURN NEW;
END $composer$;
DROP TRIGGER IF EXISTS native_composer_root_retired ON messages;
CREATE TRIGGER native_composer_root_retired AFTER UPDATE OF deleted_at ON messages
 FOR EACH ROW EXECUTE FUNCTION native_clear_retired_composers();
DROP TRIGGER IF EXISTS native_composer_member_left ON native_group_members;
CREATE TRIGGER native_composer_member_left AFTER UPDATE OF left_at ON native_group_members
 FOR EACH ROW EXECUTE FUNCTION native_clear_retired_composers();

-- A confirmed operation never creates a second scheduled send. Keep its
-- receipt after completion but erase the stored body on send or user cancel.
CREATE TABLE IF NOT EXISTS native_scheduled_messages (
 id text PRIMARY KEY,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 request_digest text NOT NULL,
 joined_at timestamptz NOT NULL,
 body text NOT NULL CHECK(char_length(body)<=8000),
 scheduled_at timestamptz NOT NULL,
 next_attempt_at timestamptz NOT NULL,
 sent_at timestamptz,
 cancelled_at timestamptz,
 cancelled_reason text,
 UNIQUE(owner_id,client_id),
 UNIQUE(owner_id,request_digest),
 CHECK(sent_at IS NULL OR cancelled_at IS NULL),
 CHECK((cancelled_at IS NULL)=(cancelled_reason IS NULL)),
 CHECK(sent_at IS NOT NULL OR cancelled_at IS NOT NULL OR body<>'')
);
CREATE INDEX IF NOT EXISTS native_scheduled_due_idx ON native_scheduled_messages(next_attempt_at,id)
 WHERE sent_at IS NULL AND cancelled_at IS NULL;
CREATE INDEX IF NOT EXISTS native_scheduled_room_page_idx ON native_scheduled_messages(room_id,owner_id,scheduled_at,id) WHERE sent_at IS NULL;

CREATE OR REPLACE FUNCTION native_cancel_departed_schedules() RETURNS trigger LANGUAGE plpgsql AS $schedule$
BEGIN
 IF OLD.left_at IS NULL AND NEW.left_at IS NOT NULL THEN
  UPDATE native_scheduled_messages SET cancelled_at=coalesce(cancelled_at,clock_timestamp()),
    cancelled_reason='membership-changed',body=''
  WHERE room_id=NEW.room_id AND owner_id=NEW.account_id AND sent_at IS NULL AND body<>'';
 END IF;
 RETURN NEW;
END $schedule$;
DROP TRIGGER IF EXISTS native_cancel_departed_schedules ON native_group_members;
CREATE TRIGGER native_cancel_departed_schedules AFTER UPDATE OF left_at ON native_group_members
 FOR EACH ROW EXECUTE FUNCTION native_cancel_departed_schedules();

-- One atomic receipt grants one authenticated download for a limited time.
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_view_once bool NOT NULL DEFAULT false;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_viewed_at timestamptz;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_viewed_by text REFERENCES accounts(id) ON DELETE SET NULL;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_view_grant_hash text;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_view_session_hash text;
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_view_grant_until timestamptz;
CREATE INDEX IF NOT EXISTS native_one_time_photo_grants_idx ON messages(native_view_grant_until)
 WHERE native_view_grant_until IS NOT NULL;

CREATE TABLE IF NOT EXISTS native_voice_bios (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 asset_id text UNIQUE,
 payload bytea,
 duration_ms int,
 visibility text NOT NULL DEFAULT 'private' CHECK(visibility IN ('private','connections')),
 revision bigint NOT NULL CHECK(revision > 0),
 CHECK((asset_id IS NULL)=(payload IS NULL) AND (asset_id IS NULL)=(duration_ms IS NULL)),
 CHECK(payload IS NULL OR octet_length(payload) BETWEEN 16044 AND 480044),
 CHECK(duration_ms IS NULL OR duration_ms BETWEEN 500 AND 15000)
);

-- Custom soundtrack clips are separate from spoken bios and message media.
CREATE TABLE IF NOT EXISTS native_profile_soundtracks (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 asset_id text UNIQUE,
 payload bytea,
 duration_ms int,
 visibility text NOT NULL DEFAULT 'private' CHECK(visibility IN ('private','connections')),
 revision bigint NOT NULL CHECK(revision > 0),
 CHECK((asset_id IS NULL)=(payload IS NULL) AND (asset_id IS NULL)=(duration_ms IS NULL)),
 CHECK(payload IS NULL OR octet_length(payload) BETWEEN 16044 AND 480044),
 CHECK(duration_ms IS NULL OR duration_ms BETWEEN 500 AND 15000)
);

CREATE TABLE IF NOT EXISTS native_priority_contacts (
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 peer_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 enabled bool NOT NULL,
 revision bigint NOT NULL CHECK(revision>0),
 connection_revision bigint NOT NULL,
 PRIMARY KEY(account_id,peer_id),
 CHECK(account_id<>peer_id)
);

-- Existing enabled preferences stay enabled, but their unknown historical
-- grant time must not authorize messages that predate this upgrade.
BEGIN;
ALTER TABLE native_priority_contacts ADD COLUMN IF NOT EXISTS enabled_since timestamptz;
UPDATE native_priority_contacts SET enabled_since=clock_timestamp()
 WHERE enabled AND enabled_since IS NULL;
COMMIT;

-- Native multi-device group call signaling. Raw session tokens are never stored.
BEGIN;
CREATE TABLE IF NOT EXISTS native_group_calls (
 id text PRIMARY KEY,
 room_id text NOT NULL UNIQUE REFERENCES rooms(id) ON DELETE CASCADE,
 kind text NOT NULL CHECK(kind IN ('voice','video')),
 started_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS native_group_call_expiry_idx ON native_group_calls(expires_at);
CREATE TABLE IF NOT EXISTS native_group_call_members (
 call_id text NOT NULL REFERENCES native_group_calls(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 attempt_id text NOT NULL,
 session_hash text NOT NULL REFERENCES sessions(token_hash) ON DELETE CASCADE,
 joined_at timestamptz NOT NULL DEFAULT now(),
 seen_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(call_id,account_id),
 UNIQUE(call_id,account_id,attempt_id)
);
CREATE INDEX IF NOT EXISTS native_group_call_account_idx ON native_group_call_members(account_id,seen_at);
-- Attempt receipts survive the call. A canceled or retired attempt cannot
-- recreate a call when a delayed join request arrives.
CREATE TABLE IF NOT EXISTS native_group_call_attempts (
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 session_hash text NOT NULL REFERENCES sessions(token_hash) ON DELETE CASCADE,
 attempt_id text NOT NULL,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 call_id text NOT NULL DEFAULT '',
 expected_call_id text NOT NULL DEFAULT '',
 kind text NOT NULL CHECK(kind IN ('voice','video')),
 canceled bool NOT NULL DEFAULT false,
 expires_at timestamptz NOT NULL,
 PRIMARY KEY(account_id,session_hash,attempt_id)
);
CREATE INDEX IF NOT EXISTS native_group_call_attempt_expiry_idx ON native_group_call_attempts(expires_at);
CREATE TABLE IF NOT EXISTS native_group_call_signals (
 seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 call_id text NOT NULL,
 sender_id text NOT NULL,
 sender_attempt text NOT NULL,
 recipient_id text NOT NULL,
 recipient_attempt text NOT NULL,
 event text NOT NULL CHECK(event IN ('gcall:offer','gcall:answer','gcall:ice')),
 digest text NOT NULL,
 payload jsonb NOT NULL,
 expires_at timestamptz NOT NULL,
 CHECK(sender_id<>recipient_id),
 UNIQUE(call_id,sender_id,sender_attempt,recipient_id,recipient_attempt,digest),
 FOREIGN KEY(call_id,sender_id,sender_attempt)
   REFERENCES native_group_call_members(call_id,account_id,attempt_id) ON DELETE CASCADE,
 FOREIGN KEY(call_id,recipient_id,recipient_attempt)
   REFERENCES native_group_call_members(call_id,account_id,attempt_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS native_group_call_feed_idx ON native_group_call_signals(call_id,recipient_id,recipient_attempt,seq);
CREATE INDEX IF NOT EXISTS native_group_call_signal_expiry_idx ON native_group_call_signals(expires_at);
ALTER TABLE native_group_calls ADD COLUMN IF NOT EXISTS ring_by text;
ALTER TABLE native_group_calls ADD COLUMN IF NOT EXISTS ring_version text;
ALTER TABLE native_group_calls ADD COLUMN IF NOT EXISTS ring_until timestamptz;
CREATE INDEX IF NOT EXISTS native_group_call_ring_idx ON native_group_calls(ring_until) WHERE ring_until IS NOT NULL;
CREATE TABLE IF NOT EXISTS native_group_ring_push_outbox (
 call_id text NOT NULL REFERENCES native_group_calls(id) ON DELETE CASCADE,
 device_id text NOT NULL REFERENCES native_push_devices(id) ON DELETE CASCADE,
 device_revision bigint NOT NULL,
 expires_at timestamptz NOT NULL,
 attempts int NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 3),
 next_attempt_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(call_id,device_id)
);
CREATE INDEX IF NOT EXISTS native_group_ring_push_ready_idx ON native_group_ring_push_outbox(next_attempt_at,expires_at);
CREATE INDEX IF NOT EXISTS native_group_ring_push_expiry_idx ON native_group_ring_push_outbox(expires_at,call_id,device_id);
CREATE TABLE IF NOT EXISTS native_direct_ring_push_outbox (
 call_id text NOT NULL REFERENCES direct_calls(id) ON DELETE CASCADE,
 device_id text NOT NULL REFERENCES native_push_devices(id) ON DELETE CASCADE,
 device_revision bigint NOT NULL,
 expires_at timestamptz NOT NULL,
 attempts int NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 3),
 next_attempt_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(call_id,device_id)
);
CREATE INDEX IF NOT EXISTS native_direct_ring_push_ready_idx ON native_direct_ring_push_outbox(next_attempt_at,expires_at);
CREATE INDEX IF NOT EXISTS native_direct_ring_push_expiry_idx ON native_direct_ring_push_outbox(expires_at,call_id,device_id);
COMMIT;

BEGIN;
-- Mask sessions are owner scoped. Message enrollment is deliberately separate
-- from session management so partial client rollout cannot disclose authors.
CREATE TABLE IF NOT EXISTS native_mask_sessions (
 id text PRIMARY KEY CHECK(id ~ '^[0-9a-f]{32}$'),
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 avatar text NOT NULL CHECK(avatar IN ('hare','heron','moth','fox')),
 alias text NOT NULL CHECK(alias ~ '^Mask [0-9a-f]{16}$'),
 started_at timestamptz NOT NULL DEFAULT now(),
 ended_at timestamptz,
 revealed_at timestamptz,
 CHECK(ended_at IS NULL OR ended_at >= started_at),
 CHECK(revealed_at IS NULL OR (ended_at IS NOT NULL AND revealed_at >= ended_at)),
 UNIQUE(room_id,owner_id,client_id),
 UNIQUE(room_id,alias)
);
ALTER TABLE native_mask_sessions ADD COLUMN IF NOT EXISTS reveal_audience jsonb NOT NULL DEFAULT '{}'::jsonb
 CHECK(jsonb_typeof(reveal_audience)='object');
CREATE UNIQUE INDEX IF NOT EXISTS native_mask_one_active
 ON native_mask_sessions(room_id,owner_id) WHERE ended_at IS NULL;
CREATE INDEX IF NOT EXISTS native_mask_owner_recent
 ON native_mask_sessions(room_id,owner_id,started_at DESC,id DESC);

-- Leaving or removal ends a selection but is never consent to reveal. Tying
-- this to the membership row also fences administrative import/re-add paths.
CREATE OR REPLACE FUNCTION anuxeve_end_mask_on_group_membership_change() RETURNS trigger
 LANGUAGE plpgsql AS $mask_membership$
BEGIN
 IF TG_OP='UPDATE' THEN
  IF OLD.left_at IS NOT DISTINCT FROM NEW.left_at AND OLD.joined_at IS NOT DISTINCT FROM NEW.joined_at THEN
   RETURN NEW;
  END IF;
 END IF;
 UPDATE native_mask_sessions SET ended_at=greatest(started_at,clock_timestamp())
 WHERE room_id=OLD.room_id AND owner_id=OLD.account_id AND ended_at IS NULL;
 IF TG_OP='DELETE' THEN RETURN OLD; END IF;
 RETURN NEW;
END $mask_membership$;
DROP TRIGGER IF EXISTS anuxeve_mask_membership_end ON native_group_members;
CREATE TRIGGER anuxeve_mask_membership_end AFTER UPDATE OF left_at,joined_at OR DELETE ON native_group_members
 FOR EACH ROW EXECUTE FUNCTION anuxeve_end_mask_on_group_membership_change();


-- Server-only linkage. No send route may write it until all public
-- projections honor it. The trigger seals the room and owner relation.
CREATE TABLE IF NOT EXISTS native_mask_messages (
 message_id text PRIMARY KEY REFERENCES messages(id) ON DELETE CASCADE,
 session_id text NOT NULL REFERENCES native_mask_sessions(id) ON DELETE RESTRICT
);
CREATE INDEX IF NOT EXISTS native_mask_messages_by_session ON native_mask_messages(session_id,message_id);
CREATE OR REPLACE FUNCTION anuxeve_check_mask_binding() RETURNS trigger LANGUAGE plpgsql AS $mask_binding$
BEGIN
 IF TG_OP='UPDATE' THEN
  RAISE integrity_constraint_violation USING MESSAGE='Mask binding cannot be reassigned';
 END IF;
 IF NOT EXISTS (
  SELECT 1 FROM messages m JOIN native_mask_sessions s ON s.id=NEW.session_id
   AND s.room_id=m.room_id AND s.owner_id=m.sender_id AND s.ended_at IS NULL AND s.revealed_at IS NULL
  JOIN native_group_members g ON g.room_id=m.room_id AND g.account_id=m.sender_id AND g.left_at IS NULL
  WHERE m.id=NEW.message_id AND m.native_kind='text' AND m.effect='none' AND NOT m.native_view_once AND m.native_topic_id IS NULL
    AND m.native_parent_id IS NULL AND m.reply_to_id IS NULL AND m.file_name IS NULL
    AND m.deleted_at IS NULL
 ) THEN
  RAISE integrity_constraint_violation USING MESSAGE='Mask binding must match an active session and an ordinary root text';
 END IF;
 RETURN NEW;
END $mask_binding$;
DROP TRIGGER IF EXISTS anuxeve_mask_binding_guard ON native_mask_messages;
CREATE TRIGGER anuxeve_mask_binding_guard BEFORE INSERT OR UPDATE ON native_mask_messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_check_mask_binding();
COMMIT;

BEGIN;
-- One current coarse activity per authenticated session, never a history.
CREATE TABLE IF NOT EXISTS native_activity_sharing (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 sharing boolean NOT NULL DEFAULT false,
 revision bigint NOT NULL CHECK(revision>0),
 operation text NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS native_activity_leases (
 session_hash text PRIMARY KEY REFERENCES sessions(token_hash) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES native_activity_sharing(account_id) ON DELETE CASCADE,
 kind text NOT NULL CHECK(kind IN ('anuxeve','profile-audio')),
 revision bigint NOT NULL CHECK(revision>0),
 expires_at timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS native_activity_by_owner ON native_activity_leases(account_id,expires_at);
CREATE INDEX IF NOT EXISTS native_activity_expiry ON native_activity_leases(expires_at);

CREATE TABLE IF NOT EXISTS native_activity_manual(
 account_id text PRIMARY KEY REFERENCES native_activity_sharing(account_id) ON DELETE CASCADE,
 session_hash text NOT NULL REFERENCES sessions(token_hash) ON DELETE CASCADE,
 kind text NOT NULL CHECK(kind IN ('declared-game','declared-music')),
 revision bigint NOT NULL CHECK(revision>0),
 expires_at timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS native_activity_manual_expiry ON native_activity_manual(expires_at);


-- Exiting Invisible or reenabling timestamps is not permission to share
-- activity again. Old foreground requests carry an invalidated revision.
CREATE OR REPLACE FUNCTION anuxeve_retire_activity_sharing() RETURNS trigger
 LANGUAGE plpgsql AS $retire_activity$
DECLARE subject text;
BEGIN
 IF TG_TABLE_NAME='accounts' THEN
  IF NEW.presence<>'invisible' OR OLD.presence='invisible' THEN RETURN NEW; END IF;
  subject:=NEW.id;
 ELSE
  IF NEW.extras->'lastSeenVisible' IS DISTINCT FROM 'false'::jsonb OR
     OLD.extras->'lastSeenVisible' IS NOT DISTINCT FROM 'false'::jsonb THEN RETURN NEW; END IF;
  subject:=NEW.account_id;
 END IF;
 UPDATE native_activity_sharing SET sharing=false,revision=revision+1,operation='' WHERE account_id=subject AND sharing;
 DELETE FROM native_activity_leases WHERE account_id=subject;
 DELETE FROM native_activity_manual WHERE account_id=subject;
 RETURN NEW;
END $retire_activity$;
DROP TRIGGER IF EXISTS anuxeve_retire_activity_hidden ON accounts;
CREATE TRIGGER anuxeve_retire_activity_hidden AFTER UPDATE OF presence ON accounts
 FOR EACH ROW EXECUTE FUNCTION anuxeve_retire_activity_sharing();
DROP TRIGGER IF EXISTS anuxeve_retire_activity_no_seen ON native_settings;
CREATE TRIGGER anuxeve_retire_activity_no_seen AFTER UPDATE OF extras ON native_settings
 FOR EACH ROW EXECUTE FUNCTION anuxeve_retire_activity_sharing();
COMMIT;

-- Profile-only opt-in, projected only while the owner remains entitled.
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS name_motion boolean NOT NULL DEFAULT false;
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS status_motion text NOT NULL DEFAULT 'still'
    CHECK (status_motion IN ('still','glimmer','bloom'));
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS avatar_expression boolean NOT NULL DEFAULT false;
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS scene_atmosphere text NOT NULL DEFAULT 'natural'
 CHECK(scene_atmosphere IN ('natural','mist','honey','moonlit'));

CREATE TABLE IF NOT EXISTS native_trophy_shelves(
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 revision bigint NOT NULL DEFAULT 0 CHECK(revision>=0),
 visibility text NOT NULL DEFAULT 'private' CHECK(visibility IN ('private','connections')),
 featured text NOT NULL DEFAULT '' CHECK(featured IN ('','connections-100','loyalty-6-months'))
);

-- Add a native typeface without reinterpreting legacy bio_style or gradient.
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS bio_font text NOT NULL DEFAULT 'legacy'
 CHECK(bio_font IN ('legacy','modern','minimal','pixel','calligraphy'));

-- Nullable values preserve the native legacy profile look without a data backfill.
ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS bio_gradient boolean,
 ADD COLUMN IF NOT EXISTS bio_animated boolean;

ALTER TABLE profile_expression ADD COLUMN IF NOT EXISTS adaptive_music boolean NOT NULL DEFAULT false;

DO $story_catalog$
BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='stories'::regclass
  AND conname='stories_music_catalog_v2') THEN
  ALTER TABLE stories DROP CONSTRAINT IF EXISTS stories_music_check;
  ALTER TABLE stories ADD CONSTRAINT stories_music_catalog_v2
   CHECK(music IN ('none','dawn','tide','starlight','rainlight','emberwood'));
 END IF;
END $story_catalog$;

-- The journal records first accepted signaling admission, not media or ringing.
-- Its retention is independent of call, member, attempt and session retirement.
BEGIN;
CREATE TABLE IF NOT EXISTS native_group_call_history (
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 call_id text NOT NULL,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 kind text NOT NULL CHECK(kind IN ('voice','video')),
 joined_at timestamptz NOT NULL,
 PRIMARY KEY(account_id,call_id)
);
CREATE INDEX IF NOT EXISTS native_group_call_history_account_idx
 ON native_group_call_history(account_id,joined_at DESC,call_id DESC);
CREATE INDEX IF NOT EXISTS native_group_call_history_expiry_idx
 ON native_group_call_history(joined_at,account_id,call_id);
CREATE INDEX IF NOT EXISTS native_group_call_history_room_idx ON native_group_call_history(room_id);

CREATE OR REPLACE FUNCTION anuxeve_record_group_call_admission() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 INSERT INTO native_group_call_history(account_id,call_id,room_id,kind,joined_at)
 SELECT NEW.account_id,c.id,c.room_id,c.kind,NEW.joined_at
 FROM native_group_calls c WHERE c.id=NEW.call_id
 ON CONFLICT(account_id,call_id) DO NOTHING;
 RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS anuxeve_record_group_call_admission ON native_group_call_members;
CREATE TRIGGER anuxeve_record_group_call_admission AFTER INSERT ON native_group_call_members
 FOR EACH ROW EXECUTE FUNCTION anuxeve_record_group_call_admission();
COMMIT;

-- Signed native calendar. Operation tombstones retain identity without retaining
-- deleted descriptions, locations, or attendee lists.
BEGIN;
CREATE TABLE IF NOT EXISTS native_group_calendar_events (
 id text PRIMARY KEY,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 creator_id text REFERENCES accounts(id) ON DELETE SET NULL,
 title text NOT NULL CHECK(char_length(title) BETWEEN 1 AND 120),
 description text NOT NULL CHECK(char_length(description)<=1000),
 location text NOT NULL CHECK(char_length(location)<=200),
 starts_at timestamptz NOT NULL,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS native_group_calendar_start_idx ON native_group_calendar_events(room_id,starts_at,id);
CREATE INDEX IF NOT EXISTS native_group_calendar_history_idx ON native_group_calendar_events(room_id,created_at DESC,id DESC);
CREATE TABLE IF NOT EXISTS native_group_calendar_operations (
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 event_id text NOT NULL UNIQUE,
 request_digest text NOT NULL,
 PRIMARY KEY(account_id,client_id)
);
CREATE INDEX IF NOT EXISTS native_group_calendar_operations_room_idx ON native_group_calendar_operations(room_id);
CREATE TABLE IF NOT EXISTS native_group_calendar_rsvps (
 event_id text NOT NULL REFERENCES native_group_calendar_events(id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 id text NOT NULL UNIQUE,
 status text NOT NULL CHECK(status IN ('going','maybe','no')),
 checked_in_at timestamptz,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(event_id,account_id)
);
CREATE INDEX IF NOT EXISTS native_group_calendar_rsvps_account_idx ON native_group_calendar_rsvps(account_id);
CREATE TABLE IF NOT EXISTS native_group_calendar_revisions (
 room_id text PRIMARY KEY REFERENCES rooms(id) ON DELETE CASCADE,
 rev bigint NOT NULL CHECK(rev>0)
);
COMMIT;
-- Owner-only reminder journal. Never copy message text or media bytes.
BEGIN;
CREATE TABLE IF NOT EXISTS native_reminders (
 id text PRIMARY KEY,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 message_id text,
 note text NOT NULL DEFAULT '' CHECK(char_length(note)<=280),
 remind_at timestamptz NOT NULL,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 fired_at timestamptz,
 cancelled_at timestamptz,
 CHECK(cancelled_at IS NULL OR note='')
);
CREATE INDEX IF NOT EXISTS native_reminder_list_idx
 ON native_reminders(account_id,remind_at,id) WHERE cancelled_at IS NULL;
CREATE INDEX IF NOT EXISTS native_reminder_due_idx
 ON native_reminders(account_id,remind_at,id) WHERE cancelled_at IS NULL AND fired_at IS NULL;
CREATE INDEX IF NOT EXISTS native_reminder_room_idx ON native_reminders(room_id);
CREATE TABLE IF NOT EXISTS native_reminder_operations (
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 reminder_id text NOT NULL UNIQUE,
 request_digest text NOT NULL,
 PRIMARY KEY(account_id,client_id)
);
CREATE INDEX IF NOT EXISTS native_reminder_operations_room_idx ON native_reminder_operations(room_id);
COMMIT;
-- Native collaborative canvas; epochs invalidate offline batches on a reset.
BEGIN;
CREATE TABLE IF NOT EXISTS native_whiteboards (
 room_id text PRIMARY KEY REFERENCES rooms(id) ON DELETE CASCADE,
 reset_at_ms bigint NOT NULL DEFAULT 0 CHECK(reset_at_ms>=0),
 version bigint NOT NULL DEFAULT 0 CHECK(version>=0)
);
CREATE TABLE IF NOT EXISTS native_whiteboard_strokes (
 id text PRIMARY KEY,
 room_id text NOT NULL REFERENCES native_whiteboards(room_id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 reset_at_ms bigint NOT NULL CHECK(reset_at_ms>=0),
 version bigint NOT NULL CHECK(version>0),
 color text NOT NULL CHECK(color ~ '^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$'),
 width double precision NOT NULL CHECK(width BETWEEN 0.5 AND 40),
 points jsonb NOT NULL CHECK(jsonb_typeof(points)='array' AND jsonb_array_length(points) BETWEEN 2 AND 500),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 UNIQUE(room_id,version)
);
CREATE INDEX IF NOT EXISTS native_whiteboard_undo_idx ON native_whiteboard_strokes(room_id,account_id,version DESC);
CREATE INDEX IF NOT EXISTS native_whiteboard_stroke_account_idx ON native_whiteboard_strokes(account_id);
CREATE TABLE IF NOT EXISTS native_whiteboard_operations (
 room_id text NOT NULL REFERENCES native_whiteboards(room_id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 stroke_id text NOT NULL UNIQUE,
 reset_at_ms bigint NOT NULL CHECK(reset_at_ms>=0),
 digest text NOT NULL,
 PRIMARY KEY(room_id,account_id,client_id)
);
CREATE INDEX IF NOT EXISTS native_whiteboard_operation_account_idx ON native_whiteboard_operations(account_id);
-- An account erasure can otherwise change a board without invalidating a
-- previously issued page continuation. Normal undo and clear version in Go.
CREATE OR REPLACE FUNCTION native_whiteboard_account_erasure() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NOT EXISTS (SELECT 1 FROM accounts WHERE id=OLD.account_id) THEN
  UPDATE native_whiteboards SET version=version+1 WHERE room_id=OLD.room_id;
 END IF;
 RETURN OLD;
END;
$$;
DROP TRIGGER IF EXISTS native_whiteboard_account_erasure ON native_whiteboard_strokes;
CREATE TRIGGER native_whiteboard_account_erasure AFTER DELETE ON native_whiteboard_strokes
 FOR EACH ROW EXECUTE FUNCTION native_whiteboard_account_erasure();
COMMIT;
-- Shared native cards. A linked message is an access-checked reference only;
-- caps and ordering are enforced in the signed room transaction.
BEGIN;
CREATE TABLE IF NOT EXISTS native_kanban_boards (
 room_id text PRIMARY KEY REFERENCES rooms(id) ON DELETE CASCADE,
 revision bigint NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE IF NOT EXISTS native_kanban_cards (
 id text PRIMARY KEY,
 room_id text NOT NULL REFERENCES native_kanban_boards(room_id) ON DELETE CASCADE,
 creator_id text REFERENCES accounts(id) ON DELETE SET NULL,
 assignee_id text REFERENCES accounts(id) ON DELETE SET NULL,
 source_message_id text,
 title text NOT NULL CHECK(char_length(title) BETWEEN 1 AND 120),
 lane text NOT NULL CHECK(lane IN ('todo','doing','done')),
 position bigint NOT NULL CHECK(position BETWEEN 0 AND 2147483647),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS native_kanban_order_idx ON native_kanban_cards(room_id,lane,position,id);
CREATE INDEX IF NOT EXISTS native_kanban_creation_idx ON native_kanban_cards(room_id,created_at DESC,id DESC);
CREATE INDEX IF NOT EXISTS native_kanban_creator_idx ON native_kanban_cards(creator_id);
CREATE INDEX IF NOT EXISTS native_kanban_assignee_idx ON native_kanban_cards(assignee_id);
CREATE TABLE IF NOT EXISTS native_kanban_operations (
 room_id text NOT NULL REFERENCES native_kanban_boards(room_id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 card_id text NOT NULL UNIQUE,
 request_digest text NOT NULL,
 PRIMARY KEY(room_id,account_id,client_id)
);
CREATE INDEX IF NOT EXISTS native_kanban_operation_account_idx ON native_kanban_operations(account_id);
CREATE OR REPLACE FUNCTION native_kanban_release_departed_assignee() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF OLD.left_at IS NULL AND NEW.left_at IS NOT NULL THEN
  UPDATE native_kanban_cards SET assignee_id=NULL,revision=revision+1,updated_at=clock_timestamp()
   WHERE room_id=NEW.room_id AND assignee_id=NEW.account_id;
  IF FOUND THEN
   UPDATE native_kanban_boards SET revision=revision+1 WHERE room_id=NEW.room_id;
  END IF;
 END IF;
 RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS native_kanban_release_departed_assignee ON native_group_members;
CREATE TRIGGER native_kanban_release_departed_assignee AFTER UPDATE OF left_at ON native_group_members
 FOR EACH ROW EXECUTE FUNCTION native_kanban_release_departed_assignee();
COMMIT;
-- Private user-authored composer snippets; never send from this service.
BEGIN;
CREATE TABLE IF NOT EXISTS native_phrase_lists (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 revision bigint NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE IF NOT EXISTS native_quick_phrases (
 id text PRIMARY KEY,
 account_id text NOT NULL REFERENCES native_phrase_lists(account_id) ON DELETE CASCADE,
 phrase text NOT NULL CHECK(char_length(phrase) BETWEEN 1 AND 120),
 position bigint NOT NULL CHECK(position BETWEEN 0 AND 2147483647),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0)
);
CREATE INDEX IF NOT EXISTS native_quick_phrases_owner_idx ON native_quick_phrases(account_id,position,id);
CREATE TABLE IF NOT EXISTS native_phrase_operations (
 account_id text NOT NULL REFERENCES native_phrase_lists(account_id) ON DELETE CASCADE,
 client_id text NOT NULL,
 action text NOT NULL CHECK(action IN ('create','edit','delete')),
 phrase_id text NOT NULL,
 digest text NOT NULL,
 PRIMARY KEY(account_id,client_id)
);
CREATE INDEX IF NOT EXISTS native_phrase_operations_item_idx ON native_phrase_operations(account_id,phrase_id);
COMMIT;
-- Personal chat folders; membership links never change the underlying chats.
BEGIN;
CREATE TABLE IF NOT EXISTS native_folder_lists (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 revision bigint NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE IF NOT EXISTS native_folders (
 id text PRIMARY KEY,
 account_id text NOT NULL REFERENCES native_folder_lists(account_id) ON DELETE CASCADE,
 name text NOT NULL CHECK(char_length(name) BETWEEN 1 AND 24),
 icon text NOT NULL CHECK(icon IN ('folder','briefcase','game','heart','flame','target','music','brain')),
 position integer NOT NULL CHECK(position>=0),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 UNIQUE(account_id,position) DEFERRABLE INITIALLY DEFERRED
);
CREATE INDEX IF NOT EXISTS native_folders_owner_order ON native_folders(account_id,position,id);
CREATE TABLE IF NOT EXISTS native_folder_rooms (
 folder_id text NOT NULL REFERENCES native_folders(id) ON DELETE CASCADE,
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 position integer NOT NULL CHECK(position BETWEEN 0 AND 199),
 PRIMARY KEY(folder_id,room_id),
 UNIQUE(folder_id,position)
);
CREATE INDEX IF NOT EXISTS native_folder_rooms_by_room ON native_folder_rooms(room_id);
CREATE TABLE IF NOT EXISTS native_folder_create_ops (
 account_id text NOT NULL REFERENCES native_folder_lists(account_id) ON DELETE CASCADE,
 client_id text NOT NULL,
 folder_id text NOT NULL UNIQUE,
 digest text NOT NULL,
 PRIMARY KEY(account_id,client_id)
);
COMMIT;
-- Native Mentions. The recipient is fixed when the message is sent; later
-- changes to account names must never claim somebody else's historical text.
BEGIN;
CREATE TABLE IF NOT EXISTS native_message_mentions (
 recipient_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 message_id text NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
 sent_at timestamptz NOT NULL,
 PRIMARY KEY(recipient_id,message_id)
);
CREATE INDEX IF NOT EXISTS native_mention_feed_idx
 ON native_message_mentions(recipient_id,sent_at DESC,message_id COLLATE "C" DESC);
CREATE INDEX IF NOT EXISTS native_mention_message_idx ON native_message_mentions(message_id);
CREATE OR REPLACE FUNCTION native_retire_edited_mentions() RETURNS trigger LANGUAGE plpgsql AS $native_mention_retire$
BEGIN
 IF NEW.deleted_at IS NOT NULL OR NEW.edited_at IS DISTINCT FROM OLD.edited_at THEN
  DELETE FROM native_message_mentions WHERE message_id=NEW.id;
 END IF;
 RETURN NEW;
END
$native_mention_retire$;
DROP TRIGGER IF EXISTS native_retire_edited_mentions ON messages;
CREATE TRIGGER native_retire_edited_mentions AFTER UPDATE OF edited_at,deleted_at ON messages
 FOR EACH ROW EXECUTE FUNCTION native_retire_edited_mentions();
COMMIT;
-- Only rooms explicitly created as channels appear in the native directory.
-- Changing an ordinary group's announcement setting never makes it public.
BEGIN;
CREATE TABLE IF NOT EXISTS native_channel_rooms (
 room_id text PRIMARY KEY REFERENCES rooms(id) ON DELETE CASCADE,
 creator_id text REFERENCES accounts(id) ON DELETE SET NULL,
 description text NOT NULL DEFAULT '' CHECK(char_length(description)<=200),
 listed_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS native_channels_directory_idx
 ON native_channel_rooms(listed_at DESC,room_id COLLATE "C" DESC);
CREATE TABLE IF NOT EXISTS native_channel_create_ops (
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 room_id text NOT NULL UNIQUE REFERENCES rooms(id) ON DELETE CASCADE,
 digest text NOT NULL,
 PRIMARY KEY(owner_id,client_id)
);
COMMIT;
-- Reserved singleton room namespace, never an inviting group or a two-user DM.
BEGIN;
CREATE TABLE IF NOT EXISTS native_notebooks (
 owner_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 room_id text NOT NULL UNIQUE REFERENCES rooms(id) ON DELETE CASCADE,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK(room_id ~ '^s_[0-9a-f]{32}$')
);
CREATE OR REPLACE FUNCTION anuxeve_guard_native_notebook_member() RETURNS trigger LANGUAGE plpgsql AS $native_notebook$
BEGIN
 IF TG_OP='UPDATE' THEN
  IF OLD.room_id ~ '^s_[0-9a-f]{32}$' AND
     (NEW.room_id IS DISTINCT FROM OLD.room_id OR NEW.account_id IS DISTINCT FROM OLD.account_id) THEN
   RAISE EXCEPTION 'A notebook cannot transfer membership.' USING ERRCODE='23514';
  END IF;
 END IF;
 IF NEW.room_id ~ '^s_[0-9a-f]{32}$' THEN
  IF NEW.left_at IS NOT NULL OR NEW.role<>'admin' OR NOT EXISTS
    (SELECT 1 FROM native_notebooks b WHERE b.room_id=NEW.room_id AND b.owner_id=NEW.account_id) THEN
   RAISE EXCEPTION 'A notebook has exactly one private owner.' USING ERRCODE='23514';
  END IF;
 END IF;
 RETURN NEW;
END
$native_notebook$;
DROP TRIGGER IF EXISTS anuxeve_guard_native_notebook_member ON native_group_members;
CREATE TRIGGER anuxeve_guard_native_notebook_member BEFORE INSERT OR UPDATE ON native_group_members
 FOR EACH ROW EXECUTE FUNCTION anuxeve_guard_native_notebook_member();
COMMIT;
-- Personal Hub Tasks are not shared in a room or with household members.
BEGIN;
CREATE TABLE IF NOT EXISTS native_personal_tasks (
 id text PRIMARY KEY,
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 title text NOT NULL CHECK(char_length(title) BETWEEN 1 AND 120),
 status text NOT NULL CHECK(status IN ('todo','doing','done')),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS native_personal_task_history
 ON native_personal_tasks(owner_id,created_at DESC,id COLLATE "C" DESC);
CREATE TABLE IF NOT EXISTS native_personal_task_create_ops (
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 task_id text NOT NULL UNIQUE,
 digest text NOT NULL,
 PRIMARY KEY(owner_id,client_id)
);
COMMIT;
-- Private-room tic-tac-toe, with no stakes or balance operations.
BEGIN;
CREATE TABLE IF NOT EXISTS native_room_games (
 id text PRIMARY KEY CHECK(id ~ '^gm_[0-9a-f]{32}$'),
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 message_id text NOT NULL UNIQUE REFERENCES messages(id) ON DELETE CASCADE,
 player_x text NOT NULL REFERENCES accounts(id),
 player_o text REFERENCES accounts(id),
 x_joined_at timestamptz NOT NULL,
 o_joined_at timestamptz,
 board text NOT NULL DEFAULT '         ' CHECK(board ~ '^[ XO]{9}$'),
 turn text NOT NULL DEFAULT 'X' CHECK(turn IN ('X','O')),
 status text NOT NULL DEFAULT 'active' CHECK(status IN ('active','x_won','o_won','draw','abandoned')),
 move_count integer NOT NULL DEFAULT 0 CHECK(move_count BETWEEN 0 AND 9),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 CHECK(player_o IS NULL OR player_o<>player_x),
 CHECK((player_o IS NULL)=(o_joined_at IS NULL)),
 CHECK(move_count=char_length(replace(board,' ','')))
);
CREATE INDEX IF NOT EXISTS native_room_game_history ON native_room_games(room_id,created_at DESC,id COLLATE "C" DESC);
CREATE TABLE IF NOT EXISTS native_room_game_create_ops (
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 game_id text NOT NULL UNIQUE,
 digest text NOT NULL,
 PRIMARY KEY(owner_id,client_id)
);
COMMIT;
-- Room-scoped casual tic-tac-toe seasons. No stakes, currency or global XP.
BEGIN;
CREATE TABLE IF NOT EXISTS native_room_tournaments (
 id text PRIMARY KEY CHECK(id ~ '^trn_[0-9a-f]{32}$'),
 room_id text NOT NULL REFERENCES rooms(id) ON DELETE CASCADE,
 message_id text NOT NULL UNIQUE REFERENCES messages(id) ON DELETE CASCADE,
 creator_id text NOT NULL REFERENCES accounts(id),
 name text NOT NULL CHECK(char_length(name) BETWEEN 1 AND 40),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 ends_at timestamptz,
 CHECK(ends_at IS NULL OR ends_at>=created_at)
);
CREATE INDEX IF NOT EXISTS native_room_tournament_list
 ON native_room_tournaments(room_id,created_at DESC,id COLLATE "C" DESC);
CREATE UNIQUE INDEX IF NOT EXISTS native_one_running_room_season
 ON native_room_tournaments(room_id) WHERE ends_at IS NULL;
CREATE TABLE IF NOT EXISTS native_tournament_entries (
 tournament_id text NOT NULL REFERENCES native_room_tournaments(id) ON DELETE CASCADE,
 user_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 joined_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 member_since timestamptz NOT NULL,
 wins integer NOT NULL DEFAULT 0 CHECK(wins>=0),
 losses integer NOT NULL DEFAULT 0 CHECK(losses>=0),
 draws integer NOT NULL DEFAULT 0 CHECK(draws>=0),
 PRIMARY KEY(tournament_id,user_id)
);
CREATE TABLE IF NOT EXISTS native_tournament_match_admissions (
 game_id text PRIMARY KEY REFERENCES native_room_games(id) ON DELETE CASCADE,
 tournament_id text NOT NULL REFERENCES native_room_tournaments(id) ON DELETE CASCADE,
 admitted_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE IF NOT EXISTS native_tournament_scored_matches (
 game_id text PRIMARY KEY REFERENCES native_room_games(id) ON DELETE CASCADE,
 tournament_id text NOT NULL REFERENCES native_room_tournaments(id) ON DELETE CASCADE,
 scored_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE IF NOT EXISTS native_tournament_create_ops (
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 tournament_id text NOT NULL UNIQUE,
 digest text NOT NULL,
 PRIMARY KEY(owner_id,client_id)
);
COMMIT;

BEGIN;
-- Native account safety reports. Only the reporter's own reason/date
-- history is exposed; private evidence and replay receipts are moderation data.
-- Private evidence queue, intentionally invisible to named account-report history.
-- As with named reports, erasure honors an existing moderation hold.
CREATE TABLE IF NOT EXISTS native_mask_reports (
 reporter_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 reported_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 room_id text NOT NULL,
 message_id text NOT NULL,
 session_id text NOT NULL,
 reason text NOT NULL CHECK(reason IN ('spam','harassment','unsafe','other')),
 evidence text NOT NULL CHECK(char_length(evidence) BETWEEN 1 AND 8000),
 reported_at timestamptz NOT NULL DEFAULT now(),
 CHECK(reporter_id<>reported_id),
 PRIMARY KEY(reporter_id,message_id)
);
CREATE INDEX IF NOT EXISTS native_mask_reports_subject_idx ON native_mask_reports(reported_id,reported_at DESC);
CREATE INDEX IF NOT EXISTS native_mask_reports_queue_idx ON native_mask_reports(reported_at,message_id,reporter_id);

-- Operator-only review record for this exact version of a masked report.
-- A later report update opens a new review; past decisions remain recorded.
-- No app route reads this table or reveals the reported identity. A decision
-- does not remove evidence or release the existing moderation hold.
CREATE TABLE IF NOT EXISTS native_mask_review_decisions (
 reporter_id text NOT NULL,
 message_id text NOT NULL,
 report_version timestamptz NOT NULL,
 outcome text NOT NULL CHECK(outcome IN ('no_action','escalated','action_recorded')),
 reviewed_by text NOT NULL DEFAULT SESSION_USER,
 reviewed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(reporter_id,message_id,report_version,outcome),
 FOREIGN KEY(reporter_id,message_id) REFERENCES native_mask_reports(reporter_id,message_id) ON DELETE CASCADE
);
CREATE UNIQUE INDEX IF NOT EXISTS native_mask_final_decision_once
 ON native_mask_review_decisions(reporter_id,message_id,report_version) WHERE outcome<>'escalated';

CREATE TABLE IF NOT EXISTS native_account_reports (
 id text PRIMARY KEY,
 reporter_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 reported_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 reason text NOT NULL CHECK(reason IN ('spam','harassment','impersonation','inappropriate','scam','other')),
 details text NOT NULL DEFAULT '' CHECK(char_length(details)<=500),
 evidence_rev bigint NOT NULL DEFAULT 1 CHECK(evidence_rev>=1),
 reported_at timestamptz NOT NULL DEFAULT now(),
 CHECK(reporter_id<>reported_id),
 UNIQUE(reporter_id,reported_id,reason),
 UNIQUE(reporter_id,id)
);
CREATE INDEX IF NOT EXISTS native_account_reports_subject_idx ON native_account_reports(reported_id,reported_at DESC);
CREATE TABLE IF NOT EXISTS native_account_report_operations (
 reporter_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL,
 report_id text NOT NULL,
 digest text NOT NULL,
 evidence_rev bigint NOT NULL CHECK(evidence_rev>=1),
 accepted_at timestamptz NOT NULL,
 was_update boolean NOT NULL,
 PRIMARY KEY(reporter_id,client_id),
 FOREIGN KEY(reporter_id,report_id) REFERENCES native_account_reports(reporter_id,id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS native_account_report_operations_rate_idx
 ON native_account_report_operations(reporter_id,accepted_at DESC);
COMMIT;

BEGIN;
-- A private account-comparison checkmark, not an encryption key or grant.
CREATE TABLE IF NOT EXISTS native_account_comparison_marks (
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 peer_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 marked_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(owner_id,peer_id),
 CHECK(owner_id<>peer_id)
);
COMMIT;

BEGIN;
-- Optional coarse platform provided by the app at original sign-in.
-- Not an authenticated hardware identity and independent of push settings.
ALTER TABLE sessions ADD COLUMN IF NOT EXISTS reported_platform text
 CHECK(reported_platform IN ('android','ios'));
COMMIT;

BEGIN;
-- Opaque credential-bound receipts only; no copy of old/new passwords or hash.
CREATE TABLE IF NOT EXISTS native_password_change_receipts (
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 session_hash text NOT NULL REFERENCES sessions(token_hash) ON DELETE CASCADE,
 operation_id text NOT NULL,
 changed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 revoked_other_sessions bigint NOT NULL CHECK(revoked_other_sessions>=0),
 PRIMARY KEY(owner_id,session_hash,operation_id)
);
COMMIT;

-- A single profile track link, separate from internally hosted soundtrack media.
CREATE TABLE IF NOT EXISTS native_profile_track_links (
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 provider text NOT NULL,
 content_id text NOT NULL,
 visibility text NOT NULL CHECK (visibility IN ('private','connections')),
 revision bigint NOT NULL CHECK (revision >= 0),
 CHECK ((provider='' AND content_id='' AND visibility='private') OR
        (provider='spotify' AND content_id ~ '^[A-Za-z0-9]{22}$') OR
        (provider='youtube' AND content_id ~ '^[A-Za-z0-9_-]{11}$'))
);

-- Intake only. This table does not trigger account erasure.
CREATE TABLE IF NOT EXISTS native_account_deletion_requests (
 owner_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 operation_id text NOT NULL CHECK (operation_id ~ '^[A-Za-z0-9_-]{16,128}$'),
 requested_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

BEGIN;
-- Intake cannot set this state. No public route or service worker starts
-- processing until the full account lifecycle has an approved coordinator.
ALTER TABLE native_account_deletion_requests ADD COLUMN IF NOT EXISTS processing_started_at timestamptz;
ALTER TABLE native_account_deletion_requests ADD COLUMN IF NOT EXISTS processing_reviewed_at timestamptz;
ALTER TABLE native_account_deletion_requests ADD COLUMN IF NOT EXISTS publication_cleanup_reviewed_at timestamptz;
ALTER TABLE native_account_deletion_requests ADD COLUMN IF NOT EXISTS profile_cleanup_reviewed_at timestamptz;
ALTER TABLE native_account_deletion_requests ADD COLUMN IF NOT EXISTS workspace_cleanup_reviewed_at timestamptz;
CREATE INDEX IF NOT EXISTS profile_media_erasure_owner_idx ON profile_media(owner_id,id);
ALTER TABLE global_messages ADD COLUMN IF NOT EXISTS native_account_erased_at timestamptz;
ALTER TABLE stories ADD COLUMN IF NOT EXISTS native_account_erased_at timestamptz;
CREATE INDEX IF NOT EXISTS global_messages_erasure_pending_idx ON global_messages(author_id,id) WHERE native_account_erased_at IS NULL;
CREATE INDEX IF NOT EXISTS stories_erasure_pending_idx ON stories(author_id,id) WHERE native_account_erased_at IS NULL;
DO $public_erasure$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_constraint WHERE conrelid='global_messages'::regclass
   AND conname='global_erasure_stamp_requires_tombstone') THEN
  ALTER TABLE global_messages ADD CONSTRAINT global_erasure_stamp_requires_tombstone
   CHECK(native_account_erased_at IS NULL OR (hidden_at IS NOT NULL AND body='Deleted message')) NOT VALID;
 END IF;
 IF NOT EXISTS(SELECT 1 FROM pg_constraint WHERE conrelid='stories'::regclass
   AND conname='story_erasure_stamp_requires_tombstone') THEN
  ALTER TABLE stories ADD CONSTRAINT story_erasure_stamp_requires_tombstone
   CHECK(native_account_erased_at IS NULL OR (expires_at<=native_account_erased_at AND
    visibility='private' AND caption=' ' AND background='dawn' AND music='none' AND
    visual_filter='original' AND sticker='none' AND media_type IS NULL AND media_size IS NULL)) NOT VALID;
 END IF;
END $public_erasure$;
-- This approval is per request and cannot be set by intake or a client.
ALTER TABLE native_account_deletion_requests ADD COLUMN IF NOT EXISTS thread_preservation_reviewed_at timestamptz;

-- Distinguish thoroughly scrubbed rows from legacy soft deletes, which
-- may still have rich metadata or related payload rows.
ALTER TABLE messages ADD COLUMN IF NOT EXISTS native_account_erased_at timestamptz;
CREATE INDEX IF NOT EXISTS messages_native_account_erasure_idx ON messages(sender_id,id)
 WHERE native_account_erased_at IS NULL;
CREATE INDEX IF NOT EXISTS messages_native_erasure_children_idx ON messages(native_parent_id,room_id,sender_id)
 WHERE native_parent_id IS NOT NULL;

-- Fence the one transition that may skip ordinary reply retirement. A
-- marker is permanent, carries no original message content, and cannot
-- be inserted as a new message or moved to another account or room.
CREATE OR REPLACE FUNCTION anuxeve_validate_retained_thread() RETURNS trigger LANGUAGE plpgsql AS $retain$
BEGIN
 IF TG_OP='INSERT' THEN
  IF NEW.native_retained_thread_operation IS NOT NULL THEN
   RAISE EXCEPTION 'Retained threads must be scrubbed in place' USING ERRCODE='PTR01';
  END IF;
  RETURN NEW;
 END IF;
 IF OLD.native_retained_thread_operation IS NOT NULL AND
   (NEW.native_retained_thread_operation IS DISTINCT FROM OLD.native_retained_thread_operation OR
    NEW.sender_id IS DISTINCT FROM OLD.sender_id OR NEW.room_id IS DISTINCT FROM OLD.room_id OR
    NEW.id IS DISTINCT FROM OLD.id OR NEW.native_account_erased_at IS DISTINCT FROM OLD.native_account_erased_at OR
    NEW.deleted_at IS DISTINCT FROM OLD.deleted_at OR NEW.expires_at IS DISTINCT FROM OLD.expires_at OR
    NEW.created_at IS DISTINCT FROM OLD.created_at) THEN
  RAISE EXCEPTION 'Retained thread identity is immutable' USING ERRCODE='PTR01';
 END IF;
 IF NEW.native_retained_thread_operation IS NULL THEN RETURN NEW; END IF;

 IF NEW.deleted_at IS NULL OR NEW.native_account_erased_at IS NULL OR NEW.native_parent_id IS NOT NULL OR
    NEW.body IS DISTINCT FROM 'Deleted message' OR NEW.effect IS DISTINCT FROM 'none' OR
    NEW.file_name IS NOT NULL OR NEW.media_type IS NOT NULL OR NEW.media_size IS NOT NULL OR
    NEW.reply_to_id IS NOT NULL OR NEW.pinned_by IS NOT NULL OR NEW.pinned_at IS NOT NULL OR
    NEW.native_kind IS NOT NULL OR NEW.native_rich_payload IS NOT NULL OR NEW.duration_ms IS NOT NULL OR
    NEW.native_view_once OR NEW.native_viewed_at IS NOT NULL OR NEW.native_viewed_by IS NOT NULL OR
    NEW.native_view_grant_hash IS NOT NULL OR NEW.native_view_session_hash IS NOT NULL OR
    NEW.native_view_grant_until IS NOT NULL OR NEW.request_digest IS NOT NULL OR NEW.native_request_digest IS NOT NULL THEN
  RAISE EXCEPTION 'Retained root is not scrubbed' USING ERRCODE='PTR01';
 END IF;
 IF OLD.native_retained_thread_operation IS NOT NULL THEN RETURN NEW; END IF;
 IF OLD.deleted_at IS NOT NULL OR OLD.native_account_erased_at IS NOT NULL OR
    NEW.sender_id IS DISTINCT FROM OLD.sender_id OR NEW.room_id IS DISTINCT FROM OLD.room_id OR
    NEW.id IS DISTINCT FROM OLD.id OR NEW.expires_at IS DISTINCT FROM OLD.expires_at OR
    (NEW.expires_at IS NOT NULL AND NEW.expires_at<=clock_timestamp()) THEN
  RAISE EXCEPTION 'Invalid retained root transition' USING ERRCODE='PTR01';
 END IF;
 PERFORM 1 FROM native_account_deletion_requests r WHERE r.owner_id=NEW.sender_id
  AND r.operation_id=NEW.native_retained_thread_operation
  AND r.processing_started_at<=clock_timestamp() AND r.thread_preservation_reviewed_at<=clock_timestamp()
  FOR SHARE;
 IF NOT FOUND OR EXISTS (
   SELECT 1 FROM sessions WHERE account_id=NEW.sender_id AND revoked_at IS NULL AND expires_at>clock_timestamp()
  ) OR EXISTS (
   SELECT 1 FROM native_scheduled_messages WHERE owner_id=NEW.sender_id AND sent_at IS NULL AND cancelled_at IS NULL
  ) THEN
  RAISE EXCEPTION 'Retained thread operation is not authorized' USING ERRCODE='PTR01';
 END IF;
 IF EXISTS (
   SELECT 1 FROM messages c WHERE c.native_parent_id=NEW.id AND
    (c.room_id<>NEW.room_id OR (c.sender_id=NEW.sender_id AND c.native_account_erased_at IS NULL))
  ) OR NOT EXISTS (
   SELECT 1 FROM messages c WHERE c.native_parent_id=NEW.id AND c.room_id=NEW.room_id
    AND c.sender_id<>NEW.sender_id AND c.deleted_at IS NULL
    AND (c.expires_at IS NULL OR c.expires_at>clock_timestamp())
  ) THEN
  RAISE EXCEPTION 'Retained replies are outside the reviewed scope' USING ERRCODE='PTR01';
 END IF;
 RETURN NEW;
END $retain$;
DROP TRIGGER IF EXISTS anuxeve_retained_thread_guard ON messages;
CREATE TRIGGER anuxeve_retained_thread_guard BEFORE INSERT OR UPDATE ON messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_validate_retained_thread();

CREATE OR REPLACE FUNCTION anuxeve_account_erasure_in_progress(account text) RETURNS boolean
 LANGUAGE sql STABLE AS $phase$
 SELECT EXISTS(SELECT 1 FROM native_account_deletion_requests
  WHERE owner_id=account AND processing_started_at IS NOT NULL);
$phase$;

-- Intake may only create a pending request. An ops-reviewed transition
-- can start once, retaining its exact owner, operation and approval.
CREATE OR REPLACE FUNCTION anuxeve_guard_erasure_phase() RETURNS trigger LANGUAGE plpgsql AS $phase$
BEGIN
 IF TG_OP='INSERT' THEN
  IF NEW.processing_started_at IS NOT NULL THEN
   RAISE EXCEPTION 'Erasure must begin from a reviewed request' USING ERRCODE='PDE01';
  END IF;
  RETURN NEW;
 END IF;
 IF OLD.processing_started_at IS NOT NULL AND
   (NEW.processing_started_at IS DISTINCT FROM OLD.processing_started_at OR
    NEW.owner_id IS DISTINCT FROM OLD.owner_id OR NEW.operation_id IS DISTINCT FROM OLD.operation_id OR
    NEW.processing_reviewed_at IS DISTINCT FROM OLD.processing_reviewed_at) THEN
  RAISE EXCEPTION 'Erasure processing scope is immutable' USING ERRCODE='PDE01';
 END IF;
 IF NEW.processing_started_at IS NOT NULL AND
   (NEW.processing_reviewed_at IS NULL OR NEW.processing_reviewed_at>NEW.processing_started_at OR
    NEW.processing_started_at>clock_timestamp() OR
    NEW.owner_id IS DISTINCT FROM OLD.owner_id OR NEW.operation_id IS DISTINCT FROM OLD.operation_id) THEN
  RAISE EXCEPTION 'Erasure processing is not authorized' USING ERRCODE='PDE01';
 END IF;
 IF OLD.processing_started_at IS NULL AND NEW.processing_started_at IS NOT NULL THEN
  -- Version the lock target as well as locking it: a writer using an
  -- older repeatable-read snapshot must retry, not rely on stale approval.
  UPDATE accounts SET revision=revision+1 WHERE id=NEW.owner_id;
  IF NOT FOUND OR EXISTS (SELECT 1 FROM sessions WHERE account_id=NEW.owner_id
    AND revoked_at IS NULL AND expires_at>clock_timestamp())
   OR EXISTS (SELECT 1 FROM native_scheduled_messages WHERE owner_id=NEW.owner_id
    AND sent_at IS NULL AND cancelled_at IS NULL) THEN
   RAISE EXCEPTION 'Erasure requires a quiet account' USING ERRCODE='PDE01';
  END IF;
 END IF;
 RETURN NEW;
END $phase$;
DROP TRIGGER IF EXISTS anuxeve_erasure_phase_guard ON native_account_deletion_requests;
CREATE TRIGGER anuxeve_erasure_phase_guard BEFORE INSERT OR UPDATE ON native_account_deletion_requests
 FOR EACH ROW EXECUTE FUNCTION anuxeve_guard_erasure_phase();

CREATE OR REPLACE FUNCTION anuxeve_fence_erasing_owner() RETURNS trigger LANGUAGE plpgsql AS $fence$
DECLARE author text;
BEGIN
 IF TG_TABLE_NAME='sessions' THEN
  IF NEW.revoked_at IS NOT NULL OR NEW.expires_at<=clock_timestamp() THEN RETURN NEW; END IF;
  author:=NEW.account_id;
 ELSIF TG_TABLE_NAME='native_scheduled_messages' THEN
  IF NEW.cancelled_at IS NOT NULL OR NEW.sent_at IS NOT NULL THEN RETURN NEW; END IF;
  author:=NEW.owner_id;
 ELSIF TG_TABLE_NAME='global_messages' OR TG_TABLE_NAME='stories' THEN
  author:=NEW.author_id;
 ELSIF TG_TABLE_NAME='native_story_uploads' OR TG_TABLE_NAME='profile_media' THEN
  author:=NEW.owner_id;
 ELSIF TG_TABLE_NAME='native_voice_bios' OR TG_TABLE_NAME='native_profile_soundtracks' THEN
  IF NEW.payload IS NULL AND NEW.visibility='private' THEN RETURN NEW; END IF;
  author:=NEW.account_id;
 ELSIF TG_TABLE_NAME='native_profile_track_links' THEN
  IF NEW.content_id='' AND NEW.visibility='private' THEN RETURN NEW; END IF;
  author:=NEW.account_id;
 ELSIF TG_TABLE_NAME='native_discovery_boosts' THEN
  IF NEW.active_until IS NULL OR NEW.active_until<=clock_timestamp() THEN RETURN NEW; END IF;
  author:=NEW.account_id;
 ELSIF TG_TABLE_NAME='native_activity_sharing' THEN
  IF NOT NEW.sharing THEN RETURN NEW; END IF;
  author:=NEW.account_id;
 ELSIF TG_TABLE_NAME='native_reminders' THEN
  IF TG_OP='UPDATE' THEN
   IF NEW.account_id=OLD.account_id AND NEW.id=OLD.id AND NEW.room_id=OLD.room_id
      AND NEW.cancelled_at IS NOT NULL AND NEW.note='' THEN RETURN NEW; END IF;
  END IF;
  author:=NEW.account_id;
 ELSIF TG_TABLE_NAME IN ('native_activity_leases','native_activity_manual','native_profile_operations',
  'native_composer_drafts','native_composer_operations','native_saved_state','native_saved_operations',
  'native_reminder_operations') THEN
  author:=NEW.account_id;
 ELSIF TG_TABLE_NAME IN ('native_personal_tasks','native_personal_task_create_ops') THEN
  author:=NEW.owner_id;
 ELSE
  author:=NEW.sender_id;
 END IF;
 -- Share the same account whose exclusive lock is held throughout
 -- isolation, even if a different caller bypasses Go.
 PERFORM 1 FROM accounts WHERE id=author FOR SHARE;
 IF anuxeve_account_erasure_in_progress(author) THEN
  RAISE EXCEPTION 'Account unavailable' USING ERRCODE='PDE01';
 END IF;
 RETURN NEW;
END $fence$;
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_session ON sessions;
CREATE TRIGGER anuxeve_fence_erasing_session BEFORE INSERT OR UPDATE OF account_id,revoked_at,expires_at ON sessions
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_schedule ON native_scheduled_messages;
CREATE TRIGGER anuxeve_fence_erasing_schedule BEFORE INSERT OR UPDATE OF owner_id,cancelled_at,sent_at ON native_scheduled_messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_message ON messages;
CREATE TRIGGER anuxeve_fence_erasing_message BEFORE INSERT ON messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_global_message ON global_messages;
CREATE TRIGGER anuxeve_fence_erasing_global_message BEFORE INSERT ON global_messages
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_story ON stories;
CREATE TRIGGER anuxeve_fence_erasing_story BEFORE INSERT ON stories
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_story_upload ON native_story_uploads;
CREATE TRIGGER anuxeve_fence_erasing_story_upload BEFORE INSERT ON native_story_uploads
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_profile_media ON profile_media;
CREATE TRIGGER anuxeve_fence_erasing_profile_media BEFORE INSERT OR UPDATE ON profile_media
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_voice_bio ON native_voice_bios;
CREATE TRIGGER anuxeve_fence_erasing_voice_bio BEFORE INSERT OR UPDATE ON native_voice_bios
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_soundtrack ON native_profile_soundtracks;
CREATE TRIGGER anuxeve_fence_erasing_soundtrack BEFORE INSERT OR UPDATE ON native_profile_soundtracks
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_track_link ON native_profile_track_links;
CREATE TRIGGER anuxeve_fence_erasing_track_link BEFORE INSERT OR UPDATE ON native_profile_track_links
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_profile_receipt ON native_profile_operations;
CREATE TRIGGER anuxeve_fence_erasing_profile_receipt BEFORE INSERT OR UPDATE ON native_profile_operations
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_discovery_boost ON native_discovery_boosts;
CREATE TRIGGER anuxeve_fence_erasing_discovery_boost BEFORE INSERT OR UPDATE ON native_discovery_boosts
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_activity_setting ON native_activity_sharing;
CREATE TRIGGER anuxeve_fence_erasing_activity_setting BEFORE INSERT OR UPDATE ON native_activity_sharing
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_activity_lease ON native_activity_leases;
CREATE TRIGGER anuxeve_fence_erasing_activity_lease BEFORE INSERT OR UPDATE ON native_activity_leases
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_activity_manual ON native_activity_manual;
CREATE TRIGGER anuxeve_fence_erasing_activity_manual BEFORE INSERT OR UPDATE ON native_activity_manual
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner();

-- Keep an isolated profile from becoming discoverable again, while
-- still permitting a reviewed cleanup to null individual fields.
CREATE OR REPLACE FUNCTION anuxeve_fence_erasing_profile_fields() RETURNS trigger LANGUAGE plpgsql AS $profile_fence$
BEGIN
 IF NOT anuxeve_account_erasure_in_progress(NEW.id) THEN RETURN NEW; END IF;
 IF (NEW.discovery IS DISTINCT FROM OLD.discovery AND NEW.discovery<>'off') OR
    (NEW.region IS DISTINCT FROM OLD.region AND NEW.region IS NOT NULL) OR
    (NEW.worldwide_region IS DISTINCT FROM OLD.worldwide_region AND NEW.worldwide_region IS NOT NULL) OR
    (NEW.private_account IS DISTINCT FROM OLD.private_account AND NOT NEW.private_account) OR
    (NEW.presence IS DISTINCT FROM OLD.presence AND NEW.presence<>'invisible') OR
    (NEW.last_active_at IS DISTINCT FROM OLD.last_active_at AND NEW.last_active_at IS NOT NULL) OR
    (NEW.about IS DISTINCT FROM OLD.about AND NEW.about<>'') OR
    (NEW.avatar_path IS DISTINCT FROM OLD.avatar_path AND NEW.avatar_path IS NOT NULL) OR
    (NEW.cover_path IS DISTINCT FROM OLD.cover_path AND NEW.cover_path IS NOT NULL) THEN
  RAISE EXCEPTION 'Account profile unavailable' USING ERRCODE='PDE01';
 END IF;
 RETURN NEW;
END $profile_fence$;
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_profile_fields ON accounts;
CREATE TRIGGER anuxeve_fence_erasing_profile_fields
 BEFORE UPDATE OF discovery,region,worldwide_region,private_account,presence,last_active_at,about,avatar_path,cover_path
 ON accounts FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_profile_fields();
COMMIT;

BEGIN;
CREATE UNIQUE INDEX IF NOT EXISTS native_account_erasure_request_scope_idx
 ON native_account_deletion_requests(owner_id,operation_id);

-- Internal checkpoint only. Deliberately no completed_at or identity
-- purge state: draining these bounded phases is not account deletion.
CREATE TABLE IF NOT EXISTS native_account_erasure_progress (
 owner_id text PRIMARY KEY,
 operation_id text NOT NULL,
 isolated_at timestamptz,
 chat_drained_at timestamptz,
 public_drained_at timestamptz,
 profile_drained_at timestamptz,
 chat_deferred boolean NOT NULL DEFAULT false,
 public_deferred boolean NOT NULL DEFAULT false,
 profile_deferred boolean NOT NULL DEFAULT false,
 claim_nonce text CHECK(claim_nonce ~ '^[a-f0-9]{32}$'),
 claim_phase text CHECK(claim_phase IN ('isolate','chat','public','profile')),
 claim_expires_at timestamptz,
 last_phase text CHECK(last_phase IN ('isolate','chat','public','profile')),
 last_state text CHECK(last_state IN ('phase_drained','phase_progress','phase_deferred','phase_retry')),
 last_attempt_at timestamptz,
 FOREIGN KEY(owner_id,operation_id) REFERENCES native_account_deletion_requests(owner_id,operation_id) ON DELETE RESTRICT,
 CHECK((claim_nonce IS NULL)=(claim_phase IS NULL) AND (claim_nonce IS NULL)=(claim_expires_at IS NULL)),
 CHECK((last_phase IS NULL)=(last_state IS NULL) AND (last_phase IS NULL)=(last_attempt_at IS NULL)),
 CHECK(isolated_at IS NOT NULL OR (chat_drained_at IS NULL AND public_drained_at IS NULL AND profile_drained_at IS NULL)),
 CHECK(chat_drained_at IS NULL OR NOT chat_deferred),
 CHECK(public_drained_at IS NULL OR NOT public_deferred),
 CHECK(profile_drained_at IS NULL OR NOT profile_deferred)
);
COMMIT;


BEGIN;
CREATE INDEX IF NOT EXISTS native_composer_erasure_owner_idx ON native_composer_drafts(account_id,room_id,root_id);
CREATE INDEX IF NOT EXISTS native_reminder_erasure_owner_idx ON native_reminders(account_id,id);
ALTER TABLE native_account_erasure_progress ADD COLUMN IF NOT EXISTS workspace_drained_at timestamptz;
ALTER TABLE native_account_erasure_progress ADD COLUMN IF NOT EXISTS workspace_deferred boolean NOT NULL DEFAULT false;

DO $workspace$
DECLARE target text;
BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_constraint WHERE conrelid='native_account_erasure_progress'::regclass
   AND conname='native_account_erasure_workspace_state') THEN
  ALTER TABLE native_account_erasure_progress
   DROP CONSTRAINT IF EXISTS native_account_erasure_progress_claim_phase_check,
   DROP CONSTRAINT IF EXISTS native_account_erasure_progress_last_phase_check,
   ADD CONSTRAINT native_account_erasure_progress_claim_phase_check
    CHECK(claim_phase IN ('isolate','chat','public','profile','workspace')),
   ADD CONSTRAINT native_account_erasure_progress_last_phase_check
    CHECK(last_phase IN ('isolate','chat','public','profile','workspace')),
   ADD CONSTRAINT native_account_erasure_workspace_state
    CHECK(workspace_drained_at IS NULL OR (isolated_at IS NOT NULL AND NOT workspace_deferred));
 END IF;
 FOREACH target IN ARRAY ARRAY[
   'native_composer_drafts','native_composer_operations','native_saved_state','native_saved_operations',
   'native_reminders','native_reminder_operations','native_personal_tasks','native_personal_task_create_ops'
 ] LOOP
  EXECUTE format('DROP TRIGGER IF EXISTS anuxeve_fence_erasing_workspace ON %I',target);
  EXECUTE format('CREATE TRIGGER anuxeve_fence_erasing_workspace BEFORE INSERT OR UPDATE ON %I
   FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_erasing_owner()',target);
 END LOOP;
END $workspace$;
COMMIT;

-- Dormant migration metadata only. This does not enroll existing messages,
-- create grants, or expose a route. Archived history needs a separate store.
BEGIN;
CREATE TABLE IF NOT EXISTS native_group_archive_scope (
 room_id text PRIMARY KEY REFERENCES rooms(id) ON DELETE CASCADE CHECK(room_id ~ '^g_[0-9a-f]{32}$'),
 roster_digest text NOT NULL CHECK(roster_digest ~ '^[0-9a-f]{64}$'),
 sealed_at timestamptz
);
CREATE TABLE IF NOT EXISTS native_group_archive_audience (
 room_id text NOT NULL REFERENCES native_group_archive_scope(room_id) ON DELETE CASCADE,
 account_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 admission_joined_at timestamptz NOT NULL,
 PRIMARY KEY(room_id,account_id)
);

CREATE OR REPLACE FUNCTION anuxeve_guard_group_archive_audience() RETURNS trigger LANGUAGE plpgsql AS $archive_audience$
DECLARE
 target text;
 sealed timestamptz;
BEGIN
 IF TG_OP='DELETE' THEN
  -- Revocation may always shrink access, including during account/room deletion.
  RETURN OLD;
 END IF;
 IF TG_OP='UPDATE' THEN
  RAISE EXCEPTION 'archive audience entries may not be altered';
 END IF;
 target:=NEW.room_id;
 SELECT sealed_at INTO sealed FROM native_group_archive_scope WHERE room_id=target FOR UPDATE;
 IF NOT FOUND OR sealed IS NOT NULL THEN
  RAISE EXCEPTION 'archive audience is not open';
 END IF;
 RETURN NEW;
END $archive_audience$;

CREATE OR REPLACE FUNCTION anuxeve_seal_group_archive_audience() RETURNS trigger LANGUAGE plpgsql AS $archive_scope$
DECLARE roster_size integer;
BEGIN
 IF TG_OP='INSERT' THEN
  IF NEW.sealed_at IS NOT NULL THEN
   RAISE EXCEPTION 'archive scope must begin unsealed';
  END IF;
  RETURN NEW;
 END IF;
 IF OLD.sealed_at IS NOT NULL OR NEW.room_id<>OLD.room_id OR NEW.roster_digest<>OLD.roster_digest THEN
  RAISE EXCEPTION 'archive scope cannot be rewritten';
 END IF;
 IF NEW.sealed_at IS NULL THEN
  RETURN NEW;
 END IF;
 -- Serialize the seal with group admission and retirement.
 PERFORM 1 FROM rooms r WHERE r.id=NEW.room_id AND r.retired_at IS NULL AND r.group_name IS NOT NULL
  AND NOT EXISTS(SELECT 1 FROM native_notebooks n WHERE n.room_id=r.id)
  AND NOT EXISTS(SELECT 1 FROM native_channel_rooms c WHERE c.room_id=r.id) FOR UPDATE;
 IF NOT FOUND THEN
  RAISE EXCEPTION 'archive room unavailable';
 END IF;
 SELECT count(*) INTO roster_size FROM native_group_archive_audience a WHERE a.room_id=NEW.room_id;
 IF roster_size NOT BETWEEN 1 AND 250 OR EXISTS (
  SELECT 1 FROM native_group_archive_audience a
  LEFT JOIN native_group_members g ON g.room_id=a.room_id AND g.account_id=a.account_id
  WHERE a.room_id=NEW.room_id AND (g.account_id IS NULL OR g.left_at IS NOT NULL OR g.joined_at<>a.admission_joined_at)
 ) OR EXISTS (
  SELECT 1 FROM native_group_members g WHERE g.room_id=NEW.room_id AND g.left_at IS NULL
  AND NOT EXISTS(SELECT 1 FROM native_group_archive_audience a WHERE a.room_id=g.room_id AND a.account_id=g.account_id)
 ) OR EXISTS (
  SELECT 1 FROM native_group_archive_audience a JOIN blocks b ON b.blocker=a.account_id
  JOIN native_group_archive_audience peer ON peer.room_id=a.room_id AND peer.account_id=b.blocked
  WHERE a.room_id=NEW.room_id
 ) THEN
  RAISE EXCEPTION 'archive audience does not match active unblocked admissions';
 END IF;
 NEW.sealed_at:=clock_timestamp();
 RETURN NEW;
END $archive_scope$;

DROP TRIGGER IF EXISTS anuxeve_guard_group_archive_audience ON native_group_archive_audience;
CREATE TRIGGER anuxeve_guard_group_archive_audience BEFORE INSERT OR UPDATE ON native_group_archive_audience
 FOR EACH ROW EXECUTE FUNCTION anuxeve_guard_group_archive_audience();
DROP TRIGGER IF EXISTS anuxeve_seal_group_archive_audience ON native_group_archive_scope;
CREATE TRIGGER anuxeve_seal_group_archive_audience BEFORE INSERT OR UPDATE ON native_group_archive_scope
 FOR EACH ROW EXECUTE FUNCTION anuxeve_seal_group_archive_audience();

-- This is an additional archive admission predicate, not authentication.
-- Future readers must validate the caller's session and scope the payload query.
CREATE OR REPLACE FUNCTION anuxeve_group_archive_admission_visible(target_room text,viewer text)
 RETURNS boolean LANGUAGE sql STABLE SECURITY INVOKER AS $archive_visibility$
 SELECT EXISTS (
  SELECT 1 FROM native_group_archive_audience a
  JOIN native_group_archive_scope s ON s.room_id=a.room_id AND s.sealed_at IS NOT NULL
  JOIN rooms r ON r.id=s.room_id AND r.retired_at IS NULL AND r.group_name IS NOT NULL
  JOIN native_group_members g ON g.room_id=a.room_id AND g.account_id=a.account_id
   AND g.left_at IS NULL AND g.joined_at=a.admission_joined_at
  WHERE a.room_id=target_room AND a.account_id=viewer
   AND NOT EXISTS(SELECT 1 FROM native_notebooks n WHERE n.room_id=r.id)
   AND NOT EXISTS(SELECT 1 FROM native_channel_rooms c WHERE c.room_id=r.id)
   AND NOT EXISTS(SELECT 1 FROM native_group_members peer JOIN blocks b
    ON (b.blocker=viewer AND b.blocked=peer.account_id) OR (b.blocked=viewer AND b.blocker=peer.account_id)
    WHERE peer.room_id=r.id)
 );
$archive_visibility$;
COMMIT;

-- The archive remains separate from normal chat, attachments, search, push,
-- receipts and exports. It has no automatic population or activation.
BEGIN;
CREATE INDEX IF NOT EXISTS native_group_archive_audience_account_idx
 ON native_group_archive_audience(account_id,room_id);

CREATE OR REPLACE FUNCTION anuxeve_fence_group_archive_owner() RETURNS trigger LANGUAGE plpgsql AS $archive_owner$
DECLARE owner_key text;
BEGIN
 IF TG_TABLE_NAME='native_group_archive_audience' THEN
  owner_key:=NEW.account_id;
 ELSE
  owner_key:=NEW.sender_id;
 END IF;
 PERFORM 1 FROM accounts WHERE id=owner_key FOR UPDATE;
 IF NOT FOUND OR anuxeve_account_erasure_in_progress(owner_key) THEN
  RAISE EXCEPTION 'archive owner unavailable';
 END IF;
 RETURN NEW;
END $archive_owner$;
DROP TRIGGER IF EXISTS anuxeve_fence_group_archive_owner ON native_group_archive_audience;
CREATE TRIGGER anuxeve_fence_group_archive_owner BEFORE INSERT ON native_group_archive_audience
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_group_archive_owner();
CREATE TABLE IF NOT EXISTS native_group_archive_text (
 room_id text NOT NULL,
 source_order integer NOT NULL CHECK(source_order BETWEEN 1 AND 100000),
 message_id text NOT NULL UNIQUE CHECK(message_id ~ '^[0-9a-f]{32}$'),
 sender_id text NOT NULL,
 created_at timestamptz NOT NULL CHECK(isfinite(created_at)),
 retained_until timestamptz NOT NULL CHECK(isfinite(retained_until) AND retained_until>created_at),
 body text NOT NULL CHECK(char_length(body) BETWEEN 1 AND 8000 AND octet_length(body)<=32000),
 PRIMARY KEY(room_id,source_order),
 FOREIGN KEY(room_id,sender_id) REFERENCES native_group_archive_audience(room_id,account_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS native_group_archive_text_sender_idx ON native_group_archive_text(sender_id,room_id);
CREATE INDEX IF NOT EXISTS native_group_archive_text_retention_idx ON native_group_archive_text(retained_until,room_id,source_order);

CREATE OR REPLACE FUNCTION anuxeve_guard_group_archive_text() RETURNS trigger LANGUAGE plpgsql AS $archive_text$
DECLARE sealed timestamptz;
BEGIN
 IF TG_OP='UPDATE' THEN
  RAISE EXCEPTION 'archived group text may not be rewritten';
 END IF;
 SELECT sealed_at INTO sealed FROM native_group_archive_scope WHERE room_id=NEW.room_id FOR UPDATE;
 IF NOT FOUND OR sealed IS NOT NULL THEN
  RAISE EXCEPTION 'archive scope is not open for staging';
 END IF;
 RETURN NEW;
END $archive_text$;
DROP TRIGGER IF EXISTS anuxeve_guard_group_archive_text ON native_group_archive_text;
CREATE TRIGGER anuxeve_guard_group_archive_text BEFORE INSERT OR UPDATE ON native_group_archive_text
 FOR EACH ROW EXECUTE FUNCTION anuxeve_guard_group_archive_text();
DROP TRIGGER IF EXISTS anuxeve_fence_group_archive_owner ON native_group_archive_text;
CREATE TRIGGER anuxeve_fence_group_archive_owner BEFORE INSERT ON native_group_archive_text
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_group_archive_owner();

CREATE TABLE IF NOT EXISTS update_topics (
 slug text PRIMARY KEY CHECK(slug ~ '^[a-z0-9-]{1,48}$'),
 label text NOT NULL,
 enabled boolean NOT NULL DEFAULT true
);
INSERT INTO update_topics(slug,label) VALUES
 ('art-design','Art & design'),('technology','Technology'),('music','Music'),
 ('photography','Photography'),('science','Science'),('books','Books'),
 ('food','Food'),('sports','Sports'),('travel','Travel'),('city-life','City life')
 ON CONFLICT DO NOTHING;
CREATE TABLE IF NOT EXISTS update_interests (
 viewer_id text REFERENCES accounts(id) ON DELETE CASCADE,
 topic text REFERENCES update_topics(slug),
 PRIMARY KEY(viewer_id,topic)
);
CREATE TABLE IF NOT EXISTS update_follows (
 viewer_id text REFERENCES accounts(id) ON DELETE CASCADE,
 author_id text REFERENCES accounts(id) ON DELETE CASCADE,
 PRIMARY KEY(viewer_id,author_id), CHECK(viewer_id<>author_id)
);
CREATE TABLE IF NOT EXISTS update_posts (
 id text PRIMARY KEY,
 seq bigint GENERATED ALWAYS AS IDENTITY UNIQUE,
 author_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 audience text NOT NULL CHECK(audience IN ('public','connections')),
 kind text NOT NULL CHECK(kind IN ('post','reply','quote','repost')),
 parent_id text REFERENCES update_posts(id) ON DELETE CASCADE,
 original_id text REFERENCES update_posts(id) ON DELETE SET NULL,
 body text NOT NULL CHECK(char_length(body)<=5000),
 client_id text NOT NULL,
 intent_hash text NOT NULL,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 deleted_at timestamptz,
 held_at timestamptz,
 UNIQUE(author_id,client_id),
 CHECK((kind='reply')=(parent_id IS NOT NULL)),
 CHECK(kind IN ('quote','repost') OR original_id IS NULL)
);
-- A mobile publication UUID has one terminal decision per account. A unique row
-- fences even a delayed older writer whose session began before the cancellation.
CREATE TABLE IF NOT EXISTS update_publication_operations(
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 client_id text NOT NULL CHECK(client_id ~ '^[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$'),
 state text NOT NULL CHECK(state IN ('committed','cancelled')),
 settled_at timestamptz NOT NULL DEFAULT clock_timestamp(),PRIMARY KEY(owner_id,client_id)
);
CREATE INDEX IF NOT EXISTS update_publication_cancel_rate_idx ON update_publication_operations(owner_id,settled_at) WHERE state='cancelled';
CREATE OR REPLACE FUNCTION update_guard_publication_decision() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.client_id !~ '^[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$' THEN RETURN NEW; END IF;
 PERFORM 1 FROM accounts WHERE id=NEW.author_id FOR UPDATE;
 INSERT INTO update_publication_operations(owner_id,client_id,state) VALUES(NEW.author_id,NEW.client_id,'committed')
 ON CONFLICT(owner_id,client_id) DO NOTHING;
 IF NOT FOUND THEN
  IF EXISTS(SELECT 1 FROM update_publication_operations WHERE owner_id=NEW.author_id AND client_id=NEW.client_id AND state='cancelled') THEN
   RAISE EXCEPTION USING ERRCODE='PU001',MESSAGE='Publication cancelled';
  END IF;
  RAISE unique_violation USING MESSAGE='Publication identity already settled';
 END IF;
 RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS update_guard_publication_decision ON update_posts;
CREATE TRIGGER update_guard_publication_decision BEFORE INSERT ON update_posts FOR EACH ROW EXECUTE FUNCTION update_guard_publication_decision();
ALTER TABLE update_posts ADD COLUMN IF NOT EXISTS edit_revision bigint NOT NULL DEFAULT 0 CHECK(edit_revision>=0);
ALTER TABLE update_posts ADD COLUMN IF NOT EXISTS edited_at timestamptz;
CREATE INDEX IF NOT EXISTS update_posts_author_timeline ON update_posts(author_id,seq DESC) WHERE deleted_at IS NULL AND held_at IS NULL AND kind<>'reply';
CREATE INDEX IF NOT EXISTS update_posts_author_reply_timeline ON update_posts(author_id,seq DESC)
 WHERE deleted_at IS NULL AND held_at IS NULL AND kind='reply';
CREATE INDEX IF NOT EXISTS update_posts_timeline ON update_posts(seq DESC) WHERE deleted_at IS NULL AND held_at IS NULL AND kind<>'reply';
CREATE INDEX IF NOT EXISTS update_posts_public_timeline ON update_posts(seq DESC) WHERE deleted_at IS NULL AND held_at IS NULL AND kind<>'reply' AND audience='public';
CREATE INDEX IF NOT EXISTS update_posts_thread ON update_posts(parent_id,seq DESC);
CREATE INDEX IF NOT EXISTS update_posts_original ON update_posts(original_id);
CREATE TABLE IF NOT EXISTS update_account_activity (
 event_post_id text PRIMARY KEY REFERENCES update_posts(id) ON DELETE CASCADE,
 subject_post_id text NOT NULL REFERENCES update_posts(id) ON DELETE CASCADE,
 -- Recipient is the immutable author of the subject; cascading through the
 -- subject avoids acquiring another account row during post publication.
 recipient_id text NOT NULL,
 seq bigint GENERATED ALWAYS AS IDENTITY UNIQUE,
 kind text NOT NULL CHECK(kind IN ('reply','quote','repost')),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 read_at timestamptz,
 CHECK(event_post_id<>subject_post_id)
);
CREATE INDEX IF NOT EXISTS update_account_activity_recipient ON update_account_activity(recipient_id,seq DESC);
CREATE INDEX IF NOT EXISTS update_account_activity_unread ON update_account_activity(recipient_id,seq DESC) WHERE read_at IS NULL;
CREATE INDEX IF NOT EXISTS update_account_activity_subject ON update_account_activity(subject_post_id);
CREATE INDEX IF NOT EXISTS update_account_activity_expiry ON update_account_activity(created_at,event_post_id);
CREATE UNIQUE INDEX IF NOT EXISTS update_posts_unique_repost ON update_posts(author_id,original_id) WHERE kind='repost' AND deleted_at IS NULL;
CREATE TABLE IF NOT EXISTS update_post_topics (
 post_id text REFERENCES update_posts(id) ON DELETE CASCADE,
 topic text REFERENCES update_topics(slug), PRIMARY KEY(post_id,topic)
);
CREATE INDEX IF NOT EXISTS update_post_topics_retrieval ON update_post_topics(topic,post_id);
CREATE TABLE IF NOT EXISTS update_media (
 id text PRIMARY KEY,
 owner_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 post_id text REFERENCES update_posts(id) ON DELETE CASCADE,
 ordinal smallint CHECK(ordinal BETWEEN 0 AND 7),
 description text NOT NULL DEFAULT '' CHECK(char_length(description)<=1000),
 client_id text NOT NULL,
 input_digest text NOT NULL,
 mime text NOT NULL CHECK(mime IN ('image/png','image/jpeg','video/mp4')),
 data bytea NOT NULL CHECK(octet_length(data) BETWEEN 1 AND 12582912),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 UNIQUE(owner_id,client_id), UNIQUE(post_id,ordinal), CHECK((post_id IS NULL)=(ordinal IS NULL))
);
CREATE INDEX IF NOT EXISTS update_media_pending ON update_media(owner_id,created_at) WHERE post_id IS NULL;
CREATE TABLE IF NOT EXISTS update_signals (
 viewer_id text REFERENCES accounts(id) ON DELETE CASCADE,
 post_id text REFERENCES update_posts(id) ON DELETE CASCADE,
 kind text CHECK(kind IN ('nod','save','hide','not-interested')),
 changed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(viewer_id,post_id,kind)
);
CREATE INDEX IF NOT EXISTS update_signals_affinity ON update_signals(viewer_id,changed_at DESC);
CREATE TABLE IF NOT EXISTS update_mutes (
 viewer_id text REFERENCES accounts(id) ON DELETE CASCADE,
 author_id text REFERENCES accounts(id) ON DELETE CASCADE,
 PRIMARY KEY(viewer_id,author_id), CHECK(viewer_id<>author_id)
);
CREATE TABLE IF NOT EXISTS update_reports (
 reporter_id text REFERENCES accounts(id) ON DELETE CASCADE,
 post_id text REFERENCES update_posts(id) ON DELETE CASCADE,
 reason text NOT NULL CHECK(reason IN ('spam','harassment','inappropriate','scam','other')),
 details text NOT NULL CHECK(char_length(details)<=500),
 submitted_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 reviewed_at timestamptz,
 PRIMARY KEY(reporter_id,post_id)
);
CREATE INDEX IF NOT EXISTS update_reports_queue ON update_reports(submitted_at) WHERE reviewed_at IS NULL;
CREATE TABLE IF NOT EXISTS update_feed_pages (
 id text PRIMARY KEY,
 viewer_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 ids text[] NOT NULL CHECK(cardinality(ids)<=300),
 expires_at timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS update_feed_pages_expiry ON update_feed_pages(expires_at);
CREATE INDEX IF NOT EXISTS update_feed_pages_viewer ON update_feed_pages(viewer_id,expires_at);
CREATE INDEX IF NOT EXISTS update_media_pending_expiry ON update_media(created_at,id) WHERE post_id IS NULL;
CREATE INDEX IF NOT EXISTS update_posts_recent_author ON update_posts(author_id,created_at DESC);
CREATE TABLE IF NOT EXISTS update_drafts (
 owner_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 revision bigint NOT NULL CHECK(revision>0),
 payload jsonb,
 changed_at timestamptz NOT NULL DEFAULT now()
);
-- This predicate is deliberately shared by feeds, replies, originals, and byte access.
CREATE OR REPLACE FUNCTION update_author_audience(viewer text, author text, audience text)
RETURNS boolean LANGUAGE sql STABLE AS $$
 SELECT NOT EXISTS (SELECT 1 FROM native_account_deletion_requests d WHERE d.owner_id=author AND d.processing_started_at IS NOT NULL)
 AND (viewer=author OR (
 NOT EXISTS (SELECT 1 FROM blocks WHERE (blocker=viewer AND blocked=author) OR (blocker=author AND blocked=viewer))
 AND ((audience='public' AND EXISTS(SELECT 1 FROM accounts WHERE id=author AND NOT private_account))
 OR EXISTS(SELECT 1 FROM connections WHERE low_id=least(viewer COLLATE "C",author COLLATE "C")
  AND high_id=greatest(viewer COLLATE "C",author COLLATE "C") AND state='accepted'))))
$$;
CREATE OR REPLACE FUNCTION update_visible(viewer text, target text)
RETURNS boolean LANGUAGE sql STABLE AS $$
 WITH RECURSIVE lineage AS (
  SELECT id,parent_id,author_id,audience,deleted_at,held_at,0 depth FROM update_posts WHERE id=target
  UNION ALL SELECT p.id,p.parent_id,p.author_id,p.audience,p.deleted_at,p.held_at,l.depth+1
   FROM update_posts p JOIN lineage l ON p.id=l.parent_id WHERE l.depth<8
 )
 SELECT coalesce(bool_and(deleted_at IS NULL AND held_at IS NULL
  AND (depth<8 OR parent_id IS NULL) AND update_author_audience(viewer,author_id,audience)),false) FROM lineage
$$;

ALTER TABLE update_reports ADD COLUMN IF NOT EXISTS report_version bigint GENERATED ALWAYS AS IDENTITY;
CREATE UNIQUE INDEX IF NOT EXISTS update_reports_review_version ON update_reports(report_version);
CREATE INDEX IF NOT EXISTS update_reports_post_review ON update_reports(post_id,report_version DESC);
CREATE INDEX IF NOT EXISTS update_reports_owner_history ON update_reports(reporter_id,submitted_at DESC,post_id COLLATE "C" DESC);
CREATE TABLE IF NOT EXISTS update_review_audit (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 post_id text NOT NULL REFERENCES update_posts(id) ON DELETE CASCADE,
 actor text NOT NULL,
 database_role text NOT NULL,
 decision text NOT NULL CHECK(decision IN ('hold','restore','dismiss')),
 reason text NOT NULL CHECK(char_length(reason) BETWEEN 1 AND 500),
 latest_report text,
 reviewed_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS update_review_audit_scope ON update_review_audit(post_id,id DESC);
CREATE INDEX IF NOT EXISTS update_review_audit_hold_scope ON update_review_audit(post_id,id) WHERE decision='hold';
CREATE INDEX IF NOT EXISTS update_review_audit_restore_scope ON update_review_audit(post_id,id DESC) WHERE decision='restore';
CREATE INDEX IF NOT EXISTS update_posts_held_author ON update_posts(author_id,seq DESC)
 WHERE held_at IS NOT NULL AND deleted_at IS NULL;
CREATE TABLE IF NOT EXISTS update_moderation_appeals (
 hold_id bigint PRIMARY KEY REFERENCES update_review_audit(id) ON DELETE CASCADE,
 post_id text NOT NULL REFERENCES update_posts(id) ON DELETE CASCADE,
 statement text NOT NULL CHECK(char_length(statement) BETWEEN 1 AND 1000),
 status text NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','accepted','denied','closed')),
 submitted_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 resolved_at timestamptz,
 resolved_actor text CHECK(char_length(resolved_actor) BETWEEN 1 AND 128),
 resolved_role text,
 resolution_reason text CHECK(char_length(resolution_reason) BETWEEN 1 AND 500),
 CHECK((status='pending')=(resolved_at IS NULL)),
 CHECK(((status IN ('accepted','denied')) AND resolved_actor IS NOT NULL AND resolved_role IS NOT NULL AND resolution_reason IS NOT NULL)
  OR ((status IN ('pending','closed')) AND resolved_actor IS NULL AND resolved_role IS NULL AND resolution_reason IS NULL))
);
CREATE INDEX IF NOT EXISTS update_moderation_appeals_post ON update_moderation_appeals(post_id,hold_id);
CREATE INDEX IF NOT EXISTS update_moderation_appeals_pending ON update_moderation_appeals(hold_id) WHERE status='pending';

-- The post row is the common lock for review, appeal and deletion. A post
-- deletion must not leave the author's appeal statement behind.
CREATE OR REPLACE FUNCTION update_close_moderation_appeals() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF OLD.deleted_at IS NULL AND NEW.deleted_at IS NOT NULL THEN
  DELETE FROM update_moderation_appeals WHERE post_id=NEW.id;
 ELSIF OLD.held_at IS NOT NULL AND NEW.held_at IS NULL THEN
  UPDATE update_moderation_appeals SET status='closed',resolved_at=clock_timestamp()
  WHERE post_id=NEW.id AND status='pending';
 END IF;
 RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS update_close_moderation_appeals ON update_posts;
CREATE TRIGGER update_close_moderation_appeals AFTER UPDATE OF held_at,deleted_at ON update_posts
 FOR EACH ROW WHEN (OLD.held_at IS DISTINCT FROM NEW.held_at OR OLD.deleted_at IS DISTINCT FROM NEW.deleted_at)
 EXECUTE FUNCTION update_close_moderation_appeals();
ALTER TABLE update_posts ADD COLUMN IF NOT EXISTS language text
 CHECK(language IS NULL OR language ~ '^[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}$');
CREATE TABLE IF NOT EXISTS update_feed_preferences (
 viewer_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 languages text[] NOT NULL DEFAULT ARRAY[]::text[] CHECK(cardinality(languages)<=8),
 learn_from_activity boolean NOT NULL DEFAULT true,
 learning_reset_at timestamptz NOT NULL DEFAULT '-infinity'
);
ALTER TABLE update_signals ADD COLUMN IF NOT EXISTS learning_eligible boolean NOT NULL DEFAULT true;
ALTER TABLE update_media ADD COLUMN IF NOT EXISTS photo_signature_v1 bytea
 CHECK(photo_signature_v1 IS NULL OR (mime IN ('image/jpeg','image/png') AND octet_length(photo_signature_v1)=21));
ALTER TABLE update_media ADD COLUMN IF NOT EXISTS photo_signature_v2 bytea
 CHECK(photo_signature_v2 IS NULL OR (mime IN ('image/jpeg','image/png') AND octet_length(photo_signature_v2)=21));
ALTER TABLE update_media ADD COLUMN IF NOT EXISTS photo_signature_v3 bytea
 CHECK(photo_signature_v3 IS NULL OR (mime IN ('image/jpeg','image/png') AND octet_length(photo_signature_v3)=37));
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS updates_photo_epoch bigint NOT NULL DEFAULT 0;
ALTER TABLE update_media ADD COLUMN IF NOT EXISTS photo_signature_epoch bigint;

CREATE TABLE IF NOT EXISTS update_photo_cleanup_jobs (
 owner_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 withdrawn_before_epoch bigint NOT NULL CHECK(withdrawn_before_epoch>0),
 queued_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS update_photo_cleanup_jobs_queue ON update_photo_cleanup_jobs(queued_at,owner_id);
CREATE INDEX IF NOT EXISTS update_media_withdrawn_photo_epoch ON update_media(owner_id,photo_signature_epoch,id)
 WHERE post_id IS NOT NULL AND photo_signature_epoch IS NOT NULL;
CREATE INDEX IF NOT EXISTS update_media_unstamped_photo_signature ON update_media(id)
 WHERE post_id IS NOT NULL AND photo_signature_epoch IS NULL AND
 (photo_signature_v1 IS NOT NULL OR photo_signature_v2 IS NOT NULL OR photo_signature_v3 IS NOT NULL);

-- Withdraw old signatures immediately without scanning or locking an author's posts.
CREATE OR REPLACE FUNCTION update_advance_photo_privacy_epoch() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 NEW.updates_photo_epoch := OLD.updates_photo_epoch + 1;
 INSERT INTO update_photo_cleanup_jobs(owner_id,withdrawn_before_epoch)
 VALUES(OLD.id,NEW.updates_photo_epoch)
 ON CONFLICT(owner_id) DO UPDATE
 SET withdrawn_before_epoch=excluded.withdrawn_before_epoch, queued_at=clock_timestamp();
 RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS update_account_photo_privacy_epoch ON accounts;
CREATE TRIGGER update_account_photo_privacy_epoch
 BEFORE UPDATE OF private_account ON accounts
 FOR EACH ROW WHEN (NOT OLD.private_account AND NEW.private_account)
 EXECUTE FUNCTION update_advance_photo_privacy_epoch();

-- Pending images may carry a fingerprint while their audience is unknown.
-- On publication, retain it only for an eligible original with one attachment.
CREATE OR REPLACE FUNCTION update_prune_nonpublic_photo_signature() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE publication_epoch bigint;
BEGIN
 SELECT a.updates_photo_epoch INTO publication_epoch
 FROM update_posts p JOIN accounts a ON a.id=p.author_id
 WHERE p.id=NEW.post_id AND p.kind='post' AND p.audience='public'
  AND p.deleted_at IS NULL AND p.held_at IS NULL AND NOT a.private_account
  AND NOT EXISTS (SELECT 1 FROM update_media sibling WHERE sibling.post_id=p.id AND sibling.id<>NEW.id)
 -- Serialize the stamp with a privacy transition so cleanup cannot pass a late stamp.
 FOR SHARE OF a;

 UPDATE update_media SET photo_signature_v1=NULL,photo_signature_v2=NULL,
  photo_signature_v3=CASE WHEN publication_epoch IS NOT NULL THEN photo_signature_v3 END,
  photo_signature_epoch=CASE WHEN photo_signature_v3 IS NOT NULL THEN publication_epoch END
 WHERE id=NEW.id AND post_id=NEW.post_id;
 RETURN NULL;
END;
$$;
DROP TRIGGER IF EXISTS update_media_prune_nonpublic_photo_signature ON update_media;
CREATE CONSTRAINT TRIGGER update_media_prune_nonpublic_photo_signature
 AFTER UPDATE OF post_id ON update_media DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW WHEN (NEW.post_id IS NOT NULL AND (NEW.photo_signature_v1 IS NOT NULL
  OR NEW.photo_signature_v2 IS NOT NULL OR NEW.photo_signature_v3 IS NOT NULL))
 EXECUTE FUNCTION update_prune_nonpublic_photo_signature();

-- Ranking excludes these values before cleanup runs. Clear only internal metadata.
CREATE OR REPLACE FUNCTION update_clear_withdrawn_photo_signatures() RETURNS void LANGUAGE plpgsql AS $$
DECLARE job update_photo_cleanup_jobs%ROWTYPE;
BEGIN
 SELECT * INTO job FROM update_photo_cleanup_jobs
 ORDER BY queued_at,owner_id LIMIT 1 FOR UPDATE SKIP LOCKED;
 IF FOUND THEN
  WITH picked AS (
   SELECT id FROM update_media
   WHERE owner_id=job.owner_id AND post_id IS NOT NULL AND photo_signature_epoch IS NOT NULL
    AND photo_signature_epoch<job.withdrawn_before_epoch
   ORDER BY photo_signature_epoch,id LIMIT 128 FOR UPDATE SKIP LOCKED
  )
  UPDATE update_media m SET photo_signature_v1=NULL,photo_signature_v2=NULL,
   photo_signature_v3=NULL,photo_signature_epoch=NULL
  FROM picked WHERE m.id=picked.id;

  -- A skipped row can still need cleanup. Rotate unfinished work to the back.
  IF EXISTS (
   SELECT 1 FROM update_media
   WHERE owner_id=job.owner_id AND post_id IS NOT NULL AND photo_signature_epoch IS NOT NULL
    AND photo_signature_epoch<job.withdrawn_before_epoch
  ) THEN
   UPDATE update_photo_cleanup_jobs SET queued_at=clock_timestamp() WHERE owner_id=job.owner_id;
  ELSE
   DELETE FROM update_photo_cleanup_jobs WHERE owner_id=job.owner_id;
  END IF;
 END IF;

 -- Publications from before the epoch guard were never stamped. Do not touch
 -- pending uploads: their publication trigger will decide whether to retain them.
 WITH legacy AS (
  SELECT id FROM update_media
  WHERE post_id IS NOT NULL AND photo_signature_epoch IS NULL AND
   (photo_signature_v1 IS NOT NULL OR photo_signature_v2 IS NOT NULL OR photo_signature_v3 IS NOT NULL)
  ORDER BY id LIMIT 64 FOR UPDATE SKIP LOCKED
 )
 UPDATE update_media m SET photo_signature_v1=NULL,photo_signature_v2=NULL,photo_signature_v3=NULL
 FROM legacy WHERE m.id=legacy.id;
END;
$$;

ALTER TABLE update_media ADD COLUMN IF NOT EXISTS poster bytea CHECK(octet_length(poster) BETWEEN 1 AND 262144);
ALTER TABLE update_media ADD COLUMN IF NOT EXISTS duration_ms integer CHECK(duration_ms BETWEEN 1 AND 45250);
ALTER TABLE update_feed_pages ADD COLUMN IF NOT EXISTS rank_version text NOT NULL DEFAULT 'rules-v1';
CREATE INDEX IF NOT EXISTS update_follows_author_reach ON update_follows(author_id,viewer_id);
-- The public discovery corpus is separate from the source-of-truth post tables.
-- It has no audience grants, and every candidate is re-authorized before serving.
CREATE TABLE IF NOT EXISTS update_discovery_docs (
 post_id text PRIMARY KEY REFERENCES update_posts(id) ON DELETE CASCADE,
 author_id text NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
 seq bigint NOT NULL,
 language text,
 published_at timestamptz NOT NULL,
 document text NOT NULL CHECK(char_length(document)<=9000),
 terms tsvector GENERATED ALWAYS AS (to_tsvector('simple',document)) STORED,
 vector real[],
 model text,
 embedded_at timestamptz,
 CHECK((vector IS NULL)=(model IS NULL)),
 CHECK(vector IS NULL OR (array_ndims(vector)=1 AND cardinality(vector)=384))
);
CREATE INDEX IF NOT EXISTS update_discovery_docs_author ON update_discovery_docs(author_id);
CREATE INDEX IF NOT EXISTS update_discovery_docs_terms ON update_discovery_docs USING gin(terms);
CREATE INDEX IF NOT EXISTS update_discovery_docs_recent ON update_discovery_docs(seq DESC);
CREATE INDEX IF NOT EXISTS update_discovery_docs_model ON update_discovery_docs(model,seq DESC) WHERE vector IS NOT NULL;
CREATE TABLE IF NOT EXISTS update_topic_aliases(
 topic text REFERENCES update_topics(slug),
 term text CHECK(char_length(term) BETWEEN 2 AND 96),
 PRIMARY KEY(topic,term)
);
INSERT INTO update_topic_aliases(topic,term) VALUES
 ('photography','film photography'),('photography','camera'),('photography','darkroom'),('photography','ফটোগ্রাফি'),('photography','ছবি তোলা'),
 ('art-design','typography'),('art-design','illustration'),('art-design','graphic design'),('art-design','চিত্রকলা'),('art-design','নকশা'),
 ('technology','software'),('technology','programming'),('technology','কম্পিউটার'),('technology','প্রযুক্তি'),
 ('science','physics'),('science','biology'),('science','বিজ্ঞান'),('science','পদার্থবিজ্ঞান'),
 ('music','song'),('music','concert'),('music','সংগীত'),('music','গান'),
 ('books','novel'),('books','book'),('books','বই'),('books','উপন্যাস'),
 ('food','recipe'),('food','cooking'),('food','রান্না'),('food','খাবার'),
 ('sports','cricket'),('sports','football'),('sports','ক্রিকেট'),('sports','ফুটবল'),
 ('travel','travel'),('travel','journey'),('travel','ভ্রমণ'),('travel','ভ্রমণকাহিনি'),
 ('city-life','street life'),('city-life','neighbourhood'),('city-life','নগরজীবন'),('city-life','শহর')
ON CONFLICT DO NOTHING;
CREATE TABLE IF NOT EXISTS update_topic_vectors(
 topic text REFERENCES update_topics(slug) ON DELETE CASCADE,
 model text,
 vector real[] NOT NULL CHECK(array_ndims(vector)=1 AND cardinality(vector)=384),
 PRIMARY KEY(topic,model)
);

CREATE OR REPLACE FUNCTION update_refresh_discovery(target text)
RETURNS void LANGUAGE plpgsql AS $update_index$
DECLARE source record;
 subject text;
BEGIN
 SELECT a.id INTO subject FROM accounts a JOIN update_posts p ON p.author_id=a.id WHERE p.id=target FOR SHARE OF a;
 SELECT p.id,p.author_id,p.seq,p.language,p.created_at,
   left(concat_ws(' ',p.body,(SELECT string_agg(m.description,' ' ORDER BY m.ordinal) FROM update_media m WHERE m.post_id=p.id)),9000) AS document
 INTO source
 FROM update_posts p JOIN accounts a ON a.id=p.author_id
 WHERE p.id=target AND p.kind IN ('post','quote') AND p.audience='public' AND NOT a.private_account
   AND p.deleted_at IS NULL AND p.held_at IS NULL
   AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests d WHERE d.owner_id=p.author_id AND d.processing_started_at IS NOT NULL)
 FOR SHARE OF p;
 IF NOT FOUND OR btrim(source.document)='' THEN
  DELETE FROM update_discovery_docs WHERE post_id=target;
  RETURN;
 END IF;
 INSERT INTO update_discovery_docs(post_id,author_id,seq,language,published_at,document)
 VALUES(source.id,source.author_id,source.seq,source.language,source.created_at,source.document)
 ON CONFLICT(post_id) DO UPDATE SET document=excluded.document,language=excluded.language,
 vector=CASE WHEN update_discovery_docs.document=excluded.document THEN update_discovery_docs.vector END,
 model=CASE WHEN update_discovery_docs.document=excluded.document THEN update_discovery_docs.model END,
 embedded_at=CASE WHEN update_discovery_docs.document=excluded.document THEN update_discovery_docs.embedded_at END
 WHERE (update_discovery_docs.document,update_discovery_docs.language) IS DISTINCT FROM (excluded.document,excluded.language);
END $update_index$;
CREATE OR REPLACE FUNCTION update_index_post_change()
RETURNS trigger LANGUAGE plpgsql AS $update_index$
BEGIN
 -- Write paths already hold the required account/post locks. Changes that revoke
 -- eligibility withdraw the index entry immediately in the same transaction.
 IF NEW.deleted_at IS NOT NULL OR NEW.held_at IS NOT NULL OR NEW.audience<>'public' THEN
  DELETE FROM update_discovery_docs WHERE post_id=NEW.id;
 END IF;
 RETURN NULL;
END $update_index$;
DROP TRIGGER IF EXISTS update_index_post_change ON update_posts;
CREATE TRIGGER update_index_post_change AFTER UPDATE OF audience,deleted_at,held_at ON update_posts
 FOR EACH ROW EXECUTE FUNCTION update_index_post_change();
CREATE OR REPLACE FUNCTION update_index_account_change()
RETURNS trigger LANGUAGE plpgsql AS $update_index$
BEGIN
 IF NEW.private_account THEN DELETE FROM update_discovery_docs WHERE author_id=NEW.id; END IF;
 RETURN NULL;
END $update_index$;
DROP TRIGGER IF EXISTS update_index_account_change ON accounts;
CREATE TRIGGER update_index_account_change AFTER UPDATE OF private_account ON accounts
 FOR EACH ROW WHEN (OLD.private_account IS DISTINCT FROM NEW.private_account)
 EXECUTE FUNCTION update_index_account_change();

ALTER TABLE update_feed_preferences ADD COLUMN IF NOT EXISTS rank_revision bigint NOT NULL DEFAULT 0;
ALTER TABLE update_feed_preferences ADD COLUMN IF NOT EXISTS record_feed_impressions boolean NOT NULL DEFAULT false;
CREATE TABLE IF NOT EXISTS update_feed_impressions (
 viewer_id text REFERENCES accounts(id) ON DELETE CASCADE,
 post_id text REFERENCES update_posts(id) ON DELETE CASCADE,
 snapshot_id text NOT NULL,
 position smallint NOT NULL CHECK(position BETWEEN 1 AND 300),
 rank_version text NOT NULL,
 shown_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(viewer_id,snapshot_id,position)
);
CREATE INDEX IF NOT EXISTS update_feed_impressions_expiry ON update_feed_impressions(shown_at);
CREATE INDEX IF NOT EXISTS update_feed_impressions_attribution ON update_feed_impressions(viewer_id,post_id,shown_at DESC);
CREATE TABLE IF NOT EXISTS update_feed_outcomes(
 viewer_id text NOT NULL,
 snapshot_id text NOT NULL,
 position smallint NOT NULL,
 action text CHECK(action IN ('nod','save','reply','repost','hide','not-interested','report')),
 observed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(viewer_id,snapshot_id,position,action),
 FOREIGN KEY(viewer_id,snapshot_id,position) REFERENCES update_feed_impressions(viewer_id,snapshot_id,position) ON DELETE CASCADE
);
-- Conservative recommendation-only screening. Matching campaigns do not
-- delete posts, block accounts, or change their authoritative audience.
ALTER TABLE update_discovery_docs ADD COLUMN IF NOT EXISTS campaign_key text
 GENERATED ALWAYS AS (CASE WHEN char_length(document)>=80 AND document ~* 'https?://'
  THEN md5(btrim(regexp_replace(lower(document),'[[:space:]]+',' ','g'))) END) STORED;
CREATE INDEX IF NOT EXISTS update_discovery_campaign_recent
 ON update_discovery_docs(campaign_key,published_at DESC) WHERE campaign_key IS NOT NULL;
CREATE OR REPLACE FUNCTION update_recommendation_clear(target text, viewer text)
RETURNS boolean LANGUAGE sql STABLE AS $updates_campaign$
 SELECT NOT EXISTS(
  SELECT 1 FROM update_discovery_docs x WHERE x.post_id=target
   AND x.campaign_key IS NOT NULL AND x.published_at>now()-interval '30 minutes' AND (
    SELECT count(DISTINCT candidate.author_id) FROM (
      SELECT d.author_id FROM update_discovery_docs d JOIN accounts a ON a.id=d.author_id AND NOT a.private_account
       JOIN update_posts p ON p.id=d.post_id AND p.audience='public' AND p.held_at IS NULL AND p.deleted_at IS NULL
      WHERE d.campaign_key=x.campaign_key AND d.published_at>now()-interval '30 minutes'
       AND update_visible(viewer,d.post_id) ORDER BY d.published_at DESC,d.post_id LIMIT 80
    ) candidate
   )>=4
 )
$updates_campaign$;
ALTER TABLE update_follows ADD COLUMN IF NOT EXISTS followed_at timestamptz NOT NULL DEFAULT clock_timestamp();
CREATE INDEX IF NOT EXISTS update_follows_graph_by_author ON update_follows(author_id,followed_at DESC,viewer_id);
CREATE INDEX IF NOT EXISTS update_follows_graph_by_viewer ON update_follows(viewer_id,followed_at DESC,author_id);
ALTER TABLE update_feed_preferences ADD COLUMN IF NOT EXISTS share_public_follow_graph boolean NOT NULL DEFAULT false;
CREATE OR REPLACE FUNCTION update_index_account_change()
RETURNS trigger LANGUAGE plpgsql AS $update_index$
BEGIN
 IF NEW.private_account THEN
  DELETE FROM update_discovery_docs WHERE author_id=NEW.id;
  UPDATE update_feed_preferences SET share_public_follow_graph=false,rank_revision=rank_revision+1
   WHERE viewer_id=NEW.id AND share_public_follow_graph;
 END IF;
 RETURN NULL;
END $update_index$;
-- Public semantic processing uses a restart-safe, coalescing work queue.
-- No document text or vectors are duplicated into queue records.
CREATE TABLE IF NOT EXISTS update_embedding_runtime (
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 model text NOT NULL CHECK(model ~ '^[a-zA-Z0-9_-]{1,128}$'),
 activated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE IF NOT EXISTS update_embedding_jobs (
 post_id text PRIMARY KEY REFERENCES update_discovery_docs(post_id) ON DELETE CASCADE,
 enqueued_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 available_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 lease_token text,
 lease_until timestamptz,
 attempts smallint NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 12),
 CHECK((lease_token IS NULL)=(lease_until IS NULL))
);
CREATE INDEX IF NOT EXISTS update_embedding_jobs_ready ON update_embedding_jobs(available_at,post_id);
CREATE TABLE IF NOT EXISTS update_embedding_repair (
 model text PRIMARY KEY,
 next_before bigint NOT NULL,
 done boolean NOT NULL DEFAULT false
);
CREATE OR REPLACE FUNCTION update_enqueue_embedding()
RETURNS trigger LANGUAGE plpgsql AS $updates_queue$
BEGIN
 IF TG_OP='UPDATE' THEN
  IF OLD.document IS NOT DISTINCT FROM NEW.document THEN RETURN NULL; END IF;
 END IF;
 INSERT INTO update_embedding_jobs(post_id) VALUES(NEW.post_id)
 ON CONFLICT(post_id) DO UPDATE SET enqueued_at=clock_timestamp(),
  available_at=clock_timestamp(),lease_token=NULL,lease_until=NULL,attempts=0;
 RETURN NULL;
END $updates_queue$;
DROP TRIGGER IF EXISTS update_enqueue_embedding ON update_discovery_docs;
CREATE TRIGGER update_enqueue_embedding AFTER INSERT OR UPDATE OF document ON update_discovery_docs
 FOR EACH ROW EXECUTE FUNCTION update_enqueue_embedding();
CREATE OR REPLACE FUNCTION update_reset_embedding_epoch()
RETURNS trigger LANGUAGE plpgsql AS $updates_queue$
BEGIN
 IF TG_OP='UPDATE' THEN
  IF NEW.model=OLD.model THEN RETURN NULL; END IF;
 END IF;
 DELETE FROM update_embedding_repair WHERE model=NEW.model;
 RETURN NULL;
END $updates_queue$;
DROP TRIGGER IF EXISTS update_reset_embedding_epoch ON update_embedding_runtime;
CREATE TRIGGER update_reset_embedding_epoch AFTER INSERT OR UPDATE OF model ON update_embedding_runtime
 FOR EACH ROW EXECUTE FUNCTION update_reset_embedding_epoch();
ALTER TABLE update_feed_pages ADD COLUMN IF NOT EXISTS preference_revision bigint NOT NULL DEFAULT -1;
CREATE INDEX IF NOT EXISTS update_feed_pages_reuse ON update_feed_pages(viewer_id,preference_revision,expires_at DESC);
CREATE TABLE IF NOT EXISTS update_document_jobs (
 post_id text PRIMARY KEY REFERENCES update_posts(id) ON DELETE CASCADE,
 enqueued_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 available_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 lease_token text, lease_until timestamptz,
 attempts smallint NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 10),
 CHECK((lease_token IS NULL)=(lease_until IS NULL))
);
CREATE INDEX IF NOT EXISTS update_document_jobs_ready ON update_document_jobs(available_at,post_id);
CREATE TABLE IF NOT EXISTS update_document_rebuild (
 singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 next_before bigint NOT NULL,
 done boolean NOT NULL DEFAULT false
);
CREATE TABLE IF NOT EXISTS update_document_author_jobs (
 author_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 next_before bigint NOT NULL,
 enqueued_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS update_document_author_jobs_age ON update_document_author_jobs(enqueued_at,author_id);

CREATE OR REPLACE FUNCTION update_index_post_change()
RETURNS trigger LANGUAGE plpgsql AS $updates_lexical$
BEGIN
 IF NEW.deleted_at IS NOT NULL OR NEW.held_at IS NOT NULL OR NEW.audience<>'public'
   OR NEW.kind NOT IN ('post','quote') THEN
  IF TG_OP='UPDATE' THEN
   DELETE FROM update_discovery_docs WHERE post_id=NEW.id;
   DELETE FROM update_document_jobs WHERE post_id=NEW.id;
  END IF;
  RETURN NULL;
 END IF;
 IF TG_OP='UPDATE' THEN
  IF (OLD.body,OLD.language) IS DISTINCT FROM (NEW.body,NEW.language) THEN
   DELETE FROM update_discovery_docs WHERE post_id=NEW.id;
  END IF;
 END IF;
 IF EXISTS(SELECT 1 FROM accounts a WHERE a.id=NEW.author_id AND NOT a.private_account)
   AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests a WHERE a.owner_id=NEW.author_id AND a.processing_started_at IS NOT NULL) THEN
  INSERT INTO update_document_jobs(post_id) VALUES(NEW.id)
   ON CONFLICT(post_id) DO UPDATE SET enqueued_at=clock_timestamp(),available_at=clock_timestamp(),
    lease_token=NULL,lease_until=NULL,attempts=0;
 END IF;
 RETURN NULL;
END $updates_lexical$;
DROP TRIGGER IF EXISTS update_index_post_change ON update_posts;
CREATE TRIGGER update_index_post_change AFTER INSERT OR UPDATE OF audience,deleted_at,held_at,body,language ON update_posts
 FOR EACH ROW EXECUTE FUNCTION update_index_post_change();

CREATE OR REPLACE FUNCTION update_index_account_change()
RETURNS trigger LANGUAGE plpgsql AS $updates_lexical$
BEGIN
 IF NEW.private_account THEN
  DELETE FROM update_discovery_docs WHERE author_id=NEW.id;
  DELETE FROM update_document_author_jobs WHERE author_id=NEW.id;
  UPDATE update_feed_preferences SET share_public_follow_graph=false,rank_revision=rank_revision+1
   WHERE viewer_id=NEW.id AND share_public_follow_graph;
 ELSE
  INSERT INTO update_document_author_jobs(author_id,next_before) VALUES(NEW.id,9223372036854775807)
  ON CONFLICT(author_id) DO UPDATE SET next_before=excluded.next_before,enqueued_at=clock_timestamp();
 END IF;
 RETURN NULL;
END $updates_lexical$;
CREATE OR REPLACE FUNCTION update_withdraw_discovery_on_erasure()
RETURNS trigger LANGUAGE plpgsql AS $updates_lexical$
BEGIN
 IF OLD.processing_started_at IS NULL AND NEW.processing_started_at IS NOT NULL THEN
  DELETE FROM update_discovery_docs WHERE author_id=NEW.owner_id;
  DELETE FROM update_document_author_jobs WHERE author_id=NEW.owner_id;
 END IF;
 RETURN NULL;
END $updates_lexical$;
DROP TRIGGER IF EXISTS update_withdraw_discovery_on_erasure ON native_account_deletion_requests;
CREATE TRIGGER update_withdraw_discovery_on_erasure AFTER UPDATE OF processing_started_at ON native_account_deletion_requests
 FOR EACH ROW EXECUTE FUNCTION update_withdraw_discovery_on_erasure();
CREATE OR REPLACE FUNCTION update_index_description_change()
RETURNS trigger LANGUAGE plpgsql AS $updates_lexical$
DECLARE target text;
BEGIN
 IF TG_OP='DELETE' THEN target:=OLD.post_id; ELSE target:=NEW.post_id; END IF;
 IF target IS NULL THEN RETURN NULL; END IF;
 IF TG_OP='UPDATE' THEN
  IF (OLD.post_id,OLD.description) IS NOT DISTINCT FROM (NEW.post_id,NEW.description) THEN RETURN NULL; END IF;
 END IF;
 IF EXISTS(SELECT 1 FROM update_posts p JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
  WHERE p.id=target AND p.audience='public' AND p.kind IN ('post','quote') AND p.deleted_at IS NULL AND p.held_at IS NULL
   AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests r WHERE r.owner_id=p.author_id AND r.processing_started_at IS NOT NULL)) THEN
  DELETE FROM update_discovery_docs WHERE post_id=target;
  INSERT INTO update_document_jobs(post_id) VALUES(target)
   ON CONFLICT(post_id) DO UPDATE SET enqueued_at=clock_timestamp(),available_at=clock_timestamp(),
    lease_token=NULL,lease_until=NULL,attempts=0;
 END IF;
 RETURN NULL;
END $updates_lexical$;
DROP TRIGGER IF EXISTS update_index_description_change ON update_media;
CREATE TRIGGER update_index_description_change AFTER INSERT OR DELETE OR UPDATE OF description,post_id ON update_media
 FOR EACH ROW EXECUTE FUNCTION update_index_description_change();
CREATE INDEX IF NOT EXISTS update_discovery_publication_age ON update_discovery_docs(published_at,post_id);
COMMIT;

BEGIN;
-- Owner-only private scene slot. There is no audience or profile projection.
CREATE TABLE IF NOT EXISTS native_private_scene_packs(
 account_id text PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE,
 revision bigint NOT NULL CHECK(revision BETWEEN 1 AND 9007199254740991),
 reviewed_revision bigint NOT NULL CHECK(reviewed_revision>=0 AND reviewed_revision=revision-1),
 operation_id text NOT NULL CHECK(operation_id ~ '^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$'),
 mutation_kind text NOT NULL CHECK(mutation_kind IN ('save','delete')),
 recipe bytea,
 digest bytea,
 CHECK((recipe IS NULL)=(digest IS NULL)),
 CHECK((mutation_kind='delete')=(recipe IS NULL)),
 CHECK(recipe IS NULL OR octet_length(recipe) BETWEEN 1 AND 1536),
 CHECK(digest IS NULL OR octet_length(digest)=32)
);

-- This account_id table must not fall through the generic sender_id fence.
-- Reviewed account cleanup deletes the whole row without using this writer.
CREATE OR REPLACE FUNCTION anuxeve_fence_private_scene_pack()
RETURNS trigger LANGUAGE plpgsql AS $pack_fence$
BEGIN
 IF TG_OP='UPDATE' THEN
  IF NEW.account_id IS DISTINCT FROM OLD.account_id THEN
   RAISE EXCEPTION 'Invalid private scene owner' USING ERRCODE='PDE01';
  END IF;
 END IF;
 PERFORM 1 FROM accounts WHERE id=NEW.account_id FOR SHARE;
 IF NOT FOUND OR anuxeve_account_erasure_in_progress(NEW.account_id) THEN
  RAISE EXCEPTION 'Account unavailable' USING ERRCODE='PDE01';
 END IF;
 RETURN NEW;
END $pack_fence$;
DROP TRIGGER IF EXISTS anuxeve_fence_erasing_private_scene_pack ON native_private_scene_packs;
CREATE TRIGGER anuxeve_fence_erasing_private_scene_pack BEFORE INSERT OR UPDATE ON native_private_scene_packs
 FOR EACH ROW EXECUTE FUNCTION anuxeve_fence_private_scene_pack();
COMMIT;
