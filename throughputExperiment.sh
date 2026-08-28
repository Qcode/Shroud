#!/bin/bash

source ~/.profile

NUM_RUNS=25
STREAM_DURATION=30
PACKET_SIZE=4048

usage() {
    echo "Usage: $0 <mode>"
    echo "  mode: shiba_to_ali | ali_to_shiba | both | all"
    echo "  'all' runs all three modes sequentially ($NUM_RUNS runs each)"
    exit 1
}

[[ $# -lt 1 ]] && usage

case "$1" in
    shiba_to_ali|ali_to_shiba|both)
        MODES=("$1")
        ;;
    all)
        MODES=("shiba_to_ali" "ali_to_shiba" "both")
        ;;
    *)
        usage
        ;;
esac

mapfile -t SONGS < <(find Audio/Music -name "*.mp3" -type f)

pick_song() {
    echo "${SONGS[$((RANDOM % ${#SONGS[@]}))]}"
}

kill_tshark() {
    kill "$1" 2>/dev/null
    local waited=0
    while kill -0 "$1" 2>/dev/null; do
        if (( waited >= 10 )); then kill -9 "$1" 2>/dev/null; break; fi
        sleep 1; (( waited++ ))
    done
    wait "$1" 2>/dev/null
}

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DATA_DIR="throughput_${TIMESTAMP}"
mkdir -p "$DATA_DIR"
LOGFILE="${DATA_DIR}/throughput_experiment.csv"

echo "mode,run,song,elapsed_shiba_ms,elapsed_ali_ms,shiba_received_bytes,ali_received_bytes,shiba_kbps,ali_kbps,shiba_seq_status,ali_seq_status" > "$LOGFILE"
echo "Logging to $LOGFILE"

wait_bt() {
    echo "Waiting for BT $2 on $1..."
    while ! adb -s "$1" shell dumpsys bluetooth_manager | grep -q "state: $2"; do
        sleep 1
    done
}

reset_bluetooth() {
    echo "--- Resetting Bluetooth ---"
    adb -s $ALI shell am broadcast -a com.example.shroud.STOP_STREAM
    adb -s $SHIBA shell am broadcast -a com.example.shroud.STOP_STREAM
    sleep 3

    adb -s $SHIBA shell am broadcast -a com.example.shroud.A2DP_DISCONNECT --es mac $ALI_MAC
    adb -s $SHIBA shell am broadcast -a com.example.shroud.A2DP_SINK_DISCONNECT --es mac $ALI_MAC
    adb -s $ALI shell am broadcast -a com.example.shroud.A2DP_DISCONNECT --es mac $SHIBA_MAC
    adb -s $ALI shell am broadcast -a com.example.shroud.A2DP_SINK_DISCONNECT --es mac $SHIBA_MAC
    sleep 10

    adb -s $ALI shell am broadcast -a com.example.shroud.BLUETOOTH_DISABLE
    adb -s $SHIBA shell am broadcast -a com.example.shroud.BLUETOOTH_DISABLE
    wait_bt $ALI OFF
    wait_bt $SHIBA OFF
    sleep 5

    adb -s $ALI shell am broadcast -a com.example.shroud.BLUETOOTH_ENABLE
    adb -s $SHIBA shell am broadcast -a com.example.shroud.BLUETOOTH_ENABLE
    wait_bt $ALI ON
    wait_bt $SHIBA ON
    sleep 5
}

run_single() {
    local mode=$1
    local run_num=$2

    local song
    song=$(pick_song)

    echo ""
    echo "===== Mode: $mode | Run: $run_num / $NUM_RUNS ====="
    echo "  Song: $song"

    adb -s $SHIBA shell am force-stop com.example.shroud
    adb -s $SHIBA shell am start -n com.example.shroud/.MainActivity >/dev/null
    adb -s $ALI shell am force-stop com.example.shroud
    adb -s $ALI shell am start -n com.example.shroud/.MainActivity >/dev/null
    sleep 3

    # Fresh random data each run
    dd if=/dev/urandom of=shiba_toSend.bin bs=1M count=4 2>/dev/null
    dd if=/dev/urandom of=ali_toSend.bin bs=1M count=4 2>/dev/null

    adb -s $ALI push ali_toSend.bin /data/data/com.example.shroud/files/toSend.bin > /dev/null
    adb -s $SHIBA push shiba_toSend.bin /data/data/com.example.shroud/files/toSend.bin > /dev/null

    adb -s $ALI shell rm -f /data/data/com.example.shroud/files/received.bin
    adb -s $SHIBA shell rm -f /data/data/com.example.shroud/files/received.bin

    if [[ $mode == "both" ]]; then
        adb -s $SHIBA shell "echo 'override_packet_size=$PACKET_SIZE' > /data/misc/bluetooth/shroud.conf"
        adb -s $ALI shell "echo 'override_packet_size=$PACKET_SIZE' > /data/misc/bluetooth/shroud.conf"
    else
        adb -s $SHIBA shell "echo '' > /data/misc/bluetooth/shroud.conf"
        adb -s $ALI shell "echo '' > /data/misc/bluetooth/shroud.conf"
    fi

    reset_bluetooth

    local base="${DATA_DIR}/${mode}_run${run_num}"
    tshark -i android-bluetooth-btsnoop-net-$ALI -w "${base}_ali.pcap" >/dev/null 2>&1 &
    local tpid_ali=$!
    tshark -i android-bluetooth-btsnoop-net-$SHIBA -w "${base}_shiba.pcap" >/dev/null 2>&1 &
    local tpid_shiba=$!
    sleep 3

    # Connect A2DP based on mode
    if [[ $mode == "shiba_to_ali" || $mode == "both" ]]; then
        echo "Shiba connect"
        adb -s $SHIBA shell am broadcast -a com.example.shroud.A2DP_CONNECT --es mac $ALI_MAC
        sleep 15
    fi

    if [[ $mode == "ali_to_shiba" || $mode == "both" ]]; then
        echo "Ali connect"
        adb -s $ALI shell am broadcast -a com.example.shroud.A2DP_CONNECT --es mac $SHIBA_MAC
        sleep 15
    fi

    # Determine stream direction for each device
    local shiba_dir ali_dir
    case $mode in
        shiba_to_ali)
            shiba_dir=send
            ali_dir=receive
            ;;
        ali_to_shiba)
            shiba_dir=receive
            ali_dir=send
            ;;
        both)
            shiba_dir=both
            ali_dir=both
            ;;
    esac

    echo "Start stream (shiba=$shiba_dir, ali=$ali_dir)"
    adb -s $SHIBA shell am broadcast -a com.example.shroud.START_STREAM --es dir $shiba_dir --es play "$song"
    T_START_SHIBA=$(date +%s%3N)
    sleep 1
    adb -s $ALI shell am broadcast -a com.example.shroud.START_STREAM --es dir $ali_dir --es play "$song"
    T_START_ALI=$(date +%s%3N)

    sleep $STREAM_DURATION

    echo "Stop stream"
    adb -s $SHIBA shell am broadcast -a com.example.shroud.STOP_STREAM
    adb -s $ALI shell am broadcast -a com.example.shroud.STOP_STREAM
    T_STOP=$(date +%s%3N)

    kill_tshark $tpid_ali
    kill_tshark $tpid_shiba

    # Pull received files and seq CSVs
    adb -s $SHIBA pull /data/data/com.example.shroud/files/received.bin shiba_received.bin 2>/dev/null
    adb -s $ALI pull /data/data/com.example.shroud/files/received.bin ali_received.bin 2>/dev/null
    adb -s $SHIBA pull /data/data/com.example.shroud/files/received_seq.csv shiba_received_seq.csv 2>/dev/null
    adb -s $ALI pull /data/data/com.example.shroud/files/received_seq.csv ali_received_seq.csv 2>/dev/null

    SHIBA_RECEIVED=$(wc -c < shiba_received.bin 2>/dev/null || echo 0)
    ALI_RECEIVED=$(wc -c < ali_received.bin 2>/dev/null || echo 0)

    T_ELAPSED_SHIBA_MS=$(( T_STOP - T_START_SHIBA ))
    T_ELAPSED_ALI_MS=$(( T_STOP - T_START_ALI ))

    # Compute throughput (shiba receives what ali sent, and vice versa)
    SHIBA_KBPS=$(echo "scale=2; $SHIBA_RECEIVED / $T_ELAPSED_ALI_MS * 1000 / 1024" | bc 2>/dev/null || echo 0)
    ALI_KBPS=$(echo "scale=2; $ALI_RECEIVED / $T_ELAPSED_SHIBA_MS * 1000 / 1024" | bc 2>/dev/null || echo 0)

    # Sequence analysis
    local shiba_seq_status="N/A"
    local ali_seq_status="N/A"

    if [[ $mode == "ali_to_shiba" || $mode == "both" ]]; then
        if [[ -f shiba_received_seq.csv ]]; then
            shiba_seq_status=$(./fileCompare.py shiba_received_seq.csv | egrep "Success|Failure")
        fi
    fi

    if [[ $mode == "shiba_to_ali" || $mode == "both" ]]; then
        if [[ -f ali_received_seq.csv ]]; then
		ali_seq_status=$(./fileCompare.py ali_received_seq.csv | egrep "Success|Failure")
        fi
    fi

    echo ""
    echo "  Shiba received: ${SHIBA_RECEIVED} bytes @ ${SHIBA_KBPS} KB/s [seq: $shiba_seq_status]"
    echo "  Ali received:   ${ALI_RECEIVED} bytes @ ${ALI_KBPS} KB/s [seq: $ali_seq_status]"

    local reject=false
    # Sometimes the connectoin seems to drpo/fail due to app crashes
    # Catch this by inspecting for kbps and make sure the experiment ran the whole time
    if [[ $mode == "both" ]]; then
        local min_kbps=60

        if (( $(echo "$SHIBA_KBPS < $min_kbps" | bc -l) )); then
            echo "  OUTLIER: Shiba throughput ${SHIBA_KBPS} KB/s < ${min_kbps} KB/s"
            reject=true
        fi

        if (( $(echo "$ALI_KBPS < $min_kbps" | bc -l) )); then
            echo "  OUTLIER: Ali throughput ${ALI_KBPS} KB/s < ${min_kbps} KB/s"
            reject=true
        fi
    elif [[ $mode == "shiba_to_ali" ]]; then
	local min_kbps=10
	if (( $(echo "$ALI_KBPS < $min_kbps" | bc -l) )); then
            echo "  outlier: ali throughput ${ALI_KBPS} kb/s < ${min_kbps} kb/s"
            reject=true
        fi
    elif [[ $mode == "ali_to_shiba" ]]; then
	local min_kbps=10
   	if (( $(echo "$SHIBA_KBPS < $min_kbps" | bc -l) )); then
            echo "  outlier: shiba throughput ${SHIBA_KBPS} kb/s < ${min_kbps} kb/s"
            reject=true
        fi
    fi	

    if [[ $reject == true ]]; then
    	echo "  Run $run_num rejected as outlier, will retry"
        rm -f shiba_received.bin ali_received.bin shiba_toSend.bin ali_toSend.bin shiba_received_seq.csv ali_received_seq.csv "${base}_ali.pcap" "${base}_shiba.pcap"
        return 1
    fi

    # Save seq CSVs, send/received files to data dir
    [[ -f shiba_received_seq.csv ]] && mv shiba_received_seq.csv "${base}_shiba_seq.csv"
    [[ -f ali_received_seq.csv ]] && mv ali_received_seq.csv "${base}_ali_seq.csv"
    [[ -f shiba_received.bin ]] && mv shiba_received.bin "${base}_shiba_received.bin"
    [[ -f ali_received.bin ]] && mv ali_received.bin "${base}_ali_received.bin"
    mv shiba_toSend.bin "${base}_shiba_toSend.bin"
    mv ali_toSend.bin "${base}_ali_toSend.bin"

    echo "$mode,$run_num,$song,$T_ELAPSED_SHIBA_MS,$T_ELAPSED_ALI_MS,$SHIBA_RECEIVED,$ALI_RECEIVED,$SHIBA_KBPS,$ALI_KBPS,$shiba_seq_status,$ali_seq_status" >> "$LOGFILE"
}

# --- Main ---

adb -s $ALI wait-for-device
adb -s $SHIBA wait-for-device
adb -s $ALI root
adb -s $SHIBA root

adb -s $ALI shell input keyevent KEYCODE_WAKEUP
adb -s $ALI shell input keyevent 82
adb -s $SHIBA shell input keyevent KEYCODE_WAKEUP
adb -s $SHIBA shell input keyevent 82

for mode in "${MODES[@]}"; do
    echo ""
    echo "############################################"
    echo "# Starting mode: $mode ($NUM_RUNS runs)"
    echo "############################################"
    run=1
    while (( run <= NUM_RUNS )); do
        if run_single "$mode" "$run"; then
            (( run++ ))
        fi
    done
done

echo ""
echo "============================================"
echo "Experiment complete. Results in $LOGFILE"
echo "============================================"
