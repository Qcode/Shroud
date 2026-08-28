package com.example.shroud.ui

import android.content.Intent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextField
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.ContextCompat.startForegroundService
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.shroud.DataTransferService

@Composable
fun ExperimentScreen(viewModel: ExperimentViewModel = viewModel(factory = ExperimentViewModel.Factory)) {
    val experimentRunning = viewModel.experimentRepository.isRunning().collectAsStateWithLifecycle()
    val logs = viewModel.getLogs().collectAsStateWithLifecycle()
    val toggleRandomPayload = viewModel.getSendRandomPayload().collectAsStateWithLifecycle()
    val userPayload = viewModel.getUserPayload().collectAsStateWithLifecycle()
    val received = viewModel.getReceivedData().collectAsStateWithLifecycle()
    val context = LocalContext.current
    var serviceRunning by remember { mutableStateOf(false) }

    Column(modifier = Modifier.verticalScroll(rememberScrollState())) {
        Button(onClick = { viewModel.toggleExperiment() }) {
            Text(if (!experimentRunning.value) "Begin Experiment" else "End Experiment")
        }
        Button(onClick = {
            val intent = Intent(context, DataTransferService::class.java)
            intent.action = if (serviceRunning) "stop" else "start"
            startForegroundService(context, intent)
            serviceRunning = !serviceRunning
        }) {
            Text(if (serviceRunning) "End Service" else "Start Service")
        }
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("Use Random Payload: ")
            Switch(
                checked = toggleRandomPayload.value,
                onCheckedChange = { viewModel.toggleRandomPayload() })
        }
        if (!toggleRandomPayload.value) {
            TextField(value = userPayload.value, onValueChange = {viewModel.updateUserPayload(it)})
        }
        Button(onClick = {viewModel.writeToFile()}) {Text("Write info to users")}
        Button(onClick = {viewModel.a2dpConnect()}) {Text("A2DP Connect")}

        Text("Received Contents:")

        Text(received.value)

        logs.value.forEach {
            Text(it)
        }
    }
}