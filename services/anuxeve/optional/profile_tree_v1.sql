-- Optional, single-transaction v1 migration for reviewed operator use only.
-- NOT embedded in the normal server migrate command. Installs OFF, with no enrollment,
-- no historical data backfill and no guessed season data. A second application fails without changing state.
BEGIN;
SET LOCAL lock_timeout='2s';
SET LOCAL statement_timeout='30s';
CREATE SCHEMA profile_tree_v1;
REVOKE ALL ON SCHEMA profile_tree_v1 FROM PUBLIC;
-- An operator-managed pgcrypto may already exist in a different namespace. Never move or
-- replace it. Bind qualified wrappers to the registered extension namespace at install time.
CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA profile_tree_v1;
DO $ext$
DECLARE ext name;
BEGIN
 SELECT n.nspname INTO STRICT ext FROM pg_catalog.pg_extension e JOIN pg_catalog.pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='pgcrypto';
 EXECUTE format('CREATE FUNCTION profile_tree_v1.keyed_hash(data bytea,key bytea) RETURNS bytea LANGUAGE sql IMMUTABLE STRICT SET search_path=pg_catalog AS %L',
  format('SELECT %I.hmac($1,$2,''sha256'')',ext));
 EXECUTE format('CREATE FUNCTION profile_tree_v1.random_material() RETURNS bytea LANGUAGE sql VOLATILE SET search_path=pg_catalog AS %L',format('SELECT %I.gen_random_bytes(32)',ext));
END $ext$;
CREATE TABLE profile_tree_v1.clock(singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
 contract integer NOT NULL DEFAULT 1 CHECK(contract=1), enabled boolean NOT NULL DEFAULT false,
 gate_generation bigint NOT NULL DEFAULT 0 CHECK(gate_generation>=0), suspended_on integer CHECK(suspended_on>0),
 origin_utc date NOT NULL DEFAULT ((statement_timestamp() AT TIME ZONE 'UTC')::date),
 open_day integer NOT NULL CHECK(open_day>0));
INSERT INTO profile_tree_v1.clock(singleton,open_day) VALUES(true,1);
CREATE FUNCTION profile_tree_v1.today() RETURNS integer LANGUAGE sql STABLE SET search_path=pg_catalog AS $$
 SELECT (statement_timestamp() AT TIME ZONE 'UTC')::date-origin_utc+1 FROM profile_tree_v1.clock WHERE singleton
$$;
-- Shared, explicitly authored seasons, not a hemisphere recommendation or a device location.
CREATE TABLE profile_tree_v1.phenology(day integer PRIMARY KEY CHECK(day>0),season text NOT NULL
 CHECK(season IN ('spring','summer','autumn','winter')));
-- A circuit-breaker pause is unknown observation, not absence. Only pre-existing
-- enrollments that span the pause can be affected; account age, IP and location do not enter it.
CREATE TABLE profile_tree_v1.pause_window(generation bigint PRIMARY KEY CHECK(generation>0),
 first_day integer NOT NULL CHECK(first_day>0),last_day integer NOT NULL CHECK(last_day>=first_day));
CREATE INDEX profile_tree_pause_day_idx ON profile_tree_v1.pause_window(last_day,first_day);
-- Simulation inputs can be entered only for the current day. A closed phenology label is immutable.
CREATE FUNCTION profile_tree_v1.close_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 IF TG_OP='DELETE' OR NEW.origin_utc<>OLD.origin_utc THEN RAISE EXCEPTION 'immutable Tree clock origin'; END IF;
 IF NEW.enabled IS DISTINCT FROM OLD.enabled THEN
   IF NEW.open_day<>OLD.open_day THEN RAISE EXCEPTION 'change Tree permit separately from the calendar'; END IF;
   NEW.gate_generation:=OLD.gate_generation+1;
   IF NEW.enabled THEN
    IF OLD.suspended_on IS NOT NULL THEN
     INSERT INTO profile_tree_v1.pause_window VALUES(NEW.gate_generation,OLD.suspended_on,greatest(OLD.suspended_on,profile_tree_v1.today()));
    END IF;
    NEW.suspended_on:=NULL;
   ELSE NEW.suspended_on:=profile_tree_v1.today(); END IF;
 ELSIF NEW.gate_generation<>OLD.gate_generation OR NEW.suspended_on IS DISTINCT FROM OLD.suspended_on THEN
   RAISE EXCEPTION 'Tree permit history is managed by the gate';
 END IF;
 IF NEW.open_day=OLD.open_day THEN RETURN NEW; END IF;
 IF NEW.open_day<>OLD.open_day+1 OR NEW.open_day>profile_tree_v1.today() OR NOT EXISTS(SELECT 1 FROM profile_tree_v1.phenology WHERE day=OLD.open_day)
    OR NOT EXISTS(SELECT 1 FROM profile_tree_v1.phenology WHERE day=NEW.open_day) THEN
   RAISE EXCEPTION 'invalid Tree calendar transition'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER profile_tree_close_guard BEFORE UPDATE OR DELETE ON profile_tree_v1.clock FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.close_guard();
