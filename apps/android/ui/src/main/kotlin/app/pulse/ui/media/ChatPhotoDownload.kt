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
val LocalChatUnmetered=staticCompositionLocalOf{false}
val LocalChatPhotoSession=staticCompositionLocalOf<String?>{null}

/** A Coil/OkHttp request tag. Never serialized to a URL or HTTP header. */
object UnmeteredChatPhotoRequest

/** Reads only the current path's metering bit, no network name or telemetry. */
@Suppress("DEPRECATION")
@Composable
fun rememberChatUnmetered(watch:Boolean):Boolean{
    val context=LocalContext.current.applicationContext
    val owner=LocalLifecycleOwner.current
    var allowed by remember(context,watch){mutableStateOf(false)}
    DisposableEffect(context,owner,watch){
        val manager=context.getSystemService(Context.CONNECTIVITY_SERVICE) as? ConnectivityManager
        if(!watch||manager==null||Build.VERSION.SDK_INT<Build.VERSION_CODES.M)
            return@DisposableEffect onDispose {}
        val live=AtomicBoolean(true)
        val handler=Handler(Looper.getMainLooper())
        val update=Runnable{
            if(live.get())allowed=runCatching{
                val network=manager.activeNetwork
                val capabilities=network?.let(manager::getNetworkCapabilities)
                capabilities != null && capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) &&
                    capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED) &&
                    !manager.isActiveNetworkMetered && manager.activeNetwork==network
            }.getOrDefault(false)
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
    return watch&&allowed
}

@Composable
fun ChatPhotoDownload(key:String,explicitOpen:Boolean=false,content:@Composable (requireUnmetered:Boolean,onFailure:()->Unit)->Unit){
    val policy=LocalChatPhotoDownload.current
    val unmetered=LocalChatUnmetered.current
    val session=LocalChatPhotoSession.current
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    var visible by remember(lifecycle){mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))}
    var requested by remember(key,session,lifecycle){mutableStateOf(false)}
    var failed by remember(key,session,lifecycle,policy,unmetered){mutableStateOf(false)}
    var attempt by remember(key,session,lifecycle){mutableStateOf(0L)}
    DisposableEffect(lifecycle,key,session){
        val observer=LifecycleEventObserver{_,event->
            if(event==Lifecycle.Event.ON_PAUSE){visible=false;requested=false;failed=false;attempt++}
            else if(event==Lifecycle.Event.ON_RESUME)visible=true
        }
        lifecycle.addObserver(observer)
        onDispose{lifecycle.removeObserver(observer)}
    }
    val automatic=explicitOpen||policy=="any"||(policy=="unmetered"&&unmetered)
    if(visible&&session!=null&&!failed&&(automatic||requested)){
        val restricted=!explicitOpen&&policy=="unmetered"&&!requested
        val ticket=attempt
        androidx.compose.runtime.key(key,session,restricted,ticket){
            content(restricted){
                if(visible&&attempt==ticket){failed=true;requested=false}
            }
        }
    }else if(visible&&session!=null){
        TextButton(onClick={attempt++;requested=true;failed=false}){Text(if(failed)"Try loading photo" else "Load photo")}
    }
}
