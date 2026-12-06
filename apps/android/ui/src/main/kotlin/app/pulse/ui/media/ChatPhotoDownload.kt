package app.pulse.ui.media

import android.content.Context
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.os.Build
import android.os.Handler
import android.os.Looper
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import java.util.concurrent.atomic.AtomicBoolean

val LocalChatPhotoDownload=staticCompositionLocalOf{"any"}
data class ChatPhotoPath(val eligible:Boolean=false,val revision:Long=0L)
val LocalChatUnmetered=staticCompositionLocalOf{ChatPhotoPath()}
val LocalChatPhotoSession=staticCompositionLocalOf<String?>{null}

/** A Coil/OkHttp request tag. Never serialized to a URL or HTTP header. */
object UnmeteredChatPhotoRequest

/** Reads only the current path's metering bit, no network name or telemetry. */
@Suppress("DEPRECATION")
@Composable
fun rememberChatUnmetered(watch:Boolean):ChatPhotoPath{
    val context=LocalContext.current.applicationContext
    val owner=LocalLifecycleOwner.current
    var path by remember(context,watch){mutableStateOf(ChatPhotoPath())}
    DisposableEffect(context,owner,watch){
        val manager=context.getSystemService(Context.CONNECTIVITY_SERVICE) as? ConnectivityManager
        if(!watch||manager==null||Build.VERSION.SDK_INT<Build.VERSION_CODES.M)
            return@DisposableEffect onDispose {}
        val live=AtomicBoolean(true)
        val handler=Handler(Looper.getMainLooper())
        val update=Runnable{
            if(!live.get())return@Runnable
            val eligible=runCatching{
                val network=manager.activeNetwork
                val capabilities=network?.let(manager::getNetworkCapabilities)
                capabilities != null && capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) &&
                    capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED) &&
                    !manager.isActiveNetworkMetered && manager.activeNetwork==network
            }.getOrDefault(false)
            if(path.eligible!=eligible)path=ChatPhotoPath(eligible,path.revision+1)
        }
        fun changed(){
            handler.removeCallbacks(update)
            handler.post(update)
        }
        val callback=object:ConnectivityManager.NetworkCallback(){
            override fun onAvailable(network:Network){changed()}
            override fun onLost(network:Network){changed()}
            override fun onCapabilitiesChanged(network:Network,capabilities:NetworkCapabilities){changed()}
        }
        val registered=runCatching{
            if(Build.VERSION.SDK_INT>=Build.VERSION_CODES.N)manager.registerDefaultNetworkCallback(callback)
            else manager.registerNetworkCallback(NetworkRequest.Builder().addCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET).build(),callback)
        }.isSuccess
        val lifecycle=LifecycleEventObserver{_,event->if(event==Lifecycle.Event.ON_RESUME)changed()}
        owner.lifecycle.addObserver(lifecycle)
        update.run()
        onDispose{
            live.set(false)
            handler.removeCallbacks(update)
            owner.lifecycle.removeObserver(lifecycle)
            if(registered)runCatching{manager.unregisterNetworkCallback(callback)}
        }
    }
    return if(watch) path else ChatPhotoPath()
}

@Composable
fun ChatPhotoDownload(key:String,explicitOpen:Boolean=false,content:@Composable (requireUnmetered:Boolean,onFailure:()->Unit)->Unit){
    val photoKey=key
    val policy=LocalChatPhotoDownload.current
    val path=LocalChatUnmetered.current
    val session=LocalChatPhotoSession.current
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    var visible by remember(lifecycle){mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))}
    var requested by remember(photoKey,session,policy,lifecycle){mutableStateOf(false)}
    var attempt by remember(photoKey,session,policy,lifecycle){mutableStateOf(0L)}
    DisposableEffect(lifecycle,photoKey,session,policy){
        val observer=LifecycleEventObserver{_,event->
            if(event==Lifecycle.Event.ON_PAUSE){visible=false;requested=false;attempt++}
            else if(event==Lifecycle.Event.ON_RESUME)visible=true
        }
        lifecycle.addObserver(observer)
        onDispose{lifecycle.removeObserver(observer)}
    }
    if(visible&&session!=null){
        val activeAutomaticPolicy=policy.takeUnless{explicitOpen||requested}
        val permitted=activeAutomaticPolicy==null||activeAutomaticPolicy=="any"||
            (activeAutomaticPolicy=="unmetered"&&path.eligible)
        val restricted=activeAutomaticPolicy=="unmetered"
        val retry:()->Unit={attempt++}
        val requestManually:()->Unit={requested=true;attempt++}
        if(permitted){
            // Give each load its own state. Errors from a removed Coil painter
            // cannot block a fresh request or clear a later explicit tap.
            androidx.compose.runtime.key(photoKey,session,explicitOpen,activeAutomaticPolicy,path.revision.takeIf{restricted},attempt){
                var failed by remember{mutableStateOf(false)}
                if(failed)TextButton(onClick=retry){
                    Text(if(restricted)"Retry on unmetered network" else "Try loading photo")
                }
                else content(restricted){failed=true}
            }
        }else{
            TextButton(onClick=requestManually){
                Text(if(restricted)"Load photo using any network" else "Load photo")
            }
        }
    }
}
