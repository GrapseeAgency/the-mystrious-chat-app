package app.pulse.ui

import androidx.compose.material3.Typography
import androidx.compose.ui.text.font.DeviceFontFamilyName
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.googlefonts.Font as GoogleFontFont
import androidx.compose.ui.text.googlefonts.GoogleFont
import androidx.compose.ui.unit.sp

/**
 * R35 Neo type system - the native mirror of the web's next/font setup
 * (src/app/layout.tsx: Space Grotesk carries the whole UI, JetBrains Mono
 * speaks for timestamps, handles, IDs and stat numerals).
 *
 * Both families load through the Google Play Services downloadable-fonts
 * provider (certs: res/values/font_certs.xml). The trailing platform faces
 * in each chain are the graceful offline fallback: if the provider cannot
 * fetch the font, Compose walks down the family to sans-serif / monospace
 * instead of crashing or blocking - the app is honest offline-first.
 */

private val pulseFontProvider = GoogleFont.Provider(
    providerAuthority = "com.google.android.gms.fonts",
    providerPackage = "com.google.android.gms",
    certificates = R.array.com_google_android_gms_fonts_certs,
)

private val spaceGrotesk = GoogleFont("Space Grotesk")
private val jetBrainsMono = GoogleFont("JetBrains Mono")

/** Display/UI face (weights 400/500/600/700) - fallback: platform sans-serif. */
val PulseDisplayFamily: FontFamily = FontFamily(
    GoogleFontFont(googleFont = spaceGrotesk, fontProvider = pulseFontProvider, weight = FontWeight.Normal),
    GoogleFontFont(googleFont = spaceGrotesk, fontProvider = pulseFontProvider, weight = FontWeight.Medium),
    GoogleFontFont(googleFont = spaceGrotesk, fontProvider = pulseFontProvider, weight = FontWeight.SemiBold),
    GoogleFontFont(googleFont = spaceGrotesk, fontProvider = pulseFontProvider, weight = FontWeight.Bold),
    // Platform fallback chain: DeviceFontFamilyName resolves the platform
    // face by name at draw time (API-safe at every minSdk, no Typeface
    // constants, and degrades to the system default if the face is absent).
    Font(DeviceFontFamilyName("sans-serif"), FontWeight.Normal),
    Font(DeviceFontFamilyName("sans-serif"), FontWeight.Medium),
    Font(DeviceFontFamilyName("sans-serif"), FontWeight.SemiBold),
    Font(DeviceFontFamilyName("sans-serif"), FontWeight.Bold),
)

/** Mono face for timestamps, handles, IDs and stat numerals - fallback: monospace. */
val PulseMonoFamily: FontFamily = FontFamily(
    GoogleFontFont(googleFont = jetBrainsMono, fontProvider = pulseFontProvider, weight = FontWeight.Normal),
    GoogleFontFont(googleFont = jetBrainsMono, fontProvider = pulseFontProvider, weight = FontWeight.Medium),
    GoogleFontFont(googleFont = jetBrainsMono, fontProvider = pulseFontProvider, weight = FontWeight.SemiBold),
    GoogleFontFont(googleFont = jetBrainsMono, fontProvider = pulseFontProvider, weight = FontWeight.Bold),
    Font(DeviceFontFamilyName("monospace"), FontWeight.Normal),
    Font(DeviceFontFamilyName("monospace"), FontWeight.Bold),
)

/** Native UI typography. Platform sans uses Android's language fallbacks and
 * remains available immediately offline; opt-in display and mono faces remain
 * available for product treatments that request them explicitly. */
fun pulseTypography(): Typography {
    val base = Typography()
    val family = FontFamily.SansSerif
    return base.copy(
        displayLarge = base.displayLarge.copy(fontFamily = family, fontWeight = FontWeight.Medium),
        displayMedium = base.displayMedium.copy(fontFamily = family, fontWeight = FontWeight.Medium),
        displaySmall = base.displaySmall.copy(fontFamily = family, fontWeight = FontWeight.Medium),
        headlineLarge = base.headlineLarge.copy(fontFamily = family, fontWeight = FontWeight.SemiBold),
        headlineMedium = base.headlineMedium.copy(fontFamily = family, fontWeight = FontWeight.SemiBold),
        headlineSmall = base.headlineSmall.copy(fontFamily = family, fontWeight = FontWeight.SemiBold),
        titleLarge = base.titleLarge.copy(fontFamily = family, fontWeight = FontWeight.SemiBold),
        titleMedium = base.titleMedium.copy(fontFamily = family, letterSpacing = 0.sp),
        titleSmall = base.titleSmall.copy(fontFamily = family, letterSpacing = 0.sp),
        bodyLarge = base.bodyLarge.copy(fontFamily = family, letterSpacing = 0.sp, lineHeight = 23.sp),
        bodyMedium = base.bodyMedium.copy(fontFamily = family, letterSpacing = 0.sp, lineHeight = 20.sp),
        bodySmall = base.bodySmall.copy(fontFamily = family, letterSpacing = 0.sp, lineHeight = 17.sp),
        labelLarge = base.labelLarge.copy(fontFamily = family, letterSpacing = 0.sp),
        labelMedium = base.labelMedium.copy(fontFamily = family, letterSpacing = 0.sp),
        labelSmall = base.labelSmall.copy(fontFamily = family, letterSpacing = 0.sp),
    )
}
