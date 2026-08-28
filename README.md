# Shroud

This repository contains the Shroud implementation (Section 4) and all data and scripts needed to reproduce the evaluation (Sections 7.1 and 7.2).

The evaluation results can be fully reproduced from the data included in this repository ([Shroud Evaluation](#shroud-evaluation-sections-71-and-72)).
The [Building and Data Collection](#building-and-data-collection) section documents the hardware setup and experiment automation for reference, but reproducing data collection requires the specific Bluetooth hardware used in the paper.

## Shroud Evaluation (Sections 7.1 and 7.2)

## Prerequisites

- Python 3.8+
- `tshark` (Wireshark CLI), used by the feature extractor to parse HCI btsnoop `.pcap` files

## Setup

The experiment data is hosted separately due to its size (~13GB). Download `analysis-data.tar.gz` from the anonymous [Figshare repository](https://figshare.com/s/a2f979e82708b06f7650) and extract it into the `analysis` directory:

```
tar -xzf analysis-data.tar.gz -C analysis/
```

All of the data analysis uses Python scripts located in the `analysis` directory.
To set up your Python environment to perform the data analysis, do the following:

```
cd analysis
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Traffic Analysis Resistance (Section 7.1) (~15 minutes on 8-core machine)

### Running the Classifier

Shroud's traffic analysis resistance evaluation can be re-run by calling `./classifyAll.sh` from within the `analysis` directory.
This script will create an `extractedFeatures` directory and a `classificationResults` directory.

The script runs two types of experiments:

- **Same-device experiments** (Figure 4): For each device pair (ali-plt, ali-shiba, shiba-ali, shiba-plt), the classifier is trained to distinguish baseline Bluetooth audio from audio with an active Shroud covert channel. Features are extracted from Ellisys over-the-air packet captures (`.csv` files).
- **Cross-device experiments** (Figure 5): The classifier is trained on HCI-level traces (`--hci` flag, using `.pcap` files parsed via `tshark`) to test whether Shroud traffic from one sink device is distinguishable from baseline traffic to a different sink device.

### Outputs

Figures 4 and 5 in the paper are recreated in full by the `./classifyAll.sh` script.
Inside of the `classificationResults` directory, see the following mapping from paper figures to the appropriate result directory:

| Figure | Directory                                                             |
|--------|-----------------------------------------------------------------------|
|4a      |`combined_0_120_ali-plt-baseline_ali-plt-shroud`                       |
|4b      |`combined_0_120_ali-shiba-baseline_ali-shiba-covert`                   |
|4c      |`combined_0_120_shiba-ali-baseline_shiba-ali-covert`                   |
|4d      |`combined_0_120_shiba-plt-baseline_shiba-plt-covert`                   |
|5a      |`Stats_0_120_ali-plt-shiba-confound-plt_ali-plt-shiba-confound-shiba`  |
|5b      |`Stats_0_120_ali-plt-shiba-baseline_ali-plt-shiba-shroud`              |
|5c      |`combined_0_59.0_shiba-plt-ali-confound-ali_shiba-plt-ali-confound-plt`|
|5d      |`combined_0_59.0_shiba-plt-ali-baseline_shiba-plt-ali-shroud`          |

### Feature Extractor

The feature extractor (`feature_extractor.py`), adapted from [Protozoa's repository](https://github.com/dmbb/Protozoa), parses packet traces and computes per-trace feature vectors.

```
python3 feature_extractor.py [--hci] [--start START] [--end END] <baseline> <covert>
```

- `baseline`, `covert` — paths to the two data directories (relative to `data/`), e.g. `ali-plt/baseline ali-plt/shroud`
- `--hci` — use HCI btsnoop `.pcap` files (parsed via `tshark`) instead of the default Ellisys over-the-air `.csv` exports
- `--start START` — window start in seconds from the first packet
- `--end END` — window end in seconds from the first packet

Features are written to `extractedFeatures/` as CSV files, one row per trace.

### Traffic Classifier

The traffic classifier (`traffic_classifier.py`) takes the extracted feature CSVs and trains an XGBoost binary classifier to distinguish between the two experimental conditions (e.g., baseline vs. shroud).

```
python3 traffic_classifier.py [--start START] [--end END] <baseline> <covert>
```

- `baseline`, `covert` — same directory arguments as the feature extractor (used to locate the corresponding extracted feature CSVs)
- `--start START`, `--end END` — must match the values passed to the feature extractor so that the correct feature CSVs are found

ROC curves are saved as PDF plots in `classificationResults/`.

## Shroud Performance (Section 7.2) (< 1 minute)

The results from section 7.2, including Table 2, can be re-run by calling `python performance.py` from within the `analysis` directory.

This script computes goodput, median payload size, and packet loss statistics from the throughput experiment data in `data/throughput_bi`, `data/throughput_from_ali`, and `data/throughput_from_shiba`.

# Building and Data Collection

This section documents the build and data collection pipeline for reference.
Reproducing data collection requires specific hardware.
The pre-collected data in `analysis/data/` is sufficient to reproduce evaluation results, but we document the process for collecting data/generating new data below.

## Prerequisites

- Two Android phones with unlocked bootloaders and root access (we use a Motorola Moto G6 and a Google Pixel 8)
- A Bluetooth audio sink device (we use a Plantronics BackBeat PRO 2 headset)
- AOSP source tree (for the Pixel build) and LineageOS source tree (for the Moto G6 build)
- Android SDK with ADB
- `tshark` (Wireshark CLI), for capturing HCI btsnoop logs over ADB
- `ffmpeg`, for preprocessing the audio corpus
- An Ellisys Bluetooth Explorer (or equivalent over-the-air Bluetooth sniffer) with the Ellisys Bluetooth Analyzer application and `btacli` command-line tool
- Python 3 with `zeroc-ice` (`pip install zeroc-ice`), for exporting Ellisys traces via the remote control API. The `.ice` interface definitions and generated Python stubs are included in this repository (sourced from Ellisys's [BTA Remote API](http://downloads.ellisys.com/bta_remote_api.zip))

## Platform Builds

Shroud modifies the Android Bluetooth stack at the native level.
The modifications are distributed as `git diff` patches in the `aosp/` and `lineage/` directories.
Building from source requires a full AOSP or LineageOS source tree — see [Downloading the Source](https://source.android.com/docs/setup/download) and [Building Android](https://source.android.com/docs/setup/build/building) for setup instructions.

> **Warning — Anti-rollback protection can permanently brick Pixel devices.**

> **BEWARE: We bricked a device during Shroud development. Flashing custom ROMS comes at your own risk**

> AOSP builds based on an older tag (e.g., `android-15.0.0_r17`) may have a lower anti-rollback version than the device's current firmware. Flashing such a build will trip Android Verified Boot's [rollback protection](https://source.android.com/docs/security/features/verifiedboot/verified-boot#rollback-protection). See warnings about rollback versions being incremented [here](https://developers.google.com/android/images). Before flashing a custom AOSP build onto a Pixel, verify that the build does not trigger anti-rollback measures.

### AOSP (Pixel 8 / shiba)

Our patches apply to `packages/modules/Bluetooth` in the AOSP source tree, against the `android-15.0.0_r17` tag:

```
cd <aosp>/packages/modules/Bluetooth
git checkout android-15.0.0_r17
git apply 01-force-aac.patch
git apply 02-unidirectional-shroud.patch
git apply 03-bidirectional.patch 
git apply 04-override-mtu.patch
```

Build the Bluetooth module with:

```
source build/envsetup.sh
lunch <shiba-target>
m com.android.btservices
```

For our experiments, we used the `aosp_shiba-ap4a-userdebug` target.

The output is `libbluetooth_jni.so`, found in `product/shiba/apex/com.android.btservices/lib64/libbluetooth_jni.so`.
Different builds are produced by applying different patches:

| Build              | Patches        | Description                                  |
|----------------------------|----------------|----------------------------------------------|
| `baseline-with-pin`        | 01, 04         | Force AAC + standardize MTU, no Shroud    |
| `unidirectional`           | 01, 02         | Force AAC + Shroud           |
| `unidirectional-cross-device` | 01, 02, 04 | Force AAC + Shroud + standardize MTU      |

When shiba acts as receiver, the stock APEX Bluetooth is used (no patches needed).

The bidirectional variant (patches 01, 02, 03, 04) is not used in the traffic analysis experiments but can be built by applying all four patches.

### LineageOS (Moto G6 / ali)

The Moto G6 is not officially supported by LineageOS. We used an [unofficial LineageOS 19.1 build](https://xdaforums.com/t/rom-unofficial-12-moto-g6-ali-lineageos-19-1-by-fwiep.4480349/) as the base ROM.

LineageOS patches are split across two repositories, both against the `lineage-19.1` branch:

**`system/bt`** (Bluetooth native stack):

```
cd <lineage>/system/bt
git checkout m/lineage-19.1
git apply 01-sink-included.patch
git apply 02-unidirectional-shroud.patch
git apply 03-bidirectional.patch
git apply 04-override-mtu.patch
```

**`packages/apps/Bluetooth`** (Bluetooth app + JNI):

```
cd <lineage>/packages/apps/Bluetooth
git checkout m/lineage-19.1
git apply 01-force-aac.patch
git apply 02-only-sink.patch
git apply 03-bidirectional.patch 
```

From the main directory, build with

```
source build/envsetup.sh
breakfast ali
m out/target/product/ali/system/lib64/libbluetooth.so
m out/target/product/ali/system/lib64/libbluetooth_jni.so
m out/target/product/ali/system/app/Bluetooth/Bluetooth.apk
```

| Build              | `system/bt` patches | `packages/apps/Bluetooth` patches | Description                                         |
|----------------------------|---------------------|------------------------------------|-----------------------------------------------------|
| `baseline`                 | 01                  | 01                                 | A2DP source, force AAC, no covert channel           |
| `baseline-with-pin`        | 01, 04              | 01                                 | Baseline + pinned MTU (sender in confound tests)    |
| `baseline-receiver`        | 01                  | 01, 02                             | Sink-only baseline (ali as receiver)                |
| `unidirectional`           | 01, 02, 04          | 01                                 | Covert channel send + pinned MTU                    |
| `unidirectional-cross-device` | 01, 02, 04       | 01                                 | Same as unidirectional (sender in cross-device tests) |
| `shroud-receiver`          | 01, 02              | 01, 02                             | Covert channel receive (ali as receiver)            |

The bidirectional variant (`system/bt` patches 01-04, `packages/apps/Bluetooth` patches 01-03) is not used in the evaluation experiments but can be built by applying all patches.

### Device Configuration

Before running experiments, two device settings must be configured:

1. **Enable A2DP sink on the Pixel.** The Pixel must act as both A2DP source and sink. Enable the sink profile with:

   ```
   adb shell setprop bluetooth.profile.a2dp.sink.enabled true
   ```

2. **Disable A2DP hardware offloading.** On both devices, disable A2DP hardware offloading in Settings → Developer Options → "Disable Bluetooth A2DP hardware offload". This forces audio encoding through the CPU, where Shroud can intercept and modify the A2DP stream.

### Builds for Traffic Analysis Experiments

Pre-built builds for traffic analysis experiments are stored under `bt_builds/`

The experiment script `unidirectionalExperiment.sh` hot-swaps these libraries onto each device before each run.

## Shroud App

The Shroud app handles experiment automation.
It uses hidden Android Bluetooth APIs (`BluetoothA2dpSink`, `BluetoothA2dp.connect()`, `setConnectionPolicy()`) and runs as a privileged system app (via `android:sharedUserId="android.uid.system"` in the manifest).
This requires two build-time dependencies that are not part of the standard Android SDK:

1. **Framework JARs** — the app's build script patches the javac/kotlinc classpath to include the platform's `framework.jar` (and `framework-bluetooth` on AOSP), which expose the hidden Bluetooth APIs. These JARs are produced as part of a full AOSP or LineageOS build. Set the environment variables `AOSP_ROOT` and `LINEAGE_ROOT` to point to your source trees (defaults to `~/aosp` and `~/lineage`). The required files are:
   - **AOSP (shiba):** `$AOSP_ROOT/out/target/common/obj/JAVA_LIBRARIES/framework-bluetooth.com.android.btservices_intermediates/classes.jar` and `$AOSP_ROOT/out/target/product/shiba/obj/JAVA_LIBRARIES/framework_intermediates/javalib.jar`
   - **LineageOS (ali):** `$LINEAGE_ROOT/out/target/product/ali/obj/JAVA_LIBRARIES/framework_intermediates/javalib.jar`

2. **Platform signing keys** — the app must be signed with the platform key matching the device's ROM so it can run with system UID. The build expects a `platform.jks` keystore at `$AOSP_ROOT/build/target/product/security/platform.jks` (AOSP) and `$LINEAGE_ROOT/build/target/product/security/platform.jks` (LineageOS). AOSP and LineageOS ship PEM-format platform keys in `build/target/product/security/`; convert them to a JKS keystore with:

   ```
   # Convert PEM platform key to PKCS12, then to JKS
   openssl pkcs8 -inform DER -nocrypt -in platform.pk8 -out platform.pem
   openssl pkcs12 -export -in platform.x509.pem -inkey platform.pem \
       -out platform.p12 -name platform -password pass:android
   keytool -importkeystore -srckeystore platform.p12 -srcstoretype PKCS12 \
       -srcstorepass android -destkeystore platform.jks -deststoretype JKS \
       -deststorepass android -destkeyalias platform -destkeypass android
   ```

   The AOSP flavor expects the keystore password `android`; the LineageOS flavor expects `123456`. Adjust `app/build.gradle.kts` if you use different passwords.

Once both dependencies are in place, build with:

```
./gradlew :app:assembleShibaRelease   # Pixel build
./gradlew :app:assembleAliRelease     # Moto G6 build
```

The app has per-device product versions (`shiba` and `ali`). `pushApp.sh` builds both versions, pushes them to `/system/priv-app/Shroud` on each device, and copies the music library to the SD card.

The app exposes broadcast intents (`com.example.shroud.BLUETOOTH_ENABLE`, `A2DP_CONNECT`, `START_STREAM`, `STOP_STREAM`, etc.) that the experiment scripts use via `adb shell am broadcast` to control Bluetooth state, A2DP connections, and covert channel streaming.

## Audio Dataset

The audio dataset is not included in this repository due to licensing restrictions on the original tracks.
Music was sourced from the [Free Music Archive](https://freemusicarchive.org).
Each track was preprocessed with `Audio/process.sh` to strip leading silence and truncate to 90 seconds.
The trace filenames in each data directory (e.g., `1st_Contact_-_Alien_Nation.csv`) follow the `Artist_-_Title` format and can be used to find the original tracks on the Free Music Archive.

## Data Collection Scripts

Data collection is automated by shell scripts that orchestrate the two phones, the Ellisys Bluetooth Tracker, and `tshark` HCI captures over ADB.
Both phones must be connected via USB with root ADB access, and the Ellisys Bluetooth Analyzer application must be running with the remote API enabled.
The scripts expect a Python virtual environment at `.venv/` in the repository root with `zeroc-ice` installed:

```
python -m venv .venv
source .venv/bin/activate
pip install zeroc-ice
```

### Traffic Analysis Experiments (`unidirectionalExperiment.sh`)

This is the main data collection script for Section 7.1.
The variables at the top of the script (ADB serial numbers, Bluetooth MAC addresses, and build paths) are specific to our hardware and must be updated to match your devices.
The sender/receivers must also be configured for the desired experimental pairing, our experiments tested different sender-receiver combinations by updating these variables between runs.
For each song in the dataset, it runs two interleaved versions (e.g., shroud vs. baseline) in a randomized order. Each run:

1. Generates fresh random payload data and pushes it to the sender
2. Hot-swaps the appropriate Bluetooth build onto each phone
3. Cycles Bluetooth off/on to load the new stack
4. Starts an Ellisys over-the-air recording and a `tshark` HCI capture on the sender
5. Connects A2DP and streams the song for 60 seconds while Shroud (if active) transfers data
6. Stops the stream, saves the Ellisys `.btt` trace and HCI `.pcap`, and pulls any received covert data for validation

The script supports three modes:
- **Default** (fixed receiving device setting): compares Shroud-active traffic to regular traffic with the same sender
- **`CONFOUND=shiba`** or **`CONFOUND=ali`**: both arms use the same (non-Shroud) build but different sink devices, to test whether the classifier is picking up on the sink device rather than Shroud itself

Failed runs (connection drops, stalls) are automatically retried.
Progress notifications are sent via [ntfy](https://ntfy.sh), change the topic to have notifications sent to your phone.

Output data lands in the `data` directory.
Folders should be moved into `analysis` and renamed for further processing.

### Throughput Experiments (`throughputExperiment.sh`)

Collects the data for Table 2 (Section 7.2).
Runs 25 trials in each of three modes (`both`, `ali_to_shiba`, `shiba_to_ali`), transferring random data over Shroud while streaming a random song.
Each run captures HCI `.pcap` files, received data, and sequence CSVs for goodput and packet-loss analysis.

### Utility Scripts

- **`pushApp.sh`**: Builds both versions of the Shroud app, pushes them to `/system/priv-app/Shroud` on each device, and copies the audio dataset to the SD card. Run once during initial device setup.
- **`runExperiment.sh`**: Single-run manual test script. Change the `sender` variable to move between unidirectional/bidirectional modes.
- **`fileCompare.py`**: Analyzes covert channel sequence CSVs for packet loss, duplicates, and out-of-order delivery. Used by `runExperiment.sh` and `throughputExperiment.sh` to validate each run.