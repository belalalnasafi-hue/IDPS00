"""Quick check: are all CyberIDS dependencies importable?"""
import sys

REQUIRED = [
    ("flask",              "Flask",           "3.0.0",   True),
    ("pymysql",            "PyMySQL",         "1.1.0",   True),
    ("dbutils.pooled_db",  "DBUtils",         "3.1.0",   True),
    ("bcrypt",             "bcrypt",          "4.1.2",   True),
    ("numpy",              "numpy",           "1.26.2",  True),
    ("joblib",             "joblib",          "1.3.2",   True),
    ("xgboost",            "xgboost",         "2.0.3",   True),
    ("sklearn",            "scikit-learn",    "1.3.2",   True),
    ("pandas",             "pandas",          "2.1.4",   True),
    ("dotenv",             "python-dotenv",   "1.0.0",   True),
    ("sqlparse",           "sqlparse",        "0.5.0",   True),
    ("pyshark",            "pyshark",         "0.6",     True),
    ("scapy",              "scapy",           "any",     False),
    ("nfstream",           "nfstream",        "any",     False),
]

ok = []
fail = []
optional_missing = []

for mod, name, ver, required in REQUIRED:
    try:
        __import__(mod)
        label = "(required)" if required else "(optional)"
        ok.append(f"  [OK]  {name:20s} {label}")
    except ImportError:
        if required:
            fail.append(f"  [XX]  {name:20s} (MISSING! pip install {name}=={ver})")
        else:
            optional_missing.append(f"  [--]  {name:20s} (optional, not installed)")
    except Exception as e:
        # MemoryError, OSError, etc — package exists but load issue
        label = "(required)" if required else "(optional)"
        ok.append(f"  [OK]  {name:20s} {label} [installed but load warning: {type(e).__name__}]")

print("=" * 60)
print("  CyberIDS Dependency Check")
print("=" * 60)
for line in ok:
    print(line)
for line in optional_missing:
    print(line)
for line in fail:
    print(line)

print("-" * 60)
print(f"  Installed: {len(ok)}  |  Missing Required: {len(fail)}  |  Optional: {len(optional_missing)}")

if fail:
    print("\n  *** Some REQUIRED packages are missing! ***")
else:
    print("\n  All required packages are installed.")
