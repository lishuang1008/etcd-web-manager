#!/usr/bin/env python3
"""
检查配置文件权限和路径
"""

import os
import sys
from pathlib import Path

def check_config_permissions():
    """检查配置文件权限"""
    if getattr(sys, 'frozen', False):
        # 打包后的exe
        base_dir = Path(sys.executable).parent
    else:
        # Python脚本
        base_dir = Path(__file__).parent
    
    config_file = base_dir / 'config.ini'
    
    print(f"当前目录: {os.getcwd()}")
    print(f"执行文件: {sys.executable}")
    print(f"基础目录: {base_dir}")
    print(f"配置文件: {config_file}")
    
    # 检查文件是否存在
    if config_file.exists():
        print(f"✓ 配置文件存在: {config_file}")
        
        # 检查文件权限
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"✓ 文件可读，大小: {len(content)} 字节")
            
            # 尝试写入
            with open(config_file, 'a', encoding='utf-8') as f:
                f.write('\n')
            print("✓ 文件可写")
            
        except Exception as e:
            print(f"✗ 文件权限错误: {e}")
            
    else:
        print(f"✗ 配置文件不存在")
        
        # 尝试创建配置文件
        try:
            config_file.parent.mkdir(parents=True, exist_ok=True)
            
            default_config = '''[etcd]
endpoint = 127.0.0.1:2379
username = 
password = 
etcdctl_path = etcdctl.exe

[web]
host = 0.0.0.0
port = 5000
debug = true

[features]
enable_connection_test = true
enable_json_validation = true
default_format = all
'''
            
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(default_config)
            print(f"✓ 已创建默认配置文件: {config_file}")
            
        except Exception as e:
            print(f"✗ 创建配置文件失败: {e}")
            print(f"请手动创建文件: {config_file}")

if __name__ == "__main__":
    check_config_permissions()