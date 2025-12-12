from flask import Flask, render_template, request, jsonify, send_file
import subprocess
import json
import re
from datetime import datetime
import tempfile
import os
import urllib.parse
import configparser
import logging
from pathlib import Path
import sys

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# 配置文件路径 - 修复打包后的路径问题
def get_config_path():
    """获取配置文件路径，兼容打包和开发环境"""
    if getattr(sys, 'frozen', False):
        # 如果是打包后的exe
        base_dir = os.path.dirname(sys.executable)
    else:
        # 如果是Python脚本
        base_dir = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_dir, 'config.ini')

CONFIG_FILE = get_config_path()

# 默认配置
DEFAULT_CONFIG = {
    'etcd': {
        'endpoint': '127.0.0.1:2379',
        'username': '',
        'password': '',
        'etcdctl_path': 'etcdctl.exe'
    },
    'web': {
        'host': '0.0.0.0',
        'port': '5000',
        'debug': 'true'
    },
    'features': {
        'enable_connection_test': 'true',
        'enable_json_validation': 'true',
        'default_format': 'all'
    }
}

def load_config():
    """加载配置文件"""
    config = configparser.ConfigParser()
    
    logger.info(f"加载配置文件: {CONFIG_FILE}")
    
    # 如果配置文件不存在，创建默认配置
    if not os.path.exists(CONFIG_FILE):
        logger.info(f"配置文件 {CONFIG_FILE} 不存在，创建默认配置")
        for section, options in DEFAULT_CONFIG.items():
            config[section] = options
        
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
            
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                config.write(f)
            logger.info(f"已创建默认配置文件: {CONFIG_FILE}")
        except Exception as e:
            logger.error(f"创建配置文件失败: {e}")
            # 使用内存中的配置
            return config
    
    try:
        # 读取配置文件
        config.read(CONFIG_FILE, encoding='utf-8')
        logger.info(f"成功读取配置文件，包含的section: {config.sections()}")
    except Exception as e:
        logger.error(f"读取配置文件失败: {e}")
        # 使用默认配置
        for section, options in DEFAULT_CONFIG.items():
            config[section] = options
    
    # 确保所有必需的配置项都存在
    for section, options in DEFAULT_CONFIG.items():
        if section not in config:
            config[section] = {}
        for key, value in options.items():
            if key not in config[section]:
                config[section][key] = value
                logger.info(f"添加缺失的配置项: [{section}].{key} = {value}")
    
    return config

def save_config(new_config):
    """保存配置到文件"""
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            new_config.write(f)
        logger.info(f"配置已保存到 {CONFIG_FILE}")
        
        # 验证文件是否保存成功
        if os.path.exists(CONFIG_FILE):
            file_size = os.path.getsize(CONFIG_FILE)
            logger.info(f"配置文件大小: {file_size} 字节")
            return True
        else:
            logger.error("保存后配置文件不存在")
            return False
    except Exception as e:
        logger.error(f"保存配置失败: {e}")
        import traceback
        traceback.print_exc()
        return False

# 全局配置变量
config = None

def initialize_config():
    """初始化配置（用于避免全局变量声明问题）"""
    global config
    config = load_config()

# 初始化配置
initialize_config()

# 从配置中获取ETCD设置
def get_etcd_config():
    """获取ETCD配置"""
    try:
        endpoint = config.get('etcd', 'endpoint', fallback='127.0.0.1:2379')
        username = config.get('etcd', 'username', fallback='')
        password = config.get('etcd', 'password', fallback='')
        etcdctl_path = config.get('etcd', 'etcdctl_path', fallback='etcdctl.exe')
        
        logger.info(f"获取ETCD配置: endpoint={endpoint}, username={username}, etcdctl_path={etcdctl_path}")
        
        return {
            'endpoint': endpoint,
            'username': username,
            'password': password,
            'etcdctl_path': etcdctl_path
        }
    except Exception as e:
        logger.error(f"获取ETCD配置失败: {e}")
        return DEFAULT_CONFIG['etcd']

