#!/usr/bin/env python3
"""
أداة فحص الأمان - Security Scanner
"""

import argparse
import subprocess
import json
from src.report_generator import ReportGenerator

def scan_docker_image(image_name):
    """فحص Docker image للحصول على الثغرات"""
    try:
        # استخدام docker scout أو trivy
        result = subprocess.run([
            'docker', 'scan', '--accept-license', image_name
        ], capture_output=True, text=True, timeout=300)
        
        return {
            'raw_output': result.stdout,
            'vulnerabilities': parse_scan_output(result.stdout)
        }
    except Exception as e:
        return {'error': str(e), 'vulnerabilities': []}

def parse_scan_output(output):
    """تحليل output Docker scan"""
    vulnerabilities = []
    lines = output.split('\n')
    
    for line in lines:
        if 'CVE-' in line and ('HIGH' in line or 'MEDIUM' in line or 'LOW' in line):
            parts = line.split()
            if len(parts) >= 3:
                vulnerabilities.append({
                    'id': parts[0],
                    'severity': parts[1],
                    'package': parts[2] if len(parts) > 2 else 'unknown'
                })
    
    return vulnerabilities

def generate_summary(vulnerabilities):
    """إنشاء ملخص الثغرات"""
    summary = {
        'total_vulnerabilities': len(vulnerabilities),
        'critical': 0,
        'high': 0,
        'medium': 0,
        'low': 0
    }
    
    for vuln in vulnerabilities:
        severity = vuln.get('severity', '').lower()
        if severity == 'critical':
            summary['critical'] += 1
        elif severity == 'high':
            summary['high'] += 1
        elif severity == 'medium':
            summary['medium'] += 1
        elif severity == 'low':
            summary['low'] += 1
    
    return summary

def main():
    parser = argparse.ArgumentParser(description='أداة فحص الأمان')
    parser.add_argument('--image', help='اسم Docker image للفحص')
    parser.add_argument('--output', default='security_report', help='ملف التقرير الناتج')
    parser.add_argument('--format', choices=['json', 'html', 'console'], default='json')
    
    args = parser.parse_args()
    
    results = {}
    
    if args.image:
        print(f"🔍 فحص Docker image: {args.image}")
        docker_results = scan_docker_image(args.image)
        results['docker_scan'] = docker_results
        results['vulnerabilities'] = docker_results.get('vulnerabilities', [])
    else:
        # بيانات تجريبية إذا لم يتم提供 image
        results['vulnerabilities'] = [
            {'id': 'CVE-2024-0001', 'severity': 'high', 'package': 'django'},
            {'id': 'CVE-2024-0002', 'severity': 'medium', 'package': 'setuptools'}
        ]
    
    # إنشاء الملخص
    results['summary'] = generate_summary(results['vulnerabilities'])
    
    # إنشاء التقرير
    report_gen = ReportGenerator(results, args.format)
    report_gen.generate_report(args.output)
    
    print(f"✅ تم إنشاء التقرير بنجاح!")
    print(f"📊 الملخص: {results['summary']['total_vulnerabilities']} ثغرة")

if __name__ == "__main__":
    main()