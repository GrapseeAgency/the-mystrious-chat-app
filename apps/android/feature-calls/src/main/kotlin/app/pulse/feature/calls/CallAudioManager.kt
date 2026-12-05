package app.pulse.feature.calls

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.AudioDeviceCallback
import androidx.core.content.ContextCompat
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import android.media.AudioAttributes
import android.media.AudioDeviceInfo
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.os.Build
import android.os.Handler
import android.os.Looper
import app.pulse.core.audio.AudioOwnership
import java.util.UUID

internal enum class CallOutput(val title:String){
    SPEAKER("Speaker"), RECEIVER("Earpiece"), BLUETOOTH("Bluetooth"),
    HEADPHONES("Headphones"), EXTERNAL("External audio"), SYSTEM("System audio"), INACTIVE("Audio")
}

internal data class CallAudioRoute(val output:CallOutput=CallOutput.INACTIVE,val canToggleSpeaker:Boolean=false) {
    val description:String get() = if(!canToggleSpeaker) "Call audio: ${output.title}"
        else if(output==CallOutput.SPEAKER) "Call audio: Speaker. Use system audio routing"
        else "Call audio: ${output.title}. Switch to speaker"
}

/** Compatibility-safe route owner. Device focus/interruption acceptance is still required. */
class CallAudioManager(context: Context) {
    private val appContext=context.applicationContext
    private val _route=MutableStateFlow(CallAudioRoute())
    internal val route:StateFlow<CallAudioRoute> = _route.asStateFlow()
    private var stopRouteObservation:(()->Unit)?=null
    private var setSpeakerDevice=false
    private var legacySpeakerTouched=false
    private val am = context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    private val token = UUID.randomUUID().toString()
    private var focusRequest: AudioFocusRequest? = null
    private var active = false
    private var savedMode = AudioManager.MODE_NORMAL
    private var savedSpeaker = false
    var onFocusLost: ((transient: Boolean) -> Unit)? = null
    private val main = Handler(Looper.getMainLooper())
    private var focusEpoch = UUID.randomUUID()
    private var focusListener: AudioManager.OnAudioFocusChangeListener? = null

