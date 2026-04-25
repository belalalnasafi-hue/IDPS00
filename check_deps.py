import sys

output_file = r"c:\Users\pc\Desktop\IDPS\jules_session_13275962769494534305_ids-analysis-report-13275962769494534305 (1)\dep_results.txt"

lines = []
lines.append(f"Python: {sys.version}")

try:
    from nfstream import NFStreamer
    lines.append("NFStream: AVAILABLE")
except ImportError as e:
    lines.append(f"NFStream: NOT available - {e}")

try:
    import pyshark
    lines.append("PyShark: AVAILABLE")
except ImportError as e:
    lines.append(f"PyShark: NOT available - {e}")

import subprocess, os
tshark = r"C:\Program Files\Wireshark\tshark.exe"
if os.path.exists(tshark):
    lines.append("Wireshark tshark: FOUND")
    result = subprocess.run([tshark, "-D"], capture_output=True, text=True)
    lines.append("Interfaces:")
    lines.append(result.stdout)
    if result.stderr:
        lines.append(f"Errors: {result.stderr}")
else:
    lines.append("Wireshark tshark: NOT found at expected path")
    try:
        result = subprocess.run(["tshark", "-D"], capture_output=True, text=True)
        lines.append("tshark found in PATH:")
        lines.append(result.stdout)
    except FileNotFoundError:
        lines.append("tshark NOT found in PATH either")

# Also check Npcap
npcap_path = r"C:\Windows\System32\Npcap"
if os.path.exists(npcap_path):
    lines.append("Npcap: FOUND")
else:
    lines.append("Npcap: NOT found")

with open(output_file, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print("Done - check dep_results.txt")
