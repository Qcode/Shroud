package com.example.shroud.ui

import android.annotation.SuppressLint
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel

@SuppressLint("MissingPermission")
@Composable
fun PairingScreen(viewModel: PairingViewModel = viewModel(factory = PairingViewModel.Factory)) {
    val scanResults by
    viewModel.pairedDevicesRepository.observeFoundDevices().collectAsStateWithLifecycle(setOf())
    val currentlyScanning by viewModel.pairedDevicesRepository.isScanning()
        .collectAsStateWithLifecycle(false)
    val advertising by viewModel.pairedDevicesRepository.isAdvertising()
        .collectAsStateWithLifecycle(false)
    val gattServerOpen by viewModel.pairedDevicesRepository.isGATTServerOpen()
        .collectAsStateWithLifecycle(false)

    val bondedDevices by viewModel.pairedDevicesRepository.getBondedDevices()
        .collectAsStateWithLifecycle(listOf())

    var scanForGATT by remember { mutableStateOf(false) }

    Column(modifier = Modifier.verticalScroll(rememberScrollState())) {
        Button(
            onClick = { viewModel.beginScanning(true); scanForGATT = true },
            enabled = !currentlyScanning
        ) { Text("Scan for LE Devices (filtered)") }
        Button(
            onClick = { viewModel.beginScanning(false); scanForGATT = false },
            enabled = !currentlyScanning
        ) { Text("Scan for LE Devices (all)") }

        Button(onClick = { viewModel.toggleGATTServer() }, enabled = !advertising) {
            Text(if (!gattServerOpen) "Open GATT server" else "Close GATT server")
        }
        Button(
            onClick = { viewModel.toggleAdvertising() },
            enabled = !gattServerOpen
        ) {
            Text(if (!advertising) "Enable Advertising" else "Disable Advertising")
        }
        scanResults.forEach {
            Row(
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text(it.name ?: it.address)
                if (scanForGATT) {
                    Button(
                        onClick = { viewModel.pairedDevicesRepository.connectGATT(it) },
                    ) { Text("Read enc. char.") }
                } else {
                    val found = bondedDevices.any { device -> it.address == device.address }

                    Button(
                        onClick = {
                            viewModel.bondDevice(it)
                        },
                        enabled = !found
                    ) { Text(if (!found) "Pair" else "Paired") }
                }
            }
        }
    }
}