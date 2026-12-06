package app.pulse.feature.calls

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import app.pulse.domain.model.NativeCallAlert
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import app.pulse.core.link.PulseDeepLink

/**
 * R8 Task 3-c - the TELECOM FALLBACK ring surface. When Telecom (self-managed
 * ConnectionService) is unavailable - pre-O devices, a refused registration,
 * an OEM policy rejection - the 1:1 incoming ring still surfaces through a
 * full-screen-intent, high-priority CALL notification on top of the existing
 * in-app ring UI. Never a fake "system call": the notification deep-links
 * into the conversation where the ring UI + answer controls live.
 *
 * The same surface carries the remote-push call rings (FCM `kind: call|gcall`)
 * from the app module - one channel, one honest idiom.
 */
object CallRingNotifier {

    /** Distinct from CallForegroundService's LOW "pulse_calls" ongoing channel. */
    const val CHANNEL_ID = "pulse_calls_ring"
    private const val NATIVE_TAG="native-call:"
    private const val NATIVE_DEADLINE = "app.pulse.nativeCallPresentationUntil"
    private val lock=Any()
    private val retired=LinkedHashMap<String,Long>()
    private data class PresentedRing(val until: Long, val retainUntil: Long)
    private val presented = LinkedHashMap<String, PresentedRing>()
    private val main=Handler(Looper.getMainLooper())

    private fun NativeCallAlert.asExtras()=Bundle().apply{
        putString("attentionSource",source); putString("kind",kind)
        putString("conversationId",roomId); putString("callId",callId)
        putString("recipientUserId",recipient); putString("origin",origin); putString("expiresAt",expiresAt)
    }
    private fun decode(extras:Bundle):NativeCallAlert?=NativeCallAlert.decode(
        extras.getString("attentionSource"),extras.getString("kind"),extras.getString("callId"),
        extras.getString("conversationId"),extras.getString("recipientUserId"),extras.getString("origin"),
        extras.getString("expiresAt"),allowExpired=true,
    )

    /** Only exact native records posted by this process family, never legacy rings. */
    fun deliveredNative(context:Context,owner:String,gateway:String):List<NativeCallAlert>{
        if(Build.VERSION.SDK_INT<Build.VERSION_CODES.M)return emptyList()
        val nm=context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        return runCatching{
            nm.activeNotifications.asSequence().mapNotNull{n->
                if(n.id!=0 || n.tag?.startsWith(NATIVE_TAG)!=true)return@mapNotNull null
                decode(n.notification.extras)?.takeIf{alert->
                    n.tag==NATIVE_TAG+alert.identityDigest() && alert.matchesScope(owner,gateway)
                }
            }.take(16).toList()
        }.getOrDefault(emptyList())
    }

