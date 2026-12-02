BEGIN IMMEDIATE;
CREATE INDEX IF NOT EXISTS AnuxeveDeletedDM_low_cursor ON AnuxeveDeletedDM(lowId,conversationId);
CREATE INDEX IF NOT EXISTS AnuxeveDeletedDM_high_cursor ON AnuxeveDeletedDM(highId,conversationId);
COMMIT;
