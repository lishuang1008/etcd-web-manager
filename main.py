#!/usr/bin/env python3
"""
ETCD Web管理工具 - 主入口文件
用于打包为EXE的入口点
"""

import os
import sys
import webbrowser
import threading
import time
from pathlib import Path

def setup_directories():
    """设置必要的目录"""
    base_dir = Path(os.path.dirname(os.path.abspath(__file__)))
    
    # 确保必要的目录存在
    dirs = ['templates', 'static/css', 'static/js']
    for dir_name in dirs:
        dir_path = base_dir / dir_name
        dir_path.mkdir(exist_ok=True)
    
    # 检查模板文件
    template_file = base_dir / 'templates' / 'index.html'
    if not template_file.exists():
        print("错误: 找不到模板文件 templates/index.html")
        print("请确保所有必要的文件都存在")
        return False
    
    return True

def check_requirements():
    """检查依赖"""
    try:
        from flask import Flask
        return True
    except ImportError as e:
        print(f"导入Flask失败: {e}")
        print("请确保已安装所有依赖: pip install -r requirements.txt")
        return False

def open_browser(port):
    """在浏览器中打开应用"""
    # 等待应用启动
    time.sleep(2)
    
    # 打开浏览器
    url = f"http://localhost:{port}"
    print(f"正在浏览器中打开: {url}")
    webbrowser.open(url)

def main():
    """主函数"""
    print("=" * 60)
    print("ETCD Web管理工具启动中...")
    print("=" * 60)
    
    # 设置工作目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # 检查目录结构
    if not setup_directories():
        input("按Enter键退出...")
        sys.exit(1)
    
    # 检查依赖
    if not check_requirements():
        input("按Enter键退出...")
        sys.exit(1)
    
    try:
        # 导入应用
        from app import app, get_web_config, manual_test_connection
        
        # 获取Web配置
        web_config = get_web_config()
        port = web_config['port']
        host = web_config['host']
        
        # 启动前测试ETCD连接
        print("正在测试ETCD连接...")
        if manual_test_connection():
            print("✓ ETCD连接成功")
        else:
            print("⚠ ETCD连接失败，但Web界面仍可启动")
            print("您可以在Web界面中重新配置连接")
        
        # 在新线程中打开浏览器
        browser_thread = threading.Thread(target=open_browser, args=(port,))
        browser_thread.daemon = True
        browser_thread.start()
        
        # 启动Flask应用
        print("=" * 60)
        print(f"Web服务器: http://{host}:{port}")
        print(f"配置文件: config.ini")
        print("按 Ctrl+C 停止服务")
        print("=" * 60)
        
        app.run(
            host=host,
            port=port,
            debug=web_config['debug'],
            threaded=True
        )
        
    except KeyboardInterrupt:
        print("\n应用已停止")
    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        traceback.print_exc()
        input("按Enter键退出...")

if __name__ == "__main__":
    main()