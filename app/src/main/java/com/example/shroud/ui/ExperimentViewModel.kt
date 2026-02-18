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
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class ExperimentViewModel(
    val experimentRepository: ExperimentRepository,
    val settingsRepository: SettingsRepository,
    val pairedDevicesRepository: PairedDevicesRepository
) : ViewModel() {

    private val logs: MutableStateFlow<List<String>> = MutableStateFlow(listOf())

    private fun writeLog(newLog: String) {
        logs.update {
            val updatedList = it.toMutableList()
            updatedList.add(newLog)
            updatedList.toList()
        }
    }

    fun getLogs(): StateFlow<List<String>> = logs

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
        logs.update { listOf() }
        viewModelScope.launch {
            withContext(Dispatchers.IO) {
                experimentRepository.toggleExperiment(
                    settingsRepository.getPayloadSize().value,
                    pairedDevicesRepository.getMyUUID(),
                    pairedDevicesRepository.getBondedDevices().first(),
                    { writeLog(it) }
                )
            }
        }
    }

}