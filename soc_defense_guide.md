# 🎓 دليل شرح تقنية SOC في مشروع التخرج — CyberIDPS

## أولاً: ما هو SOC؟

**SOC = Security Operations Center = مركز عمليات الأمن**

هو المكان (أو النظام) المسؤول عن:
1. **مراقبة** الشبكة والأنظمة على مدار الساعة
2. **اكتشاف** التهديدات والهجمات
3. **تحليل** مستوى الخطورة وتحديد الأولويات
4. **الاستجابة** التلقائية أو اليدوية للحوادث
5. **توثيق** كل حادثة للتحليل المستقبلي

> [!IMPORTANT]
> الفرق بين IDPS عادي و IDPS مع SOC: النظام العادي **يكشف فقط**. نظامك **يكشف + يحلل + يستجيب + يوثق + يتعلم** — وهذا هو الـ SOC.

---

## ثانياً: هل SOC مطبق فعلاً في نظامك؟ ✅ نعم!

### المكونات المطبقة في الكود:

### 1. 🏢 هيكل فريق SOC (`soc_manager.py`)

```
الملف: modules/soc_manager.py — class SOCManager
```

نظامك يحتوي على **3 مستويات من المحللين** (SOC Tiers):

| المستوى | الدور | المسؤوليات في النظام |
|---------|------|---------------------|
| **Tier 3** | SOC Manager | اتخاذ القرارات الحرجة، مراجعة التقارير، التنسيق |
| **Tier 2** | Advanced Security Analyst | تحليل التهديدات المتقدمة، التحقيق الجنائي الرقمي |
| **Tier 1** | Operations Monitor | مراقبة الـ Dashboard، فرز التنبيهات الأولية |

> **في الكود:** `self.team` في `SOCManager.__init__()` يعرّف كل دور ومسؤولياته

---

### 2. 🤖 قواعد SOAR التلقائية (`soar_rules`)

**SOAR = Security Orchestration, Automation and Response**

نظامك يطبق 5 قواعد أتمتة:

| # | القاعدة | الشرط | الإجراء التلقائي |
|---|---------|------|-----------------|
| 1 | Auto-Block Critical Threats | خطورة حرجة + ثقة > 90% | **حظر تلقائي** |
| 2 | Escalate High Severity | خطورة عالية + نوع SQLi/XSS | **تصعيد لمحلل متقدم** |
| 3 | Alert on Brute Force | هجوم Brute Force > 10 محاولات | **تنبيه + حظر** |
| 4 | Monitor Port Scans | فحص منافذ | **تسجيل ومراقبة** |
| 5 | Quarantine Malware | برمجية خبيثة + ثقة > 80% | **عزل + تنبيه** |

> **في الكود:** `handle_auto_block()` في `app.py` سطر 766 — ينفذ الحظر التلقائي SOAR

```python
# الكود الفعلي في نظامك:
def handle_auto_block(ip, severity, confidence, threat_id):
    if severity == 'critical' or (severity == 'high' and confidence > 80):
        # 1. حظر الـ IP تلقائياً
        # 2. تسجيل حادثة SOC
        # 3. تعيين للمدير (Tier 3)
```

---

### 3. 📋 سير عمل الاستجابة للحوادث (Incident Response Workflow)

```
Monitor → Detect → Analyze → Respond → Document
مراقبة ← اكتشاف ← تحليل ← استجابة ← توثيق
```

> **في الكود:** `self.workflow_stages` — 5 مراحل مرتبطة بالحوادث

---

### 4. 📊 لوحة SOC Dashboard

صفحة `/soc` تعرض:
- **عدد الحوادث النشطة** (من قاعدة البيانات)
- **الحوادث المحلولة اليوم**
- **متوسط وقت الاستجابة** (بالدقائق)
- **عدد عمليات الأتمتة SOAR**
- **جدول الحوادث مع حالتها** (Open → Investigating → Contained → Resolved → Closed)

---

### 5. ✅ إدارة الإنذارات الخاطئة (False Positive Management)

> هذه ميزة **متقدمة جداً** لا توجد في أنظمة الطلاب الآخرين!

```
الملف: app.py — api_soc_false_positive() سطر 919
```

عندما يضغط المحلل "False Positive" من صفحة SOC:
1. ✅ يغلق الحادثة
2. ✅ يفك الحظر عن الـ IP
3. ✅ يضيف الـ IP للـ Whitelist في الذاكرة (تأثير فوري)
4. ✅ يحفظ القرار في قاعدة البيانات (يبقى بعد إعادة التشغيل)

---

### 6. 🔄 التكامل بين SOC والمكونات الأخرى

```mermaid
graph TD
    A[WAF Middleware] -->|يكشف تهديد| B[Threat Engine]
    B -->|يسجل في DB| C[SOC Manager]
    C -->|severity=critical| D[SOAR: Auto-Block]
    C -->|severity=high| E[Escalate to Analyst]
    C -->|severity=medium| F[Monitor & Log]
    D -->|يسجل حادثة| G[SOC Dashboard]
    E -->|يسجل حادثة| G
    G -->|المحلل يراجع| H{قرار}
    H -->|تهديد حقيقي| I[إبقاء الحظر]
    H -->|إنذار خاطئ| J[False Positive → Whitelist]
```

---

## ثالثاً: كيف تتميز في المناقشة 🌟

### سيناريو العرض المقترح (5 دقائق):

#### الخطوة 1: افتح Terminal + Dashboard
```
"النظام يعمل الآن ويراقب الشبكة في الوقت الحقيقي"
```

