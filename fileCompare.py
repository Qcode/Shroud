#!/usr/bin/env python3
import csv
import sys

def analyze(path):
    seqs = []
    lengths = []
    with open(path) as f:
        for row in csv.DictReader(f):
            seqs.append(int(row['seq']))
            lengths.append(int(row['length']))

    if not seqs:
        print(f"  No packets received")
        return

    total_payload = sum(lengths)
    expected = set(range(seqs[0], seqs[0] + len(seqs)))
    received = set(seqs)
    missing = sorted(expected - received)
    duplicates = len(seqs) - len(received)

    out_of_order = 0
    for i in range(1, len(seqs)):
        if seqs[i] <= seqs[i - 1]:
            out_of_order += 1

    gap_ranges = []
    if missing:
        start = missing[0]
        end = missing[0]
        for s in missing[1:]:
            if s == end + 1:
                end = s
            else:
                gap_ranges.append((start, end))
                start = end = s
        gap_ranges.append((start, end))

    print(f"Packets: {len(seqs)} {seqs[0]} to {seqs[-1]}")
    print(f"Payload bytes: {total_payload:,}")
    print(f"Missing: {len(missing)}")
    print(f"Duplicates: {duplicates}")
    print(f"Out-of-order: {out_of_order}")

    if not missing and duplicates == 0 and out_of_order == 0:
        print("Success")
    else:
        print("Failure")

analyze(sys.argv[1])