CREATE FUNCTION profile_tree_v1.season_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE current_day integer;
BEGIN
 SELECT open_day INTO STRICT current_day FROM profile_tree_v1.clock WHERE singleton FOR SHARE;
 IF OLD.day<current_day OR (OLD.day=current_day AND EXISTS(SELECT 1 FROM profile_tree_v1.clock WHERE enabled)) OR (TG_OP='UPDATE' AND NEW.day<>OLD.day) THEN RAISE EXCEPTION 'sealed Tree season'; END IF;
 IF TG_OP='DELETE' THEN RETURN OLD; END IF; RETURN NEW;
END $$;
CREATE TRIGGER profile_tree_season_guard BEFORE UPDATE OR DELETE ON profile_tree_v1.phenology FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.season_guard();
CREATE TABLE profile_tree_v1.scrub_key(singleton boolean PRIMARY KEY CHECK(singleton), material bytea NOT NULL CHECK(octet_length(material)=32));
INSERT INTO profile_tree_v1.scrub_key VALUES(true,profile_tree_v1.random_material());
CREATE FUNCTION profile_tree_v1.scrub_tag(who text) RETURNS bytea LANGUAGE sql STABLE SET search_path=pg_catalog AS $$
 SELECT profile_tree_v1.keyed_hash(convert_to(jsonb_build_array('tree-peer-erasure',who)::text,'UTF8'),material)
 FROM profile_tree_v1.scrub_key WHERE singleton
$$;
-- Enrolling starts at the current calendar day. A false tombstone retains only consent revision,
-- so an old mobile retry cannot replant after withdrawal. Account erasure also removes the tombstone.
CREATE TABLE profile_tree_v1.consent(owner text PRIMARY KEY REFERENCES public.accounts ON DELETE CASCADE,revision bigint NOT NULL CHECK(revision>0),active boolean NOT NULL,
 render_nonce bytea CHECK(octet_length(render_nonce)=32),CHECK(active=(render_nonce IS NOT NULL)));
CREATE VIEW profile_tree_v1.display_grant AS SELECT owner,render_nonce FROM profile_tree_v1.consent WHERE active;
CREATE TABLE profile_tree_v1.stream(owner text PRIMARY KEY REFERENCES profile_tree_v1.consent ON DELETE CASCADE,
 gate_at_planting bigint NOT NULL CHECK(gate_at_planting>=0),
 due_day integer NOT NULL CHECK(due_day>0), retry_after timestamptz NOT NULL DEFAULT '-infinity',
 planted integer NOT NULL CHECK(planted>0),
 secret bytea NOT NULL DEFAULT profile_tree_v1.random_material() CHECK(octet_length(secret)=32));
CREATE INDEX profile_tree_due_idx ON profile_tree_v1.stream(due_day,owner COLLATE "C");
CREATE TABLE profile_tree_v1.input_day(owner text REFERENCES profile_tree_v1.stream ON DELETE CASCADE,
 day integer NOT NULL CHECK(day>0), kind text NOT NULL CHECK(kind IN ('story','friend','message')),
 units smallint NOT NULL CHECK(units BETWEEN 1 AND 8), PRIMARY KEY(owner,day,kind));
-- Only credited identities are retained; there are at most 24 per owner/day. No message body,
-- client-id, room, story title or peer ID is copied. Rotation or erasure requires new enrollment.
CREATE TABLE profile_tree_v1.credited(owner text REFERENCES profile_tree_v1.stream ON DELETE CASCADE,
 kind text NOT NULL CHECK(kind IN('story','friend','message')), marker bytea NOT NULL CHECK(octet_length(marker)=32),
 credited_day integer NOT NULL CHECK(credited_day>0), anchor integer NOT NULL CHECK(anchor BETWEEN 0 AND 383),
 peer_tag bytea CHECK(peer_tag IS NULL OR octet_length(peer_tag)=32),
 CHECK((kind='friend')=(peer_tag IS NOT NULL)), PRIMARY KEY(owner,kind,marker));
