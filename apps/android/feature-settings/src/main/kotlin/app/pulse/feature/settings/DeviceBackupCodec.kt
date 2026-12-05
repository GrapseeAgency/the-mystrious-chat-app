package app.pulse.feature.settings

import app.pulse.domain.settings.DevicePreferenceBackup
import java.security.SecureRandom
import java.text.Normalizer
import javax.crypto.Cipher
import javax.crypto.Mac
import javax.crypto.spec.GCMParameterSpec
import javax.crypto.spec.SecretKeySpec
import kotlin.coroutines.coroutineContext
import kotlinx.coroutines.ensureActive
import org.json.JSONObject

/**
 * ANUXDEV1: 8 magic bytes, 16 salt, 12 IV, AES-256-GCM ciphertext + 16 tag.
 * Full header is authenticated. PBKDF2-HMAC-SHA256, fixed 600k iterations,
 * one 32-byte block, UTF-8 / NFC. Fixed work factor prevents untrusted files
 * from selecting expensive parameters. No credentials or identifiers in JSON.
 */
internal object DeviceBackupCodec {
    const val MAX_BYTES = 8192
    private const val ITERATIONS = 600_000
    private const val HEADER_LENGTH = 36
    private val magic = "ANUXDEV1".encodeToByteArray()
    private val fields = setOf("motion", "textSize", "contrast", "photoDownload", "photoQuality")
    private val rng = SecureRandom()

    fun acceptable(passphrase: String): Boolean {
        val normalized = Normalizer.normalize(passphrase, Normalizer.Form.NFC)
        return normalized.codePointCount(0, normalized.length) >= 12 &&
            normalized.encodeToByteArray().size <= 256 && normalized.any { !it.isWhitespace() }
    }

    suspend fun seal(value: DevicePreferenceBackup, passphrase: String): ByteArray {
        value.validated()
        val salt = ByteArray(16).also(rng::nextBytes)
        val iv = ByteArray(12).also(rng::nextBytes)
        val header = magic + salt + iv
        val plaintext = JSONObject()
            .put("motion", value.motion).put("textSize", value.textSize)
            .put("contrast", value.contrast).put("photoDownload", value.photoDownload)
            .put("photoQuality", value.photoQuality).toString().encodeToByteArray()
        return try {
            header + crypt(Cipher.ENCRYPT_MODE, plaintext, header, passphrase)
        } finally {
            plaintext.fill(0)
        }
    }

    fun hasSupportedEnvelope(bytes: ByteArray): Boolean =
        bytes.size in (HEADER_LENGTH + 17)..MAX_BYTES && bytes.copyOfRange(0, magic.size).contentEquals(magic)

    suspend fun open(bytes: ByteArray, passphrase: String): DevicePreferenceBackup {
        require(hasSupportedEnvelope(bytes))
        val header = bytes.copyOfRange(0, HEADER_LENGTH)
        val plain = crypt(Cipher.DECRYPT_MODE, bytes.copyOfRange(HEADER_LENGTH, bytes.size), header, passphrase)
        return try {
            val json = JSONObject(plain.decodeToString())
            require(json.keys().asSequence().toSet() == fields && json.get("contrast") is Boolean)
            DevicePreferenceBackup(json.get("motion") as String, json.get("textSize") as String,
                json.getBoolean("contrast"), json.get("photoDownload") as String,
                json.get("photoQuality") as String).validated()
        } finally {
            plain.fill(0)
        }
    }

    private suspend fun crypt(mode: Int, input: ByteArray, header: ByteArray, phrase: String): ByteArray {
        require(acceptable(phrase))
        val password = Normalizer.normalize(phrase, Normalizer.Form.NFC).encodeToByteArray()
        val salt = header.copyOfRange(8, 24)
        val key = try { derive(password, salt) } finally { password.fill(0) }
        return try {
            Cipher.getInstance("AES/GCM/NoPadding").run {
                init(mode, SecretKeySpec(key, "AES"), GCMParameterSpec(128, header.copyOfRange(24, 36)))
                updateAAD(header)
                doFinal(input)
            }
        } finally {
            key.fill(0)
        }
    }

    // Android 21–25 lack the PBKDF2-HMAC-SHA256 SecretKeyFactory.
    // RFC 8018 F for block index 1 using Android's HMAC primitive; no
    // platform-dependent password conversion or allocation per round.
    private suspend fun derive(password: ByteArray, salt: ByteArray): ByteArray {
        val mac = Mac.getInstance("HmacSHA256")
        mac.init(SecretKeySpec(password, "HmacSHA256"))
        val first = salt + byteArrayOf(0, 0, 0, 1)
        val result = mac.doFinal(first)
        var u = result.copyOf()
        var v = ByteArray(32)
        try {
            val job = coroutineContext
            repeat(ITERATIONS - 1) { i ->
                if (i % 4096 == 0) job.ensureActive()
                mac.update(u)
                mac.doFinal(v, 0)
                for (j in result.indices) result[j] = (result[j].toInt() xor v[j].toInt()).toByte()
                val next = v
                v = u
                u = next
            }
            return result
        } catch (error: Throwable) {
            result.fill(0)
            throw error
        } finally {
            u.fill(0)
            v.fill(0)
        }
    }
}
