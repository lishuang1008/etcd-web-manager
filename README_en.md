# ETCD Web Visual Manager

[中文](README.md) | [Home](README_en.md)

A web-based visual management tool for ETCD, supporting Key/Value CRUD operations, JSON formatting, data export, and more.

## 🚀 Features

- **🎯 Visual Interface**: Modern web-based management interface
- **🔍 Real-time Search**: Real-time search and filtering for Keys
- **📊 Data Statistics**: Display total number of Keys and various statistics
- **📝 CRUD Operations**: Complete Key/Value management functionality
- **🎨 JSON Support**: Automatic formatting, validation, and syntax highlighting
- **📤 Data Export**: Export to JSON file
- **⚙️ Configuration Management**: GUI-based configuration file management
- **🔌 Connection Testing**: One-click ETCD connection test
- **📱 Responsive Design**: Adapts to various screen sizes
- **🔒 Authentication Support**: Supports ETCD username/password authentication

## 📦 Installation & Deployment

### Requirements
- Python 3.6+
- etcdctl command-line tool
- Modern web browser (Chrome/Firefox/Edge, etc.)

### Quick Start

```bash
# Clone or download the project
git clone <project-url>
cd etcd-web-manager

# Install dependencies
pip install -r requirements.txt

# Start the application
python main.py
```

The application will automatically open your browser to `http://localhost:5000`

## 🛠️ Configuration

On first run, a configuration file `config.ini` will be automatically created:

```ini
[etcd]
# ETCD server address
endpoint = 127.0.0.1:2379
# Authentication username (leave empty if not using authentication)
username = 
# Authentication password (leave empty if not using authentication)
password = 
# etcdctl.exe path (specify full path if not in PATH)
etcdctl_path = etcdctl.exe

[web]
# Web server listening address
host = 0.0.0.0
# Web server listening port
port = 5000
# Enable debug mode
debug = true

[features]
# Enable connection test
enable_connection_test = true
# Enable JSON validation
enable_json_validation = true
# Default display format: all/json/text/binary
default_format = all
```

## 🖥️ Interface

### Main Layout
```
+---------------------------------------------------+
|               ETCD Visual Manager                 |
+-------------------+------------------------------+
|  Left Panel       |        Right Panel           |
|  +-------------+  |  +------------------------+  |
|  | Toolbar     |  |  | Key Details           |  |
|  +-------------+  |  +------------------------+  |
|  | Search &    |  |  | Key: /example/key     |  |
|  | Filter      |  |  | Type: JSON            |  |
|  +-------------+  |  | Size: 1.2 KB          |  |
|  | Statistics  |  |  +------------------------+  |
|  | Total: 150  |  |  | Value:               |  |
|  | Showing: 50 |  |  |   {                 |  |
|  | JSON: 30    |  |  |     "name": "test"  |  |
|  | Text: 15    |  |  |   }                 |  |
|  | Binary: 5   |  |  +------------------------+  |
|  +-------------+  |  | Action Buttons        |  |
|  | Key List     |  |  | [Copy][Edit]         |  |
|  | □ /key1      |  |  +------------------------+  |
|  | □ /key2      |  |                              |
|  | □ /key3      |  |                              |
|  +-------------+  |                              |
|  | Status Bar   |  |                              |
|  +-------------+  |                              |
+-------------------+------------------------------+
```

### Function Descriptions

#### 1. Toolbar
- **Refresh**: Reload all Keys
- **Add**: Create new Key/Value
- **Edit**: Modify selected Key
- **Delete**: Delete selected Key
- **Export JSON**: Export selected Key as JSON file
- **Config**: Open system configuration interface

#### 2. Search & Filter
- **Search Box**: Real-time Key name search
- **Format Filter**: Filter by JSON/Text/Binary format

#### 3. Statistics
- Display total number of Keys
- Display filtered Key count
- Statistics by type (JSON, Text, Binary, Empty)

#### 4. Key List
- Display all Keys with preview values
- Support multi-selection (checkboxes)
- Click on Key to view details
- Display Key type and size

