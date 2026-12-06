#!/usr/bin/env python3
"""Inspect an Anuxeve SQLite snapshot without migrating it or printing records."""

import argparse
from collections import Counter
from datetime import datetime
import hashlib
from itertools import groupby
import json
import os
import re
import sqlite3
import stat
import sys
from pathlib import Path

REQUIRED = {
    "User": ("id", "username", "serviceKey", "avatar", "coverImage"),
    "Conversation": ("id", "isGroup", "isSelf", "appKey", "photo", "slowModeSeconds"),
    "ConversationParticipant": ("id", "userId", "conversationId", "role", "archivedAt", "mutedUntil", "draft"),
    "Message": ("id", "conversationId", "senderId", "content", "kind", "deletedAt", "expiresAt",
                "parentId", "topicId", "anon", "viewOnce", "replyToId", "imagePath", "audioPath", "filePath"),
    "MessageReadObservation": ("participantId", "messageId", "source"),
    "UserBlock": ("blockerId", "blockedId"),
    "StatusStory": ("id", "userId", "imagePath"),
    "UploadedFile": ("name", "size", "bytes"),
}
OTHER = ("Reaction", "Poll", "Topic", "PushToken", "CallLog", "UserVerification",
         "ScheduledMessage", "SavedMessage", "WalletLedger")

CHECKS = {
    "users_without_handle": """SELECT COUNT(*) FROM User WHERE trim(coalesce(username,''))=''""",
    "users_with_noncanonical_handle": """SELECT COUNT(*) FROM User
        WHERE trim(coalesce(username,''))<>'' AND
        (length(username) NOT BETWEEN 3 AND 32 OR username GLOB '*[^a-z0-9_]*')""",
    "service_identities": "SELECT COUNT(*) FROM User WHERE serviceKey IS NOT NULL",
    "self_rooms": "SELECT COUNT(*) FROM Conversation WHERE isSelf=1",
    "application_rooms": """SELECT COUNT(*) FROM Conversation WHERE trim(coalesce(appKey,''))<>''""",
    "nonpair_ordinary_direct_rooms": """SELECT COUNT(*) FROM Conversation c
        WHERE c.isGroup=0 AND c.isSelf=0 AND c.appKey IS NULL AND
        (SELECT COUNT(*) FROM ConversationParticipant p WHERE p.conversationId=c.id)<>2""",
    "groups_without_admin": """SELECT COUNT(*) FROM Conversation c WHERE c.isGroup=1 AND NOT EXISTS
        (SELECT 1 FROM ConversationParticipant p WHERE p.conversationId=c.id AND p.role='admin')""",
    "rooms_with_slow_mode": "SELECT COUNT(*) FROM Conversation WHERE slowModeSeconds>0",
    "memberships_with_local_state": """SELECT COUNT(*) FROM ConversationParticipant
        WHERE archivedAt IS NOT NULL OR mutedUntil IS NOT NULL OR trim(coalesce(draft,''))<>''""",
    "message_tombstones": "SELECT COUNT(*) FROM Message WHERE deletedAt IS NOT NULL",
    "messages_with_expiry": "SELECT COUNT(*) FROM Message WHERE expiresAt IS NOT NULL",
    "message_attachments": """SELECT COUNT(*) FROM Message
        WHERE deletedAt IS NULL AND coalesce(imagePath,'')||coalesce(audioPath,'')||coalesce(filePath,'')<>''""",
    "thread_topic_or_special_messages": """SELECT COUNT(*) FROM Message WHERE deletedAt IS NULL AND
        (parentId IS NOT NULL OR topicId IS NOT NULL OR anon=1 OR viewOnce=1
          OR kind NOT IN ('text','image','audio','file'))""",
    "cross_room_quotes": """SELECT COUNT(*) FROM Message m JOIN Message q ON q.id=m.replyToId
        WHERE m.conversationId<>q.conversationId""",
    "cross_room_read_observations": """SELECT COUNT(*) FROM MessageReadObservation o
        JOIN ConversationParticipant p ON p.id=o.participantId JOIN Message m ON m.id=o.messageId
        WHERE p.conversationId<>m.conversationId""",
    "read_observations_with_unknown_source": """SELECT COUNT(*) FROM MessageReadObservation
        WHERE source IS NULL OR source NOT IN ('visible','all','legacy')""",
    "media_metadata_without_complete_payload": """SELECT COUNT(*) FROM UploadedFile
        WHERE bytes IS NULL OR size<1 OR length(bytes)<>size""",
}
MEDIA_CHECK = """
WITH paths(path) AS (
 SELECT imagePath FROM Message WHERE deletedAt IS NULL UNION ALL
 SELECT audioPath FROM Message WHERE deletedAt IS NULL UNION ALL
 SELECT filePath FROM Message WHERE deletedAt IS NULL UNION ALL
 SELECT avatar FROM User UNION ALL SELECT coverImage FROM User UNION ALL
 SELECT photo FROM Conversation UNION ALL SELECT imagePath FROM StatusStory
), normalized(name) AS (
 SELECT DISTINCT CASE
  WHEN substr(path,1,13)='/api/uploads/' THEN substr(path,14)
  WHEN substr(path,1,9)='/uploads/' THEN substr(path,10)
  ELSE path END
 FROM paths WHERE path IS NOT NULL AND trim(path)<>''
)
SELECT COUNT(*) FROM normalized n WHERE NOT EXISTS (
 SELECT 1 FROM UploadedFile u WHERE u.name=n.name AND u.bytes IS NOT NULL AND u.size>0 AND length(u.bytes)=u.size
)
"""


# Each query returns only source IDs and totals in memory. No message bodies,
# file names, session records, email, or passwords are needed to audit a map.
ACCOUNT_REFERENCES = {
    "room_participant_rows_without_link": """
        SELECT userId, COUNT(*) FROM ConversationParticipant GROUP BY userId""",
    "message_sender_rows_without_link": """
        SELECT senderId, COUNT(*) FROM Message GROUP BY senderId""",
    "blocks_without_linked_accounts": """
        SELECT blockerId, blockedId FROM UserBlock""",
    "story_owner_rows_without_link": """
        SELECT userId, COUNT(*) FROM StatusStory GROUP BY userId""",
}
SOURCE_ACCOUNT_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
TARGET_ACCOUNT_ID = re.compile(r"[0-9a-f]{32}")
MAX_MAP_BYTES = 32 * 1024 * 1024


class ManifestError(ValueError):
    """A stable redacted diagnostic, never a JSON exception or row value."""


