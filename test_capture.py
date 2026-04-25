"""Test which capture engine actually works on this system."""
import sys
import os
import time

output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capture_test.txt')
lines = []

# 1. Test NFStream
lines.append("=== NFStream Test ===")
try:
    from nfstream import NFStreamer
    lines.append("NFStream imported OK")
    
    # Try to detect interface
    import subprocess
    tshark = r"C:\Program Files\Wireshark\tshark.exe"
    result = subprocess.run([tshark, "-D"], capture_output=True, text=True)
    
    wifi_iface = None
    first_iface = None
    for line in result.stdout.splitlines():
        # Format: "5. \Device\NPF_{...} (شبكة Wi-Fi)"
        # Need to extract the device path
        stripped = line.strip()
        if not stripped:
            continue
        # Split on first dot+space: "5. rest..."
        dot_pos = stripped.find('. ')
        if dot_pos < 0:
            continue
        rest = stripped[dot_pos + 2:]
        # rest is like: "\Device\NPF_{...} (description)"
        paren_pos = rest.find(' (')
        if paren_pos > 0:
            device_path = rest[:paren_pos].strip()
            desc = rest[paren_pos:].lower()
        else:
            device_path = rest.strip()
            desc = ""
        
        lines.append(f"  Found: {device_path} -> {desc}")
        
        if 'loopback' in desc or 'vmware' in desc or 'virtualbox' in desc or 'bluetooth' in desc or 'usbpcap' in desc.lower() or 'etw' in desc.lower():
            continue
        
        if first_iface is None:
            first_iface = device_path
        
        if 'wi-fi' in desc or 'wifi' in desc or 'wireless' in desc:
            wifi_iface = device_path
    
    chosen = wifi_iface or first_iface
    lines.append(f"  Wi-Fi interface: {wifi_iface}")
    lines.append(f"  First interface: {first_iface}")
    lines.append(f"  Chosen: {chosen}")
    
    # Try a quick NFStream capture
    lines.append(f"  Attempting NFStream capture on: {chosen}")
    try:
        streamer = NFStreamer(
            source=chosen,
            idle_timeout=5,
            active_timeout=10,
        )
        count = 0
        start = time.time()
        for flow in streamer:
            count += 1
            lines.append(f"  Flow #{count}: {flow.src_ip}:{flow.src_port} -> {flow.dst_ip}:{flow.dst_port} ({flow.application_name}) pkts={flow.bidirectional_packets}")
            if count >= 3 or (time.time() - start) > 15:
                break
        lines.append(f"  NFStream captured {count} flows in {time.time()-start:.1f}s")
        if count == 0:
            lines.append("  NFStream: NO FLOWS CAPTURED!")
    except Exception as e:
        lines.append(f"  NFStream capture FAILED: {e}")
        import traceback
        lines.append(traceback.format_exc())

except ImportError as e:
    lines.append(f"NFStream NOT available: {e}")
except Exception as e:
    lines.append(f"NFStream test error: {e}")
    import traceback
    lines.append(traceback.format_exc())

# 2. Test PyShark briefly
lines.append("")
lines.append("=== PyShark Test ===")
try:
    import pyshark
    lines.append("PyShark imported OK")
    
    import asyncio
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    chosen_pyshark = wifi_iface or first_iface or 'Wi-Fi'
    lines.append(f"  Attempting PyShark capture on: {chosen_pyshark}")
    
    capture = pyshark.LiveCapture(interface=chosen_pyshark)
    count = 0
    start = time.time()
    try:
        for pkt in capture.sniff_continuously():
            count += 1
            if hasattr(pkt, 'ip'):
                lines.append(f"  Packet #{count}: {pkt.ip.src} -> {pkt.ip.dst} len={pkt.length}")
            else:
                lines.append(f"  Packet #{count}: non-IP, len={pkt.length}")
            if count >= 3 or (time.time() - start) > 10:
                break
    except Exception as e2:
        lines.append(f"  PyShark sniff error: {e2}")
    finally:
        if hasattr(capture, 'close'):
            capture.close()
    
    lines.append(f"  PyShark captured {count} packets in {time.time()-start:.1f}s")
    
except ImportError as e:
    lines.append(f"PyShark NOT available: {e}")
except Exception as e:
    lines.append(f"PyShark test error: {e}")
    import traceback
    lines.append(traceback.format_exc())

with open(output_file, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f"Results written to {output_file}")
