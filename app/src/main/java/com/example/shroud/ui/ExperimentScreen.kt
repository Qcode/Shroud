package com.example.shroud.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel

@Composable
fun ExperimentScreen(viewModel: ExperimentViewModel = viewModel(factory = ExperimentViewModel.Factory)) {
    val experimentRunning = viewModel.experimentRepository.isRunning().collectAsStateWithLifecycle()
    val logs = viewModel.experimentRepository.getLogs().collectAsStateWithLifecycle()
    Column(modifier = Modifier.verticalScroll(rememberScrollState())) {
        Button(onClick = { viewModel.toggleExperiment() }) {
            Text(if (!experimentRunning.value) "Begin Experiment" else "End Experiment")
        }
        logs.value.forEach {
            Text(it)
        }
    }
}