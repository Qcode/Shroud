package com.example.shroud

import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.adaptive.navigationsuite.NavigationSuiteScaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.tooling.preview.PreviewScreenSizes
import androidx.compose.ui.unit.dp
import androidx.core.app.ActivityCompat
import com.example.shroud.ui.ConfigScreen
import com.example.shroud.ui.ExperimentScreen
import com.example.shroud.ui.L2capScreen
import com.example.shroud.ui.PairingScreen
import com.example.shroud.ui.theme.ShroudTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        ActivityCompat.requestPermissions(
            this, arrayOf(
                android.Manifest.permission.BLUETOOTH_SCAN,
                android.Manifest.permission.BLUETOOTH_CONNECT,
                android.Manifest.permission.BLUETOOTH_ADVERTISE,
                android.Manifest.permission.ACCESS_FINE_LOCATION,
            ), 0
        )
        if (Build.VERSION.SDK_INT >= 33) {
            ActivityCompat.requestPermissions(this, arrayOf("android.permission.POST_NOTIFICATIONS"), 0)
        }
        enableEdgeToEdge()
        setContent {
            ShroudTheme {
                Scaffold(modifier = Modifier.fillMaxSize()) {
                    Surface(Modifier.padding(top = it.calculateTopPadding())) {
                        ShroudApp()
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@PreviewScreenSizes
@Composable
fun ShroudApp() {
    var currentDestination by rememberSaveable { mutableStateOf(AppDestinations.CONFIG) }

    NavigationSuiteScaffold(
        navigationSuiteItems = {
            AppDestinations.entries.forEach {
                item(
                    icon = {
                        Icon(painterResource(it.resource), it.label)
                    },
                    label = { Text(it.label) },
                    selected = it == currentDestination,
                    onClick = { currentDestination = it }
                )
            }
        }
    ) {
        Scaffold(
            topBar = { TopAppBar(title = { Text(currentDestination.label) }) }
        ) {
            Surface(
                modifier = Modifier
                    .padding(it)
                    .padding(start = 12.dp, end = 12.dp)
            ) {
                when (currentDestination) {
                    AppDestinations.CONFIG -> ConfigScreen()
                    AppDestinations.EXPERIMENT -> ExperimentScreen()
                    AppDestinations.PAIRING -> PairingScreen()
                    AppDestinations.L2CAP -> L2capScreen()
                }
            }
        }
    }
}

enum class AppDestinations(
    val label: String,
    val resource: Int
) {
    CONFIG("Config", R.drawable.settings),
    PAIRING("Pairing", R.drawable.bluetooth),
    EXPERIMENT("Experiment", R.drawable.experiment),
    L2CAP("L2CAP", R.drawable.bluetooth),
}