#### 5. Key Details Panel
- Display complete Key path
- Display formatted Value view
- Support JSON formatted/raw view toggle
- Support JSON validation
- Support copy Key/Value

## 🔧 Detailed Features

### 1. Key Management
- **View All Keys**: Display all Key/Values in table format
- **Search Keys**: Support real-time Key name search
- **Filter Keys**: Filter by data type (JSON/Text/Binary)
- **View Details**: Click Key to view complete Value

### 2. Add/Edit Key
```json
// JSON format example
{
  "name": "test",
  "value": 123,
  "enabled": true,
  "config": {
    "timeout": 30,
    "retries": 3
  }
}

// Text format example
This is a plain text value
```

### 3. JSON Support
- **Auto Formatting**: Automatically identify and format JSON data
- **Syntax Highlighting**: Color-highlighted JSON structure display
- **Format Validation**: Validate JSON format correctness
- **Timestamp Conversion**: Automatically identify and convert Unix timestamps
- **Format Toggle**: Switch between formatted and raw views

### 4. Data Export
- **Selective Export**: Export specific selected Keys
- **Full Export**: Export all Keys
- **JSON Format**: Export as standard JSON file
- **Structure Preservation**: Maintain original data types

### 5. Configuration Management
- **ETCD Configuration**: Server address, authentication info, etc.
- **Web Configuration**: Listening address, port, debug mode
- **Feature Configuration**: Enable/disable specific features
- **Real-time Testing**: Test if configuration is correct
- **Configuration Save**: Save configuration and reload

### 6. Connection Management
- **Connection Test**: One-click ETCD connection status test
- **Status Display**: Real-time connection status display
- **Error Messages**: Detailed error information
- **Auto Reconnect**: Automatically reconnect after configuration changes

## 📁 Project Structure

```
etcd-web-manager/
├── main.py                    # Main entry file
├── app.py                     # Flask application core
├── run.py                     # Simplified startup script
├── build.py                   # Build script
├── setup.py                   # Installation configuration
├── config.ini                 # Configuration file
├── requirements.txt           # Python dependencies
├── check_config.py           # Configuration check tool
├── README.md                  # Documentation
├── templates/                 # HTML templates
│   └── index.html            # Main interface
└── static/                    # Static resources
    ├── css/
    │   └── style.css         # Style file
    └── js/
        └── main.js           # Frontend logic
```

## 🚀 Multiple Running Methods

### 1. Using Enhanced Main Entry (Recommended)
```bash
python main.py
```
Features: Automatically opens browser, better startup logs and user experience

### 2. Using Simplified Startup Script
```bash
python run.py
```
Features: Automatically checks dependencies, simplified startup process

### 3. Using Original Flask Application
```bash
python app.py
```
Features: Maintains original compatibility

### 4. Using Flask Command Line
```bash
# Set environment variables
export FLASK_APP=app.py
export FLASK_ENV=development

# Start application
flask run
```

### 5. Package as Standalone EXE
```bash
# Install packaging tool
pip install pyinstaller

# Run build script
python build.py

# Run packaged program
cd dist
./etcd-web-manager.exe  # Windows
./etcd-web-manager      # Linux/macOS
```

## ⚙️ Configuration Details

### [etcd] Section
| Configuration | Description          | Default Value     | Example               |
| ------------- | -------------------- | ----------------- | --------------------- |
| endpoint      | ETCD server address  | 127.0.0.1:2379    | 192.168.1.100:2379   |
| username      | Authentication username | root              | admin                 |
| password      | Authentication password |                | password123           |
| etcdctl_path  | etcdctl tool path    | etcdctl.exe       | /usr/bin/etcdctl      |

### [web] Section
| Configuration | Description     | Default Value | Example      |
| ------------- | --------------- | ------------- | ------------ |
| host          | Listening address | 0.0.0.0      | 127.0.0.1    |
| port          | Listening port  | 5000          | 8080         |
| debug         | Debug mode      | true          | false        |

### [features] Section
| Configuration           | Description     | Default Value | Example  |
| ----------------------- | --------------- | ------------- | -------- |
| enable_connection_test  | Enable connection test | true     | false    |
| enable_json_validation  | Enable JSON validation | true     | false    |
| default_format          | Default display format | all      | json     |

