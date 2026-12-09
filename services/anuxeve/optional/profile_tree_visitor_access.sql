-- Optional visitor grants only. Separate from conversion of existing app data.
-- An authorized operator provisions THIS dedicated unprivileged NOLOGIN group separately;
-- this file never creates a role or grants membership to an application/login.
BEGIN;
SET LOCAL lock_timeout='2s';
DO $role$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname='anuxeve_tree_visitor_v1'
 AND NOT r.rolcanlogin AND NOT r.rolsuper AND NOT r.rolcreaterole AND NOT r.rolcreatedb AND NOT r.rolreplication AND NOT r.rolbypassrls
 AND NOT EXISTS(SELECT 1 FROM pg_catalog.pg_auth_members m WHERE m.member=r.oid))
 THEN RAISE EXCEPTION 'Provision a dedicated NOLOGIN Tree visitor group with no inherited memberships'; END IF;
END $role$;
GRANT USAGE ON SCHEMA profile_tree_v1 TO anuxeve_tree_visitor_v1;
GRANT SELECT ON profile_tree_v1.clock,profile_tree_v1.phenology,profile_tree_v1.display_grant TO anuxeve_tree_visitor_v1;
GRANT EXECUTE ON FUNCTION profile_tree_v1.today() TO anuxeve_tree_visitor_v1;
GRANT SELECT(id) ON public.accounts TO anuxeve_tree_visitor_v1;
GRANT SELECT(account_id,token_hash,expires_at,revoked_at) ON public.sessions TO anuxeve_tree_visitor_v1;
GRANT SELECT(account_id,scene_visibility,visibility) ON public.profile_expression TO anuxeve_tree_visitor_v1;
GRANT SELECT(owner_id,processing_started_at) ON public.native_account_deletion_requests TO anuxeve_tree_visitor_v1;
GRANT SELECT(low_id,high_id,state,requester,revision,signal_kind) ON public.connections TO anuxeve_tree_visitor_v1;
GRANT SELECT(owner_id,peer_id) ON public.close_friends TO anuxeve_tree_visitor_v1;
GRANT SELECT(id,author_id,created_at,expires_at,visibility) ON public.stories TO anuxeve_tree_visitor_v1;
GRANT SELECT(blocker,blocked) ON public.blocks TO anuxeve_tree_visitor_v1;
COMMIT;
