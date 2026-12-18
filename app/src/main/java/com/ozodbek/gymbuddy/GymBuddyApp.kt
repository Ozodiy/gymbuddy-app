package com.ozodbek.gymbuddy

import android.app.Application
import com.google.firebase.Firebase
import com.google.firebase.auth.auth
import com.google.firebase.firestore.firestore

class GymBuddyApp : Application() {
    val container = AppContainer()

    override fun onCreate() {
        super.onCreate()
        // Debug builds talk to the local Firebase Emulator Suite, release builds to the cloud project.
        // The switch is a build configuration (app/build.gradle.kts), not a code edit.
        // It must run before any other Firebase call.
        if (BuildConfig.USE_EMULATORS) {
            Firebase.auth.useEmulator(BuildConfig.EMULATOR_HOST, 9099)
            Firebase.firestore.useEmulator(BuildConfig.EMULATOR_HOST, 8080)
        }
    }
}
