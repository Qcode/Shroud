package com.example.shroud.data

import android.annotation.SuppressLint
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothServerSocket
import android.bluetooth.BluetoothSocket
import android.bluetooth.le.AdvertiseCallback
import android.bluetooth.le.AdvertiseData
import android.bluetooth.le.AdvertiseSettings
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanResult
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import okio.IOException
import java.util.UUID
import kotlin.math.min
import kotlin.random.Random

@SuppressLint("MissingPermission")
class ExperimentRepository(
    private val bluetoothManager: BluetoothManager,
) {
    companion object {
        private const val RFCOMM_ID = "bd132423-483d-4eed-b60e-c6fe1e653a01"
    }

    private val adapter = bluetoothManager.adapter
    private val advertiser = adapter.bluetoothLeAdvertiser
    private val bluetoothLeScanner = adapter.bluetoothLeScanner
    private val experimentRunning = MutableStateFlow(false)
    private val logs: MutableStateFlow<List<String>> = MutableStateFlow(listOf())

    private var btServerSocket: BluetoothServerSocket? = null

    private val detectedInExperiment = mutableListOf<String>()

    private var payloadSize: Int = 0

    private val advertiseCallback = object : AdvertiseCallback() {
        override fun onStartSuccess(settingsInEffect: AdvertiseSettings?) {
            super.onStartSuccess(settingsInEffect)
            writeLog("Started Advertising")
        }

        override fun onStartFailure(errorCode: Int) {
            super.onStartFailure(errorCode)
            writeLog("Failed to start advertising, error: $errorCode")
            // See reason for failure here https://developer.android.com/reference/android/bluetooth/le/AdvertiseCallback
        }
    }

    suspend fun toggleExperiment(payloadSize: Int, myUUID: String, pairedDevices: List<Device>) {
        this.payloadSize = payloadSize

        logs.update { listOf() }

        val scanCallback = object : ScanCallback() {
            override fun onScanFailed(errorCode: Int) {
                super.onScanFailed(errorCode)
                writeLog("Failed to scan, error: $errorCode")
                // See reason here https://developer.android.com/reference/android/bluetooth/le/ScanCallback
            }

            override fun onScanResult(callbackType: Int, result: ScanResult?) {
                super.onScanResult(callbackType, result)
                if (result != null && result.device.bondState == BluetoothDevice.BOND_BONDED) {
                    val deviceInfo: Device? =
                        pairedDevices.firstOrNull { it.address == result.device.address }
                    if (!detectedInExperiment.contains(result.device.address) && deviceInfo != null) {
                        writeLog("Detected Bonded Device, ${result.device.name}")
                        writeLog(result.device.address)
                        detectedInExperiment.add(result.device.address)
                        if (myUUID < deviceInfo.uuid) {
                            return
                        }
                        val btSocket =
                            result.device.createRfcommSocketToServiceRecord(
                                UUID.fromString(
                                    RFCOMM_ID
                                )
                            )
                        CoroutineScope(Dispatchers.IO).launch {
                            try {
                                btSocket.connect()
                                writeLog("Connected as client")
                                transferData(btSocket)
                                writeLog("Closing Client")
                                btSocket.close()
                            } catch (exception: IOException) {
                                writeLog("Failed to connect to other device")
                                writeLog(exception.toString())
                            }
                        }
                    }
                }
            }
        }

        experimentRunning.value = !experimentRunning.value
        if (experimentRunning.value) {
            writeLog("Starting Experiment")
            val setParams = AdvertiseSettings.Builder().build()
            val data = AdvertiseData.Builder().setIncludeDeviceName(false).build()
            advertiser.startAdvertising(
                setParams,
                data,
                advertiseCallback
            )
            bluetoothLeScanner.startScan(scanCallback)
            btServerSocket =
                adapter.listenUsingRfcommWithServiceRecord("Shroud", UUID.fromString(RFCOMM_ID))

            if (btServerSocket == null) {
                writeLog("Could not open RFCOMM Socket")
            } else {
                writeLog("Listening as Server")
                openRFCOMMServer(btServerSocket!!)
            }
        } else {
            advertiser.stopAdvertising(advertiseCallback)
            bluetoothLeScanner.stopScan(scanCallback)
            detectedInExperiment.clear()
            btServerSocket?.close()
        }
    }

    private fun writeLog(newLog: String) {
        logs.update {
            val updatedList = it.toMutableList()
            updatedList.add(newLog)
            updatedList.toList()
        }
    }

    private suspend fun openRFCOMMServer(serverSocket: BluetoothServerSocket) {
        try {
            val socket = serverSocket.accept()
            detectedInExperiment.add(socket.remoteDevice.address)
            writeLog("Connected as Server")
            transferData(socket)
            writeLog("Closing Server")
            socket.close()
        } catch (exception: IOException) {
            writeLog("RFCOMM Server Socket aborted/closed")
            writeLog(exception.toString())
        }
    }

    private suspend fun transferData(btSocket: BluetoothSocket) = coroutineScope {
        val data = ByteArray(payloadSize)
        Random.nextBytes(data)

        launch(Dispatchers.IO) {
            writeLog("Reading payload from other user")
            val bufferToRead = ByteArray(payloadSize)
            var totalBytesRead = 0
            val receiveSize =
                if (btSocket.maxReceivePacketSize != 0) btSocket.maxReceivePacketSize else 1024
            while (totalBytesRead < payloadSize) {
                val acceptSize = min(receiveSize, payloadSize - totalBytesRead)
                val bytesRead = btSocket.inputStream.read(
                    bufferToRead,
                    totalBytesRead,
                    acceptSize
                )
                totalBytesRead += bytesRead
                writeLog("Total Read $totalBytesRead")
            }
            writeLog("Finished reading payload from other user")
            val hex = bufferToRead.joinToString(" ") { "%02X".format(it) }
            writeLog(hex)
        }
        launch(Dispatchers.IO) {
            writeLog("Writing payload to other user")
            var totalWritten = 0
            val transmitSize =
                if (btSocket.maxTransmitPacketSize != 0) btSocket.maxTransmitPacketSize else 1024
            while (totalWritten < payloadSize) {
                val chunkSize = min(transmitSize, payloadSize - totalWritten)
                btSocket.outputStream.write(
                    data,
                    totalWritten,
                    chunkSize
                )
                totalWritten += chunkSize
                writeLog("Total Written $totalWritten")
            }
            writeLog("Finished writing data")
        }
        writeLog("Data transfer completed")
    }

    fun isRunning(): StateFlow<Boolean> = experimentRunning
    fun getLogs(): StateFlow<List<String>> = logs
}