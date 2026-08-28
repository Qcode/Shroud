package com.example.shroud

import android.app.Activity.RESULT_CANCELED
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import com.example.shroud.data.ExperimentRepository
import java.io.File

class ShroudReceiver(private val repo: ExperimentRepository) : BroadcastReceiver() {

    fun getMacAndCallFun(intent: Intent, theFun: (String) -> Unit) {
        val mac = intent.getStringExtra("mac")
        if (mac == null) {
            resultCode = RESULT_CANCELED
        } else {
            theFun(mac)
        }
    }

    override fun onReceive(context: Context, intent: Intent) {
        when (intent.action) {
            "com.example.shroud.BLUETOOTH_DISABLE" -> repo.disableBluetooth()
            "com.example.shroud.BLUETOOTH_ENABLE" -> repo.enableBluetooth()
            "com.example.shroud.A2DP_CONNECT" -> getMacAndCallFun(intent, repo::connectA2DP)
            "com.example.shroud.A2DP_DISCONNECT" -> getMacAndCallFun(intent, repo::disconnectA2DP)
            "com.example.shroud.A2DP_SINK_CONNECT" -> getMacAndCallFun(intent, repo::connectA2DPSink)
            "com.example.shroud.A2DP_SINK_DISCONNECT" -> getMacAndCallFun(intent, repo::disconnectA2DPSink)
            "com.example.shroud.START_STREAM" -> {
                val sendFile = File(context.filesDir, "toSend.bin")
                val receiveFile = File(context.filesDir, "received.bin")
                receiveFile.outputStream().close()
                val dir = intent.getStringExtra("dir") ?: "both"
                val toPlay = intent.getStringExtra("play") ?: "none"
                repo.startStream(sendFile, receiveFile, dir, toPlay)
            }
            "com.example.shroud.STOP_STREAM" -> repo.stopStream()
        }
    }
}