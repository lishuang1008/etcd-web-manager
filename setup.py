from setuptools import setup, find_packages
import os

# 读取 requirements.txt
with open('requirements.txt', 'r', encoding='utf-8') as f:
    requirements = f.read().splitlines()

# 版本信息
VERSION = '1.0.0'
DESCRIPTION = 'ETCD Web可视化管理工具'
AUTHOR = 'ETCD Web Manager'
AUTHOR_EMAIL = ''
URL = ''

setup(
    name="etcd-web-manager",
    version=VERSION,
    author=AUTHOR,
    author_email=AUTHOR_EMAIL,
    description=DESCRIPTION,
    long_description=open('README.md', 'r', encoding='utf-8').read() if os.path.exists('README.md') else DESCRIPTION,
    long_description_content_type="text/markdown",
    url=URL,
    packages=find_packages(),
    include_package_data=True,
    install_requires=requirements,
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX :: Linux",
        "Operating System :: MacOS",
    ],
    python_requires='>=3.6',
    entry_points={
        'console_scripts': [
            'etcd-web-manager=main:main',
        ],
    },
)