def get_web_config():
    """获取Web配置"""
    try:
        host = config.get('web', 'host', fallback='0.0.0.0')
        port = config.get('web', 'port', fallback='5000')
        debug = config.get('web', 'debug', fallback='true')
        
        # 转换类型
        port_int = int(port) if port.isdigit() else 5000
        debug_bool = debug.lower() == 'true'
        
        logger.info(f"获取Web配置: host={host}, port={port_int}, debug={debug_bool}")
        
        return {
            'host': host,
            'port': port_int,
            'debug': debug_bool
        }
    except Exception as e:
        logger.error(f"获取Web配置失败: {e}")
        return {
            'host': '0.0.0.0',
            'port': 5000,
            'debug': True
        }

def get_features_config():
    """获取功能配置"""
    try:
        enable_test = config.get('features', 'enable_connection_test', fallback='true')
        enable_validation = config.get('features', 'enable_json_validation', fallback='true')
        default_format = config.get('features', 'default_format', fallback='all')
        
        # 转换布尔值
        test_bool = enable_test.lower() == 'true'
        validation_bool = enable_validation.lower() == 'true'
        
        logger.info(f"获取功能配置: enable_test={test_bool}, enable_validation={validation_bool}, default_format={default_format}")
        
        return {
            'enable_connection_test': test_bool,
            'enable_json_validation': validation_bool,
            'default_format': default_format
        }
    except Exception as e:
        logger.error(f"获取功能配置失败: {e}")
        return {
            'enable_connection_test': True,
            'enable_json_validation': True,
            'default_format': 'all'
        }

