package app.pulse.android

import android.app.Application
import android.os.Build
import android.os.Process
import androidx.annotation.RequiresApi
import androidx.core.app.AppComponentFactory

/** Never instantiate the Hilt application inside the isolated PDF process. */
@RequiresApi(Build.VERSION_CODES.P)
class PulseProcessFactory : AppComponentFactory() {
    override fun instantiateApplicationCompat(cl: ClassLoader, className: String): Application =
        if (Process.isIsolated()) Application() else super.instantiateApplicationCompat(cl, className)
}
