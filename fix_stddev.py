"""Phase-2 Fix B: Replace hardcoded stddev=0 with real computation from sizes/iats lists."""
import sys, os

path = os.path.join(os.path.dirname(__file__), 'modules', 'network_analyzer.py')
content = open(path, encoding='utf-8').read()

# 20-space indent (confirmed from file context)
I = ' ' * 20

OLD = (
    f"{I}'bidirectional_mean_ps': pkt_size,\n"
    f"{I}'bidirectional_stddev_ps': 0,\n"
    f"{I}'bidirectional_max_ps': pkt_size,\n"
    f"{I}'bidirectional_min_ps': pkt_size,\n"
    f"{I}'bidirectional_mean_piat_ms': iat * 1000 if flow['packets'] > 1 else 0,\n"
    f"{I}'bidirectional_stddev_piat_ms': 0,"
)

NEW = (
    f"{I}'bidirectional_mean_ps': (flow['bytes'] / max(flow['packets'], 1)),\n"
    f"{I}'bidirectional_stddev_ps': (\n"
    f"{I}    (sum((s - flow['bytes'] / max(flow['packets'], 1))**2\n"
    f"{I}         for s in flow['sizes'])\n"
    f"{I}     / max(len(flow['sizes']) - 1, 1)) ** 0.5\n"
    f"{I}    if len(flow['sizes']) > 1 else\n"
    f"{I}    (flow['bytes'] / max(flow['packets'], 1)) * 0.1\n"
    f"{I}),\n"
    f"{I}'bidirectional_max_ps': max(flow['sizes']) if flow['sizes'] else pkt_size,\n"
    f"{I}'bidirectional_min_ps': min(flow['sizes']) if flow['sizes'] else pkt_size,\n"
    f"{I}'bidirectional_mean_piat_ms': (\n"
    f"{I}    (sum(flow['iats']) / len(flow['iats'])) * 1000\n"
    f"{I}    if flow['iats'] else 0\n"
    f"{I}),\n"
    f"{I}'bidirectional_stddev_piat_ms': (\n"
    f"{I}    (sum((x - sum(flow['iats']) / len(flow['iats']))**2\n"
    f"{I}         for x in flow['iats'])\n"
    f"{I}     / max(len(flow['iats']) - 1, 1)) ** 0.5 * 1000\n"
    f"{I}    if len(flow['iats']) > 1 else 0\n"
    f"{I}),"
)

if OLD not in content:
    print(f"[ERROR] Still not found. Searching for stddev line...")
    idx = content.find("'bidirectional_stddev_ps': 0")
    if idx >= 0:
        # Show exact start of line
        line_start = content.rfind('\n', 0, idx) + 1
        print(f"Indent spaces: {idx - line_start}")
        print(repr(content[line_start - 80: idx + 150]))
    sys.exit(1)

content = content.replace(OLD, NEW, 1)
open(path, 'w', encoding='utf-8').write(content)
print("[OK] Phase-2 Fix B applied successfully (stddev from sizes/iats).")