def run_etcdctl(args):
    """运行 etcdctl 命令"""
    etcd_config = get_etcd_config()
    etcdctl_path = etcd_config['etcdctl_path']
    
    # 构建基本命令
    cmd = [etcdctl_path, "--endpoints", etcd_config['endpoint']]
    
    # 如果有认证信息，添加认证
    if etcd_config['username'] and etcd_config['password']:
        cmd.extend(["--user", f"{etcd_config['username']}:{etcd_config['password']}"])
    
    cmd.extend(args)
    
    logger.debug(f"执行命令: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        
        if result.returncode != 0:
            logger.warning(f"命令执行失败: {' '.join(cmd)}")
            logger.warning(f"错误输出: {result.stderr}")
        
        return {
            'code': result.returncode,
            'output': result.stdout,
            'error': result.stderr
        }
    except FileNotFoundError:
        error_msg = f'未找到 {etcdctl_path}，请确保文件存在且可执行'
        logger.error(error_msg)
        return {'code': 1, 'output': '', 'error': error_msg}
    except Exception as e:
        error_msg = str(e)
        logger.error(f"执行命令异常: {error_msg}")
        return {'code': 1, 'output': '', 'error': error_msg}

def parse_etcd_output(output):
    """解析 etcdctl get 的输出"""
    keys = []
    lines = output.strip().split('\n')
    
    i = 0
    while i < len(lines):
        key = lines[i].strip()
        if key:  # 跳过空行
            if i + 1 < len(lines):
                value = lines[i + 1].strip()
                keys.append({"key": key, "value": value})
                i += 2
            else:
                # 只有key没有value的情况
                keys.append({"key": key, "value": ""})
                i += 1
        else:
            i += 1
    
    return keys

def format_json_value(value_str):
    """格式化JSON字符串，使其更易读"""
    if not value_str:
        return {'formatted': '', 'is_json': False, 'original': ''}
    
    try:
        # 尝试解析JSON
        parsed = json.loads(value_str)
        
        # 设置格式化选项
        formatted = json.dumps(
            parsed, 
            ensure_ascii=False, 
            indent=2, 
            sort_keys=False,
            separators=(',', ': ')
        )
        
        # 高亮时间戳（如果存在）
        if isinstance(parsed, dict):
            # 查找可能的时间戳字段
            for key, val in parsed.items():
                if isinstance(val, (int, float)) and 1000000000 < val < 2000000000:
                    # 可能是Unix时间戳
                    try:
                        dt = datetime.fromtimestamp(val)
                        formatted = formatted.replace(
                            f'"{key}": {val}',
                            f'"{key}": {val}  # {dt.strftime("%Y-%m-%d %H:%M:%S")}'
                        )
                    except:
                        pass
        
        return {'formatted': formatted, 'is_json': True, 'original': value_str}
    except json.JSONDecodeError:
        # 不是JSON，返回原始值
        return {'formatted': value_str, 'is_json': False, 'original': value_str}
    except Exception:
        return {'formatted': value_str, 'is_json': False, 'original': value_str}

def detect_value_type(value):
    """检测值类型"""
    if not value:
        return "empty"
    
    try:
        json.loads(value)
        return "JSON"
    except:
        # 检查是否为二进制数据
        if is_binary(value):
            return "binary"
        elif len(value) < 100 and '\n' not in value:
            return "text"
        else:
            return "long text"

def is_binary(value):
    """检查是否为二进制数据"""
    if not value:
        return False
    
    # 简单检查：如果有大量不可打印字符，可能是二进制
    printable = sum(1 for c in value if 32 <= ord(c) < 127 or c in '\n\r\t')
    return printable / len(value) < 0.7

@app.route('/')
def index():
    """主页面"""
    etcd_config = get_etcd_config()
    features_config = get_features_config()
    web_config = get_web_config()
    
    logger.info(f"渲染主页: port={web_config['port']}, host={web_config['host']}")
    
    # 隐藏密码，用于前端显示
    display_config = etcd_config.copy()
    if 'password' in display_config:
        display_config['password'] = '********'
    
    return render_template('index.html', 
                         etcd_config=display_config,
                         web_config=web_config,
                         features_config=features_config,
                         config_file=CONFIG_FILE)

@app.route('/api/config', methods=['GET'])
def get_config_api():
    """获取配置信息（API）"""
    try:
        etcd_config = get_etcd_config()
        features_config = get_features_config()
        web_config = get_web_config()
        
        logger.info(f"返回配置信息: web.port={web_config['port']}, etcd.endpoint={etcd_config['endpoint']}")
        
        # 不返回密码给前端
        safe_etcd_config = etcd_config.copy()
        if 'password' in safe_etcd_config:
            safe_etcd_config.pop('password')
        
        return jsonify({
            'success': True,
            'etcd': safe_etcd_config,
            'web': web_config,
            'features': features_config,
            'config_file': CONFIG_FILE
        })
    except Exception as e:
        logger.error(f"获取配置API失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'config_file': CONFIG_FILE
        })