CREATE INDEX profile_tree_peer_erase_idx ON profile_tree_v1.credited(peer_tag) WHERE peer_tag IS NOT NULL;
CREATE TABLE profile_tree_v1.checkpoint(owner text PRIMARY KEY REFERENCES profile_tree_v1.stream ON DELETE CASCADE,
 day integer NOT NULL CHECK(day>0), model integer NOT NULL CHECK(model=1), stem_count integer NOT NULL CHECK(stem_count BETWEEN 1 AND 384),
 frame bytea NOT NULL CHECK(octet_length(frame) BETWEEN 1 AND 2000000),
 checksum bytea NOT NULL CHECK(octet_length(checksum)=32));
CREATE TABLE profile_tree_v1.rebuild(owner text PRIMARY KEY REFERENCES profile_tree_v1.stream ON DELETE CASCADE,
 target integer NOT NULL CHECK(target>0), through integer NOT NULL CHECK(through>0 AND through<target),
 frame bytea NOT NULL CHECK(octet_length(frame) BETWEEN 1 AND 2000000),
 checksum bytea NOT NULL CHECK(octet_length(checksum)=32));
CREATE FUNCTION profile_tree_v1.credit(who text,k text,identity_parts jsonb) RETURNS void LANGUAGE plpgsql
 SET search_path=pg_catalog AS $$
DECLARE v_day integer; planted_day integer; pepper bytea; mark bytea; seen integer;
BEGIN
 IF NOT EXISTS(SELECT 1 FROM profile_tree_v1.stream WHERE owner=who) THEN RETURN; END IF;
 -- Shared lock survives source commit. Advancing the clock cannot overtake a committing event.
 SELECT profile_tree_v1.today() INTO v_day FROM profile_tree_v1.clock WHERE singleton AND enabled FOR SHARE;
 IF NOT FOUND THEN RETURN; END IF;
 -- A delayed worker cannot silently assign a committed action to yesterday. Calendar rows must
 -- exist before enrollment/activation; the worker may fill already-past growth days later.
 IF v_day<(SELECT open_day FROM profile_tree_v1.clock WHERE singleton) THEN RETURN; END IF;
 -- If the approved season schedule runs out, preserve the journal; do not invent a season or mutate the tree.
 -- Projection locks stream FOR NO KEY UPDATE, compatible with this key-share. The tiny
 -- day/category row, not the potentially expensive model reducer, serializes the first eight events.
 SELECT planted,secret INTO planted_day,pepper FROM profile_tree_v1.stream WHERE owner=who FOR KEY SHARE;
 IF NOT FOUND OR v_day<planted_day THEN RETURN; END IF;
 IF EXISTS(SELECT 1 FROM public.native_account_deletion_requests WHERE
 (owner_id=who OR (k='friend' AND owner_id=identity_parts->>0)) AND processing_started_at IS NOT NULL) THEN RETURN; END IF;
 SELECT units INTO seen FROM profile_tree_v1.input_day WHERE owner=who AND day=v_day AND kind=k;
 IF coalesce(seen,0)>=8 THEN RETURN; END IF;
 mark=profile_tree_v1.keyed_hash(convert_to(jsonb_build_array('anuxeve-tree-v1',k,identity_parts)::text,'UTF8'),pepper);
 INSERT INTO profile_tree_v1.credited VALUES(who,k,mark,v_day,((get_byte(mark,0)*256+get_byte(mark,1))%coalesce((SELECT stem_count FROM profile_tree_v1.checkpoint WHERE owner=who),1)),CASE WHEN k='friend' THEN profile_tree_v1.scrub_tag(identity_parts->>0) END) ON CONFLICT DO NOTHING;
 IF NOT FOUND THEN RETURN; END IF;
 INSERT INTO profile_tree_v1.input_day VALUES(who,v_day,k,1) ON CONFLICT(owner,day,kind)
 DO UPDATE SET units=profile_tree_v1.input_day.units+1 WHERE profile_tree_v1.input_day.units<8;
 IF NOT FOUND THEN DELETE FROM profile_tree_v1.credited WHERE owner=who AND kind=k AND marker=mark; END IF;
