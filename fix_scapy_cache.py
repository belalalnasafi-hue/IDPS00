"""
Fix Scapy import with pathlib.Path.exists monkeypatch to handle PermissionError on Windows.
This allows Scapy to import successfully even when .cache/scapy has locked permissions.
"""
import os

path = os.path.join(os.path.dirname(__file__), 'modules', 'network_analyzer.py')
content = open(path, encoding='utf-8').read()

OLD = (
    "try:\n"
    "    # Fix Windows permission error on Scapy cache.\n"
    "    # Redirect scapy cache to a temp dir we control before importing.\n"
    "    import os as _os, tempfile as _tmp\n"
    "    _scapy_cache = _os.path.join(_tmp.gettempdir(), 'scapy_cache_ids')\n"
    "    _os.makedirs(_scapy_cache, exist_ok=True)\n"
    "    _os.environ.setdefault('SCAPY_CACHE_DIR', _scapy_cache)\n"
    "    # Also patch scapy's conf before full import\n"
    "    import scapy.config as _scapy_cfg\n"
    "    _scapy_cfg.conf.cache_dir = _scapy_cache\n"
    "    del _os, _tmp, _scapy_cfg, _scapy_cache\n"
    "    from scapy.layers.inet import IP, TCP, UDP, ICMP\n"
    "    from scapy.sendrecv import AsyncSniffer\n"
    "    SCAPY_AVAILABLE = True\n"
    "except (ImportError, PermissionError, OSError):\n"
    "    SCAPY_AVAILABLE = False\n"
)

NEW = (
    "try:\n"
    "    # Phase-3: Import Scapy with pathlib monkeypatch to bypass Windows cache PermissionError.\n"
    "    # The .cache/scapy directory may have locked ACLs when first created as Admin.\n"
    "    from pathlib import Path as _Path\n"
    "    _orig_exists = _Path.exists\n"
    "    def _safe_exists(self, **kw):\n"
    "        try:\n"
    "            return _orig_exists(self, **kw)\n"
    "        except (PermissionError, OSError):\n"
    "            return False\n"
    "    _Path.exists = _safe_exists\n"
    "    try:\n"
    "        from scapy.layers.inet import IP as _ScapyIP, TCP as _ScapyTCP\n"
    "        from scapy.layers.inet import UDP as _ScapyUDP, ICMP as _ScapyICMP\n"
    "        from scapy.sendrecv import AsyncSniffer as _ScapyAsyncSniffer\n"
    "        IP, TCP, UDP, ICMP, AsyncSniffer = _ScapyIP, _ScapyTCP, _ScapyUDP, _ScapyICMP, _ScapyAsyncSniffer\n"
    "        SCAPY_AVAILABLE = True\n"
    "    finally:\n"
    "        _Path.exists = _orig_exists   # Always restore\n"
    "    del _Path, _orig_exists, _safe_exists\n"
    "    del _ScapyIP, _ScapyTCP, _ScapyUDP, _ScapyICMP, _ScapyAsyncSniffer\n"
    "except (ImportError, Exception):\n"
    "    SCAPY_AVAILABLE = False\n"
)

if OLD not in content:
    print("[ERROR] Old import block not found.")
    import sys; sys.exit(1)

content = content.replace(OLD, NEW, 1)
open(path, 'w', encoding='utf-8').write(content)
print("[OK] Scapy monkeypatch import applied")
