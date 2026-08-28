#!b/usr/bin/env python
import sys
import collections
import csv as csvlib
import subprocess
import socket
import os
from pathlib import Path
import random
import re
import math
import traceback
import numpy as np
from scipy.stats import kurtosis, skew
from termcolor import colored 

def PrintColored(string, color):
    print(colored(string, color))

def PrintDynamic(string):
    print("\033[K", string, "\r")
    sys.stdout.flush()
    
def RoundToNearest(n, m):
        r = n % m
        return n + m - r if r + r >= m else n - r

def parse_ts(s):
    time_part, frac = s.split(".")
    hms, ampm = time_part.rsplit(" ", 1)
    h, m, sec = map(int, hms.split(":"))
    if ampm == "PM" and h != 12:
        h += 12
    elif ampm == "AM" and h == 12:
        h = 0
    frac = int(frac.replace(" ", ""))
    return (((h * 60 + m) * 60 + sec) * 1_000_000_000 + frac) / (1_000_000)

DAY_MS = 24 * 60 * 60 * 1_000

def parse_ts_with_rollover(s, state):
    ts = parse_ts(s)
    if state['prev'] is not None and ts < state['prev'] - DAY_MS / 2:
        state['offset'] += DAY_MS
    state['prev'] = ts
    return ts + state['offset']

def get_addr(s):
    match = re.search(r'([0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5})', s)
    if match:
        return match.group(1)
    return ''

allowed_macs = ["24:46:C8:C0:75:0C", "94:45:60:73:3F:97", "E4:22:A5:7F:3B:80", "50:F3:51:BF:E7:CE"]

mac_mapping = {
    "ali": "24:46:C8:C0:75:0C",
    "shiba": "94:45:60:73:3F:97",
    "plt": "E4:22:A5:7F:3B:80"
}

def get_pairing(s):
    pattern = r"\b(?:ali-shiba|ali-plt|shiba-ali|shiba-plt)\b"

    match = re.search(pattern, s)

    return match.group(0)

def get_sender_receiver(csv):
    pairing_string = get_pairing(csv)

    devices = pairing_string.split('-')
    return [mac_mapping[devices[0]], mac_mapping[devices[1]]]


def parse_air_csv(csv_path, start_time, end_time):
    """Parse Ellisys air CSV. Returns list of (ts_ms, is_outgoing, payload_size)."""
    expected_macs = get_sender_receiver(str(csv_path))
    expected_sender = expected_macs[0]
    expected_receiver = expected_macs[1]

    packets = []
    ts_state = {'prev': None, 'offset': 0}
    first_ts = None

    with open(csv_path) as f:
        reader = csvlib.DictReader(f)
        for row in reader:
            ts = parse_ts_with_rollover(row['Time'], ts_state)
            if first_ts is None:
                first_ts = ts
            if not (first_ts + start_time * 1000 <= ts < first_ts + start_time * 1000 + end_time * 1000):
                continue
            try:
                transmitter_addr = get_addr(row['Transmitter'])
                receiver_addr = get_addr(row['Receiver'])
                if transmitter_addr not in allowed_macs or receiver_addr not in allowed_macs:
                    continue
                payload = row['Payload']
                if payload == '':
                    continue
                payload_size = int(payload.split(' ')[0])
                if transmitter_addr == expected_sender:
                    packets.append((ts, True, payload_size))
                elif transmitter_addr == expected_receiver:
                    packets.append((ts, False, payload_size))
            except:
                pass
    return packets


def _tshark_fields(pcap_path, display_filter):
    """Run tshark and return list of (time_relative_s, direction_int, l2cap_length)."""
    result = subprocess.run(
        ["tshark", "-r", str(pcap_path), "-Y", display_filter,
         "-T", "fields",
         "-e", "frame.time_relative",
         "-e", "hci_h4.direction",
         "-e", "btl2cap.length"],
        capture_output=True, text=True)
    rows = []
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 3 or not parts[2]:
            continue
        try:
            rows.append((float(parts[0]), int(parts[1], 16), int(parts[2].split(",")[0])))
        except (ValueError, IndexError):
            continue
    return rows


def _tshark_with_cid(pcap_path, display_filter):
    """Run tshark returning (time_s, direction, l2cap_length, cid)."""
    result = subprocess.run(
        ["tshark", "-r", str(pcap_path), "-Y", display_filter,
         "-T", "fields",
         "-e", "frame.time_relative",
         "-e", "hci_h4.direction",
         "-e", "btl2cap.length",
         "-e", "btl2cap.cid"],
        capture_output=True, text=True)
    rows = []
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 4 or not parts[2]:
            continue
        try:
            rows.append((float(parts[0]), int(parts[1], 16),
                         int(parts[2].split(",")[0]), parts[3].strip()))
        except (ValueError, IndexError):
            continue
    return rows


def parse_hci_pcap(pcap_path, start_time, end_time):
    """Parse HCI btsnoop pcap via tshark. Returns list of (ts_ms, is_outgoing, payload_size).

    Tries bta2dp first; falls back to dominant outgoing L2CAP channel when tshark
    can't decode the AVDTP session (missing signaling in the capture).
    """
    rows = _tshark_fields(pcap_path, "bta2dp")

    if not rows:
        cid_rows = _tshark_with_cid(pcap_path,
                                     "hci_h4.direction==0x00 && btl2cap.length > 50")
        if cid_rows:
            cid_counts = {}
            for _, _, _, cid in cid_rows:
                cid_counts[cid] = cid_counts.get(cid, 0) + 1
            dominant_cid = max(cid_counts, key=cid_counts.get)
            rows = [(t, d, sz) for t, d, sz, cid in cid_rows if cid == dominant_cid]

    packets = []
    first_ts = None
    for ts_s, direction, size in rows:
        ts_ms = ts_s * 1000.0
        if first_ts is None:
            first_ts = ts_ms
        rel_ms = ts_ms - first_ts
        if not (start_time * 1000 <= rel_ms < start_time * 1000 + end_time * 1000):
            continue
        packets.append((ts_ms, direction == 0x00, size))
    return packets


