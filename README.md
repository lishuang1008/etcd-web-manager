# ETCD Web可视化管理器
## 🌐 语言选择 / Language Selection

- [中文文档 🇨🇳](README.md)
- [English Documentation 🇺🇸](README_en.md)

基于Web的ETCD可视化管理工具，支持Key/Value的增删改查、JSON格式化、数据导出等功能。

## 🚀 功能特性

- **🎯 可视化界面**: 基于Web的现代化管理界面
- **🔍 实时搜索**: 支持Key的实时搜索和过滤
- **📊 数据统计**: 显示总Key数和各类统计信息
- **📝 增删改查**: 完整的Key/Value管理功能
- **🎨 JSON支持**: 自动格式化、验证和语法高亮
- **📤 数据导出**: 支持导出为JSON文件
- **⚙️ 配置管理**: 图形化配置文件管理
- **🔌 连接测试**: 一键测试ETCD连接状态
- **📱 响应式设计**: 适配各种屏幕尺寸
- **🔒 认证支持**: 支持ETCD用户名密码认证

## 📦 安装部署

### 环境要求
- Python 3.6+
- etcdctl命令行工具
- 现代Web浏览器（Chrome/Firefox/Edge等）

### 快速开始

```bash
# 克隆或下载项目
git clone <项目地址>
cd etcd-web-manager

# 安装依赖
pip install -r requirements.txt

# 启动应用
python main.py
```

应用启动后会自动打开浏览器，访问 `http://localhost:5000`

## 🛠️ 配置说明

首次运行会自动创建配置文件 `config.ini`：

```ini
[etcd]
# ETCD服务器地址
endpoint = 127.0.0.1:2379
# 认证用户名（如果没有认证请留空）
username = 
# 认证密码（如果没有认证请留空）
password = 
# etcdctl.exe路径（如果不在PATH中，请指定完整路径）
etcdctl_path = etcdctl.exe

[web]
# Web服务器监听地址
host = 0.0.0.0
# Web服务器监听端口
port = 5000
# 是否启用调试模式
debug = true

[features]
# 是否启用连接测试
enable_connection_test = true
# 是否启用JSON验证
enable_json_validation = true
# 默认显示格式：all/json/text/binary
default_format = all
```

## 🖥️ 使用界面

### 主界面布局
```
+---------------------------------------------------+
|               ETCD可视化管理器                   |
+-------------------+------------------------------+
|  左侧面板         |        右侧面板              |
|  +-------------+  |  +------------------------+  |
|  | 工具栏       |  |  | Key详情              |  |
|  +-------------+  |  +------------------------+  |
|  | 搜索过滤     |  |  | Key: /example/key    |  |
|  +-------------+  |  | Type: JSON           |  |
|  | 统计信息     |  |  | Size: 1.2 KB        |  |
|  | 总数: 150    |  |  | +------------------------+  |
|  | 显示: 50     |  |  | | Value:              |  |
|  | JSON: 30     |  |  |   {                |  |
|  | 文本: 15     |  |  |     "name": "test"|  |
|  | 二进制: 5    |  |  |   }                |  |
|  +-------------+  |  +------------------------+  |
|  | Key列表      |  |  | 操作按钮            |  |
|  | □ /key1      |  |  | [复制][编辑]        |  |
|  | □ /key2      |  |  +------------------------+  |
|  | □ /key3      |  |                              |
|  +-------------+  |                              |
|  | 状态栏       |  |                              |
|  +-------------+  |                              |
+-------------------+------------------------------+
```

### 功能说明

#### 1. 工具栏
- **刷新**: 重新加载所有Key
- **添加**: 创建新的Key/Value
- **编辑**: 修改选中的Key
- **删除**: 删除选中的Key
- **导出JSON**: 导出选中的Key为JSON文件
- **配置**: 打开系统配置界面

#### 2. 搜索和过滤
- **搜索框**: 实时搜索Key名称
- **格式过滤**: 按JSON/文本/二进制格式过滤

#### 3. 统计信息
- 显示总Key数量
- 显示过滤后的Key数量
- 按类型统计（JSON、文本、二进制、空值）

#### 4. Key列表
- 显示所有Key及其预览值
- 支持多选（复选框）
- 点击Key查看详情
- 显示Key类型和大小

