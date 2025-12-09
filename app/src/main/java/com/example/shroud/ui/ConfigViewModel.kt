package com.example.shroud.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.example.shroud.ShroudApplication
import com.example.shroud.data.SettingsRepository
import kotlinx.coroutines.FlowPreview
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.debounce
import kotlinx.coroutines.launch

@OptIn(FlowPreview::class)
class ConfigViewModel(val settingsRepository: SettingsRepository) : ViewModel() {
    private val _bluetoothMac = MutableStateFlow("")
    val bluetoothMac: StateFlow<String> = _bluetoothMac

    init {
        viewModelScope.launch {
            settingsRepository.bluetoothMacFlow.collect {
                _bluetoothMac.value = it
            }
        }

        viewModelScope.launch {
            _bluetoothMac.debounce(500).collect { settingsRepository.setBluetoothMac(it) }
        }
    }

    fun onBluetoothMacChanged(newMac: String) {
        _bluetoothMac.value = newMac
    }

    companion object {
        val Factory = viewModelFactory {
            initializer {
                val application = (this[APPLICATION_KEY] as ShroudApplication)
                ConfigViewModel(application.settingsRepository)
            }
        }
    }
}