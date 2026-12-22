package app.pulse.android.mirror

import android.annotation.SuppressLint
import android.net.Uri
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import java.io.ByteArrayInputStream

private const val specimenDomain = "app-magnolia.invalid"
private const val specimenEntry = "/magnolia-sapling.html"
private const val specimenParts = 109
private val specimenFiles = mapOf(
    specimenEntry to "text/html",
    "/magnolia-specimen.css" to "text/css",
    "/magnolia-specimen.js" to "application/javascript",
    "/magnolia-sapling-manifest.js" to "application/javascript",
) + (0 until specimenParts).associate { i ->
    "/magnolia-sapling-p" + i.toString().padStart(3,'0') + ".js" to "application/javascript"
}

@Composable
internal fun MagnoliaSpecimenOption() {
    val context = LocalContext.current
    val assets = context.assets
    val hasAsset = remember(assets) {
        val available = runCatching { assets.list("magnolia")?.toSet().orEmpty() }.getOrElse { emptySet() }
        specimenFiles.keys.all { it.drop(1) in available }
    }
    if (!hasAsset) return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var open by remember { mutableStateOf(false) }
    DisposableEffect(lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, e ->
            if (e == Lifecycle.Event.ON_PAUSE) open = false
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    Column(Modifier.fillMaxWidth()) {
        TextButton(onClick = { open = !open }) {
            Text(if (open) "Close Magnolia specimen" else "View Magnolia sapling specimen")
        }
        if (open) {
            Text("One authored sapling pose, separate from your Living Tree.", color = MirrorArt.TextSoft, fontSize = 12.sp)
            AndroidView(
                factory = { makeMagnoliaSpecimen(it) },
                modifier = Modifier.fillMaxWidth().height(272.dp),
                onRelease = { view -> view.stopLoading(); view.destroy() },
            )
        }
    }
}

@SuppressLint("SetJavaScriptEnabled")
private fun makeMagnoliaSpecimen(context: android.content.Context): WebView = WebView(context).apply {
    setBackgroundColor(android.graphics.Color.TRANSPARENT)
    settings.javaScriptEnabled = true               // Runs only the packaged 3D loader; no native bridge.
    settings.javaScriptCanOpenWindowsAutomatically = false
    settings.domStorageEnabled = false
    settings.allowFileAccess = false
    settings.allowContentAccess = false
    settings.setSupportMultipleWindows(false)
    setDownloadListener { _, _, _, _, _ -> }
    webViewClient = object : WebViewClient() {
        private fun blocked() = WebResourceResponse(
            "text/plain", "utf-8", 403, "Blocked", emptyMap(), ByteArrayInputStream(ByteArray(0)),
        )
        private fun local(uri: Uri, method: String): WebResourceResponse {
            if (method != "GET" || uri.scheme != "https" || uri.host != specimenDomain || uri.port != -1 ||
                uri.encodedAuthority != specimenDomain || uri.encodedQuery != null || uri.encodedFragment != null) return blocked()
            val path = uri.encodedPath ?: return blocked()
            val contentType = specimenFiles[path] ?: return blocked()
            // All requests, including unknown locations, get a synthetic response.
            // This view never uses the network or the app's authenticated API.
            return try {
                WebResourceResponse(contentType, "utf-8", context.assets.open("magnolia$path"))
            } catch (_: java.io.IOException) { blocked() }
        }

        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse =
            local(request.url, request.method)

        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean = true

        @Suppress("DEPRECATION")
        override fun shouldOverrideUrlLoading(view: WebView, url: String): Boolean = true
    }
    loadUrl("https://" + specimenDomain + specimenEntry)
}
