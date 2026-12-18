plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.compose.compiler)
    alias(libs.plugins.ksp)
    alias(libs.plugins.hilt)
}

// Release channel plumbing - CI/local overrides via -PpulseVersionCode / -PpulseVersionName.
// R76: the native-only wave - the WebView artboard shell is deleted, the
// mirror boots on EVERY build (applicationId app.pulse.chat included).
val pulseVersionCode = (project.findProperty("pulseVersionCode") as String?)?.toInt() ?: 56
val pulseVersionName = (project.findProperty("pulseVersionName") as String?) ?: "0.25.0.0.7"
val offlineDemo = providers.gradleProperty("pulseOfflineDemo").orNull == "true"
val referenceQA = providers.gradleProperty("pulseReferenceQA").orNull == "true"
require(!referenceQA || offlineDemo) { "Reference fixtures require the network-disabled offline demo." }
val resolvedAppId = if (offlineDemo) "app.pulse.chat.demo"
    else (project.findProperty("pulseAppId") as String?) ?: "app.pulse.chat"
if (offlineDemo) {
    require(listOf("pulseAppId", "pulseGateway", "pulseSocket").none { project.hasProperty(it) }) {
        "The offline demo has its own fixed app ID and cannot configure a gateway."
    }
}

android {
    namespace = "app.pulse.android"
    sourceSets.getByName("main").java.srcDir(if (offlineDemo) "src/offlineDemo/java" else "src/connected/java")
    if (offlineDemo) {
        sourceSets.getByName("main").assets.srcDir("src/offlineDemo/assets")
        sourceSets.getByName("release").manifest.srcFile("src/offlineDemo/AndroidManifest.xml")
        sourceSets.getByName("debug").manifest.srcFile("src/offlineDemo/AndroidManifest.xml")
    }
    // The system notification audio route opens these through an asset FD.
    androidResources { noCompress += "wav" }
    compileSdk = 35
    // One Unicode qualification table shared by the gateway and both composers.
    sourceSets.getByName("main").assets.srcDir(project.file("../../../services/anuxeve/emoji"))
    sourceSets.getByName("main").assets.srcDir(project.file("../../shared/message-effects"))
    // The app's own emoji artwork; absent until `bun run emoji:pack` (see docs/emoji-pipeline.md).
    if (project.file("../../shared/emoji-pack/emoji-pack.json").exists()) {
        sourceSets.getByName("main").assets.srcDir(project.file("../../shared/emoji-pack"))
    }
    sourceSets.getByName("main").res.srcDir(project.file("../../shared/profile-fonts/res"))
    sourceSets.getByName("main").assets.srcDir(project.file("../../shared/profile-fonts/licenses"))

    defaultConfig {
        // R59 native-audit: -PpulseAppId installs the SAME build side by side
        // with the store identity (app.pulse.chat.native + "Pulse Native").
        applicationId = resolvedAppId
        minSdk = if (offlineDemo) 23 else 21
        targetSdk = 35
        versionCode = pulseVersionCode
        versionName = pulseVersionName
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"

        // Deployment knobs. The baked default is the repo's public HTTPS CDN -
        // reachable from ANY device on earth. The old http://10.0.2.2:* emulator
        // defaults were unreachable on real phones AND cleartext (Android blocks
        // plain http → "CLEARTEXT communication not permitted"). Emulator dev:
        // -PpulseGateway=http://10.0.2.2:81 -PpulseSocket=http://10.0.2.2:3003
        buildConfigField("String", "PULSE_GATEWAY", "\"${project.findProperty("pulseGateway") ?: ""}\"")
        // R59 native-audit discriminator - ".native" suffix flips the shell to
        // MirrorRoot (the natively drawn artboard) instead of the WebView.
        buildConfigField("Boolean", "PULSE_REFERENCE_QA", "false")
        buildConfigField("String", "PULSE_APP_ID", "\"$resolvedAppId\"")
        // Blank socket base = realtime relay disabled (no public relay yet) -
        // the client then stays offline-first instead of reconnect-spamming a
        // dead address forever.
        buildConfigField("String", "PULSE_SOCKET", "\"${project.findProperty("pulseSocket") ?: ""}\"")
        // CI release smoke: freeze infinite animations so uiautomator dumps
        // settle (PulseMotionGate). Shipping builds default to false.
        buildConfigField("Boolean", "PULSE_QUIET_ANIMS", "${(project.findProperty("pulseQuietAnims") ?: "false") == "true"}")
    }

    signingConfigs {
        create("release") {
            // The committed distribution keystore (GS-distribution model): every
            // build - sandbox, CI, future waves - signs identically, so the
            // LiveUpdater can overwrite-install without an uninstall.
            //
            // Section 16 item 7 - signing exposure: the committed key is PUBLIC
            // by construction (it lives in the repo), so a production release
            // must sign with a PROTECTED key supplied out-of-band instead.
            // Authorized builds override every slot through environment
            // variables (PULSE_KEYSTORE_FILE, PULSE_KEYSTORE_PASSWORD,
            // PULSE_KEY_ALIAS, PULSE_KEY_PASSWORD) or gradle properties with
            // the same names; with no override the committed distribution
            // keystore remains the default so CI and the LiveUpdater keep
            // working and upgrade continuity is never silently broken.
            // Rotation procedure: docs/SIGNING-AND-ROTATION.md.
            storeFile = rootProject.file(
                (providers.environmentVariable("PULSE_KEYSTORE_FILE").orNull
                    ?: project.findProperty("pulseKeystoreFile") as String?)
                    ?: "keystores/pulse-release.keystore",
            )
            storePassword = providers.environmentVariable("PULSE_KEYSTORE_PASSWORD").orNull
                ?: (project.findProperty("pulseKeystorePassword") as String?)
                ?: "pulse-live-update"
            keyAlias = providers.environmentVariable("PULSE_KEY_ALIAS").orNull
                ?: (project.findProperty("pulseKeyAlias") as String?)
                ?: "pulse"
            keyPassword = providers.environmentVariable("PULSE_KEY_PASSWORD").orNull
                ?: (project.findProperty("pulseKeyPassword") as String?)
                ?: "pulse-live-update"
            // ALL signing schemes, explicitly. AGP defaults skimp on the v1 JAR
            // signature for modern minSdks, and some ROM installers reject such
            // APKs with "There was a problem parsing the package" - the exact
            // field report from v0.1.2. v1 costs ~20KB and removes the entire
            // class of picky-parser failures. minSdk itself is now 21 so even
            // pre-Android-8 devices can parse+install (a device below minSdk
            // reports the SAME parse error - the last surviving cause).
            enableV1Signing = true
            enableV2Signing = true
            enableV3Signing = true
        }
    }

    buildTypes {
        debug {
            applicationIdSuffix = ".debug"
            buildConfigField("Boolean", "PULSE_REFERENCE_QA", referenceQA.toString())
        }
        release {
            // Minify stays OFF for the shipped release: the 3–4GB sandbox cannot
            // survive R8, and CI runners are reserved for verify/build parity.
            // Re-enable alongside CI-only builds when the pipeline owns releases.
            // Wave 8 (spec §7): R8 pipeline ON with conservative keep rules
            // (all app classes kept; libraries shrink+obfuscate). The rules
            // file documents the posture; on-device release smoke stays a
            // HARDWARE-REQUIRED gate per the four-tier vocabulary.
            isMinifyEnabled = true
            isShrinkResources = true
            signingConfig = signingConfigs.getByName("release")
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    buildFeatures { compose = true; buildConfig = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
        // java.time etc. must survive on API < 26 - desugar at final DEX time.
        isCoreLibraryDesugaringEnabled = true
    }
    kotlinOptions { jvmTarget = "17" }
    packaging { resources.excludes += "/META-INF/{AL2.0,LGPL2.1}" }
}

// R59 native-audit: launcher label override ("Pulse Native") without touching
// the main app_name resource. androidComponents is a project-level extension.
androidComponents {
    onVariants { variant ->
        val label = if (offlineDemo) "Anuxeve Offline Demo" else (project.findProperty("pulseAppLabel") as String?) ?: "Pulse"
        variant.manifestPlaceholders.put("pulseAppLabel", label)
    }
}

dependencies {
    coreLibraryDesugaring(libs.desugar.jdk.libs)
    implementation(project(":core"))
    implementation(project(":ui"))
    implementation(project(":domain"))
    implementation(project(":data"))
    if (offlineDemo) implementation(libs.room.ktx)
    implementation(project(":feature-chat"))
    implementation(project(":feature-stories"))
    implementation(project(":feature-calls"))
    implementation(project(":feature-voice"))
    implementation(project(":feature-hub"))
    implementation(project(":feature-settings"))

    // SessionViewModel/OnboardingViewModel encode/decode the persisted endpoint
    // overrides directly - :protocol exposes serialization as `implementation`,
    // so :app needs the runtime on its own classpath (same coordinate).
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.7.3")
    implementation("com.android.billingclient:billing:8.3.0")

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.core.splashscreen)
    // R10-a - BiometricPrompt app lock (BIOMETRIC_WEAK | DEVICE_CREDENTIAL).
    implementation(libs.androidx.biometric)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.navigation.compose)
    implementation(libs.androidx.lifecycle.runtime)
    implementation(libs.androidx.lifecycle.viewmodel.compose)

    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.material3)
    implementation(libs.compose.material.icons)
    debugImplementation(libs.compose.ui.tooling)
    implementation(libs.compose.ui.tooling.preview)

    // R63 mirror room - photo bubbles load from {gateway}/api/uploads via Coil
    implementation(libs.coil.compose)
    // R44 - authenticated media fetches ride the same OkHttp the loader uses
    implementation(libs.okhttp)

    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
    implementation(libs.hilt.navigation.compose)

    // OutboxWorker (Wave 0 offline core) - the expedited flusher lives in :app.
    implementation(libs.androidx.work.runtime)

    // R8 Task 3-c - FCM remote push (client wiring). The google-services
    // plugin is INTENTIONALLY absent: the build stays green with no
    // google-services.json. FirebaseApp is initialized ONLY when the
    // pulse_fcm_* string credentials exist (fail-closed, feature-disabled
    // otherwise) - see PulseApplication + PulseMessagingService.
    implementation(libs.firebase.messaging)

    // R10-a - the quick-reply payload parser is pinned by a pure JVM test.
    testImplementation(libs.junit4)

    androidTestImplementation(platform(libs.compose.bom))
    androidTestImplementation("androidx.compose.ui:ui-test-junit4")
    debugImplementation("androidx.compose.ui:ui-test-manifest")
    androidTestImplementation(libs.androidx.test.core.ktx)
    androidTestImplementation(libs.androidx.test.ext.junit)
    androidTestImplementation(libs.androidx.test.runner)
    androidTestImplementation(libs.androidx.exifinterface)
}
