package com.example.shroud

import android.app.Application
import android.app.NotificationChannel
import android.app.NotificationManager
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothManager
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.Build
import androidx.datastore.core.CorruptionException
import androidx.datastore.core.Serializer
import androidx.datastore.dataStore
import androidx.datastore.preferences.preferencesDataStore
import com.example.shroud.data.ExperimentRepository
import com.example.shroud.data.PairedDevicesData
import com.example.shroud.data.PairedDevicesRepository
import com.example.shroud.data.SettingsRepository
import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.Json
import java.io.InputStream
import java.io.OutputStream
import java.util.UUID

object PairedDevicesSerializer : Serializer<PairedDevicesData> {
    override val defaultValue: PairedDevicesData =
        PairedDevicesData(emptyList(), UUID.randomUUID().toString())

    override suspend fun readFrom(input: InputStream): PairedDevicesData = try {
        Json.decodeFromString<PairedDevicesData>(input.readBytes().decodeToString())
    } catch (exception: SerializationException) {
        throw CorruptionException("Unable to read PairedDevicesData", exception)
    }

    override suspend fun writeTo(t: PairedDevicesData, output: OutputStream) {
        output.write(Json.encodeToString(t).encodeToByteArray())
    }
}

val Context.settingsDataStore by preferencesDataStore("settings")
val Context.devicesDataStore by dataStore(
    fileName = "pairedDevices.json",
    serializer = PairedDevicesSerializer
)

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

        val filter = IntentFilter(BluetoothDevice.ACTION_BOND_STATE_CHANGED)
        registerReceiver(bondReceiver, filter)

        val notificationChannel = NotificationChannel(
            "DataTransfer", "Data Transfer",
            NotificationManager.IMPORTANCE_DEFAULT
        )
        notificationChannel.description = "Transferring Data..."

        val notificationManager =
            getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        notificationManager.createNotificationChannel(notificationChannel)
    }

    private val bondReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            val device: BluetoothDevice? =
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                    intent.getParcelableExtra(
                        BluetoothDevice.EXTRA_DEVICE,
                        BluetoothDevice::class.java
                    )
                } else {
                    @Suppress("DEPRECATION")
                    intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE)
                }

            val bondState =
                intent.getIntExtra(BluetoothDevice.EXTRA_BOND_STATE, BluetoothDevice.BOND_NONE)

            if (device != null && bondState == BluetoothDevice.BOND_BONDED) {
                pairedDevicesRepository.onBonded(device)
            }
        }
    }
}