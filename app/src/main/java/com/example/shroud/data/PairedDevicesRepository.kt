package com.example.shroud.data

import android.Manifest
import android.annotation.SuppressLint
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothGatt
import android.bluetooth.BluetoothGattCallback
import android.bluetooth.BluetoothGattCharacteristic
import android.bluetooth.BluetoothGattServer
import android.bluetooth.BluetoothGattServerCallback
import android.bluetooth.BluetoothGattService
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothProfile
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
import androidx.annotation.RequiresPermission
import androidx.datastore.core.DataStore
import com.example.shroud.utils.addUnique
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import java.util.UUID

@Serializable
data class Device(
    val address: String,
    val uuid: String
)

@Serializable
data class PairedDevicesData(
    val devices: List<Device>,
    val myUUID: String
)

@SuppressLint("MissingPermission")
class PairedDevicesRepository(
    private val bluetoothManager: BluetoothManager,
    private val dataStore: DataStore<PairedDevicesData>,
    private val context: Context
) {
    companion object {
        private const val SERVICE_UUID = "c960b66b-e5ea-4a3a-8673-add5c397595b"
        private const val CHARACTERISTIC_UUID = "d722a41e-d212-49ca-abbb-af5f9b24631a"

        private const val INFO_EXCHANGE_UUID = "ef9df5e8-9ea5-4816-93dc-6a5ee2e5d0ea"
    }

    private val gattCharacteristic = BluetoothGattCharacteristic(
        UUID.fromString(CHARACTERISTIC_UUID),
        BluetoothGattCharacteristic.PROPERTY_READ,
        BluetoothGattCharacteristic.PERMISSION_READ_ENCRYPTED_MITM,
    )

    private var gattServer: BluetoothGattServer? = null

    private val bluetoothLeScanner = bluetoothManager.adapter.bluetoothLeScanner
    private val scanning = MutableStateFlow(false)
    private val advertising = MutableStateFlow(false)
    private val gattServerOpen = MutableStateFlow(false)

    private val foundDevices = MutableStateFlow<List<BluetoothDevice>>(listOf())

    private val advertiseCallback = object : AdvertiseCallback() {
    }

    private var initiatedBond = false

    private val gattServerCallback = object : BluetoothGattServerCallback() {
        override fun onCharacteristicReadRequest(
            device: BluetoothDevice?,
            requestId: Int,
            offset: Int,
            characteristic: BluetoothGattCharacteristic?
        ) {
            super.onCharacteristicReadRequest(device, requestId, offset, characteristic)
            gattServer!!.sendResponse(device, requestId, 0, offset, byteArrayOf(0))
        }
    }

    private val bluetoothGattCallback = object : BluetoothGattCallback() {
        override fun onConnectionStateChange(gatt: BluetoothGatt?, status: Int, newState: Int) {
            super.onConnectionStateChange(gatt, status, newState)
            if (newState == BluetoothProfile.STATE_CONNECTED) {
                gatt!!.discoverServices()
            }
        }

        override fun onServicesDiscovered(gatt: BluetoothGatt?, status: Int) {
            super.onServicesDiscovered(gatt, status)
            if (status == BluetoothGatt.GATT_SUCCESS) {
                val service = gatt!!.getService(UUID.fromString(SERVICE_UUID))
                val characteristic = service.getCharacteristic(UUID.fromString(CHARACTERISTIC_UUID))
                gatt.readCharacteristic(characteristic)
            }
        }
    }

    private val scanCallback = object : ScanCallback() {
        override fun onScanResult(callbackType: Int, result: ScanResult?) {
            super.onScanResult(callbackType, result)
            if (result != null) {
                foundDevices.update {
                    it.addUnique(
                        result.device
                    )
                }
            }
        }
    }

    @RequiresPermission(Manifest.permission.BLUETOOTH_SCAN)
    suspend fun startScanning(filtered: Boolean) {
        val filters = if (filtered) listOf(
            ScanFilter.Builder()
                .setServiceUuid(ParcelUuid(UUID.fromString(SERVICE_UUID)))
                .build()
        ) else listOf()
        val settings = ScanSettings.Builder().build()
        if (!scanning.value) {
            scanning.value = true
            bluetoothLeScanner.startScan(filters, settings, scanCallback)
            delay(10000)
            bluetoothLeScanner.stopScan(scanCallback)
            scanning.value = false
        }
    }


    fun toggleAdvertising() {
        advertising.value = !advertising.value
        val advertiser = bluetoothManager.adapter.bluetoothLeAdvertiser
        if (advertising.value) {
            val setParams = AdvertiseSettings.Builder().build()
            val data =
                AdvertiseData.Builder().setIncludeDeviceName(true).build()

            advertiser.startAdvertising(
                setParams,
                data,
                advertiseCallback
            )
        } else {
            advertiser.stopAdvertising(advertiseCallback)
        }
    }

    fun toggleGATTServer() {
        gattServerOpen.value = !gattServerOpen.value
        if (gattServerOpen.value) {
            gattServer =
                bluetoothManager.openGattServer(context, gattServerCallback)
            val service = BluetoothGattService(
                UUID.fromString(SERVICE_UUID),
                BluetoothGattService.SERVICE_TYPE_PRIMARY
            )

            service.addCharacteristic(gattCharacteristic)
            gattServer!!.addService(service)
            val data = AdvertiseData.Builder()
                .addServiceUuid(ParcelUuid(UUID.fromString(SERVICE_UUID)))
                .build()

            val settings = AdvertiseSettings.Builder()
                .setConnectable(true)
                .build()

            bluetoothManager.adapter.bluetoothLeAdvertiser.startAdvertising(
                settings,
                data,
                advertiseCallback
            )
        } else {
            gattServer!!.close()
            gattServer = null
        }
    }

    fun connectGATT(device: BluetoothDevice) {
        device.connectGatt(context, false, bluetoothGattCallback, BluetoothDevice.TRANSPORT_LE)
    }

    fun observeFoundDevices(): Flow<List<BluetoothDevice>> = foundDevices
    fun isScanning(): Flow<Boolean> = scanning
    fun isAdvertising(): Flow<Boolean> = advertising
    fun isGATTServerOpen(): Flow<Boolean> = gattServerOpen

    fun onBonded(device: BluetoothDevice) {
        if (initiatedBond) {
            CoroutineScope(Dispatchers.IO).launch {
                val socket =
                    device.createRfcommSocketToServiceRecord(UUID.fromString(INFO_EXCHANGE_UUID))
                try {
                    socket.connect()
                    transferData(socket, device.address)
                } finally {
                    socket.close()
                }
            }
        } else {
            CoroutineScope(Dispatchers.IO).launch {
                val server = bluetoothManager.adapter.listenUsingRfcommWithServiceRecord(
                    "Shroud",
                    UUID.fromString(INFO_EXCHANGE_UUID)
                )
                val socket = server.accept()
                try {
                    transferData(socket, device.address)
                } finally {
                    socket.close()
                    server.close()
                }
            }
        }
        initiatedBond = false
    }


    fun getBondedDevices(): Flow<List<Device>> {

        return dataStore.data.map { data ->
            data.devices.filter { device -> device.address in bluetoothManager.adapter.bondedDevices.map { device -> device.address } }
        }
    }

    suspend fun getMyUUID(): String {
        return dataStore.data.map { it.myUUID }.first()
    }

    fun bondDevice(device: BluetoothDevice) {
        initiatedBond = true
        device.createBond()
    }


    private suspend fun transferData(
        btSocket: BluetoothSocket,
        remoteAddress: String
    ) = withContext(Dispatchers.IO) {

        val myUuid = dataStore.data.first().myUUID.toByteArray(Charsets.US_ASCII)
        btSocket.outputStream.write(myUuid)

        val readBuffer = ByteArray(myUuid.size)
        btSocket.inputStream.read(readBuffer)

        val theirUuid = readBuffer.toString(Charsets.US_ASCII)

        dataStore.updateData { data ->
            val newList = data.devices.toMutableList()
            val idx = newList.indexOfFirst { it.address == remoteAddress }

            val newDevice = Device(remoteAddress, theirUuid)
            if (idx == -1) newList.add(newDevice) else newList[idx] = newDevice

            PairedDevicesData(newList, data.myUUID)
        }

        Log.d("transferData", "Got remote UUID: $theirUuid")
    }
}