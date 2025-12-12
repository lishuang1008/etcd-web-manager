#!/usr/bin/env python3
"""
ETCD Web管理器 - 简化启动脚本
这个文件提供了最简单的启动方式
"""

import os
import sys
import subprocess

def main():
    """主函数"""
    print("=" * 60)
    print("ETCD Web管理器 - 简化启动")
    print("=" * 60)
    
    # 检查依赖
    try:
        import flask
    except ImportError:
        print("错误: Flask未安装")
        print("正在安装依赖...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
            print("✓ 依赖安装完成")
        except:
            print("✗ 安装依赖失败")
            print("请手动运行: pip install -r requirements.txt")
            input("按Enter键退出...")
            sys.exit(1)
    
    # 运行应用
    print("启动ETCD Web管理器...")
    
    try:
        # 导入并运行main.py
        from main import main as run_app
        run_app()
    except KeyboardInterrupt:
        print("\n应用已停止")
    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        traceback.print_exc()
        input("按Enter键退出...")

if __name__ == "__main__":
    main()