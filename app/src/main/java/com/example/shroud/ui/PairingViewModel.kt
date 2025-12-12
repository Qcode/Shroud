package com.example.shroud.ui

import android.annotation.SuppressLint
import android.bluetooth.BluetoothDevice
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.example.shroud.ShroudApplication
import com.example.shroud.data.PairedDevicesRepository
import com.example.shroud.data.SettingsRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@SuppressLint("MissingPermission")
class PairingViewModel(
    private val settingsRepository: SettingsRepository,
    val pairedDevicesRepository: PairedDevicesRepository
) : ViewModel() {

    fun beginScanning(filtered: Boolean) {
        viewModelScope.launch {
            pairedDevicesRepository.startScanning(filtered)
        }
    }

    fun bondDevice(device: BluetoothDevice) {
        viewModelScope.launch {
            withContext(Dispatchers.IO) {
                pairedDevicesRepository.bondDevice(device)
            }
        }
    }

    fun toggleAdvertising() {
        pairedDevicesRepository.toggleAdvertising()
    }

    fun toggleGATTServer() {
        pairedDevicesRepository.toggleGATTServer()
    }

    companion object {
        val Factory = viewModelFactory {
            initializer {
                val application = (this[APPLICATION_KEY] as ShroudApplication)
                PairingViewModel(
                    application.settingsRepository,
                    application.pairedDevicesRepository
                )
            }
        }
    }
}