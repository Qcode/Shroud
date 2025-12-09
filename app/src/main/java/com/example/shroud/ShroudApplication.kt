package com.example.shroud

import android.app.Application
import android.bluetooth.BluetoothManager
import android.content.Context
import androidx.datastore.preferences.preferencesDataStore
import com.example.shroud.data.ExperimentRepository
import com.example.shroud.data.PairedDevicesRepository
import com.example.shroud.data.SettingsRepository

val Context.settingsDataStore by preferencesDataStore("settings")
val Context.devicesDataStore by preferencesDataStore("devices")

class ShroudApplication : Application() {
    lateinit var settingsRepository: SettingsRepository
    lateinit var pairedDevicesRepository: PairedDevicesRepository
    lateinit var experimentRepository: ExperimentRepository
    override fun onCreate() {
        super.onCreate()
        settingsRepository = SettingsRepository(settingsDataStore)
        val bluetoothManager: BluetoothManager =
            applicationContext.getSystemService(Context.BLUETOOTH_SERVICE) as BluetoothManager
        pairedDevicesRepository =
            PairedDevicesRepository(bluetoothManager, devicesDataStore, applicationContext)
        experimentRepository = ExperimentRepository(bluetoothManager)
    }
}