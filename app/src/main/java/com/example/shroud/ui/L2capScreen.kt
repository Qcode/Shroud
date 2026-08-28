package com.example.shroud.ui

import android.annotation.SuppressLint
import android.app.Application
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothServerSocket
import android.bluetooth.BluetoothSocket
import android.bluetooth.le.AdvertiseCallback
import android.bluetooth.le.AdvertiseData
import android.bluetooth.le.AdvertiseSettings
import android.bluetooth.le.ScanCallback
import android.bluetooth.le.ScanFilter
import android.bluetooth.le.ScanResult
import android.bluetooth.le.ScanSettings
import android.content.Context
import android.os.ParcelUuid
import android.util.Log
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.material3.TextField
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import java.nio.ByteBuffer
import java.util.UUID
import kotlin.random.Random

@SuppressLint("MissingPermission")
class L2capViewModel(application: Application) : AndroidViewModel(application) {

    data class DiscoveredServer(
        val device: BluetoothDevice,
        val psm: Int,
    )

    private val L2CAP_CoC_UUID = ParcelUuid(UUID.fromString("d490e681-9dba-4802-99f3-1ca848d3e908"))

    private val adapter =
        (application.getSystemService(Context.BLUETOOTH_SERVICE) as BluetoothManager).adapter

    private val _logs = MutableStateFlow<List<String>>(emptyList())
    val logs: StateFlow<List<String>> = _logs

    private val _serverPsm = MutableStateFlow<Int?>(null)
    val serverPsm: StateFlow<Int?> = _serverPsm

    private val _connected = MutableStateFlow(false)
    val connected: StateFlow<Boolean> = _connected

    private val _scanning = MutableStateFlow(false)
    val scanning: StateFlow<Boolean> = _scanning

    private val _discovered = MutableStateFlow<List<DiscoveredServer>>(emptyList())
    val discovered: StateFlow<List<DiscoveredServer>> = _discovered

    private var serverSocket: BluetoothServerSocket? = null
    private var socket: BluetoothSocket? = null
    private var serverJob: Job? = null
    private var readJob: Job? = null
    private var advertiseCallback: AdvertiseCallback? = null
    private var scanCallback: ScanCallback? = null

    init {
    }

    private fun log(msg: String) {
        Log.d("ShroudL2CAP", msg)
        _logs.update { it + msg }
    }

    fun startServer() {
        serverJob = viewModelScope.launch(Dispatchers.IO) {
            try {
                serverSocket = adapter.listenUsingInsecureL2capChannel()
                val psm = serverSocket!!.psm
                _serverPsm.value = psm
                log("L2CAP listening on PSM ${psm}")

                startAdvertising(psm)

                log("Waiting for client...")
                socket = serverSocket!!.accept()
                _connected.value = true
                log("Client connected: ${socket!!.remoteDevice.address}")
                stopAdvertising()
                startReading()
            } catch (e: Exception) {
                log("Server error: ${e.message}")
            }
        }
    }

    private fun startAdvertising(psm: Int) {
        val psmBytes = ByteBuffer.allocate(2).putShort(psm.toShort()).array()

        val settings = AdvertiseSettings.Builder()
            .setAdvertiseMode(AdvertiseSettings.ADVERTISE_MODE_LOW_LATENCY)
            .build()

        val data = AdvertiseData.Builder()
            .setIncludeDeviceName(false)
            .addServiceData(L2CAP_CoC_UUID, psmBytes)
            .build()

        advertiseCallback = object : AdvertiseCallback() {
            override fun onStartSuccess(settingsInEffect: AdvertiseSettings?) {
                log("Advertising PSM $psm")
            }

            override fun onStartFailure(errorCode: Int) {
                log("Advertise failed: error $errorCode")
            }
        }
        adapter.bluetoothLeAdvertiser.startAdvertising(settings, data, advertiseCallback)
    }

    private fun stopAdvertising() {
        advertiseCallback?.let { adapter.bluetoothLeAdvertiser.stopAdvertising(it) }
        advertiseCallback = null
    }

    fun startScanning() {
        if (_scanning.value) return
        _discovered.value = emptyList()
        _scanning.value = true

        val filter = ScanFilter.Builder()
            .setServiceData(L2CAP_CoC_UUID, null)
            .build()

        val settings = ScanSettings.Builder()
            .setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY)
            .build()

