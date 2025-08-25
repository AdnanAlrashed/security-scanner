#!/usr/bin/env python3
"""
الماسح الأمني المطور - مع دعم فحص Django
"""

import subprocess
import json
import re
from .vulnerability_db import check_django_vulnerabilities, check_dependencies_vulnerabilities

class SecurityScanner:
    def __init__(self):
        self.results = {
            'django_scan': {},
            'dependencies_scan': {},
            'docker_scan': {},
            'summary': {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        }
    
    def scan_django_project(self, project_path):
        """فحص مشروع Django شامل"""
        print("🔍 فحص مشروع Django...")
        
        django_info = self._get_django_info(project_path)
        dependencies = self._get_dependencies(project_path)
        
        # فحص ثغرات Django
        django_vulns = check_django_vulnerabilities(django_info.get('version', 'unknown'))
        
        # فحص ثغرات dependencies
        deps_vulns = check_dependencies_vulnerabilities(dependencies)
        
        # فحص إعدادات Django
        config_vulns = self._check_django_config(project_path)
        
        self.results['django_scan'] = {
            'version': django_info,
            'vulnerabilities': django_vulns,
            'config_issues': config_vulns
        }
        
        self.results['dependencies_scan'] = {
            'vulnerabilities': deps_vulns,
            'dependencies': dependencies
        }
        
        # تحديث الملخص
        self._update_summary(django_vulns + deps_vulns + config_vulns)
    
    def _get_django_info(self, project_path):
        """الحصول على معلومات Django"""
        try:
            # محاولة الحصول على إصدار Django
            result = subprocess.run([
                'python', '-c', 
                'import django; print(django.VERSION); print(django.get_version())'
            ], cwd=project_path, capture_output=True, text=True)
            
            version = "unknown"
            if result.returncode == 0:
                version = result.stdout.strip()
            
            return {'version': version, 'status': 'found'}
            
        except Exception as e:
            return {'version': 'unknown', 'status': f'error: {str(e)}'}
    
    def _get_dependencies(self, project_path):
        """الحصول على قائمة dependencies"""
        dependencies = {}
        
        try:
            # محاولة قراءة requirements.txt
            with open(f'{project_path}/requirements.txt', 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if '==' in line:
                            pkg, version = line.split('==', 1)
                            dependencies[pkg.lower()] = version.strip()
                        elif '>=' in line:
                            pkg, version = line.split('>=', 1)
                            dependencies[pkg.lower()] = version.strip()
            
            # أو استخدام pip list
            result = subprocess.run([
                'pip', 'list', '--format=json'
            ], cwd=project_path, capture_output=True, text=True)
            
            if result.returncode == 0:
                packages = json.loads(result.stdout)
                for pkg in packages:
                    dependencies[pkg['name'].lower()] = pkg['version']
                    
        except Exception as e:
            print(f"⚠️ خطأ في قراءة dependencies: {e}")
        
        return dependencies
    
    def _check_django_config(self, project_path):
        """فحص إعدادات Django الخطيرة"""
        config_issues = []
        
        try:
            # فحص إعدادات شائعة الخطأ
            settings_files = [
                f'{project_path}/settings.py',
                f'{project_path}/settings/*.py',
                f'{project_path}/*/settings.py'
            ]
            
            for settings_file in settings_files:
                try:
                    with open(settings_file, 'r') as f:
                        content = f.read()
                        
                        # 🔴 DEBUG = True في production
                        if 'DEBUG = True' in content or 'DEBUG=True' in content:
                            config_issues.append({
                                'id': 'DJANGO-001',
                                'severity': 'high',
                                'description': 'DEBUG mode enabled in production',
                                'file': settings_file
                            })
                        
                        # 🔴 SECRET_KEY ضعيف أو مفقود
                        if 'SECRET_KEY = ' in content:
                            secret_line = None
                            for line in content.split('\n'):
                                if 'SECRET_KEY' in line:
                                    secret_line = line
                                    break
                            
                            if secret_line and ('example' in secret_line or 'test' in secret_line):
                                config_issues.append({
                                    'id': 'DJANGO-002',
                                    'severity': 'high',
                                    'description': 'Weak or default SECRET_KEY',
                                    'file': settings_file
                                })
                        
                        # 🔴 CSRF protection معطلة
                        if 'django.middleware.csrf.CsrfViewMiddleware' not in content:
                            config_issues.append({
                                'id': 'DJANGO-003', 
                                'severity': 'high',
                                'description': 'CSRF protection middleware missing',
                                'file': settings_file
                            })
                            
                except FileNotFoundError:
                    continue
                    
        except Exception as e:
            print(f"⚠️ خطأ في فحص الإعدادات: {e}")
        
        return config_issues
    
    def _update_summary(self, vulnerabilities):
        """تحديث ملخص الثغرات"""
        for vuln in vulnerabilities:
            severity = vuln.get('severity', 'low')
            if severity == 'critical':
                self.results['summary']['critical'] += 1
            elif severity == 'high':
                self.results['summary']['high'] += 1
            elif severity == 'medium':
                self.results['summary']['medium'] += 1
            else:
                self.results['summary']['low'] += 1
    
    def get_results(self):
        return self.results