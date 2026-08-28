package com.example.shroud.ui

import android.net.LocalSocket
import android.net.LocalSocket.SOCKET_STREAM
import android.net.LocalSocketAddress
import android.os.Build
import android.os.FileObserver
import android.util.Log
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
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
import java.io.File
import java.nio.charset.Charset
import kotlin.random.Random

class ExperimentViewModel(
    val experimentRepository: ExperimentRepository,
    val settingsRepository: SettingsRepository,
    val pairedDevicesRepository: PairedDevicesRepository
) : ViewModel() {

    private val logs: MutableStateFlow<List<String>> = MutableStateFlow(listOf())
    private val sendRandomPayload : MutableStateFlow<Boolean> = MutableStateFlow(false)
    private val userPayload : MutableStateFlow<String> = MutableStateFlow("")
    private val readContents : MutableStateFlow<String> = MutableStateFlow("")
    private val fileWatcher = object : FileObserver(File("/data/local/tmp/shroud_data_dwnld.bin"), MODIFY or CLOSE_WRITE) {
        override fun onEvent(event: Int, path: String?) {
            readContents.value = File("/data/local/tmp/shroud_data_dwnld.bin").readText(Charsets.US_ASCII);
        }
    }

    init {
        fileWatcher.startWatching()
    }

    private fun writeLog(newLog: String) {
        logs.update {
            val updatedList = it.toMutableList()
            updatedList.add(newLog)
            updatedList.toList()
        }
    }

    fun getLogs(): StateFlow<List<String>> = logs
    fun getSendRandomPayload(): StateFlow<Boolean> = sendRandomPayload
    fun getUserPayload(): StateFlow<String> = userPayload

    fun getReceivedData(): StateFlow<String> = readContents;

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

    fun toggleRandomPayload() {
        sendRandomPayload.update { !it }
    }

    fun updateUserPayload(newString : String) {
        userPayload.update { it -> newString }
    }

    fun a2dpConnect() {
        val name = Build.MODEL
        val otherMAC = if (name == "AOSP on shiba") "24:46:C8:C0:75:0C" else "94:45:60:73:3F:97"
        experimentRepository.initiateConnection(otherMAC)
    }

    fun writeToFile() {
        viewModelScope.launch(Dispatchers.IO) {
            val file = File("/data/local/tmp", "shroud_data.bin")

            val data = ByteArray(settingsRepository.getPayloadSize().value)
            Random.nextBytes(data)

            val payload =
                if (sendRandomPayload.value) data else userPayload.value.toByteArray(Charsets.US_ASCII)

            file.writeBytes(payload)
        }
    }

}