def snapshot_manifest(path, snapshot_hash, collection, prefix, return_digest=False):
    if not stat.S_ISREG(path.stat(follow_symlinks=False).st_mode):
        raise ManifestError(prefix + "_not_regular_file")
    signature = identity(path)
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
    with os.fdopen(os.open(path, flags), "rb") as manifest:
        fstat = os.fstat(manifest.fileno())
        if not stat.S_ISREG(fstat.st_mode) or (fstat.st_dev, fstat.st_ino) != signature[:2]:
            raise ManifestError(prefix + "_changed_while_reading")
        raw = manifest.read(MAX_MAP_BYTES + 1)
    if identity(path) != signature:
        raise ManifestError(prefix + "_changed_while_reading")
    if len(raw) > MAX_MAP_BYTES:
        raise ManifestError(prefix + "_too_large")

    def unique_object(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ManifestError(prefix + "_duplicate_json_key")
            obj[key] = value
        return obj

    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
        raise ManifestError(prefix + "_invalid_json") from None
    if (not isinstance(doc, dict) or set(doc) != {"version", "snapshot_sha256", collection}
        or type(doc["version"]) is not int or doc["version"] != 1
        or not isinstance(doc[collection], list)):
        raise ManifestError(prefix + "_invalid_format")
    if doc["snapshot_sha256"] != snapshot_hash:
        raise ManifestError(prefix + "_snapshot_digest_mismatch")
    return (doc[collection], hashlib.sha256(raw).hexdigest()) if return_digest else doc[collection]


def read_account_map(path, snapshot_hash, return_digest=False):
    accounts, digest = snapshot_manifest(path, snapshot_hash, "accounts", "mapping", return_digest=True)
    links, targets = {}, set()
    for entry in accounts:
        if not isinstance(entry, dict) or set(entry) != {"legacy_id", "go_account_id"}:
            raise ManifestError("mapping_invalid_entry")
        source, target = entry["legacy_id"], entry["go_account_id"]
        if (not isinstance(source, str) or SOURCE_ACCOUNT_ID.fullmatch(source) is None
            or not isinstance(target, str) or TARGET_ACCOUNT_ID.fullmatch(target) is None):
            raise ManifestError("mapping_invalid_account_id")
        if source in links:
            raise ManifestError("mapping_duplicate_legacy_account")
        if target in targets:
            raise ManifestError("mapping_duplicate_go_account")
        links[source] = target
        targets.add(target)
    return (links, digest) if return_digest else links


def inspect_account_map(db, path, snapshot_hash, reviewed_links=None):
    links = reviewed_links if reviewed_links is not None else read_account_map(path, snapshot_hash)
    legacy_rows = Counter(identity for (identity,) in db.execute("SELECT id FROM User"))
    mapped = {source for source in links if legacy_rows[source] == 1}
    diagnostics = {
        "manifest_links": len(links),
        "legacy_accounts_with_link": len(mapped),
        "legacy_accounts_without_link": len(legacy_rows.keys() - mapped),
        "manifest_links_without_unique_legacy_account": len(links.keys() - mapped),
        "duplicate_or_invalid_legacy_account_ids": sum(
            count if count > 1 or not isinstance(key, str) or SOURCE_ACCOUNT_ID.fullmatch(key) is None else 0
            for key, count in legacy_rows.items()
        ),
    }
    for name, query in ACCOUNT_REFERENCES.items():
        if name == "blocks_without_linked_accounts":
            diagnostics[name] = sum(
                blocker not in mapped or blocked not in mapped for blocker, blocked in db.execute(query)
            )
        else:
            diagnostics[name] = sum(total for account, total in db.execute(query) if account not in mapped)
    complete = all(value == 0 for name, value in diagnostics.items()
                   if name not in {"manifest_links", "legacy_accounts_with_link"})
    return {"snapshot_bound": True, "coverage_complete": complete, "verified_account_ownership": False,
            "target_accounts_checked": False, "counts": diagnostics}


def direct_pair_plan(db, links, snapshot_hash, map_hash):
    """Use only current snapshot participants from ordinary direct rooms."""
    blocked = set()
    for low, high in db.execute("SELECT blockerId,blockedId FROM UserBlock"):
        if low not in links or high not in links or low == high:
            raise ManifestError("pair_plan_invalid_source_block")
        blocked.add(tuple(sorted((links[low], links[high]))))
        if len(blocked) > 250_000:
            raise ManifestError("pair_plan_scope_too_large")

    rows = db.execute("""
        SELECT c.id,p.userId FROM Conversation c
        LEFT JOIN ConversationParticipant p ON p.conversationId=c.id
        WHERE c.isGroup=0 AND c.isSelf=0 AND c.appKey IS NULL
        ORDER BY c.id COLLATE BINARY,p.userId COLLATE BINARY
    """)
    seen, pairs = set(), []
    for room, members in groupby(rows, key=lambda row: row[0]):
        if not isinstance(room, str) or SOURCE_ACCOUNT_ID.fullmatch(room) is None:
            raise ManifestError("pair_plan_invalid_direct_identity")
        user_ids = []
        for _, user_id in members:
            if len(user_ids) >= 2 or user_id not in links:
                raise ManifestError("pair_plan_unresolved_direct_members")
            user_ids.append(user_id)
        if len(user_ids) != 2 or user_ids[0] == user_ids[1]:
            raise ManifestError("pair_plan_unresolved_direct_members")
        pair = tuple(sorted(links[user_id] for user_id in user_ids))
        if pair in seen:
            raise ManifestError("pair_plan_source_pair_repeated")
        seen.add(pair)
        pairs.append({
            "low_account_id": pair[0], "high_account_id": pair[1], "source_blocked": pair in blocked
        })
        if len(pairs) > 250_000:
            raise ManifestError("pair_plan_scope_too_large")

    if not pairs:
        raise ManifestError("pair_plan_no_ordinary_direct_rooms")
    pairs.sort(key=lambda x: (x["low_account_id"], x["high_account_id"]))
    return {"version": 1, "snapshot_sha256": snapshot_hash, "owner_map_sha256": map_hash, "pairs": pairs}


def stable_history_key(domain, namespace, legacy_id):
    return hashlib.sha256(b"\x00".join(
        part.encode("ascii") for part in (domain, namespace, legacy_id)
    )).hexdigest()


def group_roster_plan(db, links, snapshot_hash, map_hash, namespace, source_rooms=None):
    columns = {row[1] for row in db.execute('PRAGMA table_info("Conversation")')}
    if "name" not in columns:
        raise ManifestError("group_plan_source_schema_incomplete")
    rows = db.execute("""
        SELECT c.id,c.name,c.isSelf,c.appKey,p.userId,p.role,
            EXISTS(SELECT 1 FROM ConversationParticipant l
                JOIN UserBlock b ON b.blockerId=l.userId
                JOIN ConversationParticipant r ON r.conversationId=l.conversationId AND r.userId=b.blockedId
                WHERE l.conversationId=c.id)
        FROM Conversation c LEFT JOIN ConversationParticipant p ON p.conversationId=c.id
        WHERE c.isGroup=1 ORDER BY c.id COLLATE BINARY,p.userId COLLATE BINARY
    """)
    groups, counts, target_keys = [], Counter(), set()
    seats = 0
    for source_room, roster in groupby(rows, key=lambda row: row[0]):
        _, name, self_room, app_key, account, role, blocked = next(roster)
        members = []
        invalid = False
        def add_member(account, role):
            nonlocal invalid
            if account not in links or role not in ("admin", "member"):
                invalid = True
            elif len(members) <= 250:
                members.append({"account_id": links[account], "role": role})
        add_member(account, role)
        for _, _, _, _, account, role, _ in roster:
            add_member(account, role)
        if self_room != 0 or app_key is not None:
            counts["nonordinary_groups_excluded"] += 1
        elif not isinstance(name, str) or not 1 <= len(name.strip()) <= 60 or len(name) > 60 or "\x00" in name:
            counts["groups_with_invalid_name"] += 1
        elif blocked:
            counts["groups_with_source_blocks"] += 1
        elif invalid or not 1 <= len(members) <= 250 or len({m["account_id"] for m in members}) != len(members):
            counts["groups_with_invalid_roster"] += 1
        elif not any(m["role"] == "admin" for m in members):
            counts["groups_without_admin"] += 1
        else:
            if not isinstance(source_room, str) or not SOURCE_ACCOUNT_ID.fullmatch(source_room):
                raise ManifestError("invalid_group_plan_source_identity")
            room = "g_" + stable_history_key("anuxeve-history-group-v1", namespace, source_room)[:32]
            if room in target_keys:
                raise ManifestError("group_plan_candidate_identity_collision")
            target_keys.add(room)
            seats += len(members)
            if seats > 100000 or len(groups) >= 10000:
                raise ManifestError("group_plan_scope_too_large")
            members.sort(key=lambda row: row["account_id"])
            groups.append({"room_id": room, "members": members})
            if source_rooms is not None:
                source_rooms[room] = source_room
    if not groups:
        raise ManifestError("group_plan_no_candidates")
    groups.sort(key=lambda row: row["room_id"])
    return {"version": 1, "snapshot_sha256": snapshot_hash, "owner_map_sha256": map_hash,
            "source_namespace": namespace, "groups": groups}, dict(counts)


LEGACY_MESSAGE_UTC = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|\+00:00)?"
)
LEGACY_MESSAGE_EPOCH = datetime(1970, 1, 1)


