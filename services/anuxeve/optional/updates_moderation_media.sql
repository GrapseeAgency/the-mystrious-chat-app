-- Optional: apply on an approved operator database, never from the app.
-- The deployment owner creates the NOLOGIN group before applying, then
-- grants membership only to individually authenticated reviewers.
BEGIN;

DO $$
BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_catalog.pg_roles
      WHERE rolname='anuxeve_updates_media_reviewer' AND NOT rolcanlogin) THEN
  RAISE EXCEPTION 'Provision anuxeve_updates_media_reviewer before enabling case media review';
 END IF;
END;
$$;

CREATE TABLE IF NOT EXISTS public.update_media_review_access (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 post_id text NOT NULL,
 media_id text NOT NULL REFERENCES public.update_media(id) ON DELETE CASCADE,
 case_kind text NOT NULL CHECK(case_kind IN ('report','appeal')),
 case_version bigint NOT NULL CHECK(case_version>0),
 database_login name NOT NULL,
 variant text NOT NULL CHECK(variant IN ('original','poster')),
 grant_xid xid8 NOT NULL DEFAULT pg_catalog.pg_current_xact_id(),
 reason text NOT NULL CHECK(char_length(reason) BETWEEN 1 AND 500),
 accessed_at timestamptz NOT NULL DEFAULT pg_catalog.clock_timestamp()
);
CREATE INDEX IF NOT EXISTS update_media_review_access_media
 ON public.update_media_review_access(media_id);
REVOKE ALL ON TABLE public.update_media_review_access FROM PUBLIC, anuxeve_updates_media_reviewer;

CREATE OR REPLACE FUNCTION public.anuxeve_updates_review_media(
 selected_post text, selected_media text, selected_kind text, selected_case bigint,
 selected_variant text, access_reason text, requested_receipt bigint
) RETURNS TABLE(receipt_id bigint, attachment_id text, mime text, payload bytea)
LANGUAGE plpgsql VOLATILE SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
 authorized_id bigint;
BEGIN
 IF NOT coalesce(pg_catalog.pg_has_role(session_user,
     pg_catalog.to_regrole('anuxeve_updates_media_reviewer'), 'USAGE'), false) THEN
  RAISE EXCEPTION USING ERRCODE='42501', MESSAGE='case media review is not authorized';
 END IF;
 IF pg_catalog.current_setting('transaction_isolation') <> 'read committed' THEN
  RAISE EXCEPTION USING ERRCODE='25001', MESSAGE='case media review requires a current snapshot';
 END IF;
 IF selected_post IS NULL OR selected_kind IS NULL
    OR selected_kind NOT IN ('report','appeal') OR selected_case IS NULL OR selected_case<1
    OR (selected_media IS NULL AND (selected_variant IS NOT NULL
       OR access_reason IS NOT NULL OR requested_receipt IS NOT NULL))
    OR (selected_media IS NOT NULL AND (selected_variant IS NULL
       OR selected_variant NOT IN ('original','poster')
       OR (requested_receipt IS NULL AND (access_reason IS NULL
          OR char_length(btrim(access_reason)) NOT BETWEEN 1 AND 500))
       OR (requested_receipt IS NOT NULL AND access_reason IS NOT NULL))) THEN
  RAISE EXCEPTION USING ERRCODE='22023', MESSAGE='invalid case media request';
 END IF;

 -- Serialize with post deletion and operator decisions. In READ COMMITTED
 -- the later statement rechecks the case after any lock wait.
 PERFORM 1 FROM public.update_posts p
 WHERE p.id=selected_post AND p.deleted_at IS NULL FOR SHARE;
 IF NOT FOUND THEN
  RETURN;
 END IF;

 IF requested_receipt IS NOT NULL THEN
  -- A caller cannot read bytes and roll back the authorization row. An
  -- uncommitted receipt from another transaction is not visible, and a
  -- receipt inserted in this transaction is rejected even in a savepoint.
  SELECT a.id INTO authorized_id FROM public.update_media_review_access a
  WHERE a.id=requested_receipt AND a.database_login=session_user
   AND a.post_id=selected_post AND a.media_id=selected_media
   AND a.case_kind=selected_kind AND a.case_version=selected_case
   AND a.variant=selected_variant
   AND pg_catalog.pg_xact_status(a.grant_xid)='committed'
   AND a.accessed_at>pg_catalog.clock_timestamp()-interval '1 minute';
  IF NOT FOUND THEN
   RETURN;
  END IF;
 END IF;

 -- Exact attachment, exact live case and direct author ownership. Review is
 -- separate from app visibility and never follows references or thread edges.
 RETURN QUERY
 WITH target AS MATERIALIZED (
  SELECT m.id,m.mime,m.ordinal,
   CASE WHEN authorized_id IS NOT NULL
    THEN CASE WHEN selected_variant='poster' THEN m.poster ELSE m.data END END AS media_bytes
  FROM public.update_posts p
  JOIN public.update_media m ON m.post_id=p.id AND m.owner_id=p.author_id
  WHERE p.id=selected_post AND (selected_media IS NULL OR m.id=selected_media)
   AND p.deleted_at IS NULL AND (selected_variant IS DISTINCT FROM 'poster' OR m.poster IS NOT NULL)
  AND NOT EXISTS (
   SELECT 1 FROM public.native_account_deletion_requests d
   WHERE d.owner_id=p.author_id AND d.processing_started_at IS NOT NULL)
  AND (
   (selected_kind='report' AND EXISTS (
    SELECT 1 FROM public.update_reports r WHERE r.post_id=p.id
    AND r.report_version=selected_case AND r.reviewed_at IS NULL
   ))
   OR
   (selected_kind='appeal' AND p.held_at IS NOT NULL AND EXISTS (
    SELECT 1 FROM public.update_moderation_appeals a
    JOIN public.update_review_audit h ON h.id=a.hold_id AND h.post_id=p.id AND h.decision='hold'
    WHERE a.post_id=p.id AND a.hold_id=selected_case AND a.status='pending'
      AND h.id=(SELECT min(open_hold.id) FROM public.update_review_audit open_hold
       WHERE open_hold.post_id=p.id AND open_hold.decision='hold'
        AND open_hold.id>coalesce((SELECT max(closed_hold.id) FROM public.update_review_audit closed_hold
         WHERE closed_hold.post_id=p.id AND closed_hold.decision='restore'),0))
   ))
  )
  FOR SHARE OF m
 ), issued AS (
  INSERT INTO public.update_media_review_access(post_id,media_id,case_kind,case_version,database_login,variant,reason)
  SELECT selected_post,t.id,selected_kind,selected_case,session_user,selected_variant,btrim(access_reason)
  FROM target t WHERE selected_media IS NOT NULL AND requested_receipt IS NULL
  RETURNING id
 )
 SELECT result.grant_id,result.media_id,result.media_type,result.media_content FROM (
  SELECT i.id AS grant_id,selected_media AS media_id,NULL::text AS media_type,NULL::bytea AS media_content,0 AS sort_order
  FROM issued i
  UNION ALL
  SELECT authorized_id,t.id,CASE WHEN selected_variant='poster' THEN 'image/jpeg' ELSE t.mime END,
   t.media_bytes,t.ordinal
  FROM target t WHERE selected_media IS NULL OR authorized_id IS NOT NULL
 ) result ORDER BY result.sort_order;
END;
$$;
REVOKE ALL ON FUNCTION public.anuxeve_updates_review_media(text,text,text,bigint,text,text,bigint) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.anuxeve_updates_review_media(text,text,text,bigint,text,text,bigint)
 TO anuxeve_updates_media_reviewer;
COMMIT;