#### الخطوة 2: نفّذ هجمة Hydra (Brute Force)
```bash
hydra -l admin -P /usr/share/wordlists/rockyou.txt -s 5000 192.168.1.120 http-post-form "/login:username=^USER^&password=^PASS^:Invalid" -t 16
```
ثم قل:
> "شوفوا — النظام كشف الهجمة بعد 5 محاولات فاشلة وحظر الـ IP تلقائياً. هذا SOAR Rule #3 — Auto Alert and Block on Brute Force."

#### الخطوة 3: افتح صفحة SOC
> "هنا مركز عمليات الأمن — SOC. نشوف:
> - الحادثة مسجلة تلقائياً
> - مصنفة حسب الخطورة
> - معينة للمحلل المناسب
> - حالتها 'Contained' لأن الحظر التلقائي نفّذ"

#### الخطوة 4: نفّذ هجمة Nikto (Web Vulnerability Scan)
```bash
nikto -h http://192.168.1.120:5000
```
> "الآن الـ WAF يكشف 800+ محاولة اختراق — SQL Injection, XSS, Command Injection, Path Traversal — وكلها محظورة 403"

#### الخطوة 5: اشرح Workflow
> "النظام يتبع سير عمل SOC الاحترافي:
> 1. **Monitor**: المراقبة المستمرة عبر Network Analyzer
> 2. **Detect**: الكشف عبر AI Models + WAF Rules
> 3. **Analyze**: التحليل التلقائي للخطورة والثقة
> 4. **Respond**: الاستجابة التلقائية (SOAR) أو التصعيد للمحلل
> 5. **Document**: التوثيق في قاعدة البيانات"

#### الخطوة 6: اعرض False Positive
> "لو كان إنذار خاطئ — المحلل يضغط False Positive — النظام يفك الحظر ويضيف الـ IP للقائمة البيضاء تلقائياً. وهذا القرار يُحفظ في قاعدة البيانات ويبقى حتى بعد إعادة تشغيل النظام."

---

## رابعاً: ما يميزك عن الطلاب الآخرين

| النقطة | الطلاب الآخرين | نظامك CyberIDPS |
|--------|---------------|-----------------|
| الكشف | قواعد بسيطة (if/else) | **AI Models** (Isolation Forest + XGBoost) |
| الاستجابة | يدوية فقط | **SOAR تلقائي** (حظر + تصعيد + تسجيل) |
| إدارة الحوادث | لا يوجد | **SOC Dashboard كامل** |
| False Positive | لا يوجد | **Whitelist ذكي + مستمر في DB** |
| فريق SOC | لا يوجد | **3 مستويات Tier 1/2/3** |
| سير العمل | لا يوجد | **5 مراحل Incident Response** |
| أنواع الهجمات | نوع أو نوعين | **7+ أنواع** (SQLi, XSS, Brute Force, Port Scan, DoS, Cmd Injection, Web Scan) |
| WAF | لا يوجد | **Layer 7 Web Application Firewall** |
| مراقبة الشبكة | لا يوجد | **Real-time Packet Capture** (Scapy) |

---

## خامساً: جمل مفتاحية للمناقشة

> [!TIP]
> استخدم هذه الجمل أثناء الشرح:

- "النظام يطبق مفهوم **SOC-as-Code** — مركز عمليات أمن مبرمج بالكامل"
- "القواعد الخمس لـ **SOAR** تعمل تلقائياً بدون تدخل بشري"
- "**Incident Response Workflow** يتبع معيار **NIST SP 800-61**"
- "النظام يتعلم من الأخطاء عبر **False Positive Feedback Loop**"
- "الحظر يعمل على **3 مستويات**: Application (WAF) → Network (Firewall) → OS (Windows Firewall)"
- "متوسط وقت الاستجابة يُحسب تلقائياً من قاعدة البيانات — **MTTD و MTTR**"

---

## سادساً: أسئلة متوقعة من اللجنة وإجاباتها

### س1: ما الفرق بين IDS و IDPS و SOC؟
> **IDS** = يكشف فقط (Intrusion Detection)
> **IDPS** = يكشف + يمنع (Intrusion Detection & Prevention)
> **SOC** = يكشف + يمنع + يدير + يحلل + يوثق + يتعلم
>
> نظامي يجمع الثلاثة في منصة واحدة.

### س2: كيف يعمل الحظر التلقائي SOAR؟
> عندما يكتشف النظام تهديد بخطورة **critical** وثقة أكثر من **90%**، يُنفذ الحظر تلقائياً عبر دالة `handle_auto_block()` — يحظر الـ IP، يسجل حادثة SOC، ويعيّنها للمدير.

### س3: ما هو False Positive وكيف يتعامل معه نظامك؟
> False Positive = إنذار خاطئ (تصنيف حركة مرور شرعية كهجمة).
> النظام يسمح للمحلل بتصنيف الحادثة كـ False Positive — فيفك الحظر ويضيف الـ IP للقائمة البيضاء. والقرار يُحفظ في قاعدة البيانات ويبقى بعد إعادة التشغيل.

### س4: ما أنواع الهجمات التي يكشفها النظام؟
> 1. SQL Injection
> 2. XSS (Cross-Site Scripting)
> 3. Command Injection / Path Traversal
> 4. Brute Force
> 5. Port Scanning
> 6. DoS/DDoS
> 7. Web Vulnerability Scanning
> 8. التهديدات المكتشفة بالذكاء الاصطناعي (Anomaly Detection)

### س5: ما النماذج الذكية المستخدمة؟
> - **Isolation Forest**: للكشف عن الأنماط الشاذة (Anomaly Detection)
> - **XGBoost**: للتصنيف الدقيق لنوع الهجمة
> - تم تدريبهم على مجموعة بيانات **CICIDS2017**
