import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

val local = Properties().apply {
    val f = rootProject.file("local.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}

android {
    namespace = "cl.inacap.accesoiot"
    compileSdk = 35

    defaultConfig {
        applicationId = "cl.inacap.accesoiot.escaner"
        minSdk = 24 // Android 7.0+: cubre ~97% de los celulares activos
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"
        // Se leen de local.properties (no se suben a git)
        buildConfigField("String", "SERVER_URL", "\"${local.getProperty("servidor.url", "http://10.0.2.2:8000")}\"")
        if (project.hasProperty("soloArm64")) {
            ndk { abiFilters += "arm64-v8a" }
        }
    }
    buildFeatures { compose = true; buildConfig = true }
    buildTypes {
        // Solo para pruebas y la demo: el login de la versión debug viene completado con demo.usuario / demo.clave
        // de local.properties (no se sube a git). La versión release siempre trae los campos vacíos.
        fun literal(v: String) = "\"" + v.replace("\\", "\\\\").replace("\"", "\\\"").replace("$", "\\$") + "\""
        debug {
            buildConfigField("String", "DEMO_USUARIO", literal(local.getProperty("demo.usuario", "")))
            buildConfigField("String", "DEMO_CLAVE", literal(local.getProperty("demo.clave", "")))
        }
        release {
            buildConfigField("String", "DEMO_USUARIO", "\"\"")
            buildConfigField("String", "DEMO_CLAVE", "\"\"")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.getByName("debug")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    androidResources { noCompress += "tflite" }
}

dependencies {
    val bom = platform("androidx.compose:compose-bom:2024.12.01")
    implementation(bom)
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.7")
    implementation("androidx.camera:camera-camera2:1.4.1")
    implementation("androidx.camera:camera-lifecycle:1.4.1")
    implementation("androidx.camera:camera-view:1.4.1")
    implementation("com.google.mlkit:barcode-scanning:17.3.0")
    implementation("com.google.mlkit:face-detection:16.1.7")
    implementation("org.tensorflow:tensorflow-lite:2.14.0")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")
    implementation("androidx.work:work-runtime-ktx:2.9.1")
    implementation("com.github.mik3y:usb-serial-for-android:3.8.1")

    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")
}