#### 5. Key详情面板
- 显示完整的Key路径
- 显示Value的格式化视图
- 支持JSON格式化/原始视图切换
- 支持JSON验证
- 支持复制Key/Value

## 🔧 详细功能

### 1. Key管理
- **查看所有Key**: 以表格形式展示所有Key/Value
- **搜索Key**: 支持实时搜索Key名称
- **过滤Key**: 按数据类型（JSON/文本/二进制）过滤
- **查看详情**: 点击Key查看完整Value

### 2. 添加/编辑Key
```json
// JSON格式示例
{
  "name": "test",
  "value": 123,
  "enabled": true,
  "config": {
    "timeout": 30,
    "retries": 3
  }
}

// 文本格式示例
This is a plain text value
```

### 3. JSON支持
- **自动格式化**: 自动识别并格式化JSON数据
- **语法高亮**: 彩色高亮显示JSON结构
- **格式验证**: 验证JSON格式是否正确
- **时间戳转换**: 自动识别并转换Unix时间戳
- **格式化切换**: 在格式化视图和原始视图间切换

### 4. 数据导出
- **选择导出**: 选择特定Key导出
- **全量导出**: 导出所有Key
- **JSON格式**: 导出为标准JSON文件
- **保持结构**: 保持原始数据类型

### 5. 配置管理
- **ETCD配置**: 服务器地址、认证信息等
- **Web配置**: 监听地址、端口、调试模式
- **功能配置**: 启用/禁用特定功能
- **实时测试**: 测试配置是否正确
- **配置保存**: 保存配置并重新加载

### 6. 连接管理
- **连接测试**: 一键测试ETCD连接状态
- **状态显示**: 实时显示连接状态
- **错误提示**: 详细的错误信息提示
- **自动重连**: 配置变更后自动重连

## 📁 项目结构

```
etcd-web-manager/
├── main.py                    # 主入口文件
├── app.py                     # Flask应用核心
├── run.py                     # 简化启动脚本
├── build.py                   # 打包脚本
├── setup.py                   # 安装配置
├── config.ini                 # 配置文件
├── requirements.txt           # Python依赖
├── check_config.py           # 配置检查工具
├── README.md                  # 说明文档
├── templates/                 # HTML模板
│   └── index.html            # 主界面
└── static/                    # 静态资源
    ├── css/
    │   └── style.css         # 样式文件
    └── js/
        └── main.js           # 前端逻辑
```

## 🚀 多种运行方式

### 1. 使用增强版主入口（推荐）
```bash
python main.py
```
特点：自动打开浏览器，更好的启动日志和用户体验

### 2. 使用简化启动脚本
```bash
python run.py
```
特点：自动检查依赖，简化启动流程

### 3. 使用原始Flask应用
```bash
python app.py
```
特点：保持原始兼容性

### 4. 使用Flask命令行
```bash
# 设置环境变量
export FLASK_APP=app.py
export FLASK_ENV=development

# 启动应用
flask run
```

### 5. 打包为独立EXE
```bash
# 安装打包工具
pip install pyinstaller

# 运行打包脚本
python build.py

# 运行打包后的程序
cd dist
./etcd-web-manager.exe  # Windows
./etcd-web-manager      # Linux/macOS
```

## ⚙️ 配置文件详解

### [etcd] 部分
| 配置项       | 说明            | 默认值             | 示例               |
| ------------ | --------------- | ------------------ | ------------------ |
| endpoint     | ETCD服务器地址  | 127.0.0.1:2379 | 192.168.1.100:2379 |
| username     | 认证用户名      | root               | admin              |
| password     | 认证密码        |                | password123        |
| etcdctl_path | etcdctl工具路径 | etcdctl.exe        | /usr/bin/etcdctl   |

### [web] 部分
| 配置项 | 说明     | 默认值  | 示例      |
| ------ | -------- | ------- | --------- |
| host   | 监听地址 | 0.0.0.0 | 127.0.0.1 |
| port   | 监听端口 | 5000    | 8080      |
| debug  | 调试模式 | true    | false     |

### [features] 部分
| 配置项                 | 说明         | 默认值 | 示例  |
| ---------------------- | ------------ | ------ | ----- |
| enable_connection_test | 启用连接测试 | true   | false |
| enable_json_validation | 启用JSON验证 | true   | false |
| default_format         | 默认显示格式 | all    | json  |

