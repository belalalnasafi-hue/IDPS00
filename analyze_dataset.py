import csv
import os
import collections
import sys

folder = 'archive'
label_counts = collections.Counter()
total_rows = 0
files_info = []
all_headers = None

output_lines = []

for f in sorted(os.listdir(folder)):
    if not f.endswith('.csv'):
        continue
    path = os.path.join(folder, f)
    output_lines.append(f"Reading: {f}...")
    with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
        reader = csv.reader(fh)
        header = next(reader)
        if all_headers is None:
            all_headers = [h.strip() for h in header]
        label_idx = len(header) - 1
        count = 0
        file_labels = collections.Counter()
        for row in reader:
            if len(row) > label_idx:
                label = row[label_idx].strip()
                label_counts[label] += 1
                file_labels[label] += 1
                count += 1
        total_rows += count
        files_info.append((f, count, dict(file_labels)))

output_lines.append("")
output_lines.append("=" * 70)
output_lines.append("CICIDS2017 Dataset Analysis")
output_lines.append("=" * 70)
output_lines.append(f"Total Files: {len(files_info)}")
output_lines.append(f"Total Rows: {total_rows:,}")
output_lines.append(f"Total Features: {len(all_headers)}")
output_lines.append("")

output_lines.append("--- All Feature Names ---")
for i, h in enumerate(all_headers):
    output_lines.append(f"  [{i+1:2d}] {h}")

output_lines.append("")
output_lines.append("--- Labels Distribution ---")
for label, cnt in label_counts.most_common():
    pct = (cnt / total_rows) * 100
    output_lines.append(f"  {label:40s}: {cnt:>10,}  ({pct:6.2f}%)")

output_lines.append("")
output_lines.append("--- Per File Breakdown ---")
for fname, cnt, labels in files_info:
    short = fname.replace('.pcap_ISCX.csv', '')
    output_lines.append(f"")
    output_lines.append(f"  {short} ({cnt:,} rows):")
    for l, c in sorted(labels.items(), key=lambda x: -x[1]):
        output_lines.append(f"    {l}: {c:,}")

with open('dataset_analysis_output.txt', 'w', encoding='utf-8') as out:
    out.write('\n'.join(output_lines))