def FeatureExtractionCombined(csvs, baseline, covert, hci_mode=False,
                              start_time=0, end_time=120, covert_dir=None):

    suffix = f"{start_time}_{end_time}_{baseline}_{covert}"

    feature_set_folder_stats = f"extractedFeatures/Stats_{suffix}"
    if not os.path.exists(feature_set_folder_stats):
        os.makedirs(feature_set_folder_stats)

    feature_set_folder_pl = f"extractedFeatures/PL_{suffix}"
    if not os.path.exists(feature_set_folder_pl):
        os.makedirs(feature_set_folder_pl)

    arff_path_stats = feature_set_folder_stats + '/results.csv'
    arff_path_pl = feature_set_folder_pl + '/results.csv'

    arff_stats = open(arff_path_stats, 'w')
    arff_pl = open(arff_path_pl, 'w')

    written_header_stats = False
    written_header_pl = False

    for i, csv in enumerate(csvs):
        if not os.path.exists(csv):
            print("Corresponding file does not exist")
            continue

        PrintDynamic(str(csv))

        # Analyse packets transmited
        totalPackets = 0
        totalPacketsIn = 0
        totalPacketsOut = 0

        # Analyse bytes transmitted
        totalBytes = 0
        totalBytesIn = 0
        totalBytesOut = 0

        # Analyse packet sizes
        packetSizes = []
        packetSizesIn = []
        packetSizesOut = []

        bin_dict = {}
        bin_dict2 = {}
        binWidth = 5
        # Generate the set of all possible bins
        for i in range(0, 1500, binWidth):
            bin_dict[i] = 0
            bin_dict2[i] = 0

        # Analyse inter packet timing
        packetTimes = []
        packetTimesIn = []
        packetTimesOut = []

        # Analyse outcoming bursts
        out_bursts_packets = []
        out_burst_sizes = []
        out_burst_times = []
        out_burst_start = 0
        out_current_burst = 0
        out_current_burst_start = 0
        out_current_burst_size = 0
        out_current_burst_time = 0

        # Analyse incoming bursts
        in_bursts_packets = []
        in_burst_sizes = []
        in_burst_times = []
        in_burst_start = 0
        in_current_burst = 0
        in_current_burst_start = 0
        in_current_burst_size = 0
        in_current_burst_time = 0

        prev_ts = 0
        absTimesOut = []

        if hci_mode:
            packets = parse_hci_pcap(csv, start_time, end_time)
        else:
            packets = parse_air_csv(csv, start_time, end_time)

        for ts, is_out, payload_size in packets:
            totalPackets += 1
            packetSizes.append(payload_size)
            totalBytes += payload_size
            binned = RoundToNearest(payload_size, binWidth)

            if is_out:
                totalPacketsOut += 1
                totalBytesOut += payload_size
                absTimesOut.append(ts)
                packetSizesOut.append(payload_size)
                bin_dict[binned] += 1
                if (prev_ts != 0):
                    ts_difference = max(0, ts - prev_ts)
                    packetTimesOut.append(ts_difference)
                if (out_current_burst == 0):
                    out_current_burst_start = ts
                out_current_burst += 1
                out_current_burst_size += payload_size

                if (in_current_burst != 0):
                    if (in_current_burst > 1):
                        in_bursts_packets.append(out_current_burst)
                        in_burst_sizes.append(out_current_burst_size)
                        in_burst_times.append(ts - out_current_burst_start)
                    in_current_burst = 0
                    in_current_burst_size = 0
                    in_current_burst_start = 0
            else:
                totalPacketsIn += 1
                totalBytesIn += payload_size
                packetSizesIn.append(payload_size)
                bin_dict2[binned] += 1
                if (prev_ts != 0):
                    ts_difference = max(0, ts - prev_ts)
                    packetTimesIn.append(ts_difference)

                if (out_current_burst != 0):
                    if (out_current_burst > 1):
                        out_bursts_packets.append(out_current_burst)
                        out_burst_sizes.append(out_current_burst_size)
                        out_burst_times.append(ts - out_current_burst_start)
                    out_current_burst = 0
                    out_current_burst_size = 0
                    out_current_burst_start = 0
                if (in_current_burst == 0):
                    in_current_burst_start = ts
                in_current_burst += 1
                in_current_burst_size += payload_size

            if (prev_ts != 0):
                ts_difference = max(0, ts - prev_ts)
                packetTimes.append(ts_difference)

            prev_ts = ts

        ################################################################
        ####################Compute statistics#####################
        ################################################################

        _zero = [0]
        if not packetSizesIn:
            packetSizesIn = _zero
        if not packetTimesIn:
            packetTimesIn = _zero
        if not in_bursts_packets:
            in_bursts_packets = _zero
        if not in_burst_sizes:
            in_burst_sizes = _zero
        if not out_bursts_packets:
            out_bursts_packets = _zero
        if not out_burst_sizes:
            out_burst_sizes = _zero

        try:
            ##########################################################
            # Statistical indicators for packet sizes (total)
            meanPacketSizes = np.mean(packetSizes)
            medianPacketSizes = np.median(packetSizes)
            stdevPacketSizes = np.std(packetSizes)
            variancePacketSizes = np.var(packetSizes)
            kurtosisPacketSizes = kurtosis(packetSizes)
            skewPacketSizes = skew(packetSizes)
            maxPacketSize = np.amax(packetSizes)
            minPacketSize = np.amin(packetSizes)
            p10PacketSizes = np.percentile(packetSizes, 10)
            p20PacketSizes = np.percentile(packetSizes, 20)
            p30PacketSizes = np.percentile(packetSizes, 30)
            p40PacketSizes = np.percentile(packetSizes, 40)
            p50PacketSizes = np.percentile(packetSizes, 50)
            p60PacketSizes = np.percentile(packetSizes, 60)
            p70PacketSizes = np.percentile(packetSizes, 70)
            p80PacketSizes = np.percentile(packetSizes, 80)
            p90PacketSizes = np.percentile(packetSizes, 90)

            ##########################################################
            # Statistical indicators for packet sizes (in)
            meanPacketSizesIn = np.mean(packetSizesIn)
            medianPacketSizesIn = np.median(packetSizesIn)
            stdevPacketSizesIn = np.std(packetSizesIn)
            variancePacketSizesIn = np.var(packetSizesIn)
            kurtosisPacketSizesIn = kurtosis(packetSizesIn)
            skewPacketSizesIn = skew(packetSizesIn)
            maxPacketSizeIn = np.amax(packetSizesIn)
            minPacketSizeIn = np.amin(packetSizesIn)
            p10PacketSizesIn = np.percentile(packetSizesIn, 10)
            p20PacketSizesIn = np.percentile(packetSizesIn, 20)
            p30PacketSizesIn = np.percentile(packetSizesIn, 30)
            p40PacketSizesIn = np.percentile(packetSizesIn, 40)
            p50PacketSizesIn = np.percentile(packetSizesIn, 50)
            p60PacketSizesIn = np.percentile(packetSizesIn, 60)
            p70PacketSizesIn = np.percentile(packetSizesIn, 70)
            p80PacketSizesIn = np.percentile(packetSizesIn, 80)
            p90PacketSizesIn = np.percentile(packetSizesIn, 90)

            ##########################################################
            # Statistical indicators for packet sizes (out)
            meanPacketSizesOut = np.mean(packetSizesOut)
            medianPacketSizesOut = np.median(packetSizesOut)
            stdevPacketSizesOut = np.std(packetSizesOut)
            variancePacketSizesOut = np.var(packetSizesOut)
            kurtosisPacketSizesOut = kurtosis(packetSizesOut)
            skewPacketSizesOut = skew(packetSizesOut)
            maxPacketSizeOut = np.amax(packetSizesOut)
            minPacketSizeOut = np.amin(packetSizesOut)
            p10PacketSizesOut = np.percentile(packetSizesOut, 10)
            p20PacketSizesOut = np.percentile(packetSizesOut, 20)
            p30PacketSizesOut = np.percentile(packetSizesOut, 30)
            p40PacketSizesOut = np.percentile(packetSizesOut, 40)
            p50PacketSizesOut = np.percentile(packetSizesOut, 50)
            p60PacketSizesOut = np.percentile(packetSizesOut, 60)
            p70PacketSizesOut = np.percentile(packetSizesOut, 70)
            p80PacketSizesOut = np.percentile(packetSizesOut, 80)
            p90PacketSizesOut = np.percentile(packetSizesOut, 90)

            ##################################################################
            # Statistical indicators for Inter-Packet Times (total)

            meanPacketTimes = np.mean(packetTimes)
            medianPacketTimes = np.median(packetTimes)
            stdevPacketTimes = np.std(packetTimes)
            variancePacketTimes = np.var(packetTimes)
            kurtosisPacketTimes = kurtosis(packetTimes)
            skewPacketTimes = skew(packetTimes)
            maxIPT = np.amax(packetTimes)
            minIPT = np.amin(packetTimes)
            p10PacketTimes = np.percentile(packetTimes, 10)
            p20PacketTimes = np.percentile(packetTimes, 20)
            p30PacketTimes = np.percentile(packetTimes, 30)
            p40PacketTimes = np.percentile(packetTimes, 40)
            p50PacketTimes = np.percentile(packetTimes, 50)
            p60PacketTimes = np.percentile(packetTimes, 60)
            p70PacketTimes = np.percentile(packetTimes, 70)
            p80PacketTimes = np.percentile(packetTimes, 80)
            p90PacketTimes = np.percentile(packetTimes, 90)

            ##################################################################
            # Statistical indicators for Inter-Packet Times (in)
            meanPacketTimesIn = np.mean(packetTimesIn)
            medianPacketTimesIn = np.median(packetTimesIn)
            stdevPacketTimesIn = np.std(packetTimesIn)
            variancePacketTimesIn = np.var(packetTimesIn)
            kurtosisPacketTimesIn = kurtosis(packetTimesIn)
            skewPacketTimesIn = skew(packetTimesIn)
            maxPacketTimesIn = np.amax(packetTimesIn)
            minPacketTimesIn = np.amin(packetTimesIn)
            p10PacketTimesIn = np.percentile(packetTimesIn, 10)
            p20PacketTimesIn = np.percentile(packetTimesIn, 20)
            p30PacketTimesIn = np.percentile(packetTimesIn, 30)
            p40PacketTimesIn = np.percentile(packetTimesIn, 40)
            p50PacketTimesIn = np.percentile(packetTimesIn, 50)
            p60PacketTimesIn = np.percentile(packetTimesIn, 60)
            p70PacketTimesIn = np.percentile(packetTimesIn, 70)
            p80PacketTimesIn = np.percentile(packetTimesIn, 80)
            p90PacketTimesIn = np.percentile(packetTimesIn, 90)

            ##################################################################
            # Statistical indicators for Inter-Packet Times (out)
            meanPacketTimesOut = np.mean(packetTimesOut)
            medianPacketTimesOut = np.median(packetTimesOut)
            stdevPacketTimesOut = np.std(packetTimesOut)
            variancePacketTimesOut = np.var(packetTimesOut)
            kurtosisPacketTimesOut = kurtosis(packetTimesOut)
            skewPacketTimesOut = skew(packetTimesOut)
            maxPacketTimesOut = np.amax(packetTimesOut)
            minPacketTimesOut = np.amin(packetTimesOut)
            p10PacketTimesOut = np.percentile(packetTimesOut, 10)
            p20PacketTimesOut = np.percentile(packetTimesOut, 20)
            p30PacketTimesOut = np.percentile(packetTimesOut, 30)
            p40PacketTimesOut = np.percentile(packetTimesOut, 40)
            p50PacketTimesOut = np.percentile(packetTimesOut, 50)
            p60PacketTimesOut = np.percentile(packetTimesOut, 60)
            p70PacketTimesOut = np.percentile(packetTimesOut, 70)
            p80PacketTimesOut = np.percentile(packetTimesOut, 80)
            p90PacketTimesOut = np.percentile(packetTimesOut, 90)

            ########################################################################
            # Statistical indicators for Outgoing bursts

            out_totalBursts = len(out_bursts_packets)
            out_meanBurst = np.mean(out_bursts_packets)
            out_medianBurst = np.median(out_bursts_packets)
            out_stdevBurst = np.std(out_bursts_packets)
            out_varianceBurst = np.var(out_bursts_packets)
            out_maxBurst = np.amax(out_bursts_packets)
            out_kurtosisBurst = kurtosis(out_bursts_packets)
            out_skewBurst = skew(out_bursts_packets)
            out_p10Burst = np.percentile(out_bursts_packets, 10)
            out_p20Burst = np.percentile(out_bursts_packets, 20)
            out_p30Burst = np.percentile(out_bursts_packets, 30)
            out_p40Burst = np.percentile(out_bursts_packets, 40)
            out_p50Burst = np.percentile(out_bursts_packets, 50)
            out_p60Burst = np.percentile(out_bursts_packets, 60)
            out_p70Burst = np.percentile(out_bursts_packets, 70)
            out_p80Burst = np.percentile(out_bursts_packets, 80)
            out_p90Burst = np.percentile(out_bursts_packets, 90)

            ########################################################################
            # Statistical indicators for Outgoing bytes (sliced intervals)
            out_meanBurstBytes = np.mean(out_burst_sizes)
            out_medianBurstBytes = np.median(out_burst_sizes)
            out_stdevBurstBytes = np.std(out_burst_sizes)
            out_varianceBurstBytes = np.var(out_burst_sizes)
            out_kurtosisBurstBytes = kurtosis(out_burst_sizes)
            out_skewBurstBytes = skew(out_burst_sizes)
            out_maxBurstBytes = np.amax(out_burst_sizes)
            out_minBurstBytes = np.amin(out_burst_sizes)
            out_p10BurstBytes = np.percentile(out_burst_sizes, 10)
            out_p20BurstBytes = np.percentile(out_burst_sizes, 20)
            out_p30BurstBytes = np.percentile(out_burst_sizes, 30)
            out_p40BurstBytes = np.percentile(out_burst_sizes, 40)
            out_p50BurstBytes = np.percentile(out_burst_sizes, 50)
            out_p60BurstBytes = np.percentile(out_burst_sizes, 60)
            out_p70BurstBytes = np.percentile(out_burst_sizes, 70)
            out_p80BurstBytes = np.percentile(out_burst_sizes, 80)
            out_p90BurstBytes = np.percentile(out_burst_sizes, 90)

            ########################################################################
            # Statistical indicators for Incoming bursts
            in_totalBursts = len(in_bursts_packets)
            in_meanBurst = np.mean(in_bursts_packets)
            in_medianBurst = np.median(in_bursts_packets)
            in_stdevBurst = np.std(in_bursts_packets)
            in_varianceBurst = np.var(in_bursts_packets)
            in_maxBurst = np.amax(in_bursts_packets)
            in_kurtosisBurst = kurtosis(in_bursts_packets)
            in_skewBurst = skew(in_bursts_packets)
            in_p10Burst = np.percentile(in_bursts_packets, 10)
            in_p20Burst = np.percentile(in_bursts_packets, 20)
            in_p30Burst = np.percentile(in_bursts_packets, 30)
            in_p40Burst = np.percentile(in_bursts_packets, 40)
            in_p50Burst = np.percentile(in_bursts_packets, 50)
            in_p60Burst = np.percentile(in_bursts_packets, 60)
            in_p70Burst = np.percentile(in_bursts_packets, 70)
            in_p80Burst = np.percentile(in_bursts_packets, 80)
            in_p90Burst = np.percentile(in_bursts_packets, 90)

            ########################################################################
            # Statistical indicators for Incoming burst bytes (sliced intervals)
            in_meanBurstBytes = np.mean(in_burst_sizes)
            in_medianBurstBytes = np.median(in_burst_sizes)
            in_stdevBurstBytes = np.std(in_burst_sizes)
            in_varianceBurstBytes = np.var(in_burst_sizes)
            in_kurtosisBurstBytes = kurtosis(in_burst_sizes)
            in_skewBurstBytes = skew(in_burst_sizes)
            in_maxBurstBytes = np.amax(in_burst_sizes)
            in_minBurstBytes = np.amin(in_burst_sizes)
            in_p10BurstBytes = np.percentile(in_burst_sizes, 10)
            in_p20BurstBytes = np.percentile(in_burst_sizes, 20)
            in_p30BurstBytes = np.percentile(in_burst_sizes, 30)
            in_p40BurstBytes = np.percentile(in_burst_sizes, 40)
            in_p50BurstBytes = np.percentile(in_burst_sizes, 50)
            in_p60BurstBytes = np.percentile(in_burst_sizes, 60)
            in_p70BurstBytes = np.percentile(in_burst_sizes, 70)
            in_p80BurstBytes = np.percentile(in_burst_sizes, 80)
            in_p90BurstBytes = np.percentile(in_burst_sizes, 90)
        except Exception as e:
            print("Error when processing " + str(csv))
            print("Skipping sample")
            traceback.print_exc()
            continue

        
        if covert_dir:
            is_covert = Path(csv).resolve().is_relative_to(Path(covert_dir).resolve())
            label = covert if is_covert else baseline
        else:
            label = get_pairing(str(csv)) + "-covert" if "-covert" in str(csv) else get_pairing(str(csv))
        song_id = Path(csv).stem

        # Write sample features to the csv file
        f_names_stats = []
        f_values_stats = []

        f_names_pl = []
        f_values_pl = []

        od_dict = collections.OrderedDict(sorted(bin_dict.items(), key=lambda t: float(t[0])))
        bin_list = []
        for i in od_dict:
            bin_list.append(od_dict[i])

        od_dict2 = collections.OrderedDict(sorted(bin_dict2.items(), key=lambda t: float(t[0])))
        bin_list2 = []
        for i in od_dict2:
            bin_list2.append(od_dict2[i])

        ###################################################################
        # Global Packet Features
        f_names_stats.append('TotalPackets')
        f_values_stats.append(totalPackets)
        f_names_stats.append('totalPacketsIn')
        f_values_stats.append(totalPacketsIn)
        f_names_stats.append('totalPacketsOut')
        f_values_stats.append(totalPacketsOut)
        f_names_stats.append('totalBytes')
        f_values_stats.append(totalBytes)
        f_names_stats.append('totalBytesIn')
        f_values_stats.append(totalBytesIn)
        f_names_stats.append('totalBytesOut')
        f_values_stats.append(totalBytesOut)

        ###################################################################
        # Packet Length Features
        f_names_stats.append('minPacketSize')
        f_values_stats.append(minPacketSize)
        f_names_stats.append('maxPacketSize')
        f_values_stats.append(maxPacketSize)
        f_names_stats.append('medianPacketSizes')
        f_values_stats.append(medianPacketSizes)
        f_names_stats.append('meanPacketSizes')
        f_values_stats.append(meanPacketSizes)
        f_names_stats.append('stdevPacketSizes')
        f_values_stats.append(stdevPacketSizes)
        f_names_stats.append('variancePacketSizes')
        f_values_stats.append(variancePacketSizes)
        f_names_stats.append('kurtosisPacketSizes')
        f_values_stats.append(kurtosisPacketSizes)
        f_names_stats.append('skewPacketSizes')
        f_values_stats.append(skewPacketSizes)

        f_names_stats.append('p10PacketSizes')
        f_values_stats.append(p10PacketSizes)
        f_names_stats.append('p20PacketSizes')
        f_values_stats.append(p20PacketSizes)
        f_names_stats.append('p30PacketSizes')
        f_values_stats.append(p30PacketSizes)
        f_names_stats.append('p40PacketSizes')
        f_values_stats.append(p40PacketSizes)
        f_names_stats.append('p50PacketSizes')
        f_values_stats.append(p50PacketSizes)
        f_names_stats.append('p60PacketSizes')
        f_values_stats.append(p60PacketSizes)
        f_names_stats.append('p70PacketSizes')
        f_values_stats.append(p70PacketSizes)
        f_names_stats.append('p80PacketSizes')
        f_values_stats.append(p80PacketSizes)
        f_names_stats.append('p90PacketSizes')
        f_values_stats.append(p90PacketSizes)

        ###################################################################
        # Packet Length Features (in)
        f_names_stats.append('minPacketSizeIn')
        f_values_stats.append(minPacketSizeIn)
        f_names_stats.append('maxPacketSizeIn')
        f_values_stats.append(maxPacketSizeIn)
        f_names_stats.append('medianPacketSizesIn')
        f_values_stats.append(medianPacketSizesIn)
        f_names_stats.append('meanPacketSizesIn')
        f_values_stats.append(meanPacketSizesIn)
        f_names_stats.append('stdevPacketSizesIn')
        f_values_stats.append(stdevPacketSizesIn)
        f_names_stats.append('variancePacketSizesIn')
        f_values_stats.append(variancePacketSizesIn)
        f_names_stats.append('skewPacketSizesIn')
        f_values_stats.append(skewPacketSizesIn)
        f_names_stats.append('kurtosisPacketSizesIn')
        f_values_stats.append(kurtosisPacketSizesIn)

        f_names_stats.append('p10PacketSizesIn')
        f_values_stats.append(p10PacketSizesIn)
        f_names_stats.append('p20PacketSizesIn')
        f_values_stats.append(p20PacketSizesIn)
        f_names_stats.append('p30PacketSizesIn')
        f_values_stats.append(p30PacketSizesIn)
        f_names_stats.append('p40PacketSizesIn')
        f_values_stats.append(p40PacketSizesIn)
        f_names_stats.append('p50PacketSizesIn')
        f_values_stats.append(p50PacketSizesIn)
        f_names_stats.append('p60PacketSizesIn')
        f_values_stats.append(p60PacketSizesIn)
        f_names_stats.append('p70PacketSizesIn')
        f_values_stats.append(p70PacketSizesIn)
        f_names_stats.append('p80PacketSizesIn')
        f_values_stats.append(p80PacketSizesIn)
        f_names_stats.append('p90PacketSizesIn')
        f_values_stats.append(p90PacketSizesIn)

        ###################################################################
        # Packet Length Features (out)
        f_names_stats.append('minPacketSizeOut')
        f_values_stats.append(minPacketSizeOut)
        f_names_stats.append('maxPacketSizeOut')
        f_values_stats.append(maxPacketSizeOut)
        f_names_stats.append('medianPacketSizesOut')
        f_values_stats.append(medianPacketSizesOut)
        f_names_stats.append('meanPacketSizesOut')
        f_values_stats.append(meanPacketSizesOut)
        f_names_stats.append('stdevPacketSizesOut')
        f_values_stats.append(stdevPacketSizesOut)
        f_names_stats.append('variancePacketSizesOut')
        f_values_stats.append(variancePacketSizesOut)
        f_names_stats.append('skewPacketSizesOut')
        f_values_stats.append(skewPacketSizesOut)
        f_names_stats.append('kurtosisPacketSizesOut')
        f_values_stats.append(kurtosisPacketSizesOut)

        f_names_stats.append('p10PacketSizesOut')
        f_values_stats.append(p10PacketSizesOut)
        f_names_stats.append('p20PacketSizesOut')
        f_values_stats.append(p20PacketSizesOut)
        f_names_stats.append('p30PacketSizesOut')
        f_values_stats.append(p30PacketSizesOut)
        f_names_stats.append('p40PacketSizesOut')
        f_values_stats.append(p40PacketSizesOut)
        f_names_stats.append('p50PacketSizesOut')
        f_values_stats.append(p50PacketSizesOut)
        f_names_stats.append('p60PacketSizesOut')
        f_values_stats.append(p60PacketSizesOut)
        f_names_stats.append('p70PacketSizesOut')
        f_values_stats.append(p70PacketSizesOut)
        f_names_stats.append('p80PacketSizesOut')
        f_values_stats.append(p80PacketSizesOut)
        f_names_stats.append('p90PacketSizesOut')
        f_values_stats.append(p90PacketSizesOut)

        ###################################################################
        # Packet Timing Features
        f_names_stats.append('maxIPT')
        f_values_stats.append(maxIPT)
        f_names_stats.append('minIPT')
        f_values_stats.append(minIPT)
        f_names_stats.append('medianPacketTimes')
        f_values_stats.append(medianPacketTimes)
        f_names_stats.append('meanPacketTimes')
        f_values_stats.append(meanPacketTimes)
        f_names_stats.append('stdevPacketTimes')
        f_values_stats.append(stdevPacketTimes)
        f_names_stats.append('variancePacketTimes')
        f_values_stats.append(variancePacketTimes)
        f_names_stats.append('kurtosisPacketTimes')
        f_values_stats.append(kurtosisPacketTimes)
        f_names_stats.append('skewPacketTimes')
        f_values_stats.append(skewPacketTimes)

        f_names_stats.append('p10PacketTimes')
        f_values_stats.append(p10PacketTimes)
        f_names_stats.append('p20PacketTimes')
        f_values_stats.append(p20PacketTimes)
        f_names_stats.append('p30PacketTimes')
        f_values_stats.append(p30PacketTimes)
        f_names_stats.append('p40PacketTimes')
        f_values_stats.append(p40PacketTimes)
        f_names_stats.append('p50PacketTimes')
        f_values_stats.append(p50PacketTimes)
        f_names_stats.append('p60PacketTimes')
        f_values_stats.append(p60PacketTimes)
        f_names_stats.append('p70PacketTimes')
        f_values_stats.append(p70PacketTimes)
        f_names_stats.append('p80PacketTimes')
        f_values_stats.append(p80PacketTimes)
        f_names_stats.append('p90PacketTimes')
        f_values_stats.append(p90PacketTimes)

        ###################################################################
        # Packet Timing Features (in)
        f_names_stats.append('minPacketTimesIn')
        f_values_stats.append(minPacketTimesIn)
        f_names_stats.append('maxPacketTimesIn')
        f_values_stats.append(maxPacketTimesIn)
        f_names_stats.append('medianPacketTimesIn')
        f_values_stats.append(medianPacketTimesIn)
        f_names_stats.append('meanPacketTimesIn')
        f_values_stats.append(meanPacketTimesIn)
        f_names_stats.append('stdevPacketTimesIn')
        f_values_stats.append(stdevPacketTimesIn)
        f_names_stats.append('variancePacketTimesIn')
        f_values_stats.append(variancePacketTimesIn)
        f_names_stats.append('skewPacketTimesIn')
        f_values_stats.append(skewPacketTimesIn)
        f_names_stats.append('kurtosisPacketTimesIn')
        f_values_stats.append(kurtosisPacketTimesIn)

        f_names_stats.append('p10PacketTimesIn')
        f_values_stats.append(p10PacketTimesIn)
        f_names_stats.append('p20PacketTimesIn')
        f_values_stats.append(p20PacketTimesIn)
        f_names_stats.append('p30PacketTimesIn')
        f_values_stats.append(p30PacketTimesIn)
        f_names_stats.append('p40PacketTimesIn')
        f_values_stats.append(p40PacketTimesIn)
        f_names_stats.append('p50PacketTimesIn')
        f_values_stats.append(p50PacketTimesIn)
        f_names_stats.append('p60PacketTimesIn')
        f_values_stats.append(p60PacketTimesIn)
        f_names_stats.append('p70PacketTimesIn')
        f_values_stats.append(p70PacketTimesIn)
        f_names_stats.append('p80PacketTimesIn')
        f_values_stats.append(p80PacketTimesIn)
        f_names_stats.append('p90PacketTimesIn')
        f_values_stats.append(p90PacketTimesIn)

        ###################################################################
        # Packet Timing Features (out)
        f_names_stats.append('minPacketTimesOut')
        f_values_stats.append(minPacketTimesOut)
        f_names_stats.append('maxPacketTimesOut')
        f_values_stats.append(maxPacketTimesOut)
        f_names_stats.append('medianPacketTimesOut')
        f_values_stats.append(medianPacketTimesOut)
        f_names_stats.append('meanPacketTimesOut')
        f_values_stats.append(meanPacketTimesOut)
        f_names_stats.append('stdevPacketTimesOut')
        f_values_stats.append(stdevPacketTimesOut)
        f_names_stats.append('variancePacketTimesOut')
        f_values_stats.append(variancePacketTimesOut)
        f_names_stats.append('skewPacketTimesOut')
        f_values_stats.append(skewPacketTimesOut)
        f_names_stats.append('kurtosisPacketTimesOut')
        f_values_stats.append(kurtosisPacketTimesOut)

        f_names_stats.append('p10PacketTimesOut')
        f_values_stats.append(p10PacketTimesOut)
        f_names_stats.append('p20PacketTimesOut')
        f_values_stats.append(p20PacketTimesOut)
        f_names_stats.append('p30PacketTimesOut')
        f_values_stats.append(p30PacketTimesOut)
        f_names_stats.append('p40PacketTimesOut')
        f_values_stats.append(p40PacketTimesOut)
        f_names_stats.append('p50PacketTimesOut')
        f_values_stats.append(p50PacketTimesOut)
        f_names_stats.append('p60PacketTimesOut')
        f_values_stats.append(p60PacketTimesOut)
        f_names_stats.append('p70PacketTimesOut')
        f_values_stats.append(p70PacketTimesOut)
        f_names_stats.append('p80PacketTimesOut')
        f_values_stats.append(p80PacketTimesOut)
        f_names_stats.append('p90PacketTimesOut')
        f_values_stats.append(p90PacketTimesOut)

        #################################################################
        # Outgoing Packet number of Bursts features
        f_names_stats.append('out_totalBursts')
        f_values_stats.append(out_totalBursts)
        f_names_stats.append('out_maxBurst')
        f_values_stats.append(out_maxBurst)
        f_names_stats.append('out_meanBurst')
        f_values_stats.append(out_meanBurst)
        f_names_stats.append('out_medianBurst')
        f_values_stats.append(out_medianBurst)
        f_names_stats.append('out_stdevBurst')
        f_values_stats.append(out_stdevBurst)
        f_names_stats.append('out_varianceBurst')
        f_values_stats.append(out_varianceBurst)
        f_names_stats.append('out_kurtosisBurst')
        f_values_stats.append(out_kurtosisBurst)
        f_names_stats.append('out_skewBurst')
        f_values_stats.append(out_skewBurst)

        f_names_stats.append('out_p10Burst')
        f_values_stats.append(out_p10Burst)
        f_names_stats.append('out_p20Burst')
        f_values_stats.append(out_p20Burst)
        f_names_stats.append('out_p30Burst')
        f_values_stats.append(out_p30Burst)
        f_names_stats.append('out_p40Burst')
        f_values_stats.append(out_p40Burst)
        f_names_stats.append('out_p50Burst')
        f_values_stats.append(out_p50Burst)
        f_names_stats.append('out_p60Burst')
        f_values_stats.append(out_p60Burst)
        f_names_stats.append('out_p70Burst')
        f_values_stats.append(out_p70Burst)
        f_names_stats.append('out_p80Burst')
        f_values_stats.append(out_p80Burst)
        f_names_stats.append('out_p90Burst')
        f_values_stats.append(out_p90Burst)

        #################################################################
        # Outgoing Packet Bursts data size features
        f_names_stats.append('out_maxBurstBytes')
        f_values_stats.append(out_maxBurstBytes)
        f_names_stats.append('out_minBurstBytes')
        f_values_stats.append(out_minBurstBytes)
        f_names_stats.append('out_meanBurstBytes')
        f_values_stats.append(out_meanBurstBytes)
        f_names_stats.append('out_medianBurstBytes')
        f_values_stats.append(out_medianBurstBytes)
        f_names_stats.append('out_stdevBurstBytes')
        f_values_stats.append(out_stdevBurstBytes)
        f_names_stats.append('out_varianceBurstBytes')
        f_values_stats.append(out_varianceBurstBytes)
        f_names_stats.append('out_kurtosisBurstBytes')
        f_values_stats.append(out_kurtosisBurstBytes)
        f_names_stats.append('out_skewBurstBytes')
        f_values_stats.append(out_skewBurstBytes)

        f_names_stats.append('out_p10BurstBytes')
        f_values_stats.append(out_p10BurstBytes)
        f_names_stats.append('out_p20BurstBytes')
        f_values_stats.append(out_p20BurstBytes)
        f_names_stats.append('out_p30BurstBytes')
        f_values_stats.append(out_p30BurstBytes)
        f_names_stats.append('out_p40BurstBytes')
        f_values_stats.append(out_p40BurstBytes)
        f_names_stats.append('out_p50BurstBytes')
        f_values_stats.append(out_p50BurstBytes)
        f_names_stats.append('out_p60BurstBytes')
        f_values_stats.append(out_p60BurstBytes)
        f_names_stats.append('out_p70BurstBytes')
        f_values_stats.append(out_p70BurstBytes)
        f_names_stats.append('out_p80BurstBytes')
        f_values_stats.append(out_p80BurstBytes)
        f_names_stats.append('out_p90BurstBytes')
        f_values_stats.append(out_p90BurstBytes)

        #################################################################
        # Incoming Packet number of Bursts features
        f_names_stats.append('in_totalBursts')
        f_values_stats.append(in_totalBursts)
        f_names_stats.append('in_maxBurst')
        f_values_stats.append(in_maxBurst)
        f_names_stats.append('in_meanBurst')
        f_values_stats.append(in_meanBurst)
        f_names_stats.append('in_stdevBurst')
        f_values_stats.append(in_stdevBurst)
        f_names_stats.append('in_varianceBurst')
        f_values_stats.append(in_varianceBurst)
        f_names_stats.append('in_kurtosisBurst')
        f_values_stats.append(in_kurtosisBurst)
        f_names_stats.append('in_skewBurst')
        f_values_stats.append(in_skewBurst)

        f_names_stats.append('in_p10Burst')
        f_values_stats.append(in_p10Burst)
        f_names_stats.append('in_p20Burst')
        f_values_stats.append(in_p20Burst)
        f_names_stats.append('in_p30Burst')
        f_values_stats.append(in_p30Burst)
        f_names_stats.append('in_p40Burst')
        f_values_stats.append(in_p40Burst)
        f_names_stats.append('in_p50Burst')
        f_values_stats.append(in_p50Burst)
        f_names_stats.append('in_p60Burst')
        f_values_stats.append(in_p60Burst)
        f_names_stats.append('in_p70Burst')
        f_values_stats.append(in_p70Burst)
        f_names_stats.append('in_p80Burst')
        f_values_stats.append(in_p80Burst)
        f_names_stats.append('in_p90Burst')
        f_values_stats.append(in_p90Burst)

        #################################################################
        # Incoming Packet Bursts data size features
        f_names_stats.append('in_maxBurstBytes')
        f_values_stats.append(in_maxBurstBytes)
        f_names_stats.append('in_minBurstBytes')
        f_values_stats.append(in_minBurstBytes)
        f_names_stats.append('in_meanBurstBytes')
        f_values_stats.append(in_meanBurstBytes)
        f_names_stats.append('in_medianBurstBytes')
        f_values_stats.append(in_medianBurstBytes)
        f_names_stats.append('in_stdevBurstBytes')
        f_values_stats.append(in_stdevBurstBytes)
        f_names_stats.append('in_varianceBurstBytes')
        f_values_stats.append(in_varianceBurstBytes)
        f_names_stats.append('in_kurtosisBurstBytes')
        f_values_stats.append(in_kurtosisBurstBytes)
        f_names_stats.append('in_skewBurstBytes')
        f_values_stats.append(in_skewBurstBytes)

        f_names_stats.append('in_p10BurstBytes')
        f_values_stats.append(in_p10BurstBytes)
        f_names_stats.append('in_p20BurstBytes')
        f_values_stats.append(in_p20BurstBytes)
        f_names_stats.append('in_p30BurstBytes')
        f_values_stats.append(in_p30BurstBytes)
        f_names_stats.append('in_p40BurstBytes')
        f_values_stats.append(in_p40BurstBytes)
        f_names_stats.append('in_p50BurstBytes')
        f_values_stats.append(in_p50BurstBytes)
        f_names_stats.append('in_p60BurstBytes')
        f_values_stats.append(in_p60BurstBytes)
        f_names_stats.append('in_p70BurstBytes')
        f_values_stats.append(in_p70BurstBytes)
        f_names_stats.append('in_p80BurstBytes')
        f_values_stats.append(in_p80BurstBytes)
        f_names_stats.append('in_p90BurstBytes')
        f_values_stats.append(in_p90BurstBytes)


        # Write Stats csv
        f_names_stats.append('Song')
        f_values_stats.append(song_id)
        f_names_stats.append('Class')
        f_values_stats.append(label)

        if (not written_header_stats):
            arff_stats.write(', '.join(f_names_stats))
            arff_stats.write('\n')
            written_header_stats = True

        l = []
        for v in f_values_stats:
            l.append(str(v))
        arff_stats.write(', '.join(l))
        arff_stats.write('\n')


        # Write PL csv
        f_names_pl = []
        f_values_pl = []

        for i, b in enumerate(bin_list):
            f_names_pl.append('packetLengthBin_' + str(i))
            f_values_pl.append(b)

        for i, b in enumerate(bin_list2):
            f_names_pl.append('packetLengthBin2_' + str(i))
            f_values_pl.append(b)

        f_names_pl.append('Song')
        f_values_pl.append(song_id)
        f_names_pl.append('Class')
        f_values_pl.append(label)

        if (not written_header_pl):
            arff_pl.write(', '.join(f_names_pl))
            arff_pl.write('\n')
            written_header_pl = True

        l = []
        for v in f_values_pl:
            l.append(str(v))
        arff_pl.write(', '.join(l))
        arff_pl.write('\n')

    arff_stats.close()
    arff_pl.close()

import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline")
    parser.add_argument("covert")
    parser.add_argument("--hci", action="store_true",
                        help="Use HCI pcap files (via tshark) instead of Ellisys air CSVs")
    parser.add_argument("--start", type=float, default=0,
                        help="Window start in seconds from first packet (default: 0)")
    parser.add_argument("--end", type=float, default=120,
                        help="Window end in seconds from first packet (default: 120)")
    args = parser.parse_args()

    baseline = args.baseline
    covert = args.covert
    ext = "*.pcap" if args.hci else "*.csv"
    win_start = args.start
    win_duration = args.end - args.start

    baseline_dir = f"data/{baseline}"
    covert_dir = f"data/{covert}"

    baseline_tag = baseline.replace("/", "-")
    covert_tag = covert.replace("/", "-")

    files = [
        p for p in Path(baseline_dir).rglob(ext)
        if p.name != "experiment_log.csv"
    ] + [p for p in Path(covert_dir).rglob(ext)]
    FeatureExtractionCombined(files, baseline_tag, covert_tag, hci_mode=args.hci,
                              start_time=win_start, end_time=win_duration,
                              covert_dir=covert_dir)