    /** No media should be created until BOTH ownership and OS focus are granted. */
    @Suppress("DEPRECATION")
    fun acquire(): Boolean {
        if (active) return true
        if (!AudioOwnership.shared.acquireExclusive(token)) return false
        val ticket = UUID.randomUUID()
        focusEpoch = ticket
        val listener = AudioManager.OnAudioFocusChangeListener { change ->
            if (callFocusPolicyFor(change) == CallFocusPolicy.END_CALL) {
                // Privacy-first policy: end, never silently resume a microphone.
                // The listener reports whether the loss was TRANSIENT so the
                // engine can spare a still-RINGING call from its own stack's
                // ringback churn (the telecom mirror registers the call and
                // the system's phone ring steals focus for a moment - the
                // call was killing ITSELF within ~120ms of dialing).
                val transient = focusLossIsTransient(change)
                main.post { if (active && focusEpoch == ticket) onFocusLost?.invoke(transient) }
            }
        }
        focusListener = listener
        val granted = runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                val request = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN)
                    .setAudioAttributes(AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_VOICE_COMMUNICATION)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                    .setOnAudioFocusChangeListener(listener)
                    .build()
                focusRequest = request
                am.requestAudioFocus(request)
            } else {
                am.requestAudioFocus(listener, AudioManager.STREAM_VOICE_CALL, AudioManager.AUDIOFOCUS_GAIN)
            }
        }.getOrDefault(AudioManager.AUDIOFOCUS_REQUEST_FAILED) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED
        if (!granted) {
            abandonFocus()
            AudioOwnership.shared.release(token)
            return false
        }
        savedMode = am.mode
        savedSpeaker = if(Build.VERSION.SDK_INT < Build.VERSION_CODES.S) am.isSpeakerphoneOn else false
        active = true
        return runCatching {
            am.mode = AudioManager.MODE_IN_COMMUNICATION
            observeRoute(ticket)
            publishRoute()
            true
        }
            .getOrElse { release(); false }
    }

    @Suppress("DEPRECATION")
    private fun abandonFocus() {
        runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                focusRequest?.let { am.abandonAudioFocusRequest(it) }
            } else { focusListener?.let { am.abandonAudioFocus(it) } }
        }
        focusRequest = null
        focusListener = null
        focusEpoch = UUID.randomUUID()
    }

    fun release() {
        if (!active) return
        active = false
        stopRouteObservation?.invoke()
        stopRouteObservation=null
        _route.value=CallAudioRoute()
        // Clear only our own manual pin, not a route chosen by the system.
        runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                if(setSpeakerDevice && am.communicationDevice?.type == AudioDeviceInfo.TYPE_BUILTIN_SPEAKER)
                    am.clearCommunicationDevice()
            }
            else if(legacySpeakerTouched && Build.VERSION.SDK_INT>=Build.VERSION_CODES.M &&
                am.getDevices(AudioManager.GET_DEVICES_OUTPUTS).none{isAccessory(it.type)}){
                @Suppress("DEPRECATION")
                am.isSpeakerphoneOn = savedSpeaker
            }
            am.mode = savedMode
        }
        setSpeakerDevice=false
        legacySpeakerTouched=false
        abandonFocus()
        AudioOwnership.shared.release(token)
    }

    internal fun toggleSpeaker():Boolean{
        if(!active)return false
        val current=sampleRoute()
        if(!current.canToggleSpeaker){_route.value=current;return false}
        val enable=current.output!=CallOutput.SPEAKER
        val accepted=runCatching{
            if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.S){
                if(enable){
                    val target=am.availableCommunicationDevices.firstOrNull{it.type==AudioDeviceInfo.TYPE_BUILTIN_SPEAKER}
                    (target!=null && am.setCommunicationDevice(target)).also{setSpeakerDevice=it}
                }else{
                    am.clearCommunicationDevice()
                    setSpeakerDevice=false
                    true
                }
            }else{
                @Suppress("DEPRECATION")
                am.isSpeakerphoneOn=enable
                legacySpeakerTouched=true
                setSpeakerDevice=enable
                true
            }
        }.getOrDefault(false)
        // Selected state comes only from a read/callback, not the requested value.
        publishRoute()
        return accepted
    }

    private fun observeRoute(ticket:UUID){
        fun valid()=active && focusEpoch==ticket
        val deviceCallback=if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.M) object:AudioDeviceCallback(){
            override fun onAudioDevicesAdded(devices:Array<out AudioDeviceInfo>){
                if(!valid())return
                if(devices.any{it.isSink && isAccessory(it.type)})yieldSpeakerPin()
                publishRoute()
            }
            override fun onAudioDevicesRemoved(devices:Array<out AudioDeviceInfo>){if(valid())publishRoute()}
        } else null
        val deviceRegistered=deviceCallback!=null && Build.VERSION.SDK_INT>=Build.VERSION_CODES.M &&
            runCatching{am.registerAudioDeviceCallback(deviceCallback,main);true}.getOrDefault(false)
        val stopCommunication=if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.S) observeSelectedDevice(ticket) else null
        val legacyReceiver=if(Build.VERSION.SDK_INT<Build.VERSION_CODES.S) object:BroadcastReceiver(){
            override fun onReceive(context:Context,intent:Intent){if(valid())publishRoute()}
        } else null
        val legacyRegistered=legacyReceiver!=null && runCatching{
            val filter=IntentFilter(AudioManager.ACTION_SCO_AUDIO_STATE_UPDATED)
            if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.Q)filter.addAction(AudioManager.ACTION_SPEAKERPHONE_STATE_CHANGED)
            ContextCompat.registerReceiver(appContext,legacyReceiver,filter,ContextCompat.RECEIVER_NOT_EXPORTED)
            true
        }.getOrDefault(false)
        stopRouteObservation={
            if(deviceRegistered && deviceCallback!=null && Build.VERSION.SDK_INT>=Build.VERSION_CODES.M)
                runCatching{am.unregisterAudioDeviceCallback(deviceCallback)}
            stopCommunication?.invoke()
            if(legacyRegistered && legacyReceiver!=null)runCatching{appContext.unregisterReceiver(legacyReceiver)}
        }
    }

    @androidx.annotation.RequiresApi(Build.VERSION_CODES.S)
    private fun observeSelectedDevice(ticket:UUID):(() -> Unit)?{
        val listener=AudioManager.OnCommunicationDeviceChangedListener{
            if(active&&focusEpoch==ticket){
                val selected=runCatching{am.communicationDevice?.type}.getOrNull()
                if(selected!=null && isAccessory(selected))setSpeakerDevice=false
                publishRoute()
            }
        }
        return runCatching{
            am.addOnCommunicationDeviceChangedListener(appContext.mainExecutor,listener)
            val stop:()->Unit={runCatching{am.removeOnCommunicationDeviceChangedListener(listener)};Unit}
            stop
        }.getOrNull()
    }

    @Suppress("DEPRECATION")
    private fun yieldSpeakerPin(){
        if(!active||!setSpeakerDevice)return
        runCatching{
            if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.S){
                if(am.communicationDevice?.type==AudioDeviceInfo.TYPE_BUILTIN_SPEAKER)am.clearCommunicationDevice()
            }else if(am.isSpeakerphoneOn) am.isSpeakerphoneOn=false
        }
        setSpeakerDevice=false
    }

    private fun isAccessory(type:Int) = type!=AudioDeviceInfo.TYPE_BUILTIN_SPEAKER &&
        type!=AudioDeviceInfo.TYPE_BUILTIN_EARPIECE && type!=AudioDeviceInfo.TYPE_BUILTIN_MIC && type!=AudioDeviceInfo.TYPE_TELEPHONY

    private fun classify(type:Int?):CallOutput=when(type){
        AudioDeviceInfo.TYPE_BUILTIN_SPEAKER -> CallOutput.SPEAKER
        AudioDeviceInfo.TYPE_BUILTIN_EARPIECE -> CallOutput.RECEIVER
        AudioDeviceInfo.TYPE_BLUETOOTH_A2DP, AudioDeviceInfo.TYPE_BLUETOOTH_SCO,
        AudioDeviceInfo.TYPE_BLE_HEADSET, AudioDeviceInfo.TYPE_BLE_SPEAKER,
        AudioDeviceInfo.TYPE_HEARING_AID -> CallOutput.BLUETOOTH
        AudioDeviceInfo.TYPE_WIRED_HEADPHONES, AudioDeviceInfo.TYPE_WIRED_HEADSET,
        AudioDeviceInfo.TYPE_USB_HEADSET -> CallOutput.HEADPHONES
        null, AudioDeviceInfo.TYPE_UNKNOWN -> CallOutput.SYSTEM
        else -> CallOutput.EXTERNAL
    }

    @Suppress("DEPRECATION")
    private fun sampleRoute():CallAudioRoute{
        if(!active)return CallAudioRoute()
        return runCatching{
            if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.S){
                val available=am.availableCommunicationDevices
                val selected=classify(am.communicationDevice?.type)
                val alternate=if(selected==CallOutput.SPEAKER)AudioDeviceInfo.TYPE_BUILTIN_EARPIECE else AudioDeviceInfo.TYPE_BUILTIN_SPEAKER
                val canToggle=(selected==CallOutput.RECEIVER || (selected==CallOutput.SPEAKER && setSpeakerDevice)) &&
                    available.none{isAccessory(it.type)} && available.any{it.type==alternate}
                CallAudioRoute(selected,canToggle)
            }else if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.M){
                val outputs=am.getDevices(AudioManager.GET_DEVICES_OUTPUTS)
                val speaker=am.isSpeakerphoneOn
                val external=outputs.any{isAccessory(it.type)}
                val earpiece=outputs.any{it.type==AudioDeviceInfo.TYPE_BUILTIN_EARPIECE}
                val selected=when{
                    external || am.isBluetoothScoOn -> CallOutput.SYSTEM
                    speaker -> CallOutput.SPEAKER
                    else -> CallOutput.SYSTEM // no selected-device API on these Android versions
                }
                CallAudioRoute(selected,!external && !am.isBluetoothScoOn && earpiece)
            }else CallAudioRoute(CallOutput.SYSTEM)
        }.getOrDefault(CallAudioRoute(CallOutput.SYSTEM))
    }
    private fun publishRoute(){_route.value=sampleRoute()}
}
