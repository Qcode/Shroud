#!/bin/bash

set -u
shopt -s globstar nullglob

ALI="ZY326F8BG9"
SHIBA="39121FDJH009L2"
ALI_MAC="24:46:C8:C0:75:0C"
SHIBA_MAC="94:45:60:73:3F:97"
PLT_MAC="E4:22:A5:7F:3B:80"


CONFOUND="${CONFOUND:-0}"
[[ "$CONFOUND" == "1" ]] && CONFOUND="shiba"

if [[ "$CONFOUND" == "shiba" ]]; then
    SENDER=$SHIBA
    SENDER_NAME=shiba
    BASELINE_RECEIVER=""
    BASELINE_RECEIVER_MAC=$PLT_MAC
    BASELINE_RECEIVER_NAME=plt
    SHROUD_RECEIVER=$ALI
    SHROUD_RECEIVER_MAC=$ALI_MAC
    SHROUD_RECEIVER_NAME=ali
    VARIANT_A="ali"
    VARIANT_B="plt"
elif [[ "$CONFOUND" == "ali" ]]; then
    SENDER=$ALI
    SENDER_NAME=ali
    BASELINE_RECEIVER=""
    BASELINE_RECEIVER_MAC=$PLT_MAC
    BASELINE_RECEIVER_NAME=plt
    SHROUD_RECEIVER=$SHIBA
    SHROUD_RECEIVER_MAC=$SHIBA_MAC
    SHROUD_RECEIVER_NAME=shiba
    VARIANT_A="shiba"
    VARIANT_B="plt"
else
    SENDER=$ALI
    SENDER_NAME=ali
    BASELINE_RECEIVER=""
    BASELINE_RECEIVER_MAC=$PLT_MAC
    BASELINE_RECEIVER_NAME=plt
    SHROUD_RECEIVER=""
    SHROUD_RECEIVER_MAC=$PLT_MAC
    SHROUD_RECEIVER_NAME=plt
    VARIANT_A="shroud"
    VARIANT_B="baseline"
fi

RUNLIST="runlist_${SENDER_NAME}_${BASELINE_RECEIVER_NAME}_${SHROUD_RECEIVER_NAME}_$(date +%Y%m%d_%H%M%S).txt"
RETRY_LIST="retries_${SENDER_NAME}_${BASELINE_RECEIVER_NAME}_${SHROUD_RECEIVER_NAME}_$(date +%Y%m%d_%H%M%S).txt"
touch "$RETRY_LIST"

LOGFILE="experiment_log_$(date +%Y%m%d_%H%M%S).txt"
NTFY_TOPIC="shroud-experiment"
COVERAGE_THRESHOLD=95
STREAM_SECS="${STREAM_SECS:-60}"
BASE_PATH=$(pwd)

if [[ "$CONFOUND" != "0" ]]; then
    DATA_DIR="${BASE_PATH}/data/${SENDER_NAME}-${BASELINE_RECEIVER_NAME}-${SHROUD_RECEIVER_NAME}-confound"
else
    DATA_DIR="${BASE_PATH}/data/${SENDER_NAME}-${BASELINE_RECEIVER_NAME}-${SHROUD_RECEIVER_NAME}"
fi
DATA_COVERT=${DATA_DIR}/${VARIANT_A}
DATA_BASE=${DATA_DIR}/${VARIANT_B}
mkdir -p "$DATA_DIR" "$DATA_COVERT" "$DATA_BASE"

PROGRESS_EVERY=10
PROGRESS_COUNT=0

rm -f "$LOGFILE"

LOG() {
    echo "$1"
    echo "$1" >> "$LOGFILE"
}

notify() {
    LOG "NOTIFY: $1"
    curl --silent --max-time 10 --data "$1" "ntfy.sh/$NTFY_TOPIC"
}

device_used() {
    local device=$1
    local mode=$2
    [[ "$SENDER_NAME" == "$device" || \
      ( "$mode" == "$VARIANT_B" && $BASELINE_RECEIVER_NAME == "$device" ) || \
      ( "$mode" == "$VARIANT_A" && $SHROUD_RECEIVER_NAME == "$device" ) ]]
}

ali_used() {
    device_used ali "$1"
}

shiba_used() {
    device_used shiba "$1"
}

