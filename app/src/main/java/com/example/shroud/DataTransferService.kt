package com.example.shroud

import android.annotation.SuppressLint
import android.app.NotificationManager
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.IBinder
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.app.ServiceCompat
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class DataTransferService : Service() {
    private val serviceJob = SupervisorJob()
    private val serviceScope = CoroutineScope(serviceJob + Dispatchers.IO)

    @SuppressLint("MissingPermission")
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == "stop") {
            stopForeground(STOP_FOREGROUND_REMOVE)
            stopSelf()
            val notificationManager =
                getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            notificationManager.cancelAll()
            return START_NOT_STICKY
        }

        val notification =
            NotificationCompat.Builder(this, "DataTransfer").setContentTitle("Shroud")
                .setContentText("Discovering peers...").setPriority(
                    NotificationCompat.PRIORITY_DEFAULT
                ).setSmallIcon(R.drawable.experiment).build()
        ServiceCompat.startForeground(
            this,
            100,
            notification,
            ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE
        )

        val serviceContext = this

        serviceScope.launch {
            val app = application as ShroudApplication
            val experimentRepository = app.experimentRepository
            val pairedDevicesRepository = app.pairedDevicesRepository
            var notificationId = 0
            withContext(Dispatchers.IO) {
                experimentRepository.toggleExperiment(
                    100,
                    pairedDevicesRepository.getMyUUID(),
                    pairedDevicesRepository.getBondedDevices().first(),
                    {
                        val notification =
                            NotificationCompat.Builder(serviceContext, "DataTransfer")
                                .setContentTitle("Shroud")
                                .setContentText(it).setPriority(
                                    NotificationCompat.PRIORITY_DEFAULT
                                ).setSmallIcon(R.drawable.experiment).build()
                        notificationId += 1
                        NotificationManagerCompat.from(serviceContext)
                            .notify(notificationId, notification)
                    }
                )
            }
        }


        return START_STICKY
    }

    override fun onBind(p0: Intent?): IBinder? {
        return null
    }

    override fun onDestroy() {
        super.onDestroy()
        serviceJob.cancel()
    }
}