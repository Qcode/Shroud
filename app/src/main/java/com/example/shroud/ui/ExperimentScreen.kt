package com.example.shroud.ui

import android.content.Intent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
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
        logs.value.forEach {
            Text(it)
        }
    }
}