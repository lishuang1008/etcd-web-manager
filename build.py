#!/usr/bin/env python3
"""
ETCD Web管理器 - 打包脚本
修复PyInstaller spec文件中的__file__错误
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def check_pyinstaller():
    """检查是否安装了PyInstaller"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False

def build_with_direct_command():
    """直接使用PyInstaller命令打包，不使用spec文件"""
    print("使用PyInstaller直接打包...")
    
    cmd = [
        'pyinstaller',
        '--onefile',  # 打包为单个文件
        '--add-data', 'templates;templates',  # Windows使用分号
        '--add-data', 'static;static',
        '--add-data', 'config.ini;.',
        '--add-data', 'requirements.txt;.',
        '--hidden-import', 'flask',
        '--hidden-import', 'jinja2',
        '--hidden-import', 'werkzeug',
        '--hidden-import', 'configparser',
        '--hidden-import', 'logging',
        '--clean',
        '--noconfirm',
        '--name', 'etcd-web-manager',
        'main.py'
    ]
    
    try:
        print("执行命令:", ' '.join(cmd))
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✓ 构建成功")
        if result.stdout:
            print("输出:", result.stdout[:500])  # 只显示前500字符
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"✗ 构建失败，返回码: {e.returncode}")
        if e.stdout:
            print("标准输出:", e.stdout[:1000])
        if e.stderr:
            print("错误输出:", e.stderr[:1000])
        return False

def copy_additional_files():
    """复制额外的文件到dist目录"""
    dist_dir = Path('dist/etcd-web-manager')
    
    # 确保dist目录存在
    dist_dir.mkdir(parents=True, exist_ok=True)
    
    print("复制额外文件...")
    
    # 先检查并创建默认配置文件
    config_content = '''[etcd]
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
    
    # 如果config.ini不存在，创建默认配置
    if not os.path.exists('config.ini'):
        with open('config.ini', 'w', encoding='utf-8') as f:
            f.write(config_content)
        print("✓ 创建默认配置文件: config.ini")
    
    # 复制重要文件
    important_files = ['config.ini', 'requirements.txt']
    for file_name in important_files:
        if os.path.exists(file_name):
            shutil.copy2(file_name, dist_dir / file_name)
            print(f"✓ 复制: {file_name}")
    
    # 复制目录
    important_dirs = ['templates', 'static']
    for dir_name in important_dirs:
        if os.path.exists(dir_name):
            dest_dir = dist_dir / dir_name
            if os.path.exists(dest_dir):
                shutil.rmtree(dest_dir)
            shutil.copytree(dir_name, dest_dir)
            print(f"✓ 复制目录: {dir_name}")
    
    # 创建说明文件
    create_readme_file(dist_dir)
    
    return dist_dir

def create_readme_file(dist_dir):
    """创建说明文件"""
    readme_content = """ETCD Web管理器 - 使用说明

1. 启动应用:
   - 双击 `etcd-web-manager.exe` 启动
   - 应用会自动打开浏览器
   - 访问地址: http://localhost:5000

2. 首次使用:
   - 确保有 etcdctl.exe 文件（可从ETCD官网下载）
   - 应用会自动创建默认配置文件

3. 快速配置:
   - 点击右上角"配置"按钮
   - 输入ETCD服务器地址（如: 127.0.0.1:2379）
   - 输入用户名密码（如果有）
   - 点击"测试连接"
   - 点击"保存配置"

4. 管理Key:
   - 点击"刷新"加载所有Key
   - 点击Key查看详情
   - 使用工具栏进行添加、编辑、删除操作
   - 支持JSON格式化验证

5. 注意事项:
   - 确保ETCD服务正在运行
   - 确保防火墙允许访问
   - 配置文件: config.ini
   - 日志查看: 控制台窗口

如有问题请检查:
1. etcdctl.exe是否存在
2. ETCD服务是否运行
3. 网络连接是否正常
"""
    
    readme_path = dist_dir / '使用说明.txt'
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("✓ 已创建使用说明文件")

def create_batch_files(dist_dir):
    """创建批处理启动文件"""
    # Windows批处理文件
    bat_content = '''@echo off
