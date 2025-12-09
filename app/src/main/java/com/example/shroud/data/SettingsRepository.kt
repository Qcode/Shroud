package com.example.shroud.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.map

enum class CoverProtocol {
    RFCOMM
}

class SettingsRepository(private val dataStore: DataStore<Preferences>) {
    companion object {
        val BLUETOOTH_MAC_KEY = stringPreferencesKey("bluetooth_mac")
    }

    val bluetoothMacFlow: Flow<String> =
        dataStore.data.map { preferences -> preferences[BLUETOOTH_MAC_KEY] ?: "" }

    private val coverProtocol = MutableStateFlow(CoverProtocol.RFCOMM)
    private val payloadSize = MutableStateFlow(2000)

    suspend fun setBluetoothMac(newMac: String) {
        dataStore.edit { preferences -> preferences[BLUETOOTH_MAC_KEY] = newMac }
    }

    fun getCoverProtocol(): StateFlow<CoverProtocol> = coverProtocol
    fun setCoverProtocol(newCoverProtocol: CoverProtocol) {
        coverProtocol.value = newCoverProtocol
    }

    fun getPayloadSize(): StateFlow<Int> = payloadSize
    fun setPayloadSize(newPayloadSize: Int) {
        payloadSize.value = newPayloadSize
    }
}