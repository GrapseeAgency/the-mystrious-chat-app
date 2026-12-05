# Portable native settings backup

Settings → Data & Storage can create or restore an encrypted `.anuxeve` file from the platform's document picker. The user chooses where it goes and must keep the passphrase. Android and iOS share the data contract. The app does not open a provider or upload a backup automatically.

This backup covers five device preferences: motion intensity, minimum text size, raised contrast, automatic chat-photo loading and chat-photo quality. Messages, unsent drafts, attachments, credentials, account or privacy settings, notifications, locations and app permissions are never exported or replaced. The existing OS limits and accessibility preferences still take priority. Restoring requires a readable, authenticated file plus explicit review and confirmation.

## ANUXDEV1

The file limit is 8 KiB. The header consists of ASCII `ANUXDEV1`, 16 random salt bytes, and 12 random nonce bytes. It is authenticated as AES-GCM associated data. The remainder is the encrypted UTF-8 JSON object followed by its 16-byte authentication tag. The 32-byte AES key is derived from the UTF-8 NFC-normalized passphrase with PBKDF2-HMAC-SHA-256, using the stored salt and exactly 600,000 iterations. The file cannot supply any algorithm, work factor or archive size setting. The v1 JSON keys are `motion`, `textSize`, `contrast` (Boolean), `photoDownload`, and `photoQuality`. Import rejects unknown fields and values. No passphrase or derived key is persisted.

A later authorized device pass should verify two-way Android/iOS transfer, the wrong-passphrase and modified-file flow, typical document-provider behavior, source/data bounds, and that unrelated settings never change. No executed verification is implied by this document.