chcp 65001 > nul
title ETCD Web管理器

echo ========================================
echo        ETCD Web管理器启动中...
echo ========================================

REM 设置当前目录
cd /d "%~dp0"

REM 检查必要文件
if not exist "etcd-web-manager.exe" (
    echo 错误: 未找到 etcd-web-manager.exe
    pause
    exit /b 1
)

if not exist "config.ini" (
    echo 注意: 未找到配置文件，将使用默认配置
)

REM 启动应用
echo 正在启动ETCD Web管理器...
echo 请稍候...
start "" "etcd-web-manager.exe"

echo.
echo 如果浏览器没有自动打开，请手动访问:
echo http://localhost:5000
echo.
echo 按任意键关闭本窗口...
pause > nul
'''
    
    bat_path = dist_dir / '启动.bat'
    with open(bat_path, 'w', encoding='gbk') as f:
        f.write(bat_content)
    
    print("✓ 已创建启动批处理文件")

def cleanup():
    """清理临时文件"""
    temp_files = ['build', 'etcd-web-manager.spec']
    
    for item in temp_files:
        if os.path.exists(item):
            if os.path.isdir(item):
                shutil.rmtree(item)
            else:
                os.remove(item)
            print(f"✓ 清理: {item}")

def main():
    """主打包流程"""
    print("=" * 60)
    print("ETCD Web管理器 - 打包工具")
    print("=" * 60)
    
    # 检查必要的文件
    required_files = ['main.py', 'app.py', 'templates/index.html']
    missing_files = []
    
    for file_name in required_files:
        if not os.path.exists(file_name):
            missing_files.append(file_name)
    
    if missing_files:
        print("错误: 缺少必要的文件:")
        for file_name in missing_files:
            print(f"  - {file_name}")
        print("\n请确保项目文件完整")
        input("按Enter键退出...")
        return
    
    # 检查PyInstaller
    if not check_pyinstaller():
        print("检测到未安装PyInstaller，正在安装...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])
            print("✓ PyInstaller安装完成")
        except:
            print("✗ PyInstaller安装失败")
            print("请手动安装: pip install pyinstaller")
            input("按Enter键退出...")
            return
    
    # 构建EXE
    success = build_with_direct_command()
    
    if success:
        # 复制文件
        dist_dir = copy_additional_files()
        
        # 创建批处理文件
        create_batch_files(dist_dir)
        
        print("\n" + "=" * 60)
        print("打包完成!")
        print("=" * 60)
        print(f"\n生成的文件在: {dist_dir}")
        print("\n文件列表:")
        print(f"  📁 {dist_dir}/")
        print(f"    ├── 📄 etcd-web-manager.exe  (主程序)")
        print(f"    ├── ⚙️  config.ini           (配置文件)")
        print(f"    ├── 📖 使用说明.txt          (使用说明)")
        print(f"    ├── 🚀 启动.bat             (启动脚本)")
        print(f"    ├── 📁 templates/            (模板文件)")
        print(f"    └── 📁 static/              (静态文件)")
        
        print("\n使用步骤:")
        print("1. 将整个文件夹复制到目标计算机")
        print("2. 确保目标计算机有 etcdctl.exe 文件")
        print("3. 双击 '启动.bat' 或 'etcd-web-manager.exe'")
        print("4. 首次运行会创建默认配置文件")
        print("5. 在Web界面中配置ETCD连接")
        
        # 询问是否清理
        print("\n" + "=" * 60)
        cleanup_choice = input("是否清理临时文件? (y/n，默认n): ").lower().strip()
        if cleanup_choice == 'y':
            cleanup()
            print("✓ 临时文件已清理")
        
        print("\n打包成功完成!")
        
    else:
        print("\n" + "=" * 60)
        print("打包失败!")
        print("\n建议:")
        print("1. 检查Python和PyInstaller是否正确安装")
        print("2. 确保有足够的磁盘空间")
        print("3. 尝试以管理员身份运行")
        print("4. 查看上面的错误信息")
        print("=" * 60)
    
    input("\n按Enter键退出...")

if __name__ == "__main__":
    main()