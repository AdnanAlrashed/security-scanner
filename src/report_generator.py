import json
import os
from datetime import datetime

class ReportGenerator:
    def __init__(self, results, format='json'):
        self.results = results
        self.format = format
    
    def generate_report(self, output_file):
        if self.format == 'json':
            self.generate_json_report(output_file)
        elif self.format == 'html':
            self.generate_html_report(output_file)
        else:
            self.generate_console_report(output_file)
    
    def generate_json_report(self, output_file):
        """إنشاء تقرير JSON"""
        report_data = {
            "scan_date": datetime.now().isoformat(),
            "results": self.results,
            "summary": self.generate_summary()
        }
        
        # التأكد من وجود المجلد
        os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else '.', exist_ok=True)
        
        with open(f"{output_file}.json", 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        print(f"✅ تم حفظ التقرير JSON: {output_file}.json")
    
    def generate_html_report(self, output_file):
        """إنشاء تقرير HTML"""
        summary = self.generate_summary()
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>تقرير الأمان</title>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; direction: rtl; }}
        .critical {{ color: red; font-weight: bold; }}
        .high {{ color: orange; }}
        .medium {{ color: #cc0; }}
        .low {{ color: green; }}
    </style>
</head>
<body>
    <h1>تقرير فحص الأمان</h1>
    <p>تاريخ الفحص: {datetime.now().isoformat()}</p>
    
    <h2>📊 الملخص</h2>
    <ul>
        <li>إجمالي الثغرات: <b>{summary['total_vulnerabilities']}</b></li>
        <li class="critical">🔴 حرجة: {summary['critical']}</li>
        <li class="high">🟠 عالية: {summary['high']}</li>
        <li class="medium">🟡 متوسطة: {summary['medium']}</li>
        <li class="low">🔵 منخفضة: {summary['low']}</li>
    </ul>
</body>
</html>"""
        
        with open(f"{output_file}.html", 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"✅ تم حفظ التقرير HTML: {output_file}.html")
    
    def generate_console_report(self, output_file):
        """عرض التقرير في الكونسول"""
        summary = self.generate_summary()
        print("=" * 60)
        print("📋 تقرير فحص الأمان")
        print("=" * 60)
        print(f"تاريخ الفحص: {datetime.now().isoformat()}")
        print(f"إجمالي الثغرات: {summary['total_vulnerabilities']}")
        print(f"🔴 حرجة: {summary['critical']}")
        print(f"🟠 عالية: {summary['high']}")
        print(f"🟡 متوسطة: {summary['medium']}")
        print(f"🔵 منخفضة: {summary['low']}")
        print("=" * 60)
    
    def generate_summary(self):
        """إنشاء ملخص"""
        # مثال بسيط - يمكنك تعديله حسب بياناتك
        return {
            "total_vulnerabilities": 0,
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }