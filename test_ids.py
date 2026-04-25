import requests
import json
import time

BASE_URL = 'http://localhost:5000'
s = requests.Session()

print("=============================================")
print("  🚀 بدء اختبار نظام كشف التسلل (IDS Test) ")
print("=============================================")

# 1. تسجيل الدخول
print("\n[1] تسجيل الدخول (Login)......")
try:
    res = s.post(f'{BASE_URL}/login', data={'username': 'admin', 'password': 'admin123'})
    
    # Check if login was successful (should redirect or return 200 with dashboard on success)
    if 'logout' in res.text.lower() or 'dashboard' in res.url:
        print("✅ تم تسجيل الدخول بنجاح")
    else:
        print("❌ فشل تسجيل الدخول، لنجرب حساب belal...")
        res = s.post(f'{BASE_URL}/login', data={'username': 'belal', 'password': 'belal123'})
        if 'logout' in res.text.lower() or 'dashboard' in res.url:
             print("✅ تم تسجيل الدخول بحساب belal")
        else:
             print("❌ فشل تسجيل الدخول بجميع الحسابات! تأكد من أن السيرفر يعمل وقاعدة البيانات صحيحة.")
             exit(1)
except Exception as e:
    print(f"❌ لا يمكن الاتصال بالسيرفر: {e}")
    exit(1)

# 2. اختبار SQL Injection
print("\n[2] إرسال هجوم SQL Injection...")
try:
    sql_res = s.post(f'{BASE_URL}/api/analyze_payload', json={'payload': "' OR 1=1 --"})
    data = sql_res.json()
    if data.get('is_malicious'):
        print(f"✅ تم اكتشاف الهجوم! نوعه: {data.get('payload_type')} - الخطورة: {data.get('risk_score')}")
    else:
        print("❌ لم يتم اكتشاف الهجوم.")
except Exception as e:
    print(f"خطأ: {e}")

# 3. اختبار XSS
print("\n[3] إرسال هجوم XSS (Cross-Site Scripting)...")
try:
    xss_res = s.post(f'{BASE_URL}/api/analyze_payload', json={'payload': "<script>alert('Test Attack')</script>"})
    data = xss_res.json()
    if data.get('is_malicious'):
        print(f"✅ تم اكتشاف الهجوم! نوعه: {data.get('payload_type')} - الخطورة: {data.get('risk_score')}")
    else:
        print("❌ لم يتم اكتشاف الهجوم.")
except Exception as e:
    print(f"خطأ: {e}")

# 4. اختبار التصيد (Phishing URLs)
print("\n[4] إرسال رابط تصيد احتيالي (Phishing)...")
try:
    url_res = s.post(f'{BASE_URL}/api/analyze_url', json={'url': "http://secure-paypal-login-update.com/auth"})
    data = url_res.json()
    if data.get('is_phishing'):
        print(f"✅ تم اكتشاف الرابط الخبيث! الخطورة: {data.get('risk_score')}")
    else:
        print("❌ لم يتم اكتشاف الرابط.")
except Exception as e:
    print(f"خطأ: {e}")

# 5. تشغيل المحاكي لإنشاء هجمات شبكة (DDoS / Port Scan) للذكاء الاصطناعي
print("\n[5] بدء محاكي الشبكة للذكاء الاصطناعي (Network AI Monitoring)...")
try:
    mon_res = s.post(f'{BASE_URL}/api/start_monitoring')
    print("✅ " + str(mon_res.json().get('message', 'تم التشغيل')))
    
    print("\n⏳ ننتظر 5 ثواني لجمع بيانات الشبكة...")
    time.sleep(5)
    
    # 6. جلب إحصائيات الشبكة للتأكد من المحاكي
    stats_res = s.get(f'{BASE_URL}/api/stats')
    stats = stats_res.json()
    print("📊 إحصائيات الشبكة الحالية:")
    print(f"   - إجمالي الحزم: {stats.get('stats', {}).get('total_packets')}")
    print(f"   - الحزم المشبوهة: {stats.get('stats', {}).get('suspicious_count')}")
    print(f"   - تنبيهات نشطة من النماذج: {stats.get('active_alerts', {}).get('count')}")
    
except Exception as e:
    print(f"خطأ: {e}")

print("\n=============================================")
print("🎉 انتهى الاختبار. جميع ההجمات يجب أن تظهر الآن في لوحة التحكم (التنبيهات/التهديدات).")
print("=============================================")
