import csv
import sys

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

if len(sys.argv) < 2:
    print("Usage: python sort_csv.py <csv_file>")
    sys.exit(1)

path = sys.argv[1]

with open(path, 'r') as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

ts_state = {'prev': None, 'offset': 0}
rows_with_ts = [(parse_ts_with_rollover(row['Time'].strip(), ts_state), row) for row in rows]
rows_with_ts.sort(key=lambda x: x[0])

with open(path, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(row for _, row in rows_with_ts)

print(f"Sorted {len(rows)} rows in {path}")
