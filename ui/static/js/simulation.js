/**
 * 仿真界面交互脚本
 */

// 建立Socket.IO连接
const socket = io();

// DOM元素
const btnStart = document.getElementById('btn-start');
const btnPause = document.getElementById('btn-pause');
const btnStop = document.getElementById('btn-stop');
const speedFactor = document.getElementById('speed-factor');
const speedValue = document.getElementById('speed-value');
const simState = document.getElementById('sim-state');
const simTime = document.getElementById('sim-time');
const vehicleCount = document.getElementById('vehicle-count');
const scenarioSelect = document.getElementById('scenario-select');
const btnLoadScenario = document.getElementById('btn-load-scenario');
const btnFullscreen = document.getElementById('btn-fullscreen');
const simulationCanvas = document.getElementById('simulation-canvas');
const chatInput = document.getElementById('chat-input');
const btnSend = document.getElementById('btn-send');
const chatMessages = document.getElementById('chat-messages');

// 仿真状态
let simulationStatus = {
    state: 'STOPPED',
    currentTime: 0,
    vehicleCount: 0
};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    // 添加连接状态提示
    addSystemMessage('正在连接到服务器...');
    
    // 获取初始仿真状态
    fetchSimulationStatus();
    
    // 设置事件监听器
    setupEventListeners();
    
    // 设置Socket.IO事件处理器
    setupSocketHandlers();
});

/**
 * 设置事件监听器
 */
function setupEventListeners() {
    // 仿真控制按钮
    btnStart.addEventListener('click', () => {
        sendSimulationCommand('start');
    });
    
    btnPause.addEventListener('click', () => {
        sendSimulationCommand('pause');
    });
    
    btnStop.addEventListener('click', () => {
        sendSimulationCommand('stop');
    });
    
    // 仿真速度滑块
    speedFactor.addEventListener('input', () => {
        const value = speedFactor.value;
        speedValue.textContent = value;
        sendSimulationCommand('set_speed', { speed_factor: parseFloat(value) });
    });
    
    // 场景加载
    btnLoadScenario.addEventListener('click', () => {
        const scenarioId = scenarioSelect.value;
        if (scenarioId) {
            sendSimulationCommand('load_scenario', { scenario_id: scenarioId });
        } else {
            addSystemMessage('请先选择一个场景');
        }
    });
    
    // 全屏按钮
    btnFullscreen.addEventListener('click', () => {
        if (simulationCanvas.requestFullscreen) {
            simulationCanvas.requestFullscreen();
        }
    });
    
    // AI对话
    btnSend.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });
}

/**
 * 设置Socket.IO事件处理器
 */
function setupSocketHandlers() {
    // 连接事件
    socket.on('connect', () => {
        console.log('已连接到服务器');
        addSystemMessage('已成功连接到服务器');
    });
    
    // 连接错误事件
    socket.on('connect_error', (error) => {
        console.error('连接错误:', error);
        addSystemMessage(`连接服务器失败: ${error.message}`);
    });
    
    // 断开连接事件
    socket.on('disconnect', (reason) => {
        console.log('与服务器断开连接:', reason);
        addSystemMessage(`与服务器断开连接: ${reason}`);
    });
    
    // 重连尝试事件
    socket.io.on('reconnect_attempt', (attempt) => {
        console.log(`尝试重新连接 (${attempt})...`);
        addSystemMessage(`尝试重新连接 (${attempt})...`);
    });
    
    // 重连成功事件
    socket.io.on('reconnect', (attempt) => {
        console.log(`重新连接成功 (${attempt})`);
        addSystemMessage(`重新连接成功 (${attempt})`);
    });
    
    // 仿真结果事件
    socket.on('simulation_result', (data) => {
        console.log('收到仿真结果:', data);
        
        // 更新UI或显示消息
        if (data.status === 'success') {
            // 成功执行命令
            addSystemMessage(`命令执行成功: ${data.message || ''}`);
        } else {
            // 命令执行失败
            addSystemMessage(`仿真命令执行失败: ${data.message || '未知错误'}`);
            console.error('仿真命令执行失败:', data.message);
        }
    });
    
    // 仿真状态更新事件
    socket.on('simulation_status_update', (status) => {
        console.log('收到仿真状态更新:', status);
        updateSimulationStatus(status);
    });
    
    // AI响应事件
    socket.on('ai_response', (data) => {
        console.log('收到AI响应:', data);
        addAIMessage(data.text);
        
        // 处理AI建议的操作
        if (data.actions && data.actions.length > 0) {
            handleAIActions(data.actions);
        }
    });
    
    // 错误事件
    socket.on('error', (error) => {
        console.error('Socket.IO错误:', error);
        addSystemMessage(`发生错误: ${error.message || '未知错误'}`);
    });
}

