package com.example.shroud.data

import android.annotation.SuppressLint
import android.bluetooth.BluetoothA2dp
import android.bluetooth.BluetoothA2dpSink
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothHeadset
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothProfile
import android.bluetooth.BluetoothServerSocket
import android.bluetooth.BluetoothSocket
import android.bluetooth.le.AdvertiseCallback
import android.bluetooth.le.AdvertiseData
import android.bluetooth.le.AdvertiseSettings
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanResult
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.MediaPlayer
import android.net.LocalServerSocket
import android.net.LocalSocket
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.util.Log
import com.example.shroud.R
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.cancel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import okio.IOException
import java.io.File
import java.io.InputStream
import java.io.OutputStream
import java.util.UUID
import kotlin.math.min
import kotlin.random.Random

@SuppressLint("MissingPermission")
class ExperimentRepository(
    private val bluetoothManager: BluetoothManager,
    private val context: Context
) {
    companion object {
        private const val RFCOMM_ID = "bd132423-483d-4eed-b60e-c6fe1e653a01"
    }

    private val adapter = bluetoothManager.adapter
    private var a2dp : BluetoothA2dp? = null
    private var a2dpSink: BluetoothA2dpSink? = null
    private var mediaPlayer: MediaPlayer = MediaPlayer()

    private var streamScope: Job? = null
    private var sendJob: Job? = null
    private var receiveJob: Job? = null
    private var clientSocket: LocalSocket? = null

    private var headset: BluetoothHeadset? = null

    private val advertiser = adapter.bluetoothLeAdvertiser
    private val bluetoothLeScanner = adapter.bluetoothLeScanner
    private val experimentRunning = MutableStateFlow(false)

    private var btServerSocket: BluetoothServerSocket? = null

    private val detectedInExperiment = mutableListOf<String>()

    private var payloadSize: Int = 0

    private var loggingCallback: ((String) -> Unit)? = null

    private var localServerSocket : LocalServerSocket? = LocalServerSocket("shroud_channel")

    private val advertiseCallback = object : AdvertiseCallback() {
        override fun onStartSuccess(settingsInEffect: AdvertiseSettings?) {
            super.onStartSuccess(settingsInEffect)
            loggingCallback?.invoke("Started Advertising")
        }

        override fun onStartFailure(errorCode: Int) {
            super.onStartFailure(errorCode)
            loggingCallback?.invoke("Failed to start advertising, error: $errorCode")
            // See reason for failure here https://developer.android.com/reference/android/bluetooth/le/AdvertiseCallback
        }
    }

    init {
        adapter.getProfileProxy(context, object : BluetoothProfile.ServiceListener {
            override fun onServiceConnected(profile: Int, proxy: BluetoothProfile?) {
                when (profile) {
                    BluetoothProfile.A2DP -> {
                        Log.d("Experiment", "got source profile")
                        a2dp = proxy as BluetoothA2dp
                    }
                }
            }

            override fun onServiceDisconnected(profile: Int) {
                when (profile) {
                    BluetoothProfile.A2DP -> {
                        Log.d("Experiment", "lost source profile")
                        a2dp = null
                    }
                }
            }
        }, BluetoothProfile.A2DP)
        adapter.getProfileProxy(context, object : BluetoothProfile.ServiceListener {
            override fun onServiceConnected(profile: Int, proxy: BluetoothProfile?) {
                when (profile) {
                    BluetoothProfile.A2DP_SINK ->  {
                        Log.d("Experiment", "got sink profile")
                        a2dpSink = proxy as BluetoothA2dpSink
                    }
                }
            }

            override fun onServiceDisconnected(profile: Int) {
                when (profile) {
                    BluetoothProfile.A2DP_SINK ->  {
                        Log.d("Experiment", "lost sink profile")
                        a2dpSink = null
                    }
                }
            }
        }, BluetoothProfile.A2DP_SINK)
        adapter.getProfileProxy(context, object : BluetoothProfile.ServiceListener {
            override fun onServiceConnected(profile: Int, proxy: BluetoothProfile) {
                if (profile == BluetoothProfile.HEADSET) headset = proxy as BluetoothHeadset
            }
            override fun onServiceDisconnected(profile: Int) {
                if (profile == BluetoothProfile.HEADSET) headset = null
            }
        }, BluetoothProfile.HEADSET)
    }

    fun initiateConnection(mac: String) {
        val device = adapter.getRemoteDevice(mac)
        a2dp!!.connect(device)
    }

    fun disableBluetooth() {
        localServerSocket?.close()
        localServerSocket = null
        adapter.disable()
    }

    fun connectA2DP(mac: String) {
        val device = adapter.getRemoteDevice(mac)
        a2dp?.let { a2dp -> a2dp.setConnectionPolicy(device, 100) }
    }

    fun disconnectA2DP(mac: String) {
        val device = adapter.getRemoteDevice(mac)
        val h = headset?.setConnectionPolicy(device, 0)
        val a = a2dp?.setConnectionPolicy(device, 0)
        Log.d("Shroud", "a value ${a}, h value ${h}")
    }

    fun connectA2DPSink(mac: String) {
        val device = adapter.getRemoteDevice(mac)
        a2dpSink?.let { a2dpSink -> a2dpSink.setConnectionPolicy(device, 100) }
    }

    fun disconnectA2DPSink(mac: String) {
        val device = adapter.getRemoteDevice(mac)
        a2dpSink?.let { a2dpSink -> a2dpSink.disconnect(device) }
    }

    fun enableBluetooth() {
        if (localServerSocket == null) {
            localServerSocket = LocalServerSocket("shroud_channel")
        }
        adapter.enable()
    }

    fun startStream(sendFile: File, receiveFile: File, dir: String, toPlay: String) {
        Log.i("Shroud", "startStream called: sendFile=${sendFile.name}, receiveFile=${receiveFile.name}")
        Log.i("Shroud", "startStream call stack: ${Thread.currentThread().stackTrace.drop(2).take(6).joinToString(" <- ") { "${it.className.substringAfterLast('.')}.${it.methodName}" }}")

        if (dir == "send" || dir == "both") {
            mediaPlayer.reset()
            if (toPlay == "none") {
                Log.i("Shroud", "Playing white noise")
                context.resources.openRawResourceFd(R.raw.white_noise)?.use {
                    afd -> mediaPlayer.setDataSource(afd.fileDescriptor, afd.startOffset, afd.length)
                }
            } else {
                Log.i("Shroud", "Playing $toPlay")
                val file = File(Environment.getExternalStorageDirectory().path, "/shroud/$toPlay")
                mediaPlayer.setDataSource(file.absolutePath)
            }
            mediaPlayer.prepare()
            mediaPlayer.start()
            Log.i("Shroud", "startStream: mediaPlayer started, isPlaying=${mediaPlayer.isPlaying}")
        }
        streamScope = CoroutineScope(Dispatchers.IO).launch {
            Log.i("Shroud", "startStream: waiting for socket client")
            val client: LocalSocket = localServerSocket!!.accept()
            clientSocket = client
            Log.i("Shroud", "startStream: socket client accepted")
            val outputStream: OutputStream = client.outputStream
            val inputStream: InputStream = client.inputStream

            if (dir == "send" || dir == "both") {
                sendJob = launch {
                    try {
                        Log.i("Shroud", "sendJob: starting, sendFile size=${sendFile.length()} bytes")
                        var totalBytesSent = 0
                        sendFile.inputStream().buffered().use { fileIn ->
                            val buffer = ByteArray(4096)
                            var bytesRead: Int = 0
                            while (isActive && fileIn.read(buffer).also { bytesRead = it } != -1) {
                                outputStream.write(buffer, 0, bytesRead)
                                totalBytesSent += bytesRead
                            }
                            outputStream.flush()
                        }
                        Log.i("Shroud", "sendJob: done, totalBytesSent=$totalBytesSent")
                    } catch (e: IOException) {
                        Log.i("Shroud",     e.toString())
                        Log.i("Shroud",     e.message ?: "no message")
                        Log.i("Shroud", "sendJob: socket closed (expected on stop)")
                    }

                }
            }
            if (dir == "receive" || dir == "both") {
                receiveJob = launch {
                    try {
                        Log.i("Shroud", "receiveJob: starting, receiveFile=${receiveFile.name}")
                        val rawBuf = java.io.ByteArrayOutputStream()
                        val buffer = ByteArray(4096)
                        var bytesRead: Int = 0
                        while (isActive && inputStream.read(buffer).also { bytesRead = it } != -1) {
                            rawBuf.write(buffer, 0, bytesRead)
                        }
                        Log.i("Shroud", "receiveJob: stream done, total raw bytes=${rawBuf.size()}")

                        val raw = rawBuf.toByteArray()
                        val seqLogFile = File(receiveFile.parent, receiveFile.nameWithoutExtension + "_seq.csv")
                        receiveFile.outputStream().buffered().use { fileOut ->
                            seqLogFile.bufferedWriter().use { seqWriter ->
                                seqWriter.write("seq,length\n")
                                var offset = 0
                                while (offset + 4 <= raw.size) {
                                    val seqNum = (raw[offset].toInt() and 0xFF) or
                                            ((raw[offset + 1].toInt() and 0xFF) shl 8)
                                    val length = (raw[offset + 2].toInt() and 0xFF) or
                                            ((raw[offset + 3].toInt() and 0xFF) shl 8)
                                    offset += 4
                                    if (offset + length > raw.size) break
                                    fileOut.write(raw, offset, length)
                                    seqWriter.write("$seqNum,$length\n")
                                    offset += length
                                }
                                fileOut.flush()
                            }
                        }
                        Log.i("Shroud", "receiveJob: done, parsed ${raw.size} bytes")
                    } catch (e: IOException) {
                        Log.i("Shroud", "receiveJob: socket closed (expected on stop)")
                    }
                }
            }

            sendJob?.join()
            receiveJob?.join()
            Log.i("Shroud", "startStream: both jobs done, closing socket")
            client.close()
        }
    }

    fun stopStream() {
        streamScope?.cancel()
        streamScope = null
        clientSocket?.close()
        clientSocket = null
        receiveJob = null
        sendJob = null
        if (mediaPlayer.isPlaying) mediaPlayer.stop()
        mediaPlayer.reset()
        localServerSocket?.close()
        localServerSocket = null
    }

    suspend fun toggleExperiment(
        payloadSize: Int,
        myUUID: String,
        pairedDevices: List<Device>,
        loggingCallback: ((String) -> Unit)
    ) {
        this.loggingCallback = loggingCallback
        this.payloadSize = payloadSize

        val scanCallback = object : ScanCallback() {
            override fun onScanFailed(errorCode: Int) {
                super.onScanFailed(errorCode)
                loggingCallback("Failed to scan, error: $errorCode")
                // See reason here https://developer.android.com/reference/android/bluetooth/le/ScanCallback
            }

            override fun onScanResult(callbackType: Int, result: ScanResult?) {
                super.onScanResult(callbackType, result)
                if (result != null && result.device.bondState == BluetoothDevice.BOND_BONDED) {
                    val deviceInfo: Device? =
                        pairedDevices.firstOrNull { it.address == result.device.address }
                    if (!detectedInExperiment.contains(result.device.address) && deviceInfo != null) {
                        loggingCallback("Detected Bonded Device, ${result.device.name}")
                        loggingCallback(result.device.address)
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
                                loggingCallback("Connected as client")
                                transferData(btSocket)
                                loggingCallback("Closing Client")
                                btSocket.close()
                            } catch (exception: IOException) {
                                loggingCallback("Failed to connect to other device")
                                loggingCallback(exception.toString())
                            }
                        }
                    }
                }
            }
        }

        experimentRunning.value = !experimentRunning.value
        if (experimentRunning.value) {
            loggingCallback("Starting Experiment")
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
                loggingCallback("Could not open RFCOMM Socket")
            } else {
                loggingCallback("Listening as Server")
                openRFCOMMServer(btServerSocket!!)
            }
        } else {
            advertiser.stopAdvertising(advertiseCallback)
            bluetoothLeScanner.stopScan(scanCallback)
            detectedInExperiment.clear()
            btServerSocket?.close()
        }
    }

    private suspend fun openRFCOMMServer(serverSocket: BluetoothServerSocket) {
        try {
            val socket = serverSocket.accept()
            detectedInExperiment.add(socket.remoteDevice.address)
            loggingCallback?.invoke("Connected as Server")
            transferData(socket)
            loggingCallback?.invoke("Closing Server")
            socket.close()
        } catch (exception: IOException) {
            loggingCallback?.invoke("RFCOMM Server Socket aborted/closed")
            loggingCallback?.invoke(exception.toString())
        }
    }

    private suspend fun transferData(btSocket: BluetoothSocket) = coroutineScope {
        val data = ByteArray(payloadSize)
        Random.nextBytes(data)

        launch(Dispatchers.IO) {
            loggingCallback?.invoke("Reading payload from other user")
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
                loggingCallback?.invoke("Total Read $totalBytesRead")
            }
            loggingCallback?.invoke("Finished reading payload from other user")
            val hex = bufferToRead.joinToString(" ") { "%02X".format(it) }
            loggingCallback?.invoke(hex)
        }
        launch(Dispatchers.IO) {
            loggingCallback?.invoke("Writing payload to other user")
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
                loggingCallback?.invoke("Total Written $totalWritten")
            }
            loggingCallback?.invoke("Finished writing data")
        }
        loggingCallback?.invoke("Data transfer completed")
    }

    fun isRunning(): StateFlow<Boolean> = experimentRunning
}