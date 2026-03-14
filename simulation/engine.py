#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
仿真引擎核心模块

该模块提供了仿真引擎的核心功能，负责管理仿真时钟和状态。
"""

import os
import time
import logging
import traci
import sumolib
from enum import Enum

logger = logging.getLogger(__name__)

class SimulationState(Enum):
    """仿真状态枚举"""
    STOPPED = 0
    RUNNING = 1
    PAUSED = 2
    ERROR = 3

class SimulationEngine:
    """仿真引擎核心类"""
    
    def __init__(self, config=None):
        """初始化仿真引擎
        
        Args:
            config: 仿真配置字典
        """
        self.config = config or {}
        self.state = SimulationState.STOPPED
        self.current_time = 0  # 当前仿真时间（秒）
        self.time_step = 0.1  # 仿真时间步长（秒）
        self.speed_factor = 1.0  # 仿真速度因子
        self.sumo_binary = self._find_sumo_binary()
        self.sumo_config = None
        self.sumo_process = None
        
    def _find_sumo_binary(self):
        """查找SUMO可执行文件路径"""
        # 首先检查环境变量
        if 'SUMO_HOME' in os.environ:
            if os.name == 'nt':
                sumo_path = os.path.join(os.environ['SUMO_HOME'], 'bin', 'sumo-gui.exe')
            else:
                sumo_path = os.path.join(os.environ['SUMO_HOME'], 'bin', 'sumo-gui')
            
            if os.path.exists(sumo_path):
                logger.info(f"已找到SUMO可执行文件: {sumo_path}")
                return sumo_path
            else:
                logger.warning(f"环境变量SUMO_HOME已设置，但可执行文件不存在: {sumo_path}")
        else:
            logger.warning("环境变量SUMO_HOME未设置，将尝试查找其他可能的安装位置")
        
        # 尝试常见的安装位置
        possible_paths = []
        
        # Windows系统常见安装路径
        if os.name == 'nt':
            program_files = [os.environ.get('ProgramFiles', 'C:\Program Files'),
                            os.environ.get('ProgramFiles(x86)', 'C:\Program Files (x86)')]
            
            for pf in program_files:
                possible_paths.extend([
                    os.path.join(pf, 'SUMO', 'bin', 'sumo-gui.exe'),
                    os.path.join(pf, 'Eclipse', 'Sumo', 'bin', 'sumo-gui.exe'),
                    os.path.join(pf, 'DLR', 'Sumo', 'bin', 'sumo-gui.exe')
                ])
        # Linux/Mac系统常见安装路径
        else:
            possible_paths.extend([
                '/usr/local/bin/sumo-gui',
                '/usr/bin/sumo-gui',
                '/opt/sumo/bin/sumo-gui'
            ])
        
        # 检查可能的路径
        for path in possible_paths:
            if os.path.exists(path):
                logger.info(f"已找到SUMO可执行文件: {path}")
                return path
        
        # 如果都找不到，尝试直接调用，依赖系统PATH
        logger.warning("未找到SUMO可执行文件，将尝试直接调用sumo-gui，这依赖于系统PATH环境变量")
        return 'sumo-gui'
    
    def load_network(self, network_path):
        """加载交通网络
        
        Args:
            network_path: SUMO配置文件路径
        """
        if not os.path.exists(network_path):
            raise FileNotFoundError(f"配置文件不存在: {network_path}")
        
        # 从配置文件中解析网络文件路径
        config = sumolib.miscutils.parseXML(network_path)
        net_file = config.getAttribute('net-file', 'value')
        route_file = config.getAttribute('route-files', 'value')
        
        # 验证依赖文件存在
        config_dir = os.path.dirname(network_path)
        for f in [net_file, route_file]:
            full_path = os.path.join(config_dir, f)
            if not os.path.exists(full_path):
                raise FileNotFoundError(f"依赖文件不存在: {full_path}")
        
        self.sumo_config = network_path
        logger.info(f"已加载交通网络: {network_path}")
        return True
    
    def start(self):
        """启动仿真"""
        if self.state == SimulationState.RUNNING:
            logger.warning("仿真已经在运行中")
            return False
        
        if not self.sumo_config:
            logger.error("未加载交通网络，无法启动仿真")
            return False
        
        try:
            # 启动SUMO仿真
            sumo_cmd = [self.sumo_binary, '-c', self.sumo_config, '--start']
            traci.start(sumo_cmd)
            
            self.state = SimulationState.RUNNING
            self.current_time = 0
            logger.info("仿真已启动")
            return True
        except Exception as e:
            logger.error(f"启动仿真失败: {str(e)}")
            self.state = SimulationState.ERROR
            return False
    
    def stop(self):
        """停止仿真"""
        if self.state == SimulationState.STOPPED:
            logger.warning("仿真已经停止")
            return True
        
        try:
            traci.close()
            self.state = SimulationState.STOPPED
            logger.info("仿真已停止")
            return True
        except Exception as e:
            logger.error(f"停止仿真失败: {str(e)}")
            self.state = SimulationState.ERROR
            return False
    
    def pause(self):
        """暂停仿真"""
        if self.state != SimulationState.RUNNING:
            logger.warning("仿真未在运行，无法暂停")
            return False
        
        self.state = SimulationState.PAUSED
        logger.info("仿真已暂停")
        return True
    
    def resume(self):
        """恢复仿真"""
        if self.state != SimulationState.PAUSED:
            logger.warning("仿真未暂停，无法恢复")
            return False
        
        self.state = SimulationState.RUNNING
        logger.info("仿真已恢复")
        return True
    
    def step(self):
        """执行单步仿真"""
        if self.state != SimulationState.RUNNING:
            logger.warning("仿真未在运行，无法执行步进")
            return False
        
        try:
            traci.simulationStep()
            self.current_time += self.time_step
            return True
        except Exception as e:
            logger.error(f"执行仿真步进失败: {str(e)}")
            self.state = SimulationState.ERROR
            return False
    
    def run_for(self, duration):
        """运行指定时长的仿真
        
        Args:
            duration: 运行时长（秒）
        """
        if self.state != SimulationState.RUNNING:
            logger.warning("仿真未在运行，无法执行")
            return False
        
        start_time = self.current_time
        target_time = start_time + duration
        
        while self.current_time < target_time and self.state == SimulationState.RUNNING:
            success = self.step()
            if not success:
                return False
            
            # 根据速度因子调整实际等待时间
            if self.speed_factor < 10:  # 当速度因子较小时才进行实际延迟
                time.sleep(self.time_step / self.speed_factor)
        
        return True
    
    def set_speed_factor(self, factor):
        """设置仿真速度因子
        
        Args:
            factor: 速度因子，1.0表示实时，大于1表示加速，小于1表示减速
        """
        if factor <= 0:
            logger.warning("速度因子必须大于0")
            return False
        
        self.speed_factor = factor
        logger.info(f"仿真速度因子已设置为: {factor}")
        return True
    
    def get_status(self):
        """获取仿真状态信息"""
        return {
            'state': self.state.name,
            'current_time': self.current_time,
            'time_step': self.time_step,
            'speed_factor': self.speed_factor
        }