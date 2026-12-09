-- Optional upgrade, never part of normal migrate. No grants, backfill, consent or activation.
BEGIN;
SET LOCAL lock_timeout='2s';
SET LOCAL statement_timeout='30s';
CREATE TABLE profile_tree_v1.post_permit(singleton boolean PRIMARY KEY CHECK(singleton),enabled boolean NOT NULL DEFAULT false);
INSERT INTO profile_tree_v1.post_permit(singleton) VALUES(true);
CREATE TABLE profile_tree_v1.post_source(
 owner text PRIMARY KEY REFERENCES profile_tree_v1.stream(owner) ON DELETE CASCADE,
 revision bigint NOT NULL CHECK(revision>0), active boolean NOT NULL);
REVOKE ALL ON profile_tree_v1.post_permit,profile_tree_v1.post_source FROM PUBLIC;
ALTER TABLE profile_tree_v1.input_day DROP CONSTRAINT input_day_kind_check,
 ADD CONSTRAINT input_day_kind_check CHECK(kind IN('story','friend','message','post'));
ALTER TABLE profile_tree_v1.credited DROP CONSTRAINT credited_kind_check,
 ADD CONSTRAINT credited_kind_check CHECK(kind IN('story','friend','message','post'));
CREATE INDEX profile_tree_post_day ON profile_tree_v1.input_day(owner,day) WHERE kind='post';

-- The authenticated publisher tags its own random post ID FOR THIS TRANSACTION ONLY.
-- Source imports, drafts, retries and mutations cannot become qualifying historical posts.
CREATE FUNCTION profile_tree_v1.capture_post() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 IF current_setting('anuxeve.tree_publish',true) IS DISTINCT FROM NEW.id THEN RETURN NULL; END IF;
 IF NOT EXISTS(SELECT 1 FROM profile_tree_v1.post_source WHERE owner=NEW.author_id AND active) THEN RETURN NULL; END IF;
 PERFORM 1 FROM profile_tree_v1.post_permit WHERE singleton AND enabled FOR SHARE;
 IF NOT FOUND THEN RETURN NULL; END IF;
 -- Revocation, replant and publication are serialized on the canonical account by their writers.
 -- Re-read at commit; a held/deleted source or a rolled-back attachment cannot leave a credit.
 IF EXISTS(SELECT 1 FROM public.update_posts WHERE id=NEW.id AND author_id=NEW.author_id AND client_id=NEW.client_id
   AND kind='post' AND parent_id IS NULL AND original_id IS NULL AND deleted_at IS NULL AND held_at IS NULL)
 THEN PERFORM profile_tree_v1.credit(NEW.author_id,'post',jsonb_build_array(NEW.client_id)); END IF;
 RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER profile_tree_post AFTER INSERT ON public.update_posts DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW WHEN(NEW.kind='post' AND NEW.parent_id IS NULL AND NEW.original_id IS NULL)
 EXECUTE FUNCTION profile_tree_v1.capture_post();
-- A mixed binary rollout may still have a v1-only projector. Never accept its new checkpoint
-- or partial repair for an interval containing a post it cannot consume, including after opt-out.
CREATE FUNCTION profile_tree_v1.require_post_reader() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE through_day integer;
BEGIN
 IF current_setting('anuxeve.tree_inputs',true) IS DISTINCT FROM 'post-v1' THEN
   IF TG_TABLE_NAME='rebuild' THEN through_day:=NEW.through; ELSE through_day:=NEW.day; END IF;
   IF EXISTS(SELECT 1 FROM profile_tree_v1.input_day WHERE owner=NEW.owner AND kind='post' AND day<=through_day)
   THEN RAISE EXCEPTION 'Profile Tree projector does not support these inputs'; END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER profile_tree_post_checkpoint BEFORE INSERT OR UPDATE ON profile_tree_v1.checkpoint
 FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.require_post_reader();
CREATE TRIGGER profile_tree_post_rebuild BEFORE INSERT OR UPDATE ON profile_tree_v1.rebuild
 FOR EACH ROW EXECUTE FUNCTION profile_tree_v1.require_post_reader();
REVOKE ALL ON FUNCTION profile_tree_v1.capture_post(),profile_tree_v1.require_post_reader() FROM PUBLIC;
COMMIT;