        scanCallback = object : ScanCallback() {
            override fun onScanResult(callbackType: Int, result: ScanResult?) {
                result ?: return
                val serviceData = result.scanRecord
                    ?.getServiceData(L2CAP_CoC_UUID) ?: return
                if (serviceData.size < 2) return

                val psm = ByteBuffer.wrap(serviceData).short.toInt()

                _discovered.update { list ->
                    if (list.any { it.device.address == result.device.address }) list
                    else list + DiscoveredServer(result.device, psm)
                }
                log("Found server: ${result.device.address} PSM $psm (RSSI ${result.rssi})")
            }

            override fun onScanFailed(errorCode: Int) {
                log("Scan failed: error $errorCode")
                _scanning.value = false
            }
        }
        adapter.bluetoothLeScanner.startScan(listOf(filter), settings, scanCallback)
        log("Scanning for L2CAP servers...")
    }

    fun stopScanning() {
        scanCallback?.let { adapter.bluetoothLeScanner.stopScan(it) }
        scanCallback = null
        _scanning.value = false
        log("Scan stopped")
    }

    fun connectToServer(server: DiscoveredServer) {
        stopScanning()
        viewModelScope.launch(Dispatchers.IO) {
            try {
                log("Connecting to ${server.device.address} PSM ${server.psm}...")
                val s = server.device.createInsecureL2capChannel(server.psm)
                s.connect()
                socket = s
                _connected.value = true
                log("Connected to ${server.device.address}")
                startReading()
            } catch (e: Exception) {
                log("Connect error: ${e.message}")
            }
        }
    }

    fun sendText(text: String) {
        viewModelScope.launch(Dispatchers.IO) {
            val startTime = System.currentTimeMillis()
            var totalPackages = 0
            val packageSize = 256
            while (System.currentTimeMillis() < startTime + 10000) {
                try {
                    val randomBytes = Random.nextBytes(packageSize)
                    socket?.outputStream?.write(randomBytes)
                    socket?.outputStream?.flush()
                    totalPackages += 1
                } catch (e: Exception) {
                    log("Send error: ${e.message}")
                }
            }
            log("Sent ${totalPackages * packageSize} bytes:")
        }
    }

    private fun startReading() {
        readJob = viewModelScope.launch(Dispatchers.IO) {
            try {
                val buffer = ByteArray(4096)
                var totalBytes = 0
                while (isActive) {
                    val n = socket?.inputStream?.read(buffer) ?: break
                    if (n == -1) break
                    totalBytes += n
                    log("Total Bytes: $totalBytes")
                }
            } catch (e: Exception) {
                log("Read ended: ${e.message}")
            }
            _connected.value = false
            log("Socket closed")
        }
    }

    fun disconnect() {
        stopAdvertising()
        stopScanning()
        readJob?.cancel()
        readJob = null
        socket?.close()
        socket = null
        serverJob?.cancel()
        serverJob = null
        serverSocket?.close()
        serverSocket = null
        _connected.value = false
        _serverPsm.value = null
        log("Disconnected")
    }
}

@SuppressLint("MissingPermission")
@Composable
fun L2capScreen(viewModel: L2capViewModel = viewModel()) {
    val logs by viewModel.logs.collectAsStateWithLifecycle()
    val serverPsm by viewModel.serverPsm.collectAsStateWithLifecycle()
    val connected by viewModel.connected.collectAsStateWithLifecycle()
    val scanning by viewModel.scanning.collectAsStateWithLifecycle()
    val discovered by viewModel.discovered.collectAsStateWithLifecycle()

    var sendInput by remember { mutableStateOf("Hello L2CAP") }

    Column(modifier = Modifier.verticalScroll(rememberScrollState())) {
        Text("Server")
        Row() {
            Button(
                onClick = { viewModel.startServer() },
                enabled = !connected && serverPsm == null
            ) { Text("Start") }
            Button(
                onClick = { viewModel.disconnect() },
                enabled = connected || serverPsm != null
            ) { Text("Stop") }
        }
        if (serverPsm != null) {
            Text("PSM: $serverPsm")
        }

        Text("Client")
        Row() {
            Button(
                onClick = { viewModel.startScanning() },
                enabled = !scanning && !connected
            ) { Text("Scan") }
            Button(
                onClick = { viewModel.stopScanning() },
                enabled = scanning
            ) { Text("Stop Scan") }
        }
        if (discovered.isNotEmpty()) {
            Text("Discovered servers:")
        }
        discovered.forEach { server ->
            Text(
                text = "${server.device.address}  PSM ${server.psm}",
                modifier = Modifier
                    .clickable { viewModel.connectToServer(server) }
            )
        }

        Text("Send Data")
        TextField(
            value = sendInput,
            onValueChange = { sendInput = it },
            label = { Text("Text payload") },
            modifier = Modifier.fillMaxWidth()
        )
        Button(
            onClick = { viewModel.sendText(sendInput) },
            enabled = connected
        ) { Text("Send Text") }

        logs.asReversed().forEach { line ->
            Text(line)
        }
    }
}
