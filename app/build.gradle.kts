import org.jetbrains.kotlin.gradle.tasks.KotlinCompile

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
}

android {
    namespace = "com.example.shroud"
    val flavorName = gradle.startParameter.taskRequests
        .flatMap { it.args }
        .firstOrNull { it.contains("shiba", ignoreCase = true) || it.contains("ali", ignoreCase = true) }
        ?.let { if (it.contains("shiba", ignoreCase = true)) "shiba" else "ali" }

    compileSdk = 36

    val aospRoot = System.getenv("AOSP_ROOT") ?: "${System.getProperty("user.home")}/aosp"
    val lineageRoot = System.getenv("LINEAGE_ROOT") ?: "${System.getProperty("user.home")}/lineage"

    signingConfigs {
        create("shibaRelease") {
            storeFile = file("$aospRoot/build/target/product/security/platform.jks")
            storePassword = "android"
            keyAlias = "platform"
            keyPassword = "android"
        }
        create("aliRelease") {
            storeFile = file("$lineageRoot/build/target/product/security/platform.jks")
            storePassword = "123456"
            keyAlias = "platform"
            keyPassword = "123456"
        }
    }

    flavorDimensions += "device"
    productFlavors {
        create("shiba") {
            dimension = "device"
            signingConfig = signingConfigs.getByName("shibaRelease")
        }
        create("ali") {
            dimension = "device"
            signingConfig = signingConfigs.getByName("aliRelease")
        }
    }

    defaultConfig {
        applicationId = "com.example.shroud"
        minSdk = 24
        targetSdk = 36
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    kotlinOptions {
        jvmTarget = "11"
    }
    buildFeatures {
        compose = true
    }
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.lifecycle.runtime.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.graphics)
    implementation(libs.androidx.compose.ui.tooling.preview)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.material3.adaptive.navigation.suite)
    implementation(libs.androidx.lifecycle.compose)
    implementation(libs.androidx.datastore)
    implementation(libs.androidx.material3)
    implementation(libs.kotlinx.serialization.json)
    testImplementation(libs.junit)
    androidTestImplementation(libs.androidx.junit)
    androidTestImplementation(libs.androidx.espresso.core)
    androidTestImplementation(platform(libs.androidx.compose.bom))
    androidTestImplementation(libs.androidx.compose.ui.test.junit4)
    debugImplementation(libs.androidx.compose.ui.tooling)
    debugImplementation(libs.androidx.compose.ui.test.manifest)
}

gradle.projectsEvaluated {
    android.applicationVariants.all variant@{
        val aospRoot = System.getenv("AOSP_ROOT") ?: "${System.getProperty("user.home")}/aosp"
        val lineageRoot = System.getenv("LINEAGE_ROOT") ?: "${System.getProperty("user.home")}/lineage"
        val frameworkJar = when (flavorName) {
            "ali"   -> file("$lineageRoot/out/target/product/ali/obj/JAVA_LIBRARIES/framework_intermediates/javalib.jar")
            "shiba" -> files(
                "$aospRoot/out/target/common/obj/JAVA_LIBRARIES/framework-bluetooth.com.android.btservices_intermediates/classes.jar",
                "$aospRoot/out/target/product/shiba/obj/JAVA_LIBRARIES/framework_intermediates/javalib.jar"
            )
            else    -> return@variant
        }

        // Patch javac classpath
        javaCompileProvider.configure {
            classpath = files(frameworkJar) + classpath
        }

        // Patch kotlinc classpath
        val kotlinTaskName = "compile${name.replaceFirstChar { it.uppercase() }}Kotlin"
        tasks.named(kotlinTaskName, KotlinCompile::class.java).configure {
            val androidJar = libraries.filter { it.name == "android.jar" }
            val everythingElse = libraries.filter { it.name != "android.jar" }
            libraries.setFrom(files(frameworkJar) + everythingElse + androidJar)
        }
    }
}