def legacy_message_instant(value):
    # Prisma SQLite stores DateTime as epoch milliseconds or UTC text
    # (including SQLite's timezone-less CURRENT_TIMESTAMP default).
    if type(value) is int and 0 <= value <= 253402300799999:
        return value * 1000
    if isinstance(value, str) and LEGACY_MESSAGE_UTC.fullmatch(value):
        try:
            stamp = datetime.fromisoformat(value.removesuffix("Z").removesuffix("+00:00"))
        except ValueError:
            pass
        else:
            delta = stamp - LEGACY_MESSAGE_EPOCH
            if delta.days >= 0:
                return (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
    raise ManifestError("message_plan_invalid_source_timestamp")


PHOTO_MIME = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}
MAX_DIRECT_PHOTO_BYTES = 10 * 1024 * 1024

# Count source references, not unique filenames from eligible rows. A file
# reused elsewhere (including a restricted message) stays outside this scope.
PHOTO_REFERENCE_SQL = """
WITH refs(path) AS (
 SELECT imagePath FROM Message UNION ALL SELECT audioPath FROM Message
 UNION ALL SELECT filePath FROM Message UNION ALL SELECT avatar FROM User
 UNION ALL SELECT coverImage FROM User UNION ALL SELECT photo FROM Conversation
 UNION ALL SELECT imagePath FROM StatusStory
), normalized(name) AS (
 SELECT CASE
  WHEN substr(path,1,13)='/api/uploads/' THEN substr(path,14)
  WHEN substr(path,1,9)='/uploads/' THEN substr(path,10)
  ELSE path END FROM refs WHERE path IS NOT NULL AND path<>''
)
SELECT lower(name),count(*) FROM normalized GROUP BY lower(name) LIMIT 250001
"""


def direct_photo_name(path):
    return path.removeprefix("/api/uploads/") if path.startswith("/api/uploads/") else path.removeprefix("/uploads/")


def review_embedded_direct_photo(db, path, references):
    if not isinstance(path, str):
        return None, "unsupported_photo_reference"
    name = direct_photo_name(path)
    if not ATTACHMENT_NAME.fullmatch(name) or ".." in name:
        return None, "unsupported_photo_reference"
    suffix = name.rsplit(".", 1)[-1].lower()
    expected_mime = PHOTO_MIME.get(suffix)
    if not expected_mime:
        return None, "unsupported_photo_reference"
    if references != 1:
        return None, "shared_or_ambiguous_photo_reference"
    rows = db.execute("""
        SELECT name,mime,size,CASE WHEN typeof(bytes)='blob' AND size BETWEEN 1 AND ?
          AND length(bytes)=size THEN bytes END FROM UploadedFile WHERE name=? COLLATE NOCASE LIMIT 2
    """, (MAX_DIRECT_PHOTO_BYTES, name)).fetchall()
    if len(rows) != 1 or rows[0][0] != name:
        return None, "photo_upload_missing_or_ambiguous"
    _, mime, size, data = rows[0]
    if type(size) is not int or not isinstance(data, bytes):
        return None, "photo_bytes_unavailable"
    valid_signature = {
        "image/jpeg": data.startswith(b"\xff\xd8\xff"),
        "image/png": data.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/webp": data.startswith(b"RIFF") and data[8:12] == b"WEBP" and data[12:15] == b"VP8",
    }
    if mime != expected_mime or not valid_signature[expected_mime]:
        return None, "photo_type_mismatch"
    return {"mime": mime, "size_bytes": size, "sha256": hashlib.sha256(data).hexdigest()}, None


MAX_HISTORY_MICROSECOND = 253402300799999999


class NativeHistoryOrderProjection:
    """Assess the destination (created_at, id COLLATE C) tuple in source order."""

    def __init__(self):
        self.pending = {}
        self.inverted_rooms = set()
        self.inversions = 0
        self.offset_rows = 0
        self.max_offset_us = 0
        self.blocked_groups = 0

    def add(self, room, instant, destination_id):
        previous = self.pending.get(room)
        offset = 0
        if previous is not None:
            last_instant, last_id, last_offset = previous
            if instant < last_instant:
                raise ManifestError("message_plan_source_order_disagrees_with_utc")
            if instant == last_instant:
                inverted = destination_id < last_id
                offset = last_offset + int(inverted)
                if inverted:
                    self.inversions += 1
                    self.inverted_rooms.add(room)
            elif last_offset >= instant - last_instant:
                # Never move a later, distinct source instant just to fit
                # earlier tied rows: that requires a different import policy.
                self.blocked_groups += 1
        self.pending[room] = (instant, destination_id, offset)
        if offset:
            self.offset_rows += 1
            self.max_offset_us = max(self.max_offset_us, offset)

    def summary(self):
        overflow_groups = sum(instant + offset > MAX_HISTORY_MICROSECOND
                              for instant, _, offset in self.pending.values())
        return {
            "exact_native_order_at_unchanged_timestamps": self.inversions == 0,
            "rooms_with_equal_timestamp_id_order_conflicts": len(self.inverted_rooms),
            "adjacent_equal_timestamp_id_order_conflicts": self.inversions,
            "forward_microsecond_policy_would_shift_messages": self.offset_rows,
            "max_forward_offset_microseconds": self.max_offset_us,
            "groups_without_forward_microsecond_space": self.blocked_groups + overflow_groups,
            "forward_microsecond_policy_applied": False,
        }