/**
 * 发送仿真命令
 * @param {string} command - 命令名称
 * @param {Object} params - 命令参数
 */
function sendSimulationCommand(command, params = {}) {
    try {
        socket.emit('simulation_command', {
            command: command,
            params: params
        });
        console.log(`发送仿真命令: ${command}`, params);
    } catch (error) {
        console.error(`发送命令 ${command} 失败:`, error);
        addSystemMessage(`发送命令失败: ${error.message || '未知错误'}`);
    }
}

/**
 * 发送聊天消息
 */
function sendChatMessage() {
    const message = chatInput.value.trim();
    if (message) {
        try {
            // 添加用户消息到聊天界面
            addUserMessage(message);
            
            // 发送消息到服务器
            socket.emit('ai_message', {
                message: message
            });
            console.log('发送AI消息:', message);
            
            // 清空输入框
            chatInput.value = '';
        } catch (error) {
            console.error('发送聊天消息失败:', error);
            addSystemMessage(`发送消息失败: ${error.message || '未知错误'}`);
        }
    }
}

/**
 * 添加系统消息到聊天界面
 * @param {string} message - 消息内容
 */
function addSystemMessage(message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message system-message';
    messageDiv.innerHTML = `<div class="message-content">${message}</div>`;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * 添加用户消息到聊天界面
 * @param {string} message - 消息内容
 */
function addUserMessage(message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user-message';
    messageDiv.innerHTML = `<div class="message-content">${message}</div>`;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * 添加AI消息到聊天界面
 * @param {string} message - 消息内容
 */
function addAIMessage(message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message ai-message';
    messageDiv.innerHTML = `<div class="message-content">${message}</div>`;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * 处理AI建议的操作
 * @param {Array} actions - 操作列表
 */
function handleAIActions(actions) {
    actions.forEach(action => {
        try {
            switch (action.type) {
                case 'load_scenario':
                    // 加载场景
                    scenarioSelect.value = action.scenario_id;
                    btnLoadScenario.click();
                    break;
                    
                case 'set_parameter':
                    // 设置参数
                    sendSimulationCommand('set_parameter', {
                        name: action.name,
                        value: action.value
                    });
                    break;
                    
                case 'start_simulation':
                    // 开始仿真
                    btnStart.click();
                    break;
                    
                default:
                    console.log('未知的AI操作类型:', action.type);
            }
        } catch (error) {
            console.error(`执行AI操作 ${action.type} 失败:`, error);
            addSystemMessage(`执行AI建议的操作失败: ${error.message || '未知错误'}`);
        }
    });
}

/**
 * 获取仿真状态
 */
function fetchSimulationStatus() {
    fetch('/api/simulation/status')
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP错误: ${response.status}`);
            }
            return response.json();
        })
        .then(status => {
            console.log('获取仿真状态成功:', status);
            updateSimulationStatus(status);
        })
        .catch(error => {
            console.error('获取仿真状态失败:', error);
            addSystemMessage(`获取仿真状态失败: ${error.message}`);
        });
}

/**
 * 更新仿真状态UI
 * @param {Object} status - 仿真状态对象
 */
function updateSimulationStatus(status) {
    simulationStatus = status;
    
    // 更新状态显示
    let stateText = '未知';
    switch (status.state) {
        case 'STOPPED':
            stateText = '已停止';
            break;
        case 'RUNNING':
            stateText = '运行中';
            break;
        case 'PAUSED':
            stateText = '已暂停';
            break;
        case 'ERROR':
            stateText = '错误';
            break;
    }
    
    simState.textContent = stateText;
    simTime.textContent = status.current_time.toFixed(1);
    vehicleCount.textContent = status.vehicle_count;
    
    // 更新按钮状态
    updateButtonStates(status.state);
}

/**
 * 更新按钮状态
 * @param {string} state - 仿真状态
 */
function updateButtonStates(state) {
    switch (state) {
        case 'STOPPED':
            btnStart.disabled = false;
            btnPause.disabled = true;
            btnStop.disabled = true;
            break;
            
        case 'RUNNING':
            btnStart.disabled = true;
            btnPause.disabled = false;
            btnStop.disabled = false;
            break;
            
        case 'PAUSED':
            btnStart.disabled = false;
            btnPause.disabled = true;
            btnStop.disabled = false;
            break;
            
        case 'ERROR':
            btnStart.disabled = true;
            btnPause.disabled = true;
            btnStop.disabled = false;
            break;
    }
}