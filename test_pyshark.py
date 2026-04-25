import pyshark
import sys
import asyncio

def test_pyshark(interface):
    print(f"Testing PyShark on interface: {interface}")
    try:
        # PyShark uses asyncio. Child threads do not have an event loop by default.
        if sys.platform == 'win32':
             asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        capture = pyshark.LiveCapture(interface=interface)
        print("Listening for 5 packets...")
        
        packet_count = 0
        for packet in capture.sniff_continuously(packet_count=5):
            print(f"Packet Captured -> Protocol: {packet.transport_layer}, IP Src: {packet.ip.src if hasattr(packet, 'ip') else 'Unknown'}")
            packet_count += 1
            if packet_count >= 5:
                break
                
        print("Capture successful!")
    except Exception as e:
        print(f"Error during capture: {e}")

if __name__ == "__main__":
    iface = sys.argv[1] if len(sys.argv) > 1 else 'Wi-Fi'
    test_pyshark(iface)
