from setuptools import setup, find_packages

setup(
    name="security-scanner",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        'requests>=2.28.0',
        'docker>=6.0.0',
        'pyyaml>=6.0',
        'jinja2>=3.0.0'
    ],
    entry_points={
        'console_scripts': [
            'security-scan=main:main'
        ]
    }
)