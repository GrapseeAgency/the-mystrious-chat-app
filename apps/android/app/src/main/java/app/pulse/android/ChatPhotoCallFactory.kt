package app.pulse.android

import android.content.Context
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.os.Build
import app.pulse.ui.media.UnmeteredChatPhotoRequest
import okhttp3.Call
import okhttp3.ConnectionPool
import okhttp3.Dispatcher
import okhttp3.Dns
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.IOException

/** Coil tags are process-local metadata, not headers. Ordinary requests keep
 * the existing client; an automatic unmetered request has no default-route fallback. */
internal class ChatPhotoCallFactory(context: Context, private val ordinary: OkHttpClient) : Call.Factory {
    private val manager = context.applicationContext.getSystemService(Context.CONNECTIVITY_SERVICE) as? ConnectivityManager
    private data class Lane(val network: Network, val client: OkHttpClient)
    private val lock = Any()
    private var lane: Lane? = null
    private val callback = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) = stopIfChanged()
        override fun onLost(network: Network) = stopIfChanged(lost = network)
        override fun onCapabilitiesChanged(network: Network, capabilities: NetworkCapabilities) =
            stopIfChanged(lost = network.takeUnless { capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED) })
    }
    private val observing = Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && manager?.let { connectivity ->
        runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
                connectivity.registerDefaultNetworkCallback(callback)
            } else {
                connectivity.registerNetworkCallback(
                    NetworkRequest.Builder().addCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET).build(), callback,
                )
            }
        }.isSuccess
    } == true

    override fun newCall(request: Request): Call {
        if (request.tag(UnmeteredChatPhotoRequest::class.java) == null) return ordinary.newCall(request)
        val safe = request.newBuilder().tag(UnmeteredChatPhotoRequest::class.java, null).build()
        synchronized(lock) {
            val network = activeUnmetered() ?: throw IOException("Unmetered connection unavailable")
            lane?.takeIf { it.network == network }?.let { return it.client.newCall(safe) }
            stopLane()
            val bound = ordinary.newBuilder()
                .dispatcher(Dispatcher())
                .connectionPool(ConnectionPool())
                .socketFactory(network.socketFactory)
                .dns(object : Dns {
                    override fun lookup(hostname: String): List<java.net.InetAddress> {
                        requireNetwork(network)
                        return network.getAllByName(hostname).toList()
                    }
                })
                // Covers queued work before DNS/connect and before each redirect/exchange.
                .addInterceptor { chain ->
                    requireNetwork(network)
                    chain.proceed(chain.request())
                }
                .addNetworkInterceptor { chain ->
                    requireNetwork(network)
                    val response = chain.proceed(chain.request())
                    if (activeUnmetered() != network) {
                        response.close()
                        throw IOException("Unmetered connection changed")
                    }
                    response
                }
                .build()
            lane = Lane(network, bound)
            return bound.newCall(safe)
        }
    }

    private fun activeUnmetered(): Network? {
        if (!observing || Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return null
        val connectivity = manager ?: return null
        return runCatching {
            val network = connectivity.activeNetwork ?: return@runCatching null
            val capabilities = connectivity.getNetworkCapabilities(network) ?: return@runCatching null
            network.takeIf {
                capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) &&
                    capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED) &&
                    !connectivity.isActiveNetworkMetered && connectivity.activeNetwork == network
            }
        }.getOrNull()
    }

    private fun requireNetwork(network: Network) {
        if (activeUnmetered() != network) throw IOException("Unmetered connection changed")
    }

    private fun stopIfChanged(lost: Network? = null) {
        synchronized(lock) {
            val bound = lane ?: return@synchronized
            if (bound.network == lost || activeUnmetered() != bound.network) stopLane()
        }
    }

    private fun stopLane() {
        lane?.let { old ->
            old.client.dispatcher.cancelAll()
            old.client.connectionPool.evictAll()
        }
        lane = null
    }
}
