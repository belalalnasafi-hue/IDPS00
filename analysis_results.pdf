# تحليل شامل لنظام CyberIDS
## نظام ذكي للكشف المبكر عن الهجمات السيبرانية

---

## 1. نظرة عامة على المشروع

| العنصر | التفاصيل |
|--------|----------|
| **الاسم** | CyberIDS — AI-Powered Intrusion Detection & Response System |
| **النوع** | نظام كشف ومنع التسلل (IDPS) مدعوم بالذكاء الاصطناعي |
| **الإطار** | Flask (Python) — تطبيق ويب |
| **قاعدة البيانات** | MySQL (InnoDB) عبر PyMySQL + Connection Pooling |
| **نماذج AI** | Isolation Forest + XGBoost (مُدرّبة على CICIDS2017 + CSE-CIC-IDS2018) |
| **حجم الكود** | ~3,500 سطر Python + ~62K CSS + ~38K JavaScript |

---

## 2. البنية المعمارية (Architecture)

```mermaid
graph TB
    subgraph "Frontend — Dashboard"
        A[templates/] --> A1[login.html]
        A --> A2[dashboard.html]
        A --> A3[threats.html]
        A --> A4[analysis.html]
        A --> A5[network_monitor.html]
        A --> A6[soc.html]
        A --> A7[reports.html]
    end

    subgraph "Backend — Flask App (app.py)"
        B[WAF Layer-7 Middleware]
        C[Routes & API Endpoints]
        D[Auth System — bcrypt + sessions]
        E[SOAR Auto-Block Engine]
    end

    subgraph "Detection Modules"
        F1[PayloadAnalyzer — Layer 1]
        F2[NetworkAnalyzer — Layer 2]
        F3[FileAnalyzer]
        F4[LinkAnalyzer]
        F5[SOCManager]
    end

    subgraph "AI Models"
        G1[Isolation Forest — Anomaly Detection]
        G2[XGBoost — 5-Class Classifier]
        G3[StandardScaler]
    end

    subgraph "Capture Engines"
        H1[Scapy — Primary < 10ms]
        H2[PyShark — Fallback]
        H3[NFStream — DPI Engine]
    end

    C --> F1 & F2 & F3 & F4 & F5
    F2 --> G1 & G2
    F2 --> H1 & H2 & H3
    B --> F1
    E --> D
```

---

## 3. طبقات الكشف (Detection Layers)

النظام يعمل بنظام **3 طبقات متكاملة**:

### Layer 1 — WAF + Payload Analysis (القواعد)
| الهجوم | عدد الأنماط | المصدر |
|--------|-------------|--------|
| SQL Injection | 35+ regex + AST (sqlparse) | `payload_analyzer.py` |
| XSS | 30+ regex (DOM, SVG, Template) | `payload_analyzer.py` |
| Command Injection | 22+ regex (Linux + Windows) | `payload_analyzer.py` |
| Web Scanner/Path Traversal | 17+ regex | `payload_analyzer.py` |

> [!TIP]
> يستخدم WAF Middleware على **كل request** قبل الوصول للـ route. يحلل URL + Body مع فك التشفير (URL decode). يحتوي على حماية ذكية لصفحة `/login` تميز بين تسجيل الدخول الحقيقي وهجمات sqlmap.

### Layer 2 — AI Flow-Based Detection (الذكاء الاصطناعي)
| المكون | الوصف |
|--------|-------|
| **Isolation Forest** | كشف الشذوذ — مُدرّب على 100K flow عادي (contamination=0.001) |
| **XGBoost** | تصنيف 5 فئات: DoS/DDoS, Port Scan, Brute Force, Malware, Normal |
| **20 Flow Features** | مستخرجة من بيانات CICIDS2017 + CSE-CIC-IDS2018 |

**الفئات والعتبات (Per-Threat Confidence Thresholds):**

| الهجوم | العتبة | السبب |
|--------|--------|-------|
| DoS/DDoS | 80% + حد أدنى 10 حزم | تجنب false positives من SYN عادي |
| Port Scan | 68% | كشف مبكر للاستطلاع |
| Brute Force | 75% | عتبة معتدلة |
| Malware | 78% | تأثير عالي |
| Unknown | 82% | تهديدات غير مصنفة |
| تطبيقات موثوقة | 88% | عتبة مرتفعة لتطبيقات DPI المعروفة |

### Layer 3 — Rate-Based Detection (الكشف بالمعدل)
| الكاشف | الآلية |
|--------|--------|
| **Port Scan Detector** | يتتبع عدد المنافذ المختلفة لكل IP خلال 30 ثانية (≥3 = medium, ≥15 = high) |
| **SYN Flood Detector** | يحصي حزم SYN لكل (src,dst) خلال 5 ثوان (≥200 = high, ≥1000 = critical) |

> [!IMPORTANT]
> الكاشفان يعملان على **مستوى الحزمة** (per-packet) وليس per-flow، مما يتيح كشف هجمات hping3 --flood التي تُنشئ flow مختلف لكل حزمة.

---

## 4. محركات التقاط الحزم (Capture Engines)

| المحرك | الأولوية | زمن الاستجابة | المنصة |
|--------|----------|---------------|--------|
| **Scapy AsyncSniffer** | 1 (الأساسي) | < 10ms | Windows/Linux |
| **PyShark LiveCapture** | 2 (احتياطي) | 200-2000ms | Windows/Linux |
| **NFStream DPI** | 3 | متغير | Linux/macOS |
| **Simulation Mode** | تجريبي | N/A | الكل |

> كل محرك يُجمّع الحزم في **Flows** ثم يُمررها لنماذج AI. التجميع يتم بعد 3 ثوانٍ أو 10 حزم (أيهما أسبق).

---

## 5. قاعدة البيانات (Database Schema)

```mermaid
erDiagram
    users ||--o{ sessions : "has"
    users {
        int id PK
        varchar username
        varchar password_hash
        enum role
    }
    attack_types ||--o{ threats : "classifies"
    attack_types {
        int id PK
        varchar name_en
        varchar name_ar
        enum severity
    }
    threats ||--o{ blocked_ips : "triggers"
    threats ||--o{ soc_incidents : "creates"
    threats {
        int id PK
        varchar source_ip
        enum severity
        decimal confidence
        enum detected_by
        enum status
    }
    blocked_ips {
        int id PK
        varchar ip_address
        datetime expires_at
    }
    soc_incidents {
        int id PK
        varchar incident_title
        enum status
        enum assigned_role
    }
    payload_logs {
        int id PK
        enum payload_type
        decimal risk_score
    }
    file_scans {
        int id PK
        varchar filename
        decimal risk_score
    }
    link_scans {
        int id PK
        text url
        decimal risk_score
    }
    network_monitor_logs {
        int id PK
        varchar source_ip
        varchar threat_type
    }
```

**11 جدول إجمالاً** — مع فهارس محسّنة على `source_ip`, `severity`, `status`, `created_at`.

---

## 6. واجهة المستخدم (Frontend)

| الصفحة | الوظيفة |
|--------|---------|
| `login.html` | تسجيل دخول مع CSRF protection |
| `dashboard.html` | لوحة تحكم رئيسية — إحصائيات + تهديدات حديثة + توزيع الهجمات |
| `threats.html` | قائمة التهديدات مع فلترة بالخطورة والحالة |
| `analysis.html` | تحليل يدوي — Payload + URL + File upload |
| `network_monitor.html` | مراقبة الشبكة الحية — بدء/إيقاف + Top Talkers + Bandwidth |
| `soc.html` | مركز عمليات الأمن — فريق SOC + قواعد SOAR + حوادث |
| `reports.html` | تقارير — إحصائيات يومية + Top IPs |

**الأصول:**
- CSS واحد (`style.css` — 62KB) — تصميم متكامل
- 3 ملفات JavaScript: `main.js` (عام), `charts.js` (رسوم بيانية), `network_monitor.js` (مراقبة حية)

---

## 7. ميزات أمنية (Security Features)

| الميزة | التفاصيل |
|--------|----------|
| **CSRF Protection** | Token-based على كل form |
| **bcrypt Password Hashing** | تشفير كلمات المرور |
| **Session Management** | Flask sessions مع timeout (1 ساعة) |
| **WAF Layer-7** | جدار حماية تطبيقات ويب مدمج |
| **OS-Level Firewall Block** | حظر IP عبر `netsh` (Windows) / `iptables` (Linux) |
| **IP Validation** | فحص صيغة IP لمنع Command Injection في أوامر الفايروول |
| **Rate Limiting** | كشف ومنع SYN Flood + Port Scan |
| **Auto-Block SOAR** | حظر تلقائي للتهديدات الحرجة (confidence ≥ 90%) |
| **SOC Whitelist** | إمكانية تصنيف تنبيه كـ False Positive (يُحفظ في DB) |

