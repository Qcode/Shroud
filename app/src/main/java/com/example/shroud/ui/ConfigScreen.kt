package com.example.shroud.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExposedDropdownMenuAnchorType
import androidx.compose.material3.ExposedDropdownMenuBox
import androidx.compose.material3.ExposedDropdownMenuDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextField
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ConfigScreen(viewModel: ConfigViewModel = viewModel(factory = ConfigViewModel.Factory)) {
    val bluetoothMAC by viewModel.bluetoothMac.collectAsStateWithLifecycle()
    val focusManager = LocalFocusManager.current

    var expanded by remember { mutableStateOf(false) }
    val payloadSizes =
        mapOf("100 bytes" to 100, "500 bytes" to 500, "1KB" to 1000, "2KB" to 2000, "5KB" to 5000)

    val payloadSize = viewModel.settingsRepository.getPayloadSize().collectAsStateWithLifecycle()

    val selectedText = payloadSizes.entries.find { it.value == payloadSize.value }!!.key

    Column {
        Text("Enter static Bluetooth MAC Address")

        TextField(
            value = bluetoothMAC,
            onValueChange = { viewModel.onBluetoothMacChanged(it) },
            label = { Text("Bluetooth MAC") },
            maxLines = 1,
            keyboardOptions = KeyboardOptions(imeAction = ImeAction.Done),
            keyboardActions = KeyboardActions(onDone = { focusManager.clearFocus() })
        )

        Spacer(Modifier.height(12.dp))

        ExposedDropdownMenuBox(
            expanded = expanded,
            onExpandedChange = { expanded = !expanded }
        ) {
            TextField(
                readOnly = true,
                value = selectedText,
                onValueChange = { },
                label = { Text("Payload Size") },
                trailingIcon = {
                    ExposedDropdownMenuDefaults.TrailingIcon(expanded = expanded)
                },
                modifier = Modifier.menuAnchor(ExposedDropdownMenuAnchorType.PrimaryNotEditable)
            )
            ExposedDropdownMenu(
                expanded = expanded,
                onDismissRequest = { expanded = false }
            ) {
                payloadSizes.forEach { entry ->
                    DropdownMenuItem(
                        text = { Text(entry.key) },
                        onClick = {
                            viewModel.settingsRepository.setPayloadSize(entry.value)
                            expanded = false
                        }
                    )
                }
            }
        }
    }
}