END $$;
CREATE FUNCTION profile_tree_v1.capture() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM profile_tree_v1.clock WHERE singleton AND enabled) THEN RETURN NULL; END IF;
 IF TG_TABLE_NAME='stories' THEN
   IF NEW.expires_at>statement_timestamp() THEN PERFORM profile_tree_v1.credit(NEW.author_id,'story',jsonb_build_array(NEW.client_id)); END IF;
 ELSIF TG_TABLE_NAME='messages' THEN
   -- Deferred capture sees mask bindings written later in the same source transaction.
   -- No named credit for masked, retired, disappearing or deleted chat content.
   IF EXISTS(SELECT 1 FROM public.messages m JOIN public.rooms r ON r.id=m.room_id
    WHERE m.id=NEW.id AND r.retired_at IS NULL AND m.deleted_at IS NULL AND m.expires_at IS NULL AND NOT m.native_view_once)
    AND NOT EXISTS(SELECT 1 FROM public.native_mask_messages WHERE message_id=NEW.id) THEN
     PERFORM profile_tree_v1.credit(NEW.sender_id,'message',jsonb_build_array('room',NEW.room_id,NEW.client_id));
   END IF;
 ELSIF TG_TABLE_NAME='global_messages' THEN
   IF NEW.hidden_at IS NULL THEN PERFORM profile_tree_v1.credit(NEW.author_id,'message',jsonb_build_array('global',NEW.client_id)); END IF;
 ELSIF TG_TABLE_NAME='community_messages' THEN
   IF NEW.moderated_at IS NULL THEN PERFORM profile_tree_v1.credit(NEW.sender_id,'message',jsonb_build_array('community',NEW.community_id,NEW.client_id)); END IF;
 ELSIF TG_TABLE_NAME='connections' THEN
   IF TG_OP='UPDATE' THEN IF OLD.state='accepted' THEN RETURN NULL; END IF; END IF;
   IF NEW.state='accepted' AND NOT EXISTS(SELECT 1 FROM public.blocks WHERE
    (blocker=NEW.low_id AND blocked=NEW.high_id) OR (blocker=NEW.high_id AND blocked=NEW.low_id)) THEN
    -- Ordered locks pair with the erasure trigger's exclusive account lock before peer-token purge.
    PERFORM 1 FROM public.accounts WHERE id IN(NEW.low_id,NEW.high_id) ORDER BY id COLLATE "C" FOR KEY SHARE;
    -- One credit per real counterpart, not per reconnection. Native ordered pair is canonical.
    PERFORM profile_tree_v1.credit(NEW.low_id,'friend',jsonb_build_array(NEW.high_id));
    PERFORM profile_tree_v1.credit(NEW.high_id,'friend',jsonb_build_array(NEW.low_id));
   END IF;
 END IF;
 RETURN NULL;
END $$;
CREATE TRIGGER profile_tree_story AFTER INSERT ON public.stories FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.capture();
CREATE CONSTRAINT TRIGGER profile_tree_message AFTER INSERT ON public.messages DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.capture();
CREATE TRIGGER profile_tree_global_message AFTER INSERT ON public.global_messages FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.capture();
CREATE TRIGGER profile_tree_community_message AFTER INSERT ON public.community_messages FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.capture();
CREATE TRIGGER profile_tree_friend AFTER INSERT OR UPDATE OF state ON public.connections FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.capture();
CREATE FUNCTION profile_tree_v1.scrub() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 IF NEW.processing_started_at IS NOT NULL THEN
   PERFORM 1 FROM public.accounts WHERE id=NEW.owner_id FOR UPDATE;
   DELETE FROM profile_tree_v1.consent WHERE owner=NEW.owner_id;
   DELETE FROM profile_tree_v1.credited WHERE peer_tag=profile_tree_v1.scrub_tag(NEW.owner_id);
 END IF;
 RETURN NULL;
END $$;
CREATE TRIGGER profile_tree_scrub AFTER INSERT OR UPDATE OF processing_started_at ON public.native_account_deletion_requests
 FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.scrub();
CREATE FUNCTION profile_tree_v1.scrub_deleted_peer() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN DELETE FROM profile_tree_v1.credited WHERE peer_tag=profile_tree_v1.scrub_tag(OLD.id); RETURN NULL; END $$;
CREATE TRIGGER profile_tree_deleted_peer AFTER DELETE ON public.accounts FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.scrub_deleted_peer();
REVOKE ALL ON ALL TABLES IN SCHEMA profile_tree_v1 FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA profile_tree_v1 FROM PUBLIC;
COMMIT;
