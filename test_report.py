#!/usr/bin/env python3
from src.report_generator import ReportGenerator

# اختبار básico
test_results = {
    "docker_scan": {"vulnerabilities": []},
    "python_scan": {"vulnerabilities": []},
    "config_scan": {"vulnerabilities": []}
}

report_gen = ReportGenerator(test_results, 'json')
report_gen.generate_report('test_report')

print("✅ تم اختبار ReportGenerator بنجاح!")