---

## 8. نماذج الذكاء الاصطناعي (AI Models)

| النموذج | الحجم | التدريب |
|---------|-------|---------|
| `isolation_forest.pkl` | ~50 MB | 100K عينة عادية، contamination=0.001 |
| `xgboost_model.pkl` | ~17 MB | 500 شجرة، عمق 10، 5 فئات |
| `scaler.pkl` | ~1 KB | StandardScaler لتوحيد المعالم |

**بيانات التدريب:**
- **CICIDS2017**: ~884 MB, 8 ملفات CSV
- **CSE-CIC-IDS2018**: ~6.9 GB, 10 ملفات CSV

**الـ 20 Feature المستخدمة:**

| # | Feature | الوصف |
|---|---------|-------|
| 1 | bidirectional_duration_ms | مدة التدفق (مللي ثانية) |
| 2 | bidirectional_packets | عدد الحزم الإجمالي |
| 3 | bidirectional_bytes | حجم البايتات الإجمالي |
| 4 | src2dst_bytes | بايتات من المصدر للوجهة |
| 5 | dst2src_bytes | بايتات من الوجهة للمصدر |
| 6 | bidirectional_mean_ps | متوسط حجم الحزمة |
| 7 | bidirectional_stddev_ps | الانحراف المعياري لحجم الحزمة |
| 8 | bidirectional_max_ps | أكبر حجم حزمة |
| 9 | bidirectional_min_ps | أصغر حجم حزمة |
| 10 | bidirectional_mean_piat_ms | متوسط الفاصل بين الحزم |
| 11 | bidirectional_stddev_piat_ms | الانحراف المعياري للفاصل |
| 12 | bidirectional_syn_packets | عدد حزم SYN |
| 13 | bidirectional_rst_packets | عدد حزم RST |
| 14 | bidirectional_fin_packets | عدد حزم FIN |
| 15 | bidirectional_psh_packets | عدد حزم PSH |
| 16 | bidirectional_ack_packets | عدد حزم ACK |
| 17 | syn_ratio | نسبة SYN للإجمالي (0-1) |
| 18 | dst_port | منفذ الوجهة |
| 19 | protocol | البروتوكول (TCP=6, UDP=17) |
| 20 | bytes_ratio | نسبة بايتات المصدر/الوجهة |

---

## 9. مركز عمليات الأمن (SOC)

**هيكل الفريق الافتراضي:**

| الدور | المهام |
|-------|--------|
| **SOC Manager** | إدارة العمليات + قرارات حرجة |
| **Advanced Analyst** | تحليل تهديدات متقدم + تحليل برمجيات خبيثة |
| **Operations Monitor** | مراقبة اللوحة + فرز التنبيهات الأولي |

**5 قواعد SOAR Automation:**
1. حظر تلقائي للتهديدات الحرجة (confidence > 90%)
2. تصعيد التهديدات العالية (SQLi, XSS)
3. تنبيه وحظر عند Brute Force (> 10 محاولات)
4. مراقبة Port Scans
5. عزل البرمجيات الخبيثة (confidence > 80%)

---

## 10. الـ API Endpoints

| Endpoint | Method | الوظيفة |
|----------|--------|---------|
| `/api/start_monitoring` | POST | بدء مراقبة الشبكة |
| `/api/stop_monitoring` | POST | إيقاف المراقبة |
| `/api/stats` | GET | إحصائيات لحظية |
| `/api/alerts` | GET | التنبيهات النشطة |
| `/api/analyze_payload` | POST | تحليل payload يدوي |
| `/api/analyze_url` | POST | تحليل رابط |
| `/api/analyze_file` | POST | تحليل ملف |
| `/api/block_ip` | POST | حظر IP يدوي |
| `/api/unblock_ip` | POST | رفع الحظر |
| `/api/clear_threats` | POST | مسح سجل التهديدات |
| `/api/soc/false_positive` | POST | تصنيف كـ False Positive |
| `/api/network_monitor/stats` | GET | إحصائيات مراقب الشبكة |
| `/api/network_monitor/events` | GET | أحداث الكشف |
| `/api/threat_details/<id>` | GET | تفاصيل تهديد محدد |

