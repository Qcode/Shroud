import csv
import glob
import statistics
import sys

import pandas as pd


MODES = [
    ("Bidirectional",        "data/throughput_bi",         "both"),
    ("Unidirirectional (Moto G6 Src)", "data/throughput_from_ali",  "ali_to_shiba"),
    ("Unidirirectional (Pixel Src)",  "data/throughput_from_shiba", "shiba_to_ali"),
]

def goodput_stats(data_dir, mode_prefix):
    df = pd.read_csv(f"{data_dir}/throughput_experiment.csv")
    if mode_prefix == "both":
        kbps = (df["shiba_kbps"] + df["ali_kbps"]) / 2
    elif mode_prefix == "ali_to_shiba":
        kbps = df["shiba_kbps"]
    else:
        kbps = df["ali_kbps"]
    return kbps


def median_payload(data_dir):
    values = []
    for path in glob.glob(f"{data_dir}/*_seq.csv"):
        with open(path) as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                values.append(float(row[1]))
    return statistics.median(values) if values else 0


def packet_loss(data_dir):
    total_expected = 0
    total_missing = 0
    total_duplicates = 0
    total_ooo = 0
    total_packets = 0
    files = 0

    for path in sorted(glob.glob(f"{data_dir}/*_seq.csv")):
        seqs = []
        with open(path) as f:
            for row in csv.DictReader(f):
                seqs.append(int(row["seq"]))

        if not seqs:
            continue

        files += 1
        total_packets += len(seqs)
        expected = set(range(seqs[0], seqs[-1] + 1))
        received = set(seqs)
        total_expected += len(expected)
        total_missing += len(expected - received)
        total_duplicates += len(seqs) - len(received)

        for i in range(1, len(seqs)):
            if seqs[i] <= seqs[i - 1]:
                total_ooo += 1

    loss_pct = (total_missing / total_expected * 100) if total_expected else 0
    return {
        "files": files,
        "packets": total_packets,
        "expected": total_expected,
        "missing": total_missing,
        "duplicates": total_duplicates,
        "out_of_order": total_ooo,
        "loss_pct": loss_pct,
    }


all_kbps = []

for label, data_dir, prefix in MODES:
    kbps = goodput_stats(data_dir, prefix)
    all_kbps.append(kbps)
    med_payload = median_payload(data_dir)
    loss = packet_loss(data_dir)

    print(f"\n--- {label} ({data_dir}/) ---")
    print(f"  Goodput:  median={kbps.median():.1f}, "
          f"Q1={kbps.quantile(0.25):.1f}, Q3={kbps.quantile(0.75):.1f}, "
          f"std={kbps.std():.1f} KB/s  (n={len(kbps)})")
    print(f"  Median payload: {med_payload:.0f} bytes")
    print(f"  Packets: {loss['packets']:,} received / {loss['expected']:,} expected "
          f"across {loss['files']} runs")
    print(f"  Loss: {loss['missing']:,} missing ({loss['loss_pct']:.2f}%), "
          f"{loss['duplicates']:,} duplicates, "
          f"{loss['out_of_order']:,} out-of-order")