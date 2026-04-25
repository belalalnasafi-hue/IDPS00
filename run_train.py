import sys, os

# Force ASCII output
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='ascii', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='ascii', errors='replace')

# Set working directory
base_dir = r"c:\Users\pc\Desktop\IDPS\jules_session_13275962769494534305_ids-analysis-report-13275962769494534305 (1)"
models_dir = os.path.join(base_dir, "models")
os.chdir(base_dir)
sys.path.insert(0, models_dir)

print(f"Models dir: {models_dir}")

from train_models import main
main()

# Verify
for f in ['isolation_forest.pkl', 'xgboost_model.pkl', 'scaler.pkl']:
    path = os.path.join(models_dir, f)
    if os.path.exists(path):
        mtime = os.path.getmtime(path)
        from datetime import datetime
        t = datetime.fromtimestamp(mtime).strftime('%H:%M:%S')
        size = os.path.getsize(path)
        print(f"  [OK] {f}: {size:,} bytes (modified: {t})")
    else:
        print(f"  [MISSING] {f}")