---

## 11. DPI Whitelist (التطبيقات الموثوقة)

النظام يتعرف على **50+ تطبيق موثوق** عبر NFStream DPI:
- **Google**: YouTube, Gmail, Drive, Maps, Docs
- **Microsoft**: 365, Teams, OneDrive, Outlook
- **Social**: Facebook, Instagram, Twitter, WhatsApp, Telegram
- **Entertainment**: Netflix, Spotify, Twitch, Disney
- **Productivity**: Slack, Zoom, Discord, GitHub
- **Cloud/CDN**: AWS, Cloudflare, Azure, Akamai
- **System**: DNS, NTP, DHCP, MDNS, SSDP

> [!NOTE]
> التطبيقات الموثوقة **لا تُستثنى بالكامل** — بل تُرفع عتبة الثقة المطلوبة إلى 88% بدلاً من تجاهلها، مما يتيح كشف DNS Tunneling و HTTPS C2 حتى على التطبيقات المعروفة.

---

## 12. الإصلاحات المُطبّقة (Applied Fixes)

| # | الإصلاح | التفاصيل |
|---|---------|----------|
| Fix #1 | عتبات ثقة مخصصة لكل نوع تهديد | بدلاً من عتبة ثابتة 97% |
| Fix #2 | DPI Whitelist بعتبة مرتفعة | بدلاً من تجاهل كامل |
| Fix #3 | تحليل سلوكي على المنافذ الآمنة | كشف Slowloris, SYN Flood, DNS Tunneling |
| Fix #5 | استبدال `src_port` بـ `syn_ratio` | إزالة الضوضاء العشوائية من التدريب |
| Fix #6 | رفع الحد الأدنى للفئات النادرة | Malware: 50K عينة، Brute Force: 20K |
| Fix #7 | حفظ Whitelist في قاعدة البيانات | يبقى بعد إعادة تشغيل Flask |
| Phase-2 | تثبيت (clamping) القيم للحد الأقصى | منع انجراف القيم المتطرفة |
| Phase-3 | محرك Scapy بدلاً من PyShark | تسريع من 200ms إلى <10ms |

---

## 13. ملاحظات وتقييم

### ✅ نقاط القوة
1. **بنية متعددة الطبقات** — WAF + AI + Rate-Based تعمل بتكامل
2. **نماذج AI حقيقية** مُدرّبة على مجموعات بيانات بحثية معتمدة (CICIDS)
3. **كشف لحظي** عبر Scapy (< 10ms) مع fallback تلقائي
4. **SOAR Automation** — حظر تلقائي + تصعيد + توثيق
5. **أمان تطبيقي شامل** — CSRF, bcrypt, WAF, IP validation
6. **تعامل ذكي مع False Positives** — Whitelist مع حفظ دائم
7. **مرونة المحركات** — 3 محركات capture مع fallback تلقائي

### ⚠️ نقاط تحتاج انتباه
1. **لا يوجد HTTPS** — التطبيق يعمل على HTTP فقط (منفذ 5000)
2. **لا يوجد Rate Limiting على API** — endpoints غير محمية من brute force على الـ API نفسه
3. **`debug=False` مُصعّب** — جيد للإنتاج، لكن لا يوجد logging level متغير
4. **Connection Pool ثابت** — `maxconnections=20` قد لا يكفي تحت حمل عالٍ
5. **قاعدة بيانات SQLite (`cyber_ids.db`) موجودة لكن غير مُستخدمة** — المشروع يعتمد MySQL فقط
6. **ملفات تصحيح/اختبار متبقية** في المجلد الجذري (fix_*.py, test_*.py)
7. **WAF يمرر localhost** — لا يحظر الهجمات من `127.0.0.1` (مقصود للتطوير لكن يجب إزالته في الإنتاج)
8. **SECRET_KEY مؤقت** — يُولّد عشوائياً عند عدم وجوده في `.env` (يعني كل restart يُبطل الجلسات)

---

> [!IMPORTANT]
> **هذا التحليل يغطي الكود فقط دون تنفيذ أو تعديل أي شيء.** إذا أردت التعمق في أي جزء محدد أو بدء العمل على تحسينات، أخبرني.