## 🐛 故障排除

### 常见问题

#### 1. ETCD连接失败
```bash
错误：连接ETCD失败
```
**解决方案：**
- 检查ETCD服务是否运行：`etcdctl endpoint health`
- 检查网络连接：`ping <etcd_host>`
- 验证配置信息：endpoint、username、password是否正确
- 检查防火墙设置：确保端口可访问

#### 2. etcdctl命令找不到
```bash
错误：未找到 etcdctl
```
**解决方案：**
- 下载etcdctl工具：[ETCD Releases](https://github.com/etcd-io/etcd/releases)
- 设置正确路径：修改config.ini中的etcdctl_path
- 添加到系统PATH：将etcdctl所在目录加入PATH

#### 3. 端口被占用
```bash
错误：Address already in use
```
**解决方案：**
- 修改监听端口：修改config.ini中的port设置
- 关闭占用进程：查找并关闭占用端口的进程
- 使用其他端口：如8080、8000等

#### 4. 权限不足
```bash
错误：Permission denied
```
**解决方案：**
- 使用管理员权限运行
- 检查文件读写权限
- 检查ETCD访问权限

#### 5. JSON格式错误
```bash
错误：Invalid JSON format
```
**解决方案：**
- 使用JSON验证功能检查格式
- 使用JSON格式化工具修复格式
- 参考JSON规范：[JSON.org](https://www.json.org/)

### 调试模式
启用调试模式获取详细日志：
```ini
[web]
debug = true
```

查看日志输出：
```bash
# 控制台查看实时日志
python app.py

# 查看错误日志
# Windows: 查看控制台输出
# Linux: tail -f nohup.out
```

## 🔄 更新日志

### v1.0.0 (当前版本)
- ✅ 基础ETCD管理功能
- ✅ Web图形化界面
- ✅ JSON格式支持
- ✅ 数据导出功能
- ✅ 配置管理界面
- ✅ 连接测试功能
- ✅ 打包为EXE支持

### 计划功能
- [ ] 批量操作支持
- [ ] 数据导入功能
- [ ] 权限管理系统
- [ ] 数据备份恢复
- [ ] 监控告警功能
- [ ] 多语言支持

## 🤝 贡献指南

### 开发环境设置
```bash
# 克隆项目
git clone <repository-url>
cd etcd-web-manager

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 安装开发依赖
pip install -r requirements.txt
```
### 开发环境运行
```bash
# 克隆项目
# 安装依赖
pip install -r requirements.txt

# 运行应用（推荐）
python main.py

# 或者使用简化版
python run.py

# 或者使用原始版
python app.py
```
### 打包部署
```bash
# 打包为EXE
python build.py

# 运行打包后的程序
cd dist/etcd-web-manager
启动.bat
# 或者直接运行
etcd-web-manager.exe
```
### 代码规范
- 遵循PEP 8 Python代码规范
- 使用有意义的变量名和函数名
- 添加必要的注释和文档
- 编写单元测试

### 提交更改
1. Fork项目仓库
2. 创建特性分支：`git checkout -b feature/AmazingFeature`
3. 提交更改：`git commit -m 'Add some AmazingFeature'`
4. 推送到分支：`git push origin feature/AmazingFeature`
5. 提交Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [ETCD](https://etcd.io/) - 分布式键值存储系统
- [Flask](https://flask.palletsprojects.com/) - Python Web框架
- [PyInstaller](https://pyinstaller.org/) - Python打包工具
- 所有贡献者和用户

## 📞 支持与反馈

### 问题报告
如果你遇到任何问题或有改进建议：
1. 查看[故障排除](#故障排除)章节
2. 在GitHub提交Issue
3. 提供详细的错误信息和环境信息

### 功能请求
欢迎提出新功能建议：
1. 描述功能需求和使用场景
2. 说明预期效果
3. 提供可能的实现方案

### 联系方式
- GitHub Issues: [项目Issues页面]
- 文档更新: 提交Pull Request

---

**温馨提示**: 生产环境使用前，请在测试环境充分验证。建议定期备份重要数据。

---

*最后更新: 2025年12月12*  
*版本: 1.0.0*  
*作者: *