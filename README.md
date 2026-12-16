# Mk Cyber

موقع مؤسسة ميتريكس سايبر. كل البيانات داخل `index.html` مشفّرة (AES-256-GCM) وما تنفتح إلا بكلمة السر.

- `template.html`: شكل الموقع (بدون بيانات).
- `update.py`: يحدّث البيانات داخل الموقع المشفّر: `MK_PASSWORD=... python3 update.py new_data.json`
- لا ترفع أي ملف `.json` فيه بيانات (محجوب في `.gitignore`).
