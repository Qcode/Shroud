package com.example.shroud.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.example.shroud.ShroudApplication
import com.example.shroud.data.ExperimentRepository
import com.example.shroud.data.PairedDevicesRepository
import com.example.shroud.data.SettingsRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class ExperimentViewModel(
    val experimentRepository: ExperimentRepository,
    val settingsRepository: SettingsRepository,
    val pairedDevicesRepository: PairedDevicesRepository
) : ViewModel() {
    companion object {
        val Factory = viewModelFactory {
            initializer {
                val application = (this[APPLICATION_KEY] as ShroudApplication)
                ExperimentViewModel(
                    application.experimentRepository,
                    application.settingsRepository,
                    application.pairedDevicesRepository
                )
            }
        }
    }

    fun toggleExperiment() {
        viewModelScope.launch {
            withContext(Dispatchers.IO) {
                experimentRepository.toggleExperiment(
                    settingsRepository.getPayloadSize().value,
                    pairedDevicesRepository.getMyUUID(),
                    pairedDevicesRepository.getBondedDevices().first()
                )
            }
        }
    }

}