    /** Remove only rings delivered for the account and origin being retired. */
    fun retireDelivered(context: Context, owner: String, gateway: String, cutoff: Long) {
        if (owner.isBlank() || Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return
        synchronized(lock) {
            runCatching {
                val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
                for (item in manager.activeNotifications) {
                    if (item.id != 0 || item.postTime > cutoff || item.tag?.startsWith(NATIVE_TAG) != true) continue
                    val alert = decode(item.notification.extras) ?: continue
                    if (item.tag == NATIVE_TAG + alert.identityDigest() && alert.matchesScope(owner, gateway)) {
                        retractNative(context, alert) { true }
                    }
                }
            }
        }
    }

    /** A closed exact ring can't be recreated by an in-flight older FCM hint. */
    fun retractNative(context:Context,alert:NativeCallAlert,isCurrent:()->Boolean){
        val nm=context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val tag=NATIVE_TAG+alert.identityDigest()
        synchronized(lock){
            if(!isCurrent())return
            val now=System.currentTimeMillis()
            retired.entries.removeAll{it.value<=now}
            if(alert.expiresMs>now){
                if(retired.size>=256) retired.keys.firstOrNull()?.let(retired::remove)
                retired[tag]=alert.expiresMs
            }
            presented.remove(tag)
            runCatching{nm.cancel(tag,0)}
        }
    }

    /**
     * A fresh signed receipt can shorten an existing tray alert without
     * rebuilding it, waking the screen, or alerting a second time.
     */
    fun shortenDeliveredNative(context: Context, alert: NativeCallAlert, confirmedUntil: Long, isCurrent: () -> Boolean) {
        if (confirmedUntil >= alert.expiresMs) return
        val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val tag = NATIVE_TAG + alert.identityDigest()
        synchronized(lock) {
            val now = System.currentTimeMillis()
            if (!isCurrent() || alert.expiresMs <= now || (retired[tag] ?: 0L) > now) return
            presented.entries.removeAll { it.value.retainUntil <= now }
            val existing = presented[tag]
            if (existing != null && existing.until <= confirmedUntil) return
            if (existing == null && presented.size >= 256) {
                presented.entries.minByOrNull { it.value.retainUntil }?.key?.let(presented::remove)
            }
            presented[tag] = PresentedRing(confirmedUntil, maxOf(alert.expiresMs, existing?.retainUntil ?: 0L))
            if (confirmedUntil <= now) {
                runCatching { nm.cancel(tag, 0) }
            } else {
                scheduleExactExpiry(nm, tag, confirmedUntil, now)
            }
        }
    }

    private fun scheduleExactExpiry(nm: NotificationManager, tag: String, until: Long, now: Long) {
        main.postDelayed({
            synchronized(lock) {
                val observed = presented[tag]
                if (observed?.until == until || observed == null) {
                    runCatching { nm.cancel(tag, 0) }
                }
            }
        }, until - now)
    }

    fun ensureChannel(context: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (nm.getNotificationChannel(CHANNEL_ID) == null) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                "Calls",
                NotificationManager.IMPORTANCE_HIGH,
            ).apply {
                description = "Incoming Pulse calls"
                enableVibration(true)
                vibrationPattern = longArrayOf(0, 400, 250, 400)
                setSound(
                    android.media.RingtoneManager.getDefaultUri(android.media.RingtoneManager.TYPE_RINGTONE),
                    android.media.AudioAttributes.Builder()
                        .setUsage(android.media.AudioAttributes.USAGE_NOTIFICATION_RINGTONE)
                        .setContentType(android.media.AudioAttributes.CONTENT_TYPE_SONIFICATION)
                        .build(),
                )
            }
            nm.createNotificationChannel(channel)
        }
    }

    /**
     * Post the incoming-call ring notification. Returns true when a real
     * notification was posted (POST_NOTIFICATIONS granted on 33+); a silent
     * false is the honest "no notification surfaced" signal.
     */
    fun showIncoming(
        context: Context,
        title: String,
        body: String,
        conversationId: String?,
        notificationId: Int,
        timeoutMillis: Long = 45_000,
        nativeAlert:NativeCallAlert?=null,
        confirmedNativeUntil: Long? = null,
        canPresentNative: () -> Boolean = { true },
    ): Boolean {
        if (timeoutMillis <= 0) return false
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(context, android.Manifest.permission.POST_NOTIFICATIONS) !=
            PackageManager.PERMISSION_GRANTED
        ) {
            return false
        }
        ensureChannel(context)
        val deepLink = conversationId?.takeIf { it.isNotBlank() }
            ?.let { PulseDeepLink.roomUri(it) }
        val nativeKey=nativeAlert?.identityDigest()
        // The explicit launcher and separate opaque data identity prevent two
        // rings in one chat from updating each other's pending intent.
        val launch = if(nativeAlert!=null && nativeKey!=null){
            context.packageManager.getLaunchIntentForPackage(context.packageName)?.apply{
                data=Uri.parse("pulse-native-call://alert/"+nativeKey)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
                putExtra("attentionSource",nativeAlert.source)
                putExtra("kind",nativeAlert.kind)
                putExtra("conversationId",nativeAlert.roomId)
                putExtra("callId",nativeAlert.callId)
                putExtra("recipientUserId",nativeAlert.recipient)
                putExtra("origin",nativeAlert.origin)
                putExtra("expiresAt",nativeAlert.expiresAt)
            } ?: return false
        } else deepLink?.let { uri ->
            Intent(Intent.ACTION_VIEW, Uri.parse(uri)).apply {
                setPackage(context.packageName)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
            }
        } ?: context.packageManager.getLaunchIntentForPackage(context.packageName) ?: return false
        val contentPi = PendingIntent.getActivity(
            context,
            notificationId,
            launch,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE or
                (if(nativeAlert!=null)PendingIntent.FLAG_ONE_SHOT else 0),
        )
        val builder = NotificationCompat.Builder(context, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setContentTitle(title)
            .setContentText(body)
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setCategory(NotificationCompat.CATEGORY_CALL)
            .setContentIntent(contentPi)
            .setAutoCancel(true)
            .setTimeoutAfter(timeoutMillis.coerceAtMost(if(nativeAlert==null)45_000 else 120_000))
        // Remote alerts are explicit taps. Preserve the existing Telecom-
        // unavailable local fallback and its private full-screen presenter.
        if(nativeAlert==null)builder.setFullScreenIntent(contentPi,true)
        else builder.addExtras(nativeAlert.asExtras())
        return runCatching {
            val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if(nativeKey!=null && nativeAlert!=null){
                val tag=NATIVE_TAG+nativeKey
                synchronized(lock) {
                    val now = System.currentTimeMillis()
                    retired.entries.removeAll { it.value <= now }
                    presented.entries.removeAll { it.value.retainUntil <= now }
                    if (!canPresentNative() || nativeAlert.expiresMs <= now || retired.containsKey(tag)) {
                        return@synchronized false
                    }
                    // Never let a duplicate with a slower or missing signed read
                    // extend the earliest deadline already known for this ring.
                    val remembered = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && presented[tag] == null) {
                        runCatching {
                            nm.activeNotifications.firstOrNull { it.id == 0 && it.tag == tag }
                                ?.notification?.extras?.getLong(NATIVE_DEADLINE, 0L)
                                ?.takeIf { it > 0L }
                        }.getOrNull()
                    } else null
                    val previous = presented[tag] ?: remembered?.let { PresentedRing(it, nativeAlert.expiresMs) }
                    val until = minOf(nativeAlert.expiresMs, confirmedNativeUntil ?: Long.MAX_VALUE,
                        previous?.until ?: Long.MAX_VALUE)
                    if (until <= now) {
                        nm.cancel(tag, 0)
                    } else if (previous == null || until < previous.until) {
                        builder.addExtras(Bundle().apply { putLong(NATIVE_DEADLINE, until) })
                        nm.notify(tag, 0, builder.setOnlyAlertOnce(true).setTimeoutAfter(until - now).build())
                    }
                    // Before Android O, re-arm the in-process timeout if a
                    // still-visible alert was recovered after a restart.
                    if (until > now && Build.VERSION.SDK_INT < Build.VERSION_CODES.O &&
                        (presented[tag] == null || previous?.until != until)
                    ) {
                        scheduleExactExpiry(nm, tag, until, now)
                    }
                    if (presented[tag] == null && presented.size >= 256) {
                        presented.entries.minByOrNull { it.value.retainUntil }?.key?.let(presented::remove)
                    }
                    presented[tag] = PresentedRing(until, maxOf(nativeAlert.expiresMs, previous?.retainUntil ?: 0L))
                    until > now
                }
            }else{
                nm.notify(notificationId,builder.build())
                true
            }
        }.getOrDefault(false)
    }

    /** Best-effort cancel of one posted ring (the app opened / call ended). */
    fun cancel(context: Context, notificationId: Int) {
        runCatching {
            val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            nm.cancel(notificationId)
        }
    }
}
