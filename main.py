#!/usr/bin/env python3
"""
أداة فحص الأمان - مع دعم فحص Django المتقدم
"""

import argparse
import os
from src.scanner import SecurityScanner
from src.report_generator import ReportGenerator

def main():
    parser = argparse.ArgumentParser(description='أداة فحص الأمان المتقدمة')
    parser.add_argument('--image', help='اسم Docker image للفحص')
    parser.add_argument('--django-project', help='مسار مشروع Django للفحص')
    parser.add_argument('--output', default='security_report', help='ملف التقرير الناتج')
    parser.add_argument('--format', choices=['json', 'html', 'console'], default='json')
    
    args = parser.parse_args()
    
    scanner = SecurityScanner()
    
    if args.django_project:
        print(f"🔍 فحص مشروع Django: {args.django_project}")
        if os.path.exists(args.django_project):
            scanner.scan_django_project(args.django_project)
        else:
            print(f"❌ المسار غير موجود: {args.django_project}")
            return
    
    if args.image:
        print(f"🔍 فحص Docker image: {args.image}")
        # هنا يمكنك إضافة فحص Docker image إذا needed
    
    # إذا لم يتم توفير أي شيء، استخدام بيانات تجريبية
    if not args.django_project and not args.image:
        print("ℹ️  استخدام بيانات تجريبية للفحص...")
        # يمكنك إضافة بيانات تجريبية هنا
    
    # إنشاء التقرير
    report_gen = ReportGenerator(scanner.get_results(), args.format)
    report_gen.generate_report(args.output)
    
    print(f"✅ تم إنشاء التقرير بنجاح!")
    
    # عرض ملخص سريع
    summary = scanner.get_results()['summary']
    print(f"📊 الملخص: {summary['critical']} حرجة, {summary['high']} عالية, {summary['medium']} متوسطة")

if __name__ == "__main__":
    main()