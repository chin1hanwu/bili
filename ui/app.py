# -*- coding: utf-8 -*-

"""
用户界面应用模块

该模块提供了基于Flask的Web应用界面，用于展示交通仿真结果和AI对话交互。
"""

import os
import logging
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
from ai.dialog import VolcanoAI

logger = logging.getLogger(__name__)

# 配置日志记录
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def create_app():
    """
    创建并配置Flask应用
    
    Returns:
        Flask应用实例
    """
    app = Flask(__name__,
                template_folder='templates',
                static_folder='static')
    
    # 配置应用
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_key')
    
    # 初始化SocketIO
    socketio = SocketIO(app, cors_allowed_origins="*", logger=True, engineio_logger=True)
    
    # 注册路由
    register_routes(app)
    
    # 注册Socket.IO事件处理器
    register_socketio_handlers(socketio)
    
    return app, socketio

def register_routes(app):
    """
    注册HTTP路由
    
    Args:
        app: Flask应用实例
    """
    @app.route('/')
    def index():
        """
        首页路由
        """
        return render_template('index.html')
    
    @app.route('/simulation')
    def simulation():
        """
        仿真页面路由
        """
        return render_template('simulation.html')
    
    @app.route('/api/simulation/status')
    def simulation_status():
        """
        获取仿真状态API
        """
        # TODO: 从仿真引擎获取状态
        status = {
            'state': 'STOPPED',
            'current_time': 0,
            'vehicle_count': 0
        }
        return jsonify(status)

def register_socketio_handlers(socketio):
    """
    注册Socket.IO事件处理器
    
    Args:
        socketio: SocketIO实例
    """
    @socketio.on('connect')
    def handle_connect():
        """
        处理客户端连接事件
        """
        logger.info('客户端已连接')
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """
        处理客户端断开连接事件
        """
        logger.info('客户端已断开连接')
    
    @socketio.on('simulation_command')
    def handle_simulation_command(data):
        """
        处理仿真控制命令
        
        Args:
            data: 命令数据字典
        """
        command = data.get('command')
        params = data.get('params', {})
        
        logger.info(f'收到仿真命令: {command}, 参数: {params}')
        
        # 调用SUMO引擎执行命令
        try:
            # 尝试导入和使用SUMO引擎
            try:
                from simulation.engine import SumoEngine
                result = SumoEngine.execute_command(command, params)
                logger.info(f'命令执行结果: {result}')
            except ImportError as ie:
                logger.error(f'SUMO引擎导入失败: {str(ie)}')
                result = {'status': 'error', 'message': f'SUMO引擎未配置: {str(ie)}'}
            except Exception as e:
                logger.error(f'命令执行失败: {str(e)}')
                result = {'status': 'error', 'message': f'命令执行失败: {str(e)}'}
        except Exception as outer_e:
            logger.error(f'处理命令时发生未知错误: {str(outer_e)}')
            result = {'status': 'error', 'message': f'系统错误: {str(outer_e)}'}
        
        # 返回命令执行结果
        if 'status' not in result:
            result = {
                'status': 'success',
                'message': f'命令 {command} 已执行'
            }
        
        logger.debug(f'发送仿真结果: {result}')
        socketio.emit('simulation_result', result)
    
    # 在socketio事件处理器前初始化AI实例
    try:
        volcano_ai = VolcanoAI()
        logger.info('AI助手初始化成功')
    except Exception as e:
        logger.error(f'AI助手初始化失败: {str(e)}')
        volcano_ai = None
    
    @socketio.on('ai_message')
    def handle_ai_message(data):
        message = data.get('message', '')
        
        logger.info(f'收到AI对话消息: {message}')
        
        try:
            # 首先生成AI响应
            if volcano_ai:
                response_text = volcano_ai.generate_response(message)
            else:
                response_text = "AI助手暂时不可用，请稍后再试"
            
            # 尝试执行相关命令（如果需要）
            command_result = None
            try:
                from simulation.engine import SumoEngine
                # 这里应该先分析消息，确定是否需要执行命令
                # 简化处理，不直接执行命令
                command_result = "命令已接收，但需要进一步处理"
            except ImportError:
                logger.warning('SUMO引擎未正确安装，无法执行命令')
                command_result = "SUMO引擎未安装，无法执行仿真命令"
            except Exception as cmd_err:
                logger.error(f'执行命令失败: {str(cmd_err)}')
                command_result = f"命令执行失败: {str(cmd_err)}"
            
            # 构建响应
            if command_result:
                response = {
                    'text': f'{response_text}\n\n系统信息: {command_result}',
                    'actions': []
                }
            else:
                response = {
                    'text': response_text,
                    'actions': []
                }
                
        except Exception as e:
            logger.error(f'AI处理失败: {str(e)}')
            response = {
                'text': f'对话服务处理出错: {str(e)}',
                'actions': []
            }
        
        logger.debug(f'发送AI响应: {response}')
        socketio.emit('ai_response', response)

# 创建应用和SocketIO实例
app, socketio = create_app()

# 如果直接运行此文件，则启动应用
if __name__ == '__main__':
    logger.info('启动Web服务器...')
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)