@app.route('/api/config', methods=['POST'])
def update_config():
    """更新配置"""
    try:
        data = request.json
        if not data:
            return jsonify({'success': False, 'error': '没有提供配置数据'})
        
        logger.info(f"收到配置更新请求: {data}")
        
        # 创建新的配置对象
        new_config = configparser.ConfigParser()
        
        # 保留现有配置
        for section in config.sections():
            new_config[section] = {}
            for key in config[section]:
                new_config[section][key] = config[section][key]
        
        # 更新ETCD配置
        if 'etcd' in data:
            etcd_data = data['etcd']
            logger.info(f"更新ETCD配置: {etcd_data}")
            
            # 确保etcd section存在
            if 'etcd' not in new_config:
                new_config['etcd'] = {}
            
            for key in ['endpoint', 'username', 'password', 'etcdctl_path']:
                if key in etcd_data and etcd_data[key] is not None:
                    new_config['etcd'][key] = str(etcd_data[key])
                    logger.info(f"设置 etcd.{key} = {etcd_data[key]}")
        
        # 更新Web配置
        if 'web' in data:
            web_data = data['web']
            logger.info(f"更新Web配置: {web_data}")
            
            # 确保web section存在
            if 'web' not in new_config:
                new_config['web'] = {}
            
            for key in ['host', 'port', 'debug']:
                if key in web_data and web_data[key] is not None:
                    if key == 'port':
                        # 端口需要转换为字符串
                        new_config['web'][key] = str(int(web_data[key]))
                    elif key == 'debug':
                        # 布尔值转换为字符串
                        new_config['web'][key] = 'true' if web_data[key] else 'false'
                    else:
                        new_config['web'][key] = str(web_data[key])
                    logger.info(f"设置 web.{key} = {web_data[key]}")
        
        # 更新功能配置
        if 'features' in data:
            features_data = data['features']
            logger.info(f"更新功能配置: {features_data}")
            
            # 确保features section存在
            if 'features' not in new_config:
                new_config['features'] = {}
            
            for key in ['enable_connection_test', 'enable_json_validation', 'default_format']:
                if key in features_data and features_data[key] is not None:
                    if key in ['enable_connection_test', 'enable_json_validation']:
                        # 布尔值转换为字符串
                        new_config['features'][key] = 'true' if features_data[key] else 'false'
                    else:
                        new_config['features'][key] = str(features_data[key])
                    logger.info(f"设置 features.{key} = {features_data[key]}")
        
        # 保存配置
        logger.info(f"保存配置到: {CONFIG_FILE}")
        if save_config(new_config):
            # 更新内存中的配置
            initialize_config()  # 重新初始化配置
            logger.info("配置已更新并重新加载")
            
            return jsonify({
                'success': True, 
                'message': '配置已更新',
                'config_file': CONFIG_FILE
            })
        else:
            return jsonify({
                'success': False, 
                'error': '保存配置失败',
                'config_file': CONFIG_FILE
            })
    
    except Exception as e:
        logger.error(f"更新配置失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False, 
            'error': f'更新配置失败: {str(e)}',
            'config_file': CONFIG_FILE
        })

@app.route('/api/keys', methods=['GET'])
def get_keys():
    """获取所有keys"""
    search = request.args.get('search', '').lower()
    format_filter = request.args.get('format', get_features_config()['default_format']).lower()
    
    logger.info(f"获取keys，搜索: '{search}', 过滤: '{format_filter}'")
    result = run_etcdctl(["get", "/", "--prefix"])
    
    if result['code'] == 0:
        if result['output']:
            all_keys = parse_etcd_output(result['output'])
            logger.info(f"解析到 {len(all_keys)} 个key")
        else:
            all_keys = []
            logger.info("没有找到任何key")
        
        # 应用过滤
        filtered_keys = []
        for item in all_keys:
            key = item["key"]
            value = item["value"]
            
            # 搜索过滤
            if search and search not in key.lower():
                continue
            
            # 格式过滤
            if format_filter != "all":
                is_json = False
                try:
                    json.loads(value)
                    is_json = True
                except:
                    pass
                
                if format_filter == "json" and not is_json:
                    continue
                elif format_filter == "text" and (is_json or is_binary(value)):
                    continue
                elif format_filter == "binary" and not is_binary(value):
                    continue
            
            # 确定类型
            value_type = detect_value_type(value)
            
            # 显示截断的value
            display_value = value
            if len(display_value) > 50:
                display_value = display_value[:50] + "..."
            
            filtered_keys.append({
                'key': key,
                'value': value,
                'display_value': display_value,
                'type': value_type,
                'size': len(value)
            })
        
        # 返回所有key，不分页
        return jsonify({
            'success': True,
            'total_count': len(all_keys),
            'filtered_count': len(filtered_keys),
            'keys': filtered_keys
        })
    else:
        error_msg = result['error'] or "未知错误"
        logger.error(f"获取keys失败: {error_msg}")
        return jsonify({
            'success': False,
            'error': error_msg
        })

@app.route('/api/key-detail', methods=['GET'])
def get_key_detail():
    """通过查询参数获取key的详细信息"""
    key = request.args.get('key', '')
    
    if not key:
        return jsonify({'success': False, 'error': 'Key parameter is required'})
    
    logger.info(f"获取key详情: {key}")
    
    # 尝试获取key值
    result = run_etcdctl(["get", key])
    
    logger.debug(f"获取key结果 - 状态码: {result['code']}, 输出长度: {len(result['output'])}, 错误: {result['error']}")
    
    if result['code'] == 0:
        if result['output']:
            lines = result['output'].strip().split('\n')
            
            if len(lines) >= 2:
                key_line = lines[0].strip()
                value = lines[1].strip()
                
                # 格式化JSON
                formatted = format_json_value(value)
                
                return jsonify({
                    'success': True,
                    'key': key_line,
                    'value': value,
                    'formatted': formatted['formatted'],
                    'is_json': formatted['is_json'],
                    'type': detect_value_type(value),
                    'size': len(value)
                })
            elif len(lines) == 1:
                # 只有key没有value的情况
                return jsonify({
                    'success': True,
                    'key': lines[0].strip(),
                    'value': '',
                    'formatted': '',
                    'is_json': False,
                    'type': 'empty',
                    'size': 0
                })
        
        # 没有找到key
        return jsonify({
            'success': False,
            'error': f'Key "{key}" not found'
        })
    
    # 命令执行失败
    return jsonify({
        'success': False,
        'error': result['error'] or '获取key失败'
    })

@app.route('/api/key', methods=['POST'])
def create_or_update_key():
    """创建或更新key"""
    data = request.json
    key = data.get('key', '').strip()
    value = data.get('value', '').strip()
    
    if not key:
        return jsonify({'success': False, 'error': 'Key cannot be empty'})
    
    logger.info(f"保存key: {key}, value长度: {len(value)}")
    result = run_etcdctl(["put", key, value])
    
    if result['code'] == 0:
        return jsonify({'success': True, 'message': '保存成功'})
    else:
        error_msg = result['error'] or '保存失败'
        logger.error(f"保存失败: {error_msg}")
        return jsonify({'success': False, 'error': error_msg})

@app.route('/api/key/<path:key_path>', methods=['DELETE'])
def delete_key(key_path):
    """删除key"""
    # 解码URL编码的key
    try:
        decoded_key = urllib.parse.unquote(key_path)
    except:
        decoded_key = key_path
    
    # 检查是否有丢失开头的斜杠
    if not decoded_key.startswith('/'):
        decoded_key = '/' + decoded_key
    
    logger.info(f"删除key: {decoded_key}")
    result = run_etcdctl(["del", decoded_key])
    
    if result['code'] == 0:
        return jsonify({'success': True, 'message': '删除成功'})
    else:
        error_msg = result['error'] or '删除失败'
        logger.error(f"删除失败: {error_msg}")
        return jsonify({'success': False, 'error': error_msg})

@app.route('/api/validate-json', methods=['POST'])
def validate_json():
    """验证JSON格式"""
    features_config = get_features_config()
    if not features_config['enable_json_validation']:
        return jsonify({'success': False, 'error': 'JSON验证功能已禁用'})
    
    data = request.json
    value = data.get('value', '')
    
    try:
        json.loads(value)
        return jsonify({'success': True, 'message': '✓ JSON格式正确'})
    except json.JSONDecodeError as e:
        return jsonify({'success': False, 'error': f'✗ JSON格式错误: {str(e)}'})

@app.route('/api/export', methods=['POST'])
def export_keys():
    """导出选中的keys"""
    data = request.json
    keys = data.get('keys', [])
    
    try:
        export_data = {}
        for key in keys:
            result = run_etcdctl(["get", key])
            if result['code'] == 0 and result['output']:
                lines = result['output'].strip().split('\n')
                if len(lines) >= 2:
                    value = lines[1].strip()
                    try:
                        # 尝试解析为JSON
                        parsed = json.loads(value)
                        export_data[key] = parsed
                    except:
                        # 如果不是JSON，保持原样
                        export_data[key] = value
        
        # 格式化导出数据
        formatted = json.dumps(export_data, ensure_ascii=False, indent=2)
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', 
                                        suffix='.json', delete=False) as f:
            f.write(formatted)
            temp_file = f.name
        
        return send_file(
            temp_file,
            as_attachment=True,
            download_name=f"etcd_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mimetype='application/json'
        )
        
    except Exception as e:
        logger.error(f"导出失败: {str(e)}")
        return jsonify({'success': False, 'error': f'导出失败: {str(e)}'})

@app.route('/api/format-json', methods=['POST'])
def format_json():
    """格式化JSON"""
    data = request.json
    value = data.get('value', '')
    
    formatted = format_json_value(value)
    return jsonify({
        'success': True,
        'formatted': formatted['formatted'],
        'is_json': formatted['is_json']
    })

@app.route('/api/test-connection', methods=['GET'])
def test_connection():
    """测试ETCD连接"""
    features_config = get_features_config()
    if not features_config['enable_connection_test']:
        return jsonify({'success': False, 'error': '连接测试功能已禁用'})
    
    logger.info("测试ETCD连接...")
    result = run_etcdctl(["endpoint", "health"])
    
    if result['code'] == 0:
        return jsonify({'success': True, 'message': '连接成功', 'output': result['output']})
    else:
        # 如果endpoint health失败，尝试用get命令测试
        logger.info("endpoint health失败，尝试用get命令测试...")
        test_result = run_etcdctl(["get", "/test"])
        if test_result['code'] == 0:
            return jsonify({'success': True, 'message': '连接成功', 'output': 'ETCD服务正常'})
        else:
            return jsonify({'success': False, 'error': result['error'] or '连接失败'})

@app.route('/api/restart', methods=['POST'])
def restart_server():
    """重启服务器（重新加载配置）"""
    try:
        # 重新加载配置
        initialize_config()
        logger.info("配置已重新加载")
        return jsonify({'success': True, 'message': '配置已重新加载'})
    except Exception as e:
        logger.error(f"重新加载配置失败: {e}")
        return jsonify({'success': False, 'error': f'重新加载配置失败: {str(e)}'})

def manual_test_connection():
    """手动测试连接（用于启动时的测试）"""
    logger.info("手动测试ETCD连接...")
    result = run_etcdctl(["endpoint", "health"])
    
    if result['code'] == 0:
        logger.info(f"✓ ETCD连接成功: {result['output'][:100]}...")
        return True
    else:
        logger.info("endpoint health失败，尝试用get命令测试...")
        test_result = run_etcdctl(["get", "/test"])
        if test_result['code'] == 0:
            logger.info("✓ ETCD连接成功（通过get测试）")
            return True
        else:
            logger.error(f"✗ ETCD连接失败: {result['error'] or test_result['error']}")
            return False

if __name__ == '__main__':
    # 创建必要的目录
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    web_config = get_web_config()
    etcd_config = get_etcd_config()
    
    print("=" * 60)
    print("ETCD Web管理工具启动中...")
    print(f"配置文件: {CONFIG_FILE}")
    print(f"ETCD端点: {etcd_config['endpoint']}")
    print(f"用户名: {etcd_config['username']}")
    print(f"etcdctl路径: {etcd_config['etcdctl_path']}")
    print(f"Web服务器: http://{web_config['host']}:{web_config['port']}")
    print("=" * 60)
    
    # 手动测试连接
    connection_ok = manual_test_connection()
    
    if connection_ok:
        print("✓ ETCD连接成功")
    else:
        print("⚠ ETCD连接失败，但Web界面仍可启动")
        print("您可以在Web界面中重新配置连接")
    
    print("=" * 60)
    print("按 Ctrl+C 停止服务")
    print("=" * 60)
    
    app.run(
        host=web_config['host'], 
        port=web_config['port'], 
        debug=web_config['debug']
    )