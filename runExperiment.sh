#!/bin/bash

sender=both
source ~/.profile

wait_bt() {
    echo "Waiting for BT $2 on $1..."
    while ! adb -s $1 shell dumpsys bluetooth_manager | grep -q "state: $2"; do
        sleep 1
    done
}

adb -s $ALI wait-for-device
adb -s $SHIBA wait-for-device
adb -s $ALI root
adb -s $SHIBA root

adb -s $ALI shell input keyevent KEYCODE_WAKEUP
adb -s $ALI shell input keyevent 82
adb -s $SHIBA shell input keyevent KEYCODE_WAKEUP
adb -s $SHIBA shell input keyevent 82

dd if=/dev/urandom of=shiba_toSend.bin bs=1M count=4
dd if=/dev/urandom of=ali_toSend.bin bs=1M count=4

adb -s $ALI push ali_toSend.bin /data/data/com.example.shroud/files/toSend.bin
adb -s $SHIBA push shiba_toSend.bin /data/data/com.example.shroud/files/toSend.bin

adb -s $ALI shell rm /data/data/com.example.shroud/files/received.bin
adb -s $SHIBA shell rm /data/data/com.example.shroud/files/received.bin

adb -s $SHIBA shell "echo 'override_packet_size=4048' > /data/misc/bluetooth/shroud.conf"
adb -s $ALI shell "echo 'override_packet_size=4048' > /data/misc/bluetooth/shroud.conf"

echo "Stop Stream"
adb -s $SHIBA shell am broadcast -a com.example.shroud.STOP_STREAM
adb -s $ALI shell am broadcast -a com.example.shroud.STOP_STREAM

sleep 5

echo "Disconnecting devices"
adb -s $SHIBA shell am broadcast -a com.example.shroud.A2DP_DISCONNECT --es mac $ALI_MAC
adb -s $SHIBA shell am broadcast -a com.example.shroud.A2DP_SINK_DISCONNECT --es mac $ALI_MAC

adb -s $ALI shell am broadcast -a com.example.shroud.A2DP_DISCONNECT --es mac $SHIBA_MAC
adb -s $ALI shell am broadcast -a com.example.shroud.A2DP_SINK_DISCONNECT --es mac $SHIBA_MAC

sleep 15
echo "Bluetooth off"

adb -s $ALI shell am broadcast -a com.example.shroud.BLUETOOTH_DISABLE
adb -s $SHIBA shell am broadcast -a com.example.shroud.BLUETOOTH_DISABLE

wait_bt $ALI OFF
wait_bt $SHIBA OFF

sleep 10

echo "Bluetooth on"

adb -s $ALI shell am broadcast -a com.example.shroud.BLUETOOTH_ENABLE
adb -s $SHIBA shell am broadcast -a com.example.shroud.BLUETOOTH_ENABLE

wait_bt $ALI ON
wait_bt $SHIBA ON

read -p "Press Enter to continue"

if [[ $sender == "shiba" || $sender == "both" ]]; then
	echo "Shiba connect"
	adb -s $SHIBA shell am broadcast -a com.example.shroud.A2DP_CONNECT --es mac $ALI_MAC
	sleep 15
fi

if [[ $sender == "ali" || $sender == "both" ]]; then
	echo "Ali connect"
	adb -s $ALI shell am broadcast -a com.example.shroud.A2DP_CONNECT --es mac $SHIBA_MAC
	sleep 15
fi

echo "Stream"

dir=both
if [[ $sender == "shiba" ]]; then
	dir=send
elif [[ $sender == "ali" ]]; then
	dir=receive
fi
adb -s $SHIBA shell am broadcast -a com.example.shroud.START_STREAM --es dir $dir --es play Audio/Music/Blues/Big_Bill_Broonzy_-_Baby_Please_Don_t_Go.mp3
T_START_SHIBA=$(date +%s%3N)
sleep 1

dir=both
if [[ $sender == "shiba" ]]; then
	dir=receive
elif [[ $sender == "ali" ]]; then
	dir=send
fi
adb -s $ALI shell am broadcast -a com.example.shroud.START_STREAM --es dir $dir --es play Audio/Music/Blues/Big_Bill_Broonzy_-_Baby_Please_Don_t_Go.mp3
T_START_ALI=$(date +%s%3N)

sleep 15

echo "Stop Stream"
adb -s $SHIBA shell am broadcast -a com.example.shroud.STOP_STREAM
adb -s $ALI shell am broadcast -a com.example.shroud.STOP_STREAM

T_STOP=$(date +%s%3N)

adb -s $SHIBA pull /data/data/com.example.shroud/files/received.bin shiba_received.bin 2>/dev/null
adb -s $ALI pull /data/data/com.example.shroud/files/received.bin ali_received.bin 2>/dev/null
adb -s $SHIBA pull /data/data/com.example.shroud/files/received_seq.csv shiba_received_seq.csv 2>/dev/null
adb -s $ALI pull /data/data/com.example.shroud/files/received_seq.csv ali_received_seq.csv 2>/dev/null

SHIBA_RECEIVED=$(wc -c < shiba_received.bin 2>/dev/null || echo 0)
ALI_RECEIVED=$(wc -c < ali_received.bin 2>/dev/null || echo 0)


T_ELAPSED_SHIBA_MS=$(( T_STOP - T_START_SHIBA ))
T_ELAPSED_ALI_MS=$(( T_STOP - T_START_ALI ))


SHIBA_KBPS=$(echo "scale=2; $SHIBA_RECEIVED / $T_ELAPSED_ALI_MS * 1000 / 1024" | bc)
ALI_KBPS=$(echo "scale=2; $ALI_RECEIVED / $T_ELAPSED_SHIBA_MS * 1000 / 1024" | bc)

echo ""
echo "========== Experiment Results =========="
echo "Shiba elapsed: $(echo "scale=3; $T_ELAPSED_SHIBA_MS/1000" | bc)s"
echo "Ali elapsed:   $(echo "scale=3; $T_ELAPSED_ALI_MS/1000" | bc)s"
echo ""
echo "Shiba received:     ${SHIBA_RECEIVED} bytes @ ${SHIBA_KBPS} KB/s"
echo "Ali received:       ${ALI_RECEIVED} bytes @ ${ALI_KBPS} KB/s"

if [[ $sender == "ali" || $sender == "both" ]]; then
echo "--- Shiba sequence analysis ---"
./fileCompare.py shiba_received_seq.csv
cmp <(head -c $SHIBA_RECEIVED ali_toSend.bin) shiba_received.bin && echo "PAYLOAD: prefix match" || echo "PAYLOAD: prefix MISMATCH"
fi

if [[ $sender == "shiba" || $sender == "both" ]]; then
echo "--- Ali sequence analysis ---"
./fileCompare.py ali_received_seq.csv
cmp <(head -c $ALI_RECEIVED shiba_toSend.bin) ali_received.bin && echo "PAYLOAD: prefix match" || echo "PAYLOAD: prefix MISMATCH"
fi

echo "========================================"

echo "$TIMESTAMP,$T_ELAPSED_SHIBA_MS,$T_ELAPSED_ALI_MS,$SHIBA_RECEIVED,$ALI_RECEIVED,$SHIBA_KBPS,$ALI_KBPS" >> experiment_log.csv