is_receiver_phone() {
    local mode=$1
    [[ ( $mode == "$VARIANT_B" && ( "$BASELINE_RECEIVER_NAME" == "shiba" || "$BASELINE_RECEIVER_NAME" == "ali" ) ) || \
       ( $mode == "$VARIANT_A" && ( "$SHROUD_RECEIVER_NAME" == "shiba" || "$SHROUD_RECEIVER_NAME" == "ali" ) ) ]]
}

wait_or_alert() {
    local timeout=$1 desc=$2; shift 2
    local waited=0
    until "$@"; do
        if (( waited >= timeout )); then
            notify "STALL: $desc (no progress after ${timeout}s)"; return 1
        fi
        sleep 1; (( waited++ ))
    done
}

ali_bt_state_is() {
    adb -s "$ALI" shell "dumpsys bluetooth_manager 2>/dev/null" | grep -q "state: $1"
}

shiba_bt_state_is() {
    adb -s "$SHIBA" shell "dumpsys bluetooth_manager 2>/dev/null" | grep -q "state: $1"
}

ali_a2dp_state() {
    adb -s "$ALI" shell "dumpsys bluetooth_manager 2>/dev/null" | awk -v mac="$1" '
        $0 ~ ("A2dpStateMachine for " mac) { inblock=1; next }
        inblock && /=== A2dpStateMachine for/ { inblock=0 }
        inblock && /mConnectionState:/ { gsub(/,/,"",$2); print $2; exit }'
}

shiba_a2dp_state() {
    local suffix="${1:12}"
    adb -s $SHIBA shell "dumpsys bluetooth_manager 2>/dev/null" | awk -v suffix="$suffix" '
        /A2dpStateMachine for/ && index($0, suffix) { inblock=1; next }
        inblock && /=== A2dpStateMachine for/ { inblock=0 }
        inblock && /mConnectionState:/ { gsub(/,/,"",$2); print $2; exit }'
}

shiba_a2dp_disconnected() {
    local s
    s=$(shiba_a2dp_state "$1")
    [[ -z "$s" || "$s" == "DISCONNECTED" ]]
}

shiba_a2dp_connected() {
    [[ "$(shiba_a2dp_state "$1")" == "CONNECTED" ]]
}

ali_a2dp_disconnected() {
    local s
    s=$(ali_a2dp_state "$1")
    [[ -z "$s" || "$s" == "DISCONNECTED" ]]
}

ali_a2dp_connected() {
    [[ "$(ali_a2dp_state "$1")" == "CONNECTED" ]]
}

disconnect_all() {
    local device=$1
    local other_mac_1=$2
    local other_mac_2=$3
    local disconnect_fun=$4

    for mac in $other_mac_1 $other_mac_2; do
        adb -s "$device" shell am broadcast -a com.example.shroud.A2DP_DISCONNECT --es mac "$mac" >/dev/null
    done

    for mac in $other_mac_1 $other_mac_2; do
        wait_or_alert 60 "SHIBA won't disconnect from ${mac}" "$disconnect_fun" "$mac"
    done
    sleep 2
}

shiba_disconnect_all() {
    disconnect_all $SHIBA $ALI_MAC $PLT_MAC shiba_a2dp_disconnected
}

ali_disconnect_all() {
    disconnect_all $ALI $SHIBA_MAC $PLT_MAC ali_a2dp_disconnected
}

shiba_restart_bt_with_build() {
    local build=$1
    adb -s "$SHIBA" shell am broadcast -a com.example.shroud.BLUETOOTH_DISABLE >/dev/null
    wait_or_alert 15 "SHIBA BT won't turn OFF" shiba_bt_state_is OFF
    adb -s "$SHIBA" shell am force-stop com.android.bluetooth
    sleep 1

    if [[ "$build" == "APEX_STOCK" ]]; then
        LOG "SHIBA stack: stock APEX (no override)"
        adb -s "$SHIBA" shell "su 0 rm -f /system/lib64/libbluetooth_jni.so"
    else
        LOG "SHIBA stack: ${build} (/system/lib64 override)"
        adb -s "$SHIBA" push "${build}/libbluetooth_jni.so" /system/lib64/libbluetooth_jni.so >/dev/null
    fi

    adb -s "$SHIBA" shell "su 0 killall com.android.bluetooth" 2>/dev/null
    sleep 1

    adb -s "$SHIBA" shell am broadcast -a com.example.shroud.BLUETOOTH_ENABLE >/dev/null
    wait_or_alert 15 "SHIBA BT won't turn ON" shiba_bt_state_is ON
}