def direct_message_plan(db, links, pair_plan, namespace, include_photos=False):
    """Rehearse IDs and per-room order without emitting text or timestamps."""
    needed = {
        "Conversation": {"ttlSeconds"},
        "ConversationParticipant": {"joinedAt"},
        "Message": {"createdAt", "viaAutomation", "anonAlias", "payload", "linkUrl", "editedAt", "fileName",
                    "fileSize", "durationMs", "pinnedAt", "pinnedBy", "viewedAt", "viewedBy",
                    "transcript", "transcribedAt", "transcribedById"},
    }
    for table, extras in needed.items():
        present = {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
        if not extras.issubset(present):
            raise ManifestError("message_plan_source_schema_incomplete")
    if include_photos and "mime" not in {row[1] for row in db.execute('PRAGMA table_info("UploadedFile")')}:
        raise ManifestError("photo_plan_source_schema_incomplete")
    photo_references = dict(db.execute(PHOTO_REFERENCE_SQL)) if include_photos else {}
    if len(photo_references) > 250000:
        raise ManifestError("photo_plan_reference_scope_too_large")
    photo_counts = Counter()
    allowed_pairs = {
        (entry["low_account_id"], entry["high_account_id"])
        for entry in pair_plan["pairs"] if not entry["source_blocked"]
    }
    total = db.execute("""
        SELECT COUNT(*) FROM Message m JOIN Conversation c ON c.id=m.conversationId
        WHERE c.isGroup=0 AND c.isSelf=0 AND c.appKey IS NULL
    """).fetchone()[0]
    rows = db.execute("""
        WITH pairs AS (
            SELECT c.id, min(p.userId) AS first_member, max(p.userId) AS second_member
            FROM Conversation c JOIN ConversationParticipant p ON p.conversationId=c.id
            WHERE c.isGroup=0 AND c.isSelf=0 AND c.appKey IS NULL AND c.ttlSeconds=0
            GROUP BY c.id HAVING count(*)=2
        )
        SELECT p.id,m.id,m.senderId,p.first_member,p.second_member,m.createdAt,
               recipient.joinedAt,m.createdAt < recipient.joinedAt,observation.messageId IS NOT NULL,
               observation.source,m.imagePath,
               EXISTS(SELECT 1 FROM MessageReadObservation wrong
                      JOIN ConversationParticipant wp ON wp.id=wrong.participantId
                      WHERE wrong.messageId=m.id AND wp.conversationId<>p.id)
        FROM pairs p JOIN Message m ON m.conversationId=p.id
        LEFT JOIN ConversationParticipant recipient ON recipient.conversationId=p.id
          AND recipient.userId=CASE m.senderId WHEN p.first_member THEN p.second_member ELSE p.first_member END
        LEFT JOIN MessageReadObservation observation
          ON observation.messageId=m.id AND observation.participantId=recipient.id
        WHERE ((m.kind='text' AND m.imagePath IS NULL)
          OR (? AND m.kind='image' AND m.imagePath IS NOT NULL))
          AND typeof(m.content)='text' AND length(m.content) BETWEEN 0 AND 8000
          AND (m.kind='image' OR length(m.content)>0)
          AND instr(m.content,char(0))=0
          AND m.deletedAt IS NULL AND m.expiresAt IS NULL AND m.editedAt IS NULL
          AND m.anon=0 AND m.anonAlias IS NULL AND m.viewOnce=0 AND m.viaAutomation=0
          AND m.parentId IS NULL AND m.topicId IS NULL AND m.replyToId IS NULL
          AND m.audioPath IS NULL AND m.filePath IS NULL
          AND m.fileName IS NULL AND m.fileSize IS NULL AND m.durationMs IS NULL
          AND m.payload IS NULL AND m.linkUrl IS NULL
          AND m.pinnedAt IS NULL AND m.pinnedBy IS NULL AND m.viewedAt IS NULL AND m.viewedBy IS NULL
          AND m.transcript IS NULL AND m.transcribedAt IS NULL AND m.transcribedById IS NULL
          AND NOT EXISTS(SELECT 1 FROM Message child WHERE child.parentId=m.id)
          AND NOT EXISTS(SELECT 1 FROM Message quote WHERE quote.replyToId=m.id)
        ORDER BY p.id COLLATE BINARY,m.createdAt,m.id COLLATE BINARY
    """, (include_photos,))
    candidates, rooms, ids, clients = [], {}, set(), set()
    source_positions, last_instant = {}, {}
    timestamp_ties = 0
    order_projection = NativeHistoryOrderProjection()
    unread_counts = dict.fromkeys(("unread", "before_join", "observed", "legacy_exclusion"), 0)
    for (source_room, source_message, author, first, second, created_at, joined_at,
         raw_before_join, has_observation, observation_source, image_path, cross_room) in rows:
        if author not in (first, second):
            raise ManifestError("message_plan_author_outside_room")
        pair = tuple(sorted((links[first], links[second])))
        if pair not in allowed_pairs:
            continue
        if not all(isinstance(x, str) and SOURCE_ACCOUNT_ID.fullmatch(x) for x in (source_room, source_message)):
            raise ManifestError("message_plan_invalid_source_identity")
        photo = None
        if image_path is not None:
            key = direct_photo_name(image_path).lower() if isinstance(image_path, str) else ""
            photo, issue = review_embedded_direct_photo(db, image_path, photo_references.get(key, 0))
            if issue:
                photo_counts[issue] += 1
                continue
            photo_counts["embedded_photo_candidate"] += 1
        instant = legacy_message_instant(created_at)
        joined = legacy_message_instant(joined_at)
        if raw_before_join not in (0, 1) or bool(raw_before_join) != (instant < joined):
            raise ManifestError("message_plan_unread_join_order_disagrees_with_utc")
        if cross_room:
            raise ManifestError("message_plan_cross_room_observation")
        if has_observation and observation_source not in ("visible", "all", "legacy"):
            raise ManifestError("message_plan_unknown_observation_source")
        if raw_before_join:
            unread_state = "before_join"
        elif observation_source in ("visible", "all"):
            unread_state = "observed"
        elif observation_source == "legacy":
            unread_state = "legacy_exclusion"
        else:
            unread_state = "unread"
        unread_counts[unread_state] += 1
        previous = last_instant.get(source_room)
        if previous is not None:
            if instant < previous:
                raise ManifestError("message_plan_source_order_disagrees_with_utc")
            timestamp_ties += int(instant == previous)
        last_instant[source_room] = instant
        position = source_positions.get(source_room, 0) + 1
        source_positions[source_room] = position
        room = stable_history_key("anuxeve-history-room-v1", namespace, source_room)[:32]
        message = stable_history_key("anuxeve-history-message-v1", namespace, source_message)[:32]
        client = "migrated_" + stable_history_key("anuxeve-history-send-v1", namespace, source_message)
        if rooms.setdefault(room, source_room) != source_room or message in ids or client in clients:
            raise ManifestError("message_plan_candidate_identity_collision")
        order_projection.add(source_room, instant, message)
        ids.add(message)
        clients.add(client)
        candidates.append({
            "low_account_id": pair[0], "high_account_id": pair[1], "room_id": room,
            "message_id": message, "sender_id": links[author], "client_id": client,
            "source_order": position, "recipient_unread_state": unread_state,
            **({"photo": photo} if include_photos else {}),
        })
        if len(candidates) > 100_000:
            raise ManifestError("message_plan_scope_too_large")
    if not candidates:
        raise ManifestError("message_plan_no_candidates")
    candidates.sort(key=lambda row: row["message_id"])
    return {
        "version": 4 if include_photos else 3, "snapshot_sha256": pair_plan["snapshot_sha256"],
        "owner_map_sha256": pair_plan["owner_map_sha256"], "source_namespace": namespace,
        "messages": candidates,
    }, total - len(candidates), timestamp_ties, unread_counts, dict(photo_counts), order_projection.summary()


def group_message_plan(db, links, roster, source_rooms):
    """Nominate only text that does not predate any current membership."""
    needed = {
        "Conversation": {"ttlSeconds"},
        "ConversationParticipant": {"joinedAt"},
        "Message": {"createdAt", "viaAutomation", "anonAlias", "payload", "linkUrl", "editedAt",
                    "fileName", "fileSize", "durationMs", "pinnedAt", "pinnedBy", "viewedAt", "viewedBy",
                    "transcript", "transcribedAt", "transcribedById"},
    }
    for table, required in needed.items():
        columns = {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
        if not required.issubset(columns):
            raise ManifestError("group_message_source_schema_incomplete")
    namespace = roster["source_namespace"]
    candidates, keys, counts = [], set(), Counter()
    order = NativeHistoryOrderProjection()
    for group in roster["groups"]:
        room = group["room_id"]
        source_room = source_rooms[room]
        members = {}
        for account, joined_at in db.execute("""
            SELECT userId,joinedAt FROM ConversationParticipant WHERE conversationId=?
        """, (source_room,)):
            members[account] = legacy_message_instant(joined_at)
        if not members:
            raise ManifestError("group_message_scope_roster_missing")
        audience_floor = max(members.values())
        total = db.execute("SELECT count(*) FROM Message WHERE conversationId=?", (source_room,)).fetchone()[0]
        if not total:
            continue
        rows = db.execute("""
            SELECT m.id,m.senderId,m.createdAt
            FROM Message m JOIN Conversation c ON c.id=m.conversationId
            WHERE m.conversationId=? AND c.ttlSeconds=0
              AND m.kind='text' AND typeof(m.content)='text' AND length(m.content) BETWEEN 1 AND 8000
              AND instr(m.content,char(0))=0
              AND m.deletedAt IS NULL AND m.expiresAt IS NULL AND m.editedAt IS NULL
              AND m.anon=0 AND m.anonAlias IS NULL AND m.viewOnce=0 AND m.viaAutomation=0
              AND m.parentId IS NULL AND m.topicId IS NULL AND m.replyToId IS NULL
              AND m.imagePath IS NULL AND m.audioPath IS NULL AND m.filePath IS NULL
              AND m.fileName IS NULL AND m.fileSize IS NULL AND m.durationMs IS NULL
              AND m.payload IS NULL AND m.linkUrl IS NULL
              AND m.pinnedAt IS NULL AND m.pinnedBy IS NULL AND m.viewedAt IS NULL AND m.viewedBy IS NULL
              AND m.transcript IS NULL AND m.transcribedAt IS NULL AND m.transcribedById IS NULL
              AND NOT EXISTS(SELECT 1 FROM Message child WHERE child.parentId=m.id)
              AND NOT EXISTS(SELECT 1 FROM Message quote WHERE quote.replyToId=m.id)
            ORDER BY m.createdAt,m.id COLLATE BINARY
        """, (source_room,))
        plain_rows = 0
        position = 0
        for legacy, author, raw_instant in rows:
            plain_rows += 1
            if author not in members:
                counts["authored_outside_current_roster"] += 1
                continue
            instant = legacy_message_instant(raw_instant)
            if instant < audience_floor:
                counts["predates_current_group_membership"] += 1
                continue
            if not isinstance(legacy, str) or not SOURCE_ACCOUNT_ID.fullmatch(legacy):
                raise ManifestError("invalid_group_message_identity")
            message = stable_history_key("anuxeve-history-message-v1", namespace, legacy)[:32]
            if message in keys:
                raise ManifestError("group_message_candidate_identity_collision")
            keys.add(message)
            order.add(room, instant, message)
            position += 1
            candidates.append({
                "room_id": room, "message_id": message, "sender_id": links[author], "source_order": position,
                "client_id": "migrated_" + stable_history_key("anuxeve-history-send-v1", namespace, legacy),
            })
            if len(candidates) > 100000:
                raise ManifestError("group_message_plan_scope_too_large")
        counts["unsupported_message_shape"] += total - plain_rows
    if not candidates:
        raise ManifestError("group_message_plan_no_candidates")
    candidates.sort(key=lambda row: row["message_id"])
    return {
        "version": 1, "snapshot_sha256": roster["snapshot_sha256"],
        "owner_map_sha256": roster["owner_map_sha256"], "source_namespace": namespace,
        "group_roster_plan_sha256": hashlib.sha256(history_scope_bytes(roster, "group_plan")).hexdigest(),
        "messages": candidates,
    }, dict(counts), order.summary()


def history_scope_bytes(document, label):
    raw = json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8") + b"\n"
    if len(raw) > MAX_MAP_BYTES:
        raise ManifestError(label + "_scope_too_large")
    return raw


def verify_private_history_scope(path, expected_digest, document, label):
    prefix = "reviewed_" + label
    if not isinstance(expected_digest, str) or not FILE_DIGEST.fullmatch(expected_digest):
        raise ManifestError(prefix + "_digest_required")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
    try:
        directory = os.open(path.parent, flags | os.O_DIRECTORY)
        try:
            parent = os.fstat(directory)
            if parent.st_uid != os.geteuid() or stat.S_IMODE(parent.st_mode) & 0o077:
                raise ManifestError(prefix + "_directory_not_private")
            before = os.stat(path.name, dir_fd=directory, follow_symlinks=False)
            if (not stat.S_ISREG(before.st_mode) or before.st_uid != os.geteuid()
                or before.st_nlink != 1 or stat.S_IMODE(before.st_mode) & 0o077
                or not 1 <= before.st_size <= MAX_MAP_BYTES):
                raise ManifestError(prefix + "_not_private_regular_file")
            with os.fdopen(os.open(path.name, flags, dir_fd=directory), "rb") as stream:
                first = os.fstat(stream.fileno())
                if first.st_nlink != 1 or stat_signature(before) != stat_signature(first):
                    raise ManifestError(prefix + "_changed")
                raw = stream.read(MAX_MAP_BYTES + 1)
                after = os.fstat(stream.fileno())
                current = os.stat(path.name, dir_fd=directory, follow_symlinks=False)
                if (len(raw) != first.st_size or after.st_nlink != 1 or current.st_nlink != 1
                    or stat_signature(first) != stat_signature(after)
                    or stat_signature(first) != stat_signature(current)):
                    raise ManifestError(prefix + "_changed")
        finally:
            os.close(directory)
    except OSError:
        raise ManifestError(prefix + "_unavailable") from None
    if hashlib.sha256(raw).hexdigest() != expected_digest:
        raise ManifestError(prefix + "_digest_mismatch")
    if raw != history_scope_bytes(document, label):
        raise ManifestError(prefix + "_does_not_match_source")
    return expected_digest


def write_private_history_scope(path, document, label):
    raw = history_scope_bytes(document, label)
    # Explicit, new private artifact only. Never overwrite a snapshot or
    # follow a symlink in place of the requested output file.
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC
    try:
        parent_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        try:
            parent_info = os.fstat(parent_fd)
            if parent_info.st_uid != os.geteuid() or stat.S_IMODE(parent_info.st_mode) & 0o077:
                raise ManifestError(label + "_output_directory_not_private")
            fd = os.open(path.name, flags, 0o600, dir_fd=parent_fd)
        finally:
            os.close(parent_fd)
    except OSError:
        raise ManifestError(label + "_output_unavailable") from None
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(raw)
            output.flush()
            os.fsync(output.fileno())
    except OSError:
        # Leave a failed partial file for operator disposal; don't unlink a
        # path that might have been concurrently replaced outside this tool.
        raise ManifestError(label + "_output_incomplete") from None
    return hashlib.sha256(raw).hexdigest()


# Only persistent chat attachments enter this path. A backup must not be
# used to surface disappearing, view-once, anonymous or deleted media.
CHAT_ATTACHMENT_ROWS = """
WITH all_paths(path,restricted) AS (
 SELECT imagePath, CASE WHEN deletedAt IS NULL AND expiresAt IS NULL AND viewOnce=0 AND anon=0 THEN 0 ELSE 1 END FROM Message
 UNION ALL
 SELECT audioPath, CASE WHEN deletedAt IS NULL AND expiresAt IS NULL AND viewOnce=0 AND anon=0 THEN 0 ELSE 1 END FROM Message
 UNION ALL
 SELECT filePath, CASE WHEN deletedAt IS NULL AND expiresAt IS NULL AND viewOnce=0 AND anon=0 THEN 0 ELSE 1 END FROM Message
), normalized(name,restricted) AS (
 SELECT CASE
  WHEN substr(path,1,13)='/api/uploads/' THEN substr(path,14)
  WHEN substr(path,1,9)='/uploads/' THEN substr(path,10)
  ELSE path END, restricted
 FROM all_paths WHERE path IS NOT NULL AND trim(path)<>''
), persistent(name,conflicts) AS (
 SELECT name, MAX(restricted) FROM normalized GROUP BY name HAVING MIN(restricted)=0
)
SELECT n.name, n.conflicts, COUNT(u.name), MAX(u.size),
 MAX(CASE WHEN typeof(u.bytes)='blob' AND u.size>0 AND length(u.bytes)=u.size THEN 1 ELSE 0 END)
FROM persistent n LEFT JOIN UploadedFile u ON u.name=n.name GROUP BY n.name,n.conflicts
"""
ATTACHMENT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,190}\.[A-Za-z0-9]{1,12}")
FILE_DIGEST = re.compile(r"[0-9a-f]{64}")
MAX_RECOVERY_FILE_BYTES = 128 * 1024 * 1024


def read_media_manifest(path, snapshot_hash):
    files = {}
    for entry in snapshot_manifest(path, snapshot_hash, "files", "media_manifest"):
        if not isinstance(entry, dict) or set(entry) != {"name", "size_bytes", "sha256"}:
            raise ManifestError("media_manifest_invalid_entry")
        name, size, digest = entry["name"], entry["size_bytes"], entry["sha256"]
        if (not isinstance(name, str) or ATTACHMENT_NAME.fullmatch(name) is None
            or ".." in name or type(size) is not int or not 1 <= size <= MAX_RECOVERY_FILE_BYTES
            or not isinstance(digest, str) or FILE_DIGEST.fullmatch(digest) is None):
            raise ManifestError("media_manifest_invalid_file_metadata")
        if name in files:
            raise ManifestError("media_manifest_duplicate_name")
        files[name] = (size, digest)
    return files


def stat_signature(record):
    return record.st_dev, record.st_ino, record.st_size, record.st_mtime_ns, record.st_ctime_ns


def verify_backup_file(directory, name, expected_size, expected_digest):
    try:
        info = os.stat(name, dir_fd=directory, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            return "backup_file_not_regular"
        if info.st_size != expected_size:
            return "backup_file_size_mismatch"
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
        with os.fdopen(os.open(name, flags, dir_fd=directory), "rb") as stream:
            first = os.fstat(stream.fileno())
            if not stat.S_ISREG(first.st_mode) or first.st_nlink != 1 or stat_signature(first) != stat_signature(info):
                return "backup_file_changed"
            digest = hashlib.sha256()
            remaining = expected_size
            for chunk in iter(lambda: stream.read(min(remaining, 1024 * 1024)), b""):
                remaining -= len(chunk)
                digest.update(chunk)
            if (remaining != 0 or stream.read(1) or stat_signature(os.fstat(stream.fileno())) != stat_signature(first)
                or stat_signature(os.stat(name, dir_fd=directory, follow_symlinks=False)) != stat_signature(first)):
                return "backup_file_changed"
            return "backup_file_manifest_match" if digest.hexdigest() == expected_digest else "backup_file_digest_mismatch"
    except FileNotFoundError:
        return "backup_file_missing"
    except OSError:
        return "backup_file_unreadable"


def inspect_media_backup(db, manifest_path, directory, snapshot_hash):
    files = read_media_manifest(manifest_path, snapshot_hash)
    outcomes = Counter({
        key: 0 for key in (
            "embedded_payload_size_complete", "backup_file_manifest_match", "unsupported_attachment_reference",
            "attachment_also_referenced_by_restricted_message",
            "missing_or_ambiguous_upload_metadata", "missing_manifest_entry", "manifest_size_differs_from_snapshot",
            "backup_file_missing", "backup_file_not_regular", "backup_file_size_mismatch",
            "backup_file_digest_mismatch", "backup_file_changed", "backup_file_unreadable",
            "manifest_entries_not_needed_for_recovery",
        )
    })
    unused = set(files)
    try:
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except OSError:
        raise ManifestError("media_backup_directory_unavailable") from None
    try:
        first = stat_signature(os.fstat(fd))
        for name, conflicts, rows, size, embedded in db.execute(CHAT_ATTACHMENT_ROWS):
            if conflicts:
                outcomes["attachment_also_referenced_by_restricted_message"] += 1
            elif not isinstance(name, str) or ATTACHMENT_NAME.fullmatch(name) is None or ".." in name:
                outcomes["unsupported_attachment_reference"] += 1
            elif rows != 1 or type(size) is not int or size < 1:
                outcomes["missing_or_ambiguous_upload_metadata"] += 1
            elif embedded:
                outcomes["embedded_payload_size_complete"] += 1
            elif name not in files:
                outcomes["missing_manifest_entry"] += 1
            else:
                unused.remove(name)
                expected_size, digest = files[name]
                if size != expected_size:
                    outcomes["manifest_size_differs_from_snapshot"] += 1
                else:
                    outcomes[verify_backup_file(fd, name, expected_size, digest)] += 1
        if (stat_signature(os.fstat(fd)) != first
            or stat_signature(directory.stat(follow_symlinks=False)) != first):
            raise ManifestError("media_backup_directory_changed")
    finally:
        os.close(fd)
    outcomes["manifest_entries_not_needed_for_recovery"] = len(unused)
    complete = all(value == 0 for key, value in outcomes.items()
                   if key not in {"embedded_payload_size_complete", "backup_file_manifest_match"})
    return {"snapshot_bound": True, "persistent_chat_reference_coverage_complete": complete,
            "media_ownership_checked": False, "original_bytes_authenticated": False, "counts": dict(outcomes)}


def identity(path):
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def has_sidecars(path):
    return any(Path(str(path) + suffix).exists() for suffix in ("-wal", "-shm", "-journal"))


def inspect(path, account_map=None, media_manifest=None, media_directory=None, pair_plan_path=None,
            message_plan_path=None, source_namespace=None, include_photos=False, *,
            verify_message_plan_path=None, expected_message_plan_sha256=None, group_plan_path=None,
            group_message_plan_path=None, verify_group_plans=None):
    write_scope = any(candidate is not None for candidate in
                      (message_plan_path, pair_plan_path, group_plan_path, group_message_plan_path))
    if verify_message_plan_path is not None and (write_scope or verify_group_plans is not None):
        raise ManifestError("message_plan_verify_requires_read_only_mode")
    if verify_group_plans is not None and write_scope:
        raise ManifestError("group_plan_verify_requires_read_only_mode")
    group_text_requested = group_message_plan_path is not None or verify_group_plans is not None
    message_scope_requested = message_plan_path is not None or verify_message_plan_path is not None
    signature = identity(path)
    if not path.is_file() or has_sidecars(path):
        raise ValueError("Supply a standalone SQLite backup with no journal or WAL sidecars.")
    digest = hashlib.sha256()
    with path.open("rb") as backup:
        fstat = os.fstat(backup.fileno())
        if (fstat.st_dev, fstat.st_ino) != signature[:2]:
            raise ValueError("SQLite snapshot changed before reading.")
        if backup.read(16) != b"SQLite format 3\x00":
            raise ValueError("Input is not a SQLite snapshot.")
        backup.seek(0)
        for chunk in iter(lambda: backup.read(1024 * 1024), b""):
            digest.update(chunk)
    if identity(path) != signature or has_sidecars(path):
        raise ValueError("SQLite snapshot changed while hashing.")
    snapshot_hash = digest.hexdigest()
    map_report = None
    media_report = None
    pair_document = None
    group_document = None
    group_messages = None
    group_scope_requested = group_plan_path is not None or group_text_requested
    group_exclusions = {}
    message_document = None
    excluded_messages = None
    timestamp_ties = None
    unread_counts = None
    db = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        tables = {x[0] for x in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")}
        differences = {}
        for table, required in REQUIRED.items():
            columns = {col[1] for col in db.execute(f'PRAGMA table_info("{table}")')} if table in tables else set()
            missing = sorted(set(required) - columns)
            if missing:
                differences[table] = missing
        counts = {table: db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
                  for table in (*REQUIRED, *OTHER) if table in tables}
        checks = {}
        integrity = all(row[0] == "ok" for row in db.execute("PRAGMA quick_check"))
        orphan_rows = sum(1 for _ in db.execute("PRAGMA foreign_key_check"))
        if integrity and not differences:
            checks = {name: db.execute(sql).fetchone()[0] for name, sql in CHECKS.items()}
            checks["media_paths_without_complete_embedded_payload"] = db.execute(MEDIA_CHECK).fetchone()[0]
            if account_map is not None:
                if pair_plan_path is None and not message_scope_requested and not group_scope_requested:
                    map_report = inspect_account_map(db, account_map, snapshot_hash)
                else:
                    links, map_digest = read_account_map(account_map, snapshot_hash, return_digest=True)
                    map_report = inspect_account_map(db, account_map, snapshot_hash, reviewed_links=links)
                    if not orphan_rows and map_report.get("coverage_complete"):
                        if group_scope_requested:
                            source_rooms = {} if group_text_requested else None
                            group_document, group_exclusions = group_roster_plan(
                                db, links, snapshot_hash, map_digest, source_namespace, source_rooms)
                            if group_text_requested:
                                group_messages, message_exclusions, group_order = group_message_plan(
                                    db, links, group_document, source_rooms)
                        if pair_plan_path is not None or message_scope_requested:
                            pair_document = direct_pair_plan(db, links, snapshot_hash, map_digest)
                        if message_scope_requested:
                            (message_document, excluded_messages, timestamp_ties,
                             unread_counts, photo_counts, order_report) = direct_message_plan(
                                db, links, pair_document, source_namespace, include_photos)
            if media_manifest is not None:
                media_report = inspect_media_backup(db, media_manifest, media_directory, snapshot_hash)
    finally:
        db.close()
    if identity(path) != signature or has_sidecars(path):
        raise ValueError("SQLite snapshot changed while being inspected; use a fresh standalone backup.")
    if pair_plan_path is not None and pair_document is None:
        raise ManifestError("pair_plan_source_checks_incomplete")
    if message_scope_requested and message_document is None:
        raise ManifestError("message_plan_source_checks_incomplete")
    if group_scope_requested and group_document is None:
        raise ManifestError("group_plan_source_checks_incomplete")
    if group_text_requested and group_messages is None:
        raise ManifestError("group_message_plan_source_checks_incomplete")
    group_report = None
    group_message_report = None
    pair_report = None
    message_report = None
    if pair_plan_path is not None:
        pair_report = {"pair_count": len(pair_document["pairs"]),
                       "pair_plan_sha256": write_private_history_scope(pair_plan_path, pair_document, "pair_plan"),
                       "authorizes_import": False}
    if message_scope_requested:
        if verify_message_plan_path is not None:
            plan_digest = verify_private_history_scope(
                verify_message_plan_path, expected_message_plan_sha256, message_document, "message_plan")
            if identity(path) != signature or has_sidecars(path):
                raise ManifestError("message_plan_snapshot_changed")
        else:
            plan_digest = write_private_history_scope(message_plan_path, message_document, "message_plan")
        message_report = {
            "message_count": len(message_document["messages"]),
            "ordinary_direct_messages_not_in_scope": excluded_messages,
            "same_instant_messages_after_first": timestamp_ties,
            "native_timeline_projection": order_report,
            "recipient_unread_state_counts": unread_counts,
            **({"direct_photo_preflight_counts": photo_counts} if include_photos else {}),
            "message_plan_sha256": plan_digest,
            **({"reviewed_source_plan_matches": True} if verify_message_plan_path is not None else {}),
            "authorizes_import": False,
        }
    if group_plan_path is not None:
        group_report = {
            "group_count": len(group_document["groups"]),
            "excluded_groups_by_reason": group_exclusions,
            "group_plan_sha256": write_private_history_scope(group_plan_path, group_document, "group_plan"),
            "authorizes_import": False,
        }
    if group_text_requested:
        if verify_group_plans is not None:
            roster_path, text_path, roster_sha, text_sha = verify_group_plans
            roster_digest = verify_private_history_scope(roster_path, roster_sha, group_document, "group_plan")
            if roster_digest != group_messages["group_roster_plan_sha256"]:
                raise ManifestError("reviewed_group_plan_audience_mismatch")
            text_digest = verify_private_history_scope(text_path, text_sha, group_messages, "group_message_plan")
            if identity(path) != signature or has_sidecars(path):
                raise ManifestError("group_message_plan_snapshot_changed")
        else:
            text_digest = write_private_history_scope(group_message_plan_path, group_messages, "group_message_plan")
        group_message_report = {
            "group_roster_plan_sha256": group_messages["group_roster_plan_sha256"],
            "group_message_plan_sha256": text_digest,
            **({"reviewed_source_plans_match": True} if verify_group_plans is not None else {}),
            "candidate_count": len(group_messages["messages"]),
            "excluded_messages_by_reason": message_exclusions,
            "excluded_groups_by_reason": group_exclusions,
            "native_timeline_projection": group_order,
            "authorizes_import": False,
        }
    return {
        "snapshot_sha256": snapshot_hash,
        **({"direct_pair_plan": pair_report} if pair_report is not None else {}),
        **({"group_roster_plan": group_report} if group_report is not None else {}),
        **({"group_message_plan": group_message_report} if group_message_report is not None else {}),
        **({"direct_message_plan": message_report} if message_report is not None else {}),
        **({"account_map": map_report} if account_map is not None else {}),
        **({"media_backup": media_report} if media_manifest is not None else {}),
        "legacy_tables_seen": len(tables),
        "counts": counts,
        "missing_required_columns": differences,
        "sqlite_quick_check_passed": integrity,
        "foreign_key_violations": orphan_rows,
        "checks": checks,
        "cutover_authorized": False,
        "outstanding_cutover_requirements": [
            "Confirm the snapshot's provenance, currentness and whether it represents production.",
            "Verify legacy and Go account ownership. Do not invent credentials, age, contact consent, or identity claims.",
            "Reconcile media bytes and access, rooms and messages, retirement receipts, and every unsupported record family.",
            "Rehearse isolated PostgreSQL import, permission checks and rollback before redirecting clients.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="path to a standalone, read-only SQLite backup")
    parser.add_argument("--account-map", type=Path, help="private ownership mapping for this exact snapshot")
    parser.add_argument("--media-manifest", type=Path, help="private manifest of missing persistent chat attachments")
    parser.add_argument("--media-directory", type=Path, help="flat, standalone backup directory to inspect read-only")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--write-group-message-plan", type=Path, help="write a new private group text-candidate scope")
    scope.add_argument("--write-group-roster-plan", type=Path, help="write a new private group roster scope only")
    scope.add_argument("--write-direct-pair-plan", type=Path, help="write only a new, private ordinary-DM scope file")
    scope.add_argument("--write-direct-message-plan", type=Path, help="write a new private ID and ordering scope for plain DMs")
    scope.add_argument("--verify-direct-message-plan", type=Path,
                       help="read and compare an existing private plan against the source; write nothing")
    scope.add_argument("--verify-group-plans", type=Path, nargs=2, metavar=("ROSTER", "TEXT"),
                       help="compare both private group plans to the same source; write nothing")
    parser.add_argument("--expected-group-roster-sha256", help="independently reviewed roster plan digest")
    parser.add_argument("--expected-group-message-sha256", help="independently reviewed group text plan digest")
    parser.add_argument("--require-exact-native-order", action="store_true",
                        help="fail the read-only review if original timestamps would reorder messages")
    parser.add_argument("--expected-message-plan-sha256", help="independently reviewed digest for verification mode")
    parser.add_argument("--source-namespace", help="stable reviewed 32-hex identifier for this legacy installation")
    parser.add_argument("--include-embedded-direct-photos", action="store_true",
                        help="include narrowly scoped embedded JPEG, PNG and WebP photos in the private message plan")
    args = parser.parse_args()
    message_scope_requested = args.write_direct_message_plan is not None or args.verify_direct_message_plan is not None
    if args.include_embedded_direct_photos and not message_scope_requested:
        parser.error("--include-embedded-direct-photos needs a direct message plan mode")
    group_scope_requested = any(plan is not None for plan in
                                (args.write_group_roster_plan, args.write_group_message_plan, args.verify_group_plans))
    if (args.write_direct_pair_plan is not None or message_scope_requested or group_scope_requested) and args.account_map is None:
        parser.error("a migration scope needs --account-map")
    if message_scope_requested or group_scope_requested:
        if args.source_namespace is None or TARGET_ACCOUNT_ID.fullmatch(args.source_namespace) is None:
            parser.error("message and group roster plans need a reviewed --source-namespace")
    elif args.source_namespace is not None:
        parser.error("--source-namespace applies only to message and group roster plans")
    if args.require_exact_native_order and args.verify_direct_message_plan is None:
        parser.error("--require-exact-native-order needs --verify-direct-message-plan")
    if args.verify_direct_message_plan is not None:
        if args.expected_message_plan_sha256 is None or not FILE_DIGEST.fullmatch(args.expected_message_plan_sha256):
            parser.error("--verify-direct-message-plan needs --expected-message-plan-sha256")
    elif args.expected_message_plan_sha256 is not None:
        parser.error("--expected-message-plan-sha256 applies only to verification mode")
    group_digests = (args.expected_group_roster_sha256, args.expected_group_message_sha256)
    verify_group_plans = None
    if args.verify_group_plans is not None:
        if not all(digest is not None and FILE_DIGEST.fullmatch(digest) for digest in group_digests):
            parser.error("--verify-group-plans needs both expected group digests")
        verify_group_plans = (*args.verify_group_plans, *group_digests)
    elif any(digest is not None for digest in group_digests):
        parser.error("expected group digests apply only to --verify-group-plans")
    if (args.media_manifest is None) != (args.media_directory is None):
        parser.error("--media-manifest and --media-directory must be used together")
    try:
        result = inspect(args.snapshot.resolve(strict=True), args.account_map, args.media_manifest, args.media_directory,
                         args.write_direct_pair_plan, args.write_direct_message_plan, args.source_namespace,
                         args.include_embedded_direct_photos,
                         verify_message_plan_path=args.verify_direct_message_plan,
                         expected_message_plan_sha256=args.expected_message_plan_sha256,
                         group_plan_path=args.write_group_roster_plan,
                         group_message_plan_path=args.write_group_message_plan,
                         verify_group_plans=verify_group_plans)
    except ManifestError as error:
        print(str(error), file=sys.stderr)
        return 2
    except ValueError:
        print("Cannot inspect the snapshot; supply an unchanged standalone SQLite backup.", file=sys.stderr)
        return 2
    except (OSError, sqlite3.Error):
        # Do not surface raw database errors, paths, or row values.
        print("Cannot inspect the SQLite snapshot; verify its format, integrity and read access.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    if (args.require_exact_native_order and not result["direct_message_plan"]["native_timeline_projection"][
            "exact_native_order_at_unchanged_timestamps"]):
        return 1
    return int(not result["sqlite_quick_check_passed"] or bool(result["foreign_key_violations"])
               or bool(result["missing_required_columns"])
               or (args.account_map is not None and not (result["account_map"] or {}).get("coverage_complete"))
               or (args.media_manifest is not None and not (result["media_backup"] or {}).get(
                   "persistent_chat_reference_coverage_complete")))


if __name__ == "__main__":
    sys.exit(main())
