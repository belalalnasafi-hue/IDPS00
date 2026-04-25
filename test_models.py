import joblib
import numpy as np

with open('test_results.txt', 'w') as f:
    try:
        iso = joblib.load('models/isolation_forest.pkl')
        xgb_m = joblib.load('models/xgboost_model.pkl')
        scaler = joblib.load('models/scaler.pkl')
        f.write(f"Models loaded OK\n")
        f.write(f"Scaler features: {scaler.n_features_in_}\n")
        f.write(f"XGB classes: {xgb_m.n_classes_}\n")

        NAMES = ['DoS/DDoS', 'Port Scan', 'Brute Force', 'Malware', 'Normal']

        # Normal HTTPS
        normal = np.array([[5000,50,200000,5000,195000,4000,500,1500,40,100,50,1,0,2,20,30,50000,443,6,0.026]])
        scaled_n = scaler.transform(normal)
        pred_n = iso.predict(scaled_n)
        pred_xgb = xgb_m.predict(normal)
        proba = xgb_m.predict_proba(normal)
        f.write(f"\nNormal HTTPS: IF={'Normal' if pred_n[0]==1 else 'ANOMALY'}, XGB={NAMES[int(pred_xgb[0])]} ({max(proba[0])*100:.1f}%)\n")

        # DoS
        dos = np.array([[500,5000,300000,290000,10000,60,3,80,40,0.1,0.05,4500,5,0,0,2,40000,80,6,29.0]])
        scaled_d = scaler.transform(dos)
        pred_d = iso.predict(scaled_d)
        pred_xgb_d = xgb_m.predict(dos)
        proba_d = xgb_m.predict_proba(dos)
        f.write(f"DoS attack:   IF={'Normal' if pred_d[0]==1 else 'ANOMALY'}, XGB={NAMES[int(pred_xgb_d[0])]} ({max(proba_d[0])*100:.1f}%)\n")

        # Port Scan
        scan = np.array([[20,2,100,60,40,50,5,60,40,20,5,1,1,0,0,0,45000,22,6,1.5]])
        scaled_s = scaler.transform(scan)
        pred_s = iso.predict(scaled_s)
        pred_xgb_s = xgb_m.predict(scan)
        proba_s = xgb_m.predict_proba(scan)
        f.write(f"Port Scan:    IF={'Normal' if pred_s[0]==1 else 'ANOMALY'}, XGB={NAMES[int(pred_xgb_s[0])]} ({max(proba_s[0])*100:.1f}%)\n")

        # Brute Force SSH
        brute = np.array([[800,8,1200,700,500,150,40,300,50,100,30,1,1,0,2,3,45000,22,6,1.4]])
        scaled_b = scaler.transform(brute)
        pred_b = iso.predict(scaled_b)
        pred_xgb_b = xgb_m.predict(brute)
        proba_b = xgb_m.predict_proba(brute)
        f.write(f"Brute Force:  IF={'Normal' if pred_b[0]==1 else 'ANOMALY'}, XGB={NAMES[int(pred_xgb_b[0])]} ({max(proba_b[0])*100:.1f}%)\n")

        # Malware C2
        malware = np.array([[30000,15,3000,1500,1500,200,60,500,80,2000,500,1,0,1,3,5,45000,4444,6,1.0]])
        scaled_m = scaler.transform(malware)
        pred_m = iso.predict(scaled_m)
        pred_xgb_m = xgb_m.predict(malware)
        proba_m = xgb_m.predict_proba(malware)
        f.write(f"Malware C2:   IF={'Normal' if pred_m[0]==1 else 'ANOMALY'}, XGB={NAMES[int(pred_xgb_m[0])]} ({max(proba_m[0])*100:.1f}%)\n")

        # DNS (should be Normal)
        dns = np.array([[50,3,300,80,220,100,20,200,50,25,5,0,0,0,0,0,55000,53,17,0.36]])
        scaled_dns = scaler.transform(dns)
        pred_dns = iso.predict(scaled_dns)
        pred_xgb_dns = xgb_m.predict(dns)
        proba_dns = xgb_m.predict_proba(dns)
        f.write(f"DNS (normal): IF={'Normal' if pred_dns[0]==1 else 'ANOMALY'}, XGB={NAMES[int(pred_xgb_dns[0])]} ({max(proba_dns[0])*100:.1f}%)\n")

        f.write(f"\nAll tests complete!\n")
    except Exception as e:
        f.write(f"ERROR: {e}\n")
        import traceback
        f.write(traceback.format_exc())