## 🐛 Troubleshooting

### Common Issues

#### 1. ETCD Connection Failed
```bash
Error: Failed to connect to ETCD
```
**Solutions:**
- Check if ETCD service is running: `etcdctl endpoint health`
- Check network connection: `ping <etcd_host>`
- Verify configuration: endpoint, username, password
- Check firewall settings: Ensure port is accessible

#### 2. etcdctl Command Not Found
```bash
Error: etcdctl not found
```
**Solutions:**
- Download etcdctl tool: [ETCD Releases](https://github.com/etcd-io/etcd/releases)
- Set correct path: Modify etcdctl_path in config.ini
- Add to system PATH: Add etcdctl directory to PATH

#### 3. Port Already in Use
```bash
Error: Address already in use
```
**Solutions:**
- Change listening port: Modify port in config.ini
- Close occupying process: Find and close process using the port
- Use different port: e.g., 8080, 8000, etc.

#### 4. Insufficient Permissions
```bash
Error: Permission denied
```
**Solutions:**
- Run with administrator privileges
- Check file read/write permissions
- Check ETCD access permissions

#### 5. JSON Format Error
```bash
Error: Invalid JSON format
```
**Solutions:**
- Use JSON validation feature to check format
- Use JSON formatting tools to fix format
- Refer to JSON specification: [JSON.org](https://www.json.org/)

### Debug Mode
Enable debug mode for detailed logs:
```ini
[web]
debug = true
```

View log output:
```bash
# View real-time logs in console
python app.py

# View error logs
# Windows: View console output
# Linux: tail -f nohup.out
```

## 🔄 Changelog

### v1.0.0 (Current Version)
- ✅ Basic ETCD management functionality
- ✅ Web graphical interface
- ✅ JSON format support
- ✅ Data export functionality
- ✅ Configuration management interface
- ✅ Connection test functionality
- ✅ EXE packaging support

### Planned Features
- [ ] Batch operation support
- [ ] Data import functionality
- [ ] Permission management system
- [ ] Data backup and recovery
- [ ] Monitoring and alerting
- [ ] Multi-language support

## 🤝 Contributing

### Development Environment Setup
```bash
# Clone project
git clone <repository-url>
cd etcd-web-manager

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install development dependencies
pip install -r requirements.txt
```

### Development Environment Running
```bash
# Clone project
# Install dependencies
pip install -r requirements.txt

# Run application (recommended)
python main.py

# Or use simplified version
python run.py

# Or use original version
python app.py
```

### Packaging Deployment
```bash
# Package as EXE
python build.py

# Run packaged program
cd dist/etcd-web-manager
start.bat
# Or run directly
etcd-web-manager.exe
```

### Code Standards
- Follow PEP 8 Python code standards
- Use meaningful variable and function names
- Add necessary comments and documentation
- Write unit tests

### Submitting Changes
1. Fork the project repository
2. Create feature branch: `git checkout -b feature/AmazingFeature`
3. Commit changes: `git commit -m 'Add some AmazingFeature'`
4. Push to branch: `git push origin feature/AmazingFeature`
5. Submit Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details

## 🙏 Acknowledgments

- [ETCD](https://etcd.io/) - Distributed key-value store system
- [Flask](https://flask.palletsprojects.com/) - Python web framework
- [PyInstaller](https://pyinstaller.org/) - Python packaging tool
- All contributors and users

## 📞 Support & Feedback

### Issue Reporting
If you encounter any issues or have improvement suggestions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Submit an Issue on GitHub
3. Provide detailed error information and environment information

### Feature Requests
Welcome to suggest new features:
1. Describe feature requirements and usage scenarios
2. Explain expected results
3. Provide possible implementation solutions

### Contact
- GitHub Issues: [Project Issues Page]
- Documentation Updates: Submit Pull Request

---

**Note**: Before using in production environment, fully test in a development environment. Regular backup of important data is recommended.

---

*Last Updated: December 12, 2025*  
*Version: 1.0.0*  
*Author: *