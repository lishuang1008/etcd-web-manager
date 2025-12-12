// 全局状态
let state = {
    keys: [],
    selectedKeys: new Set(),
    currentKey: null,
    currentValue: null,
    currentIsJson: false,
    showFormatted: true,
    searchTimeout: null,
    appConfig: null,
    connectionStatus: 'disconnected',
    stats: {
        total: 0,
        filtered: 0,
        jsonCount: 0,
        textCount: 0,
        binaryCount: 0,
        emptyCount: 0
    }
};

// DOM元素
const elements = {
    keyListBody: document.getElementById('keyListBody'),
    loading: document.getElementById('loading'),
    emptyState: document.getElementById('emptyState'),
    statusBar: document.getElementById('statusBar'),
    statsBar: document.getElementById('statsBar'),
    statsText: document.getElementById('statsText'),
    detailKey: document.getElementById('detailKey'),
    detailType: document.getElementById('detailType'),
    detailSize: document.getElementById('detailSize'),
    detailValue: document.getElementById('detailValue'),
    formatBtn: document.getElementById('formatBtn'),
    validateBtn: document.getElementById('validateBtn'),
    editDialog: document.getElementById('editDialog'),
    configDialog: document.getElementById('configDialog'),
    deleteDialog: document.getElementById('deleteDialog'),
    dialogTitle: document.getElementById('dialogTitle'),
    editKey: document.getElementById('editKey'),
    editValue: document.getElementById('editValue'),
    deleteMessage: document.getElementById('deleteMessage'),
    searchInput: document.getElementById('searchInput'),
    formatFilter: document.getElementById('formatFilter'),
    selectAll: document.getElementById('selectAll'),
    connectionStatus: document.getElementById('connectionStatus'),
    statusDot: document.getElementById('statusDot'),
    statusText: document.getElementById('statusText'),

    // 配置对话框元素
    configEndpoint: document.getElementById('configEndpoint'),
    configUsername: document.getElementById('configUsername'),
    configPassword: document.getElementById('configPassword'),
    configEtcdctlPath: document.getElementById('configEtcdctlPath'),
    configHost: document.getElementById('configHost'),
    configPort: document.getElementById('configPort'),
    configDebug: document.getElementById('configDebug'),
    configEnableTest: document.getElementById('configEnableTest'),
    configEnableValidation: document.getElementById('configEnableValidation'),
    configDefaultFormat: document.getElementById('configDefaultFormat'),
    configTestResult: document.getElementById('configTestResult')
};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    console.log("ETCD Web管理器初始化...");
    loadConfig();
});

// 加载配置
async function loadConfig() {
    try {
        updateConnectionStatus('connecting', '正在连接...');

        const response = await fetch('/api/config');
        const data = await response.json();

        if (data.success) {
            state.appConfig = data;
            console.log("配置加载成功:", data);

            // 更新页面显示
            updateConfigDisplay();

            // 测试连接
            await testConnection();

            // 加载keys
            await refreshKeys();
        } else {
            showError('加载配置失败: ' + data.error);
            updateConnectionStatus('disconnected', '配置加载失败');
        }
    } catch (error) {
        console.error("加载配置错误:", error);
        showError('加载配置失败: ' + error.message);
        updateConnectionStatus('disconnected', '连接失败');
    }
}

// 更新配置显示
function updateConfigDisplay() {
    if (!state.appConfig) return;

    // 设置默认格式
    const defaultFormat = state.appConfig.features.default_format || 'all';
    elements.formatFilter.value = defaultFormat;

    // 根据配置启用/禁用功能
    const enableValidation = state.appConfig.features.enable_json_validation;
    elements.validateBtn.disabled = !enableValidation;
}

// 更新连接状态
function updateConnectionStatus(status, message) {
    state.connectionStatus = status;

    if (elements.statusDot) {
        elements.statusDot.className = 'status-dot ' + status;
    }

    if (elements.statusText) {
        elements.statusText.textContent = message || getStatusText(status);
    }
}

function getStatusText(status) {
    switch (status) {
        case 'connected': return '已连接';
        case 'disconnected': return '未连接';
        case 'connecting': return '连接中...';
        default: return '未知状态';
    }
}

// 更新统计信息
function updateStats() {
    if (!elements.statsText) return;

    const { total, filtered, jsonCount, textCount, binaryCount, emptyCount } = state.stats;

    let statsHTML = `
        <div class="stats-info">
            <div class="stat-item">
                <span class="stat-label">总数:</span>
                <span class="stat-value">${total}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">显示:</span>
                <span class="stat-value">${filtered}</span>
            </div>
    `;

    if (jsonCount > 0) {
        statsHTML += `
            <div class="stat-item">
                <span class="stat-label">JSON:</span>
                <span class="stat-value">${jsonCount}</span>
            </div>
        `;
    }

    if (textCount > 0) {
        statsHTML += `
            <div class="stat-item">
                <span class="stat-label">文本:</span>
                <span class="stat-value">${textCount}</span>
            </div>
        `;
    }

    if (binaryCount > 0) {
        statsHTML += `
            <div class="stat-item">
                <span class="stat-label">二进制:</span>
                <span class="stat-value">${binaryCount}</span>
            </div>
        `;
    }

    if (emptyCount > 0) {
        statsHTML += `
            <div class="stat-item">
                <span class="stat-label">空值:</span>
                <span class="stat-value">${emptyCount}</span>
            </div>
        `;
    }

    statsHTML += `</div>`;

    elements.statsText.innerHTML = statsHTML;
}

// 测试连接
async function testConnection() {
    try {
        updateConnectionStatus('connecting', '测试连接中...');

        const response = await fetch('/api/test-connection');
        const data = await response.json();

        if (data.success) {
            console.log("ETCD连接成功:", data.message);
            updateConnectionStatus('connected', '已连接');
            updateStatus("ETCD连接正常");
            return true;
        } else {
            console.error("ETCD连接失败:", data.error);
            updateConnectionStatus('disconnected', '连接失败');
            showError(`ETCD连接失败: ${data.error}`);
            return false;
        }
    } catch (error) {
        console.error("连接测试错误:", error);
        updateConnectionStatus('disconnected', '连接失败');
        showError(`连接测试失败: ${error.message}`);
        return false;
    }
}

// 防抖搜索
function debouncedSearch() {
    clearTimeout(state.searchTimeout);
    state.searchTimeout = setTimeout(() => {
        refreshKeys();
    }, 300);
}

// 应用过滤
function applyFilters() {
    refreshKeys();
}

// 刷新Key列表
async function refreshKeys() {
    try {
        showLoading(true);

        const search = elements.searchInput.value;
        const formatFilter = elements.formatFilter.value;

        console.log(`刷新Key列表，搜索: "${search}", 过滤: "${formatFilter}"`);

        const response = await fetch(`/api/keys?search=${encodeURIComponent(search)}&format=${formatFilter}`);
        const data = await response.json();

        if (data.success) {
            console.log(`加载了 ${data.total_count} 个总key，${data.filtered_count} 个过滤后的key`);

            state.keys = data.keys;

            // 更新统计信息
            state.stats.total = data.total_count || 0;
            state.stats.filtered = data.filtered_count || 0;

            // 统计各种类型的数量
            state.stats.jsonCount = 0;
            state.stats.textCount = 0;
            state.stats.binaryCount = 0;
            state.stats.emptyCount = 0;

            data.keys.forEach(key => {
                switch (key.type) {
                    case 'JSON':
                        state.stats.jsonCount++;
                        break;
                    case 'text':
                    case 'long text':
                        state.stats.textCount++;
                        break;
                    case 'binary':
                        state.stats.binaryCount++;
                        break;
                    case 'empty':
                        state.stats.emptyCount++;
                        break;
                }
            });

            // 更新统计信息显示
            updateStats();

            // 渲染列表
            renderKeyList();

            // 更新状态栏
            updateStatus(`已加载 ${data.total_count} 个Key，显示 ${data.filtered_count} 个`);

            // 清空选择
            state.selectedKeys.clear();
            elements.selectAll.checked = false;

            // 如果当前选中的key还存在，保持选中状态
            if (state.currentKey) {
                const exists = state.keys.some(k => k.key === state.currentKey);
                if (exists) {
                    await selectKey(state.currentKey);
                } else {
                    clearDetail();
                }
            }
        } else {
            showError(data.error);

            // 清空统计信息
            state.stats = {
                total: 0,
                filtered: 0,
                jsonCount: 0,
                textCount: 0,
                binaryCount: 0,
                emptyCount: 0
            };
            updateStats();
        }
    } catch (error) {
        console.error("刷新Key列表错误:", error);
        showError('加载失败: ' + error.message);

        // 清空统计信息
        state.stats = {
            total: 0,
            filtered: 0,
            jsonCount: 0,
            textCount: 0,
            binaryCount: 0,
            emptyCount: 0
        };
        updateStats();
    } finally {
        showLoading(false);
    }
}

// 显示/隐藏加载状态
function showLoading(show) {
    elements.loading.style.display = show ? 'block' : 'none';
    if (show) {
        elements.emptyState.style.display = 'none';
    }
}

// 更新状态栏
function updateStatus(message) {
    if (elements.statusBar) {
        // 创建状态栏HTML
        const now = new Date();
        const timeStr = now.toLocaleTimeString();

        elements.statusBar.innerHTML = `
            <div class="status-bar-left">${message}</div>
            <div class="status-bar-right">${timeStr}</div>
        `;
    }
    console.log("状态:", message);
}

// 显示错误
function showError(message) {
    updateStatus('错误: ' + message);
    console.error("错误:", message);
    alert('错误: ' + message);
}

// 渲染Key列表
function renderKeyList() {
    const tbody = elements.keyListBody;
    tbody.innerHTML = '';

    if (state.keys.length === 0) {
        elements.emptyState.style.display = 'block';
        return;
    }

    elements.emptyState.style.display = 'none';

    // 显示所有key，不分页
    state.keys.forEach((key, index) => {
        const isSelected = state.selectedKeys.has(key.key);
        const isCurrent = state.currentKey === key.key;

        const tr = document.createElement('tr');
        if (isSelected) tr.classList.add('selected');
        if (isCurrent) tr.classList.add('current');

        // 转义特殊字符
        const escapedKey = escapeHtml(key.key);

        tr.innerHTML = `
            <td>
                <input type="checkbox" 
                       ${isSelected ? 'checked' : ''}
                       onchange="toggleSelectKey('${escapedKey.replace(/'/g, "\\'")}', this.checked)">
            </td>
            <td onclick="selectKey('${escapedKey.replace(/'/g, "\\'")}')" style="cursor: pointer;">
                ${escapedKey}
            </td>
            <td onclick="selectKey('${escapedKey.replace(/'/g, "\\'")}')" style="cursor: pointer;">
                ${escapeHtml(key.display_value)}
            </td>
            <td>
                <span class="type-badge type-${key.type.toLowerCase().replace(' ', '-')}">
                    ${key.type}
                </span>
            </td>
            <td>${formatSize(key.size)}</td>
        `;

        tbody.appendChild(tr);
    });
}

// 格式化大小
function formatSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

// 转义HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 选择Key
async function selectKey(key) {
    try {
        console.log(`选择key: ${key}`);
        updateStatus(`正在加载 ${key}...`);

        const response = await fetch(`/api/key-detail?key=${encodeURIComponent(key)}`);
        const data = await response.json();

        console.log("Key详情响应:", data);

        if (data.success) {
            state.currentKey = data.key;
            state.currentValue = data.value;
            state.currentIsJson = data.is_json;
            state.showFormatted = true;

            // 更新详情区域
            elements.detailKey.textContent = data.key;
            elements.detailType.textContent = data.type;
            elements.detailSize.textContent = formatSize(data.size);

            // 更新Value显示
            updateValueDisplay(data.formatted, data.is_json);

            // 启用/禁用格式化按钮
            elements.formatBtn.disabled = !data.is_json;
            elements.formatBtn.innerHTML = '<i class="fas fa-code"></i> 格式化/原始';

            // 高亮选中的行
            document.querySelectorAll('#keyListBody tr').forEach(tr => {
                tr.classList.remove('current');
            });

            // 找到对应的行并高亮
            const keyRows = document.querySelectorAll('#keyListBody td:nth-child(2)');
            for (const td of keyRows) {
                if (td.textContent === key) {
                    td.closest('tr').classList.add('current');
                    break;
                }
            }

            updateStatus(`已选中: ${key}`);
        } else {
            showError(data.error);
        }
    } catch (error) {
        console.error("选择Key错误:", error);
        showError('加载失败: ' + error.message);
    }
}

// 更新Value显示
function updateValueDisplay(value, isJson) {
    const pre = elements.detailValue;

    if (isJson && state.showFormatted) {
        // 显示格式化JSON
        try {
            const jsonObj = JSON.parse(state.currentValue);
            const formatted = JSON.stringify(jsonObj, null, 2);

            // 应用语法高亮
            let html = escapeHtml(formatted);

            // 高亮JSON键
            html = html.replace(/"([^"]+)"\s*:/g, '<span class="json-key">"$1":</span>');

            // 高亮字符串值
            html = html.replace(/:\s*"([^"]*)"/g, ': <span class="json-string">"$1"</span>');

            // 高亮数字
            html = html.replace(/:\s*(-?\d+\.?\d*)/g, ': <span class="json-number">$1</span>');

            // 高亮布尔值
            html = html.replace(/\b(true|false)\b/gi, '<span class="json-boolean">$1</span>');

            // 高亮null
            html = html.replace(/\bnull\b/gi, '<span class="json-null">null</span>');

            // 高亮注释
            html = html.replace(/#(.*)$/gm, '<span class="json-comment">#$1</span>');

            pre.innerHTML = html;
        } catch (e) {
            console.error("JSON解析错误:", e);
            pre.textContent = value;
        }
    } else {
        // 显示原始文本
        pre.textContent = value;

        // 如果是JSON但显示原始格式，应用基本的高亮
        if (isJson && !state.showFormatted) {
            applyBasicJsonHighlight(pre);
        }
    }
}

// 应用基本的JSON高亮
function applyBasicJsonHighlight(preElement) {
    let html = preElement.textContent;

    // 高亮JSON键
    html = html.replace(/"([^"]+)"\s*:/g, '<span class="json-key">"$1":</span>');

    // 高亮字符串值
    html = html.replace(/:\s*"([^"]*)"/g, ': <span class="json-string">"$1"</span>');

    // 高亮数字
    html = html.replace(/:\s*(-?\d+\.?\d*)/g, ': <span class="json-number">$1</span>');

    // 高亮布尔值
    html = html.replace(/\b(true|false)\b/gi, '<span class="json-boolean">$1</span>');

    // 高亮null
    html = html.replace(/\bnull\b/gi, '<span class="json-null">null</span>');

    // 高亮注释
    html = html.replace(/#(.*)$/gm, '<span class="json-comment">#$1</span>');

    preElement.innerHTML = html;
}

// 切换格式化/原始视图
function toggleFormat() {
    if (!state.currentIsJson) return;

    state.showFormatted = !state.showFormatted;

    if (state.showFormatted) {
        // 显示格式化视图
        fetch(`/api/format-json`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ value: state.currentValue })
        })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateValueDisplay(data.formatted, true);
                    elements.formatBtn.innerHTML = '<i class="fas fa-code"></i> 格式化/原始';
                }
            });
    } else {
        // 显示原始视图
        updateValueDisplay(state.currentValue, true);
        elements.formatBtn.innerHTML = '<i class="fas fa-file-alt"></i> 格式化/原始';
    }
}

// 清空详情区域
function clearDetail() {
    state.currentKey = null;
    state.currentValue = null;

    elements.detailKey.textContent = '-';
    elements.detailType.textContent = '-';
    elements.detailSize.textContent = '-';
    elements.detailValue.textContent = '选择Key查看详情';
    elements.formatBtn.disabled = true;
}

// 全选/取消全选
function toggleSelectAll() {
    const checked = elements.selectAll.checked;

    if (checked) {
        state.keys.forEach(key => {
            state.selectedKeys.add(key.key);
        });
    } else {
        state.selectedKeys.clear();
    }

    renderKeyList();
}

// 选择/取消选择单个Key
function toggleSelectKey(key, selected) {
    if (selected) {
        state.selectedKeys.add(key);
    } else {
        state.selectedKeys.delete(key);
        elements.selectAll.checked = false;
    }

    renderKeyList();
}

// 复制详情
function copyDetail(type) {
    let text = '';

    if (type === 'key') {
        text = state.currentKey;
    } else if (type === 'value') {
        text = state.currentValue;
    }

    if (text) {
        navigator.clipboard.writeText(text)
            .then(() => {
                updateStatus(`${type === 'key' ? 'Key' : 'Value'} 已复制到剪贴板`);
            })
            .catch(err => {
                showError('复制失败: ' + err.message);
            });
    }
}

// 验证当前JSON
function validateCurrentJson() {
    if (!state.currentValue) return;

    fetch('/api/validate-json', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ value: state.currentValue })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert(data.message);
            } else {
                alert(data.error);
            }
        });
}

// 显示添加对话框
function showAddDialog() {
    elements.dialogTitle.textContent = '添加 Key';
    elements.editKey.value = '';
    elements.editValue.value = '';
    elements.editKey.disabled = false;
    elements.editDialog.classList.add('active');
    elements.editKey.focus();
}

// 显示编辑对话框
function editCurrent() {
    if (!state.currentKey) {
        alert('请先选择一个Key');
        return;
    }

    elements.dialogTitle.textContent = '编辑 Key';
    elements.editKey.value = state.currentKey;
    elements.editValue.value = state.currentValue;
    elements.editKey.disabled = true;
    elements.editDialog.classList.add('active');
    elements.editValue.focus();
}

// 编辑选中的Key
function editSelected() {
    const selectedKeys = Array.from(state.selectedKeys);

    if (selectedKeys.length === 0) {
        alert('请先选择要编辑的Key');
        return;
    }

    if (selectedKeys.length > 1) {
        alert('只能同时编辑一个Key');
        return;
    }

    selectKey(selectedKeys[0]);
    setTimeout(editCurrent, 100);
}

// 关闭对话框
function closeDialog() {
    elements.editDialog.classList.remove('active');
}

// 验证编辑框中的JSON
function validateEditJson() {
    const value = elements.editValue.value;

    fetch('/api/validate-json', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ value })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert(data.message);
            } else {
                alert(data.error);
            }
        });
}

// 格式化编辑框中的JSON
function formatEditJson() {
    const value = elements.editValue.value;

    fetch('/api/format-json', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ value })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                elements.editValue.value = data.formatted;
            } else {
                alert('格式化失败: 内容不是有效的JSON格式');
            }
        });
}

// 保存Key
function saveKey() {
    const key = elements.editKey.value.trim();
    const value = elements.editValue.value.trim();

    if (!key) {
        alert('Key不能为空');
        return;
    }

    fetch('/api/key', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ key, value })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                updateStatus(data.message);
                closeDialog();
                refreshKeys();

                // 选中新添加/编辑的key
                setTimeout(() => selectKey(key), 500);
            } else {
                alert('保存失败: ' + data.error);
            }
        });
}

// 删除选中的Key
function deleteSelected() {
    const selectedKeys = Array.from(state.selectedKeys);

    if (selectedKeys.length === 0) {
        alert('请先选择要删除的Key');
        return;
    }

    if (confirm(`确定要删除选中的 ${selectedKeys.length} 个Key吗？`)) {
        confirmDelete();
    }
}

// 确认删除
async function confirmDelete() {
    const selectedKeys = Array.from(state.selectedKeys);

    try {
        const promises = selectedKeys.map(key =>
            fetch(`/api/key/${encodeURIComponent(key)}`, {
                method: 'DELETE'
            }).then(res => res.json())
        );

        const results = await Promise.all(promises);
        const failed = results.filter(r => !r.success);

        if (failed.length === 0) {
            updateStatus(`成功删除 ${selectedKeys.length} 个Key`);
            state.selectedKeys.clear();
            refreshKeys();
            clearDetail();
        } else {
            showError(`删除失败: ${failed[0].error}`);
        }
    } catch (error) {
        showError('删除失败: ' + error.message);
    }
}

// 导出选中的Key
function exportSelected() {
    const selectedKeys = Array.from(state.selectedKeys);

    if (selectedKeys.length === 0) {
        alert('请先选择要导出的Key');
        return;
    }

    fetch('/api/export', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ keys: selectedKeys })
    })
        .then(response => {
            if (response.ok) {
                return response.blob().then(blob => {
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `etcd_export_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.json`;
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(url);
                    document.body.removeChild(a);
                    updateStatus(`已导出 ${selectedKeys.length} 个Key`);
                });
            } else {
                return response.json().then(data => {
                    throw new Error(data.error || '导出失败');
                });
            }
        })
        .catch(error => {
            showError(error.message);
        });
}

// 配置管理功能
function showConfigDialog() {
    // 显示配置文件路径
    const configFilePath = document.getElementById('configFilePath');
    if (configFilePath) {
        configFilePath.textContent = state.appConfig?.config_file || 'config.ini';
    }

    // 加载当前配置到表单
    if (state.appConfig) {
        // ETCD配置
        if (state.appConfig.etcd) {
            elements.configEndpoint.value = state.appConfig.etcd.endpoint || '';
            elements.configUsername.value = state.appConfig.etcd.username || '';
            elements.configEtcdctlPath.value = state.appConfig.etcd.etcdctl_path || '';
            // 密码不预填充
            elements.configPassword.value = '';
        }

        // Web配置 - 这里修复了默认值问题
        if (state.appConfig.web) {
            console.log("加载Web配置:", state.appConfig.web);
            elements.configHost.value = state.appConfig.web.host || '0.0.0.0';
            elements.configPort.value = state.appConfig.web.port || 5000;
            elements.configDebug.checked = state.appConfig.web.debug === true ||
                state.appConfig.web.debug === 'true' ||
                state.appConfig.web.debug === true;
        } else {
            // 如果没有web配置，使用默认值
            elements.configHost.value = '0.0.0.0';
            elements.configPort.value = 5000;
            elements.configDebug.checked = true;
        }

        // 功能配置
        if (state.appConfig.features) {
            elements.configEnableTest.checked = state.appConfig.features.enable_connection_test === true ||
                state.appConfig.features.enable_connection_test === 'true';
            elements.configEnableValidation.checked = state.appConfig.features.enable_json_validation === true ||
                state.appConfig.features.enable_json_validation === 'true';
            elements.configDefaultFormat.value = state.appConfig.features.default_format || 'all';
        }
    } else {
        // 如果没有配置，使用默认值
        elements.configHost.value = '0.0.0.0';
        elements.configPort.value = 5000;
        elements.configDebug.checked = true;
        elements.configEnableTest.checked = true;
        elements.configEnableValidation.checked = true;
        elements.configDefaultFormat.value = 'all';
    }

    elements.configDialog.classList.add('active');
    showConfigTab('etcd'); // 默认显示ETCD配置
}

function closeConfigDialog() {
    elements.configDialog.classList.remove('active');
    elements.configTestResult.innerHTML = '';
    elements.configTestResult.className = 'test-result';
}

function showConfigTab(tabName) {
    // 移除所有tab的active类
    document.querySelectorAll('.config-tab').forEach(tab => {
        tab.classList.remove('active');
    });

    // 移除所有tab内容的active类
    document.querySelectorAll('.config-tab-content').forEach(content => {
        content.classList.remove('active');
    });

    // 激活选中的tab
    document.querySelectorAll('.config-tab').forEach(tab => {
        if (tab.textContent.includes(tabName === 'etcd' ? 'ETCD配置' :
            tabName === 'web' ? 'Web服务' : '功能设置')) {
            tab.classList.add('active');
        }
    });

    // 显示对应的内容
    document.getElementById(tabName + 'Config').classList.add('active');
}

async function testCurrentConfig() {
    const testConfig = {
        etcd: {
            endpoint: elements.configEndpoint.value,
            username: elements.configUsername.value,
            password: elements.configPassword.value || (state.appConfig?.etcd?.password || ''),
            etcdctl_path: elements.configEtcdctlPath.value
        }
    };

    // 临时测试连接
    elements.configTestResult.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 测试连接中...';
    elements.configTestResult.className = 'test-result';

    try {
        const response = await fetch('/api/test-connection');
        const data = await response.json();

        if (data.success) {
            elements.configTestResult.innerHTML = `<i class="fas fa-check-circle"></i> 连接成功: ${data.message}`;
            elements.configTestResult.className = 'test-result success';
        } else {
            elements.configTestResult.innerHTML = `<i class="fas fa-times-circle"></i> 连接失败: ${data.error}`;
            elements.configTestResult.className = 'test-result error';
        }
    } catch (error) {
        elements.configTestResult.innerHTML = `<i class="fas fa-times-circle"></i> 测试失败: ${error.message}`;
        elements.configTestResult.className = 'test-result error';
    }
}

async function saveConfig() {
    const configData = {
        etcd: {
            endpoint: elements.configEndpoint.value.trim(),
            username: elements.configUsername.value.trim(),
            etcdctl_path: elements.configEtcdctlPath.value.trim()
        },
        web: {
            host: elements.configHost.value.trim(),
            port: parseInt(elements.configPort.value),
            debug: elements.configDebug.checked
        },
        features: {
            enable_connection_test: elements.configEnableTest.checked,
            enable_json_validation: elements.configEnableValidation.checked,
            default_format: elements.configDefaultFormat.value
        }
    };

    // 验证必要字段
    if (!configData.etcd.endpoint) {
        alert('ETCD端点不能为空');
        return;
    }

    if (!configData.web.host) {
        alert('监听地址不能为空');
        return;
    }

    if (isNaN(configData.web.port) || configData.web.port < 1 || configData.web.port > 65535) {
        alert('监听端口必须在1-65535之间');
        return;
    }

    // 如果有输入密码，则更新密码
    if (elements.configPassword.value) {
        configData.etcd.password = elements.configPassword.value;
    } else {
        // 如果没有输入密码，保持原密码（在服务器端处理）
        delete configData.etcd.password;
    }

    console.log("保存配置:", configData);

    try {
        const response = await fetch('/api/config', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(configData)
        });

        const data = await response.json();

        if (data.success) {
            alert(`配置已保存到: ${data.config_file || 'config.ini'}`);
            closeConfigDialog();

            // 重新加载配置
            await loadConfig();
        } else {
            alert(`保存配置失败: ${data.error}\n配置文件: ${data.config_file || 'config.ini'}`);
        }
    } catch (error) {
        alert('保存配置失败: ' + error.message);
    }
}

async function saveAndRestart() {
    await saveConfig();

    try {
        const response = await fetch('/api/restart', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const data = await response.json();

        if (data.success) {
            alert('配置已保存并重新加载。部分配置（如端口）可能需要重启应用才能生效。');
        } else {
            alert('重新加载配置失败: ' + data.error);
        }
    } catch (error) {
        alert('重新加载配置失败: ' + error.message);
    }
}