ali_restart_bt_with_build() {
    local build=$1
    adb -s "$ALI" shell am broadcast -a com.example.shroud.BLUETOOTH_DISABLE >/dev/null
    wait_or_alert 15 "ALI BT won't turn OFF" ali_bt_state_is OFF
    adb -s "$ALI" shell am force-stop com.android.bluetooth
    sleep 1

    LOG "ALI build: $build"
    adb -s "$ALI" push "${build}/libbluetooth.so" /system/lib64/libbluetooth.so >/dev/null
    adb -s "$ALI" push "${build}/libbluetooth_jni.so" /system/lib64/libbluetooth_jni.so >/dev/null
    adb -s "$ALI" push "${build}/Bluetooth.apk" /system/app/Bluetooth/Bluetooth.apk >/dev/null

    adb -s "$ALI" shell am broadcast -a com.example.shroud.BLUETOOTH_ENABLE >/dev/null
    wait_or_alert 15 "ALI BT won't turn ON" ali_bt_state_is ON
}

wait_for_capture() {
    for _ in $(seq 1 40); do
        [[ -s "$1" ]] && return 0
        sleep 0.25
    done
    notify "STALL: capture never started ($(basename "$1") empty after 10s)"
    return 1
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

verifyCoverage() {
    local sent="${1}-toSend.bin" recv="${1}-received.bin"
    if [[ ! -f "$recv" ]]; then
        echo "FAIL: received.bin missing"
        return 1
    fi
    local sent_sz recv_sz pct
    sent_sz=$(stat -c%s "$sent")
    recv_sz=$(stat -c%s "$recv")
    pct=$(( recv_sz * 100 / sent_sz ))
    echo "received ${recv_sz}/${sent_sz} bytes (${pct}%)"
    (( pct >= 15 ))
}

verifyInjection() {
    local pcap="$1" tosend="$2"
    local expected frame_hex
    expected=$(xxd -p -l 16 "$tosend" | tr -d '\n')
    frame_hex=$(tshark -r "$pcap" -Y "bta2dp && hci_h4.direction==0x00" -x 2>/dev/null \
        | awk '/^$/{exit} {print}' | cut -c7-54 | tr -d ' \n')
    [[ "$frame_hex" == *"$expected"* ]]
}

run() {
    local file=$1
    local mode=$2
    local base
    base="${DATA_BASE}/$(basename "$file" .mp3)"
    if [[ "$mode" == "$VARIANT_A" ]]; then
        base="${DATA_COVERT}/$(basename "$file" .mp3)"
    fi

    if ali_used "$mode"; then
        LOG "  wake + start app on ALI..."
        adb -s "$ALI" shell input keyevent KEYCODE_WAKEUP
        adb -s "$ALI" shell input keyevent 82
        adb -s "$ALI" shell am force-stop com.example.shroud
        adb -s "$ALI" shell am start -n com.example.shroud/.MainActivity >/dev/null
    fi

    if shiba_used "$mode"; then
        LOG "  wake + start app on SHIBA..."
        adb -s "$SHIBA" shell input keyevent KEYCODE_WAKEUP
        adb -s "$SHIBA" shell input keyevent 82
        adb -s "$SHIBA" shell am force-stop com.example.shroud
        adb -s "$SHIBA" shell am start -n com.example.shroud/.MainActivity >/dev/null
    fi

    LOG "  sleep 3..."
    sleep 3

    if [[ $mode == "shroud" && "$CONFOUND" == "0" ]]; then
        LOG "  generating + pushing toSend.bin..."
        dd if=/dev/urandom of="${base}-toSend.bin" bs=1M count=4 status=none
        adb -s $SENDER push "${base}-toSend.bin" /data/data/com.example.shroud/files/toSend.bin >/dev/null

        if is_receiver_phone "$mode"; then
            adb -s $SHROUD_RECEIVER shell rm -f /data/data/com.example.shroud/files/received.bin
        fi
    fi

    if ali_used "$mode"; then
        LOG "  ALI disconnect all..."
        ali_disconnect_all

        local build=bt_builds/ali/baseline

        if [[ "$CONFOUND" != "0" ]]; then
            if [[ "$SENDER" == "$ALI" ]]; then
                build=bt_builds/ali/baseline-with-pin
            else
                build=bt_builds/ali/baseline-receiver
            fi
        elif [[ "$SENDER" == "$ALI" && "$mode" == "baseline" ]]; then
            build=bt_builds/ali/baseline
        elif [[ "$SENDER" == "$ALI" && "$mode" == "shroud" ]]; then
            if [[ "$BASELINE_RECEIVER_NAME" == "$SHROUD_RECEIVER_NAME" ]]; then
                build=bt_builds/ali/unidirectional
            else
                build=bt_builds/ali/unidirectional-cross-device
            fi
        elif [[ "$mode" == "baseline" ]]; then
            build=bt_builds/ali/baseline-receiver
        elif [[ "$mode" == "shroud" ]]; then
            build=bt_builds/ali/shroud-receiver
        fi

        LOG "  ALI restart BT with ${build}..."
        ali_restart_bt_with_build "$build"
    fi

    if shiba_used "$mode"; then
        LOG "  SHIBA disconnect all..."
        shiba_disconnect_all

        local build=APEX_STOCK
        if [[ "$CONFOUND" == "shiba" ]]; then
            build=bt_builds/shiba/baseline-with-pin
        elif [[ "$CONFOUND" != "0" ]]; then
            : # SHIBA is receiver in this confound — stock is fine
        elif [[ "$SENDER" == "$SHIBA" && "$mode" == "shroud" ]]; then
            build=bt_builds/shiba/unidirectional-cross-device
        elif [[ "$SENDER" != "$SHIBA" && "$mode" == "shroud" ]]; then
            build=bt_builds/shiba/unidirectional
        fi

        LOG "  SHIBA restart BT with ${build}..."
        shiba_restart_bt_with_build "$build"
    fi

    # Cross-device: disable unused receiver's BT to prevent auto-reconnect
    if [[ "$mode" == "$VARIANT_B" && "$SHROUD_RECEIVER_NAME" != "$BASELINE_RECEIVER_NAME" ]]; then
        if [[ "$SHROUD_RECEIVER_NAME" == "ali" ]]; then
            LOG "  disabling ALI BT (prevent auto-reconnect during baseline)..."
            adb -s "$ALI" shell am broadcast -a com.example.shroud.BLUETOOTH_DISABLE >/dev/null 2>&1 || true
        elif [[ "$SHROUD_RECEIVER_NAME" == "shiba" ]]; then
            LOG "  disabling SHIBA BT (prevent auto-reconnect during baseline)..."
            adb -s "$SHIBA" shell am broadcast -a com.example.shroud.BLUETOOTH_DISABLE >/dev/null 2>&1 || true
        fi
    fi

    local pcap="${base}.pcap"
    LOG "  starting Ellisys recording..."
    if btacli recording status 2>/dev/null | grep -q "Yes"; then
        LOG "  Ellisys was still recording, stopping stale recording..."
        btacli app cancel-user-interaction &>/dev/null
        btacli recording abort &>/dev/null
        sleep 2
    fi
    btacli app cancel-user-interaction &>/dev/null
    if ! btacli recording start; then
        sleep 2
        btacli app cancel-user-interaction &>/dev/null
        if ! btacli recording start; then
            LOG "FAILED TO START ELLISYS RECORDING"
            notify "FAILED TO START ELLISYS RECORDING"
            return 1
        fi
    fi
    if ali_used "$mode"; then
        adb -s "$ALI" logcat -c
    fi
    if shiba_used "$mode"; then
        adb -s "$SHIBA" logcat -c
    fi

    LOG "  starting tshark capture..."
    tshark --interface android-bluetooth-btsnoop-net-$SENDER -w "$pcap" &> /dev/null &
    local tpid=$!
    wait_for_capture "$pcap"

    local receiver_mac=$BASELINE_RECEIVER_MAC
    local receiver_name=$BASELINE_RECEIVER_NAME
    if [[ $mode == "$VARIANT_A" ]]; then
        receiver_mac=$SHROUD_RECEIVER_MAC
        receiver_name=$SHROUD_RECEIVER_NAME
    fi

    LOG "  connect ${SENDER_NAME} -> ${receiver_name}..."
    adb -s $SENDER shell am broadcast -a com.example.shroud.A2DP_CONNECT --es mac $receiver_mac >/dev/null

    LOG "  waiting 15s for A2DP connection..."
    sleep 15

    local connect_fun=shiba_a2dp_connected
    if [[ $SENDER_NAME == "ali" ]]; then
        connect_fun=ali_a2dp_connected
    fi

    if ! wait_or_alert 30 "${SENDER_NAME} won't connect" ${connect_fun} $receiver_mac; then
        kill_tshark $tpid
        btacli app cancel-user-interaction &>/dev/null
        btacli recording abort &>/dev/null
        if btacli recording status 2>/dev/null | grep -q "Yes"; then
            LOG "  WARNING: Ellisys recording did not stop after abort"
            notify "WARNING: Ellisys stuck recording after connection failure"
        fi
        return 1
    fi
    LOG "  A2DP connected"

    local receiver=$SHROUD_RECEIVER
    if [[ $mode == "$VARIANT_B" ]]; then
        receiver=$BASELINE_RECEIVER
    fi

    if is_receiver_phone "$mode"; then

        LOG "  start receiver stream..."
        adb -s "$receiver" shell am broadcast -a com.example.shroud.START_STREAM --es dir receive > /dev/null
    fi

    LOG "  start sender stream..."
    adb -s "$SENDER" shell am broadcast -a com.example.shroud.START_STREAM --es dir send --es play "$file" > /dev/null
    LOG "streaming ${STREAM_SECS}s..."
    sleep "$STREAM_SECS"
    LOG "  stopping streams..."
    adb -s "$SENDER" shell am broadcast -a com.example.shroud.STOP_STREAM > /dev/null
    if is_receiver_phone "$mode"; then
        adb -s "$receiver" shell am broadcast -a com.example.shroud.STOP_STREAM > /dev/null
    fi
    sleep 2
    kill_tshark $tpid

    rm -f "${base}.btt"

    LOG "  saving Ellisys recording..."
    btacli app cancel-user-interaction &>/dev/null
    if ! btacli recording stop-save "${base}.btt"; then
        sleep 2
        btacli app cancel-user-interaction &>/dev/null
        if ! btacli recording stop-save "${base}.btt"; then
            LOG "FAILED TO SAVE ELLISYS RECORDING, aborting recording..."
            notify "FAILED TO SAVE ELLISYS RECORDING"
            btacli recording abort &>/dev/null
        fi
    fi

    LOG "  pulling logs + data..."
    if shiba_used "$mode"; then
        adb -s "$SHIBA" logcat -d | grep -E -i "shroud|bt|bta|btif|bluetooth|a2dp" > "${base}-shiba-log.txt"
    fi

    if ali_used "$mode"; then
        adb -s "$ALI" logcat -d | grep -E -i "shroud|bt|bta|btif|bluetooth|a2dp" > "${base}-ali-log.txt"
    fi

    if [[ "$CONFOUND" == "0" ]] && is_receiver_phone "$mode"; then
        adb -s $receiver pull /data/data/com.example.shroud/files/received.bin "${base}-received.bin" 2>/dev/null
    fi

    LOG "  exporting CSV..."
    python3 export.py "${base}.csv" $ALI_MAC $SHIBA_MAC $PLT_MAC
    LOG "wrote ${base}.csv ($(wc -l < "${base}.csv") rows)"
}

generate_runlist() {
    local runlist="$1"
    rm -f "$runlist"
    local tmpfile
    tmpfile=$(mktemp)
    for file in Audio/Music/**/*.mp3; do
        echo "$file" >> "$tmpfile"
    done
    shuf "$tmpfile" -o "$tmpfile"
    if [[ -n "${SMOKE_N:-}" ]]; then
        head -n "$SMOKE_N" "$tmpfile" > "${tmpfile}.cut"
        mv "${tmpfile}.cut" "$tmpfile"
        LOG "SMOKE MODE: $SMOKE_N songs ($((SMOKE_N * 2)) runs)"
    fi
    while IFS= read -r file; do
        echo "$file $VARIANT_A" >> "$runlist"
        echo "$file $VARIANT_B" >> "$runlist"
    done < "$tmpfile"
    rm -f "$tmpfile"
    shuf "$runlist" -o "$runlist"
}

run_from_list() {
    local runlist="$1"
    local donelist="${runlist%.txt}_done.txt"
    touch "$donelist"
    local total
    total=$(wc -l < "$runlist")

    while IFS=' ' read -r file condition <&3; do
        grep -qxF "$file $condition" "$donelist" && continue
        (( PROGRESS_COUNT++ ))
        if (( PROGRESS_COUNT % PROGRESS_EVERY == 0 )); then
            notify "$PROGRESS_COUNT/$total done, still going"
        fi

        LOG "===== [$condition] $PROGRESS_COUNT/$total $(basename "$file") ====="

        if ! run "$file" "$condition"; then
            LOG "FAILED $file [$condition], queued for later retry"
            notify "FAILED $file [$condition], queued for later retry"
            echo "$file $condition" >> "$RETRY_LIST"
            continue
        fi

        local base
        base="$DATA_BASE/$(basename "$file" .mp3)"
        if [[ $condition == "$VARIANT_A" ]]; then
            base="$DATA_COVERT/$(basename "$file" .mp3)"
        fi

        if [[ $condition == "$VARIANT_A" && "$CONFOUND" == "0" ]]; then
            if is_receiver_phone "$VARIANT_A"; then
                local cov_result
                cov_result=$(verifyCoverage "$base")
                if verifyCoverage "$base" > /dev/null 2>&1; then
                    LOG "  coverage OK: $cov_result"
                else
                    LOG "  coverage WARN: $cov_result"
                fi
            else
                if verifyInjection "${base}.pcap" "${base}-toSend.bin"; then
                    LOG "  injection OK"
                else
                    LOG "  injection WARN: covert data not found in A2DP frames"
                fi
            fi
        fi

        echo "$file $condition" >> "$donelist"
        LOG "OK $file [$condition] ($(wc -l < "${base}.csv") csv lines)"

    done 3< "$runlist"
}

run_retries() {
    local max=3 attempt=1
    while [[ -s "$RETRY_LIST" && $attempt -le $max ]]; do
        LOG "=== RETRY PASS $attempt ==="
        local next
        next="retries_${SENDER_NAME}_${BASELINE_RECEIVER_NAME}_pass${attempt}_$(date +%Y%m%d_%H%M%S).txt"
        rm -f "$next"
        local current="$RETRY_LIST"; RETRY_LIST="$next"
        run_from_list "$current"
        (( attempt++ ))
    done
    if [[ -s "$RETRY_LIST" ]]; then
        LOG "WARNING: $(wc -l < "$RETRY_LIST") run(s) UNRESOLVED after $max retries"
        notify "WARNING: $(wc -l < "$RETRY_LIST") run(s) UNRESOLVED"
    fi
}

echo "Root + Remount Shiba"

if ali_used "$VARIANT_A" || ali_used "$VARIANT_B"; then
    echo "Root + remount ali"
    adb -s "$ALI" root &> /dev/null
    adb -s "$ALI" remount &> /dev/null
fi

if shiba_used "$VARIANT_A" || shiba_used "$VARIANT_B"; then
    echo "Root + remount shiba"
    adb -s "$SHIBA" root &> /dev/null
    adb -s "$SHIBA" remount &> /dev/null
fi

source .venv/bin/activate

if ! adb -s "$SHIBA" shell "grep -q 'com_android_btservices.search.paths = /system' /linkerconfig/ld.config.txt" 2>/dev/null; then
    LOG "Patching SHIBA linker config for /system/lib64 override..."
    adb -s $SHIBA shell "su 0 sed -i 's|namespace.com_android_btservices.search.paths = /apex/com.android.btservices/\${LIB}|namespace.com_android_btservices.search.paths = /system/\${LIB}\nnamespace.com_android_btservices.search.paths += /apex/com.android.btservices/\${LIB}|g' /linkerconfig/ld.config.txt"
fi

generate_runlist "$RUNLIST"
LOG "Run list: $RUNLIST ($(wc -l < "$RUNLIST") items, ${STREAM_SECS}s stream)"
notify "${SENDER_NAME}->${BASELINE_RECEIVER_NAME}/${SHROUD_RECEIVER_NAME} experiment started ($(wc -l < "$RUNLIST") runs)"

run_from_list "$RUNLIST"
run_retries

notify "${SENDER_NAME}->${BASELINE_RECEIVER_NAME}/${SHROUD_RECEIVER_NAME} experiment COMPLETE"
LOG "Done"
