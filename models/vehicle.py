# -*- coding: utf-8 -*-

"""
车辆行为模型模块

该模块定义了不同类型车辆的行为模型，包括车辆的加速、减速、变道等行为。
"""

import logging
from enum import Enum
from typing import Dict, Any, Tuple, Optional

logger = logging.getLogger(__name__)

class VehicleType(Enum):
    """车辆类型枚举"""
    CAR = 0       # 小汽车
    BUS = 1       # 公交车
    TRUCK = 2     # 卡车
    BICYCLE = 3   # 自行车
    MOTORCYCLE = 4  # 摩托车

class DrivingStyle(Enum):
    """驾驶风格枚举"""
    CAUTIOUS = 0  # 谨慎型
    NORMAL = 1    # 普通型
    AGGRESSIVE = 2  # 激进型

class Vehicle:
    """车辆基类"""
    
    def __init__(self, vehicle_id: str, vehicle_type: VehicleType, 
                 driving_style: DrivingStyle = DrivingStyle.NORMAL):
        """初始化车辆
        
        Args:
            vehicle_id: 车辆ID
            vehicle_type: 车辆类型
            driving_style: 驾驶风格
        """
        self.id = vehicle_id
        self.type = vehicle_type
        self.driving_style = driving_style
        
        # 车辆状态
        self.position = (0.0, 0.0)  # (x, y)坐标
        self.speed = 0.0  # 当前速度 (m/s)
        self.acceleration = 0.0  # 当前加速度 (m/s²)
        self.heading = 0.0  # 朝向角度 (度)
        self.lane_id = None  # 当前车道ID
        
        # 车辆参数 (默认值，可根据车辆类型调整)
        self.params = self._get_default_params()
    
    def _get_default_params(self) -> Dict[str, Any]:
        """获取默认车辆参数
        
        Returns:
            参数字典
        """
        # 基础参数
        params = {
            'length': 4.5,  # 车长 (m)
            'width': 1.8,   # 车宽 (m)
            'max_speed': 50.0,  # 最大速度 (km/h)
            'max_acceleration': 2.6,  # 最大加速度 (m/s²)
            'max_deceleration': 4.5,  # 最大减速度 (m/s²)
            'comfortable_deceleration': 2.0,  # 舒适减速度 (m/s²)
            'min_gap': 2.5,  # 最小车距 (m)
            'reaction_time': 1.0,  # 反应时间 (s)
        }
        
        # 根据车辆类型调整参数
        if self.type == VehicleType.BUS:
            params.update({
                'length': 12.0,
                'width': 2.5,
                'max_speed': 40.0,
                'max_acceleration': 1.2,
                'max_deceleration': 3.0,
                'min_gap': 4.0,
            })
        elif self.type == VehicleType.TRUCK:
            params.update({
                'length': 16.0,
                'width': 2.6,
                'max_speed': 35.0,
                'max_acceleration': 1.0,
                'max_deceleration': 3.0,
                'min_gap': 5.0,
            })
        elif self.type == VehicleType.BICYCLE:
            params.update({
                'length': 1.8,
                'width': 0.6,
                'max_speed': 20.0,
                'max_acceleration': 1.0,
                'max_deceleration': 3.0,
                'min_gap': 1.0,
            })
        elif self.type == VehicleType.MOTORCYCLE:
            params.update({
                'length': 2.0,
                'width': 0.8,
                'max_speed': 60.0,
                'max_acceleration': 3.0,
                'max_deceleration': 6.0,
                'min_gap': 1.5,
            })
        
        # 根据驾驶风格调整参数
        if self.driving_style == DrivingStyle.CAUTIOUS:
            params['max_speed'] *= 0.8
            params['max_acceleration'] *= 0.7
            params['comfortable_deceleration'] *= 1.2
            params['min_gap'] *= 1.5
            params['reaction_time'] *= 0.8
        elif self.driving_style == DrivingStyle.AGGRESSIVE:
            params['max_speed'] *= 1.2
            params['max_acceleration'] *= 1.3
            params['comfortable_deceleration'] *= 0.8
            params['min_gap'] *= 0.7
            params['reaction_time'] *= 1.2
        
        return params
    
    def update(self, dt: float, surrounding_vehicles: Dict[str, 'Vehicle'] = None) -> None:
        """更新车辆状态
        
        Args:
            dt: 时间步长 (秒)
            surrounding_vehicles: 周围车辆字典 {vehicle_id: vehicle}
        """
        # 计算新的加速度
        self.acceleration = self._calculate_acceleration(surrounding_vehicles)
        
        # 更新速度 (限制在最大速度范围内)
        new_speed = self.speed + self.acceleration * dt
        self.speed = max(0.0, min(new_speed, self.params['max_speed'] / 3.6))  # 转换为m/s
        
        # 更新位置
        dx = self.speed * dt * self._cos_heading()
        dy = self.speed * dt * self._sin_heading()
        self.position = (self.position[0] + dx, self.position[1] + dy)
    
    def _calculate_acceleration(self, surrounding_vehicles: Dict[str, 'Vehicle'] = None) -> float:
        """计算加速度 (使用IDM模型)
        
        Args:
            surrounding_vehicles: 周围车辆字典
            
        Returns:
            计算得到的加速度 (m/s²)
        """
        # 如果没有周围车辆信息，假设自由行驶
        if not surrounding_vehicles:
            return self._free_road_acceleration()
        
        # 找到前车
        leader = self._find_leading_vehicle(surrounding_vehicles)
        if not leader:
            return self._free_road_acceleration()
        
        # 计算与前车的距离和相对速度
        gap, rel_speed = self._get_gap_and_relative_speed(leader)
        
        # 使用IDM模型计算加速度
        return self._idm_acceleration(gap, rel_speed)
    
    def _free_road_acceleration(self) -> float:
        """自由道路加速度
        
        Returns:
            加速度值 (m/s²)
        """
        # 如果速度接近最大速度，减小加速度
        max_speed_ms = self.params['max_speed'] / 3.6  # 转换为m/s
        if self.speed >= max_speed_ms * 0.9:
            return 0.0
        
        # 根据当前速度计算加速度
        return self.params['max_acceleration'] * (1.0 - (self.speed / max_speed_ms) ** 4)
    
    def _find_leading_vehicle(self, surrounding_vehicles: Dict[str, 'Vehicle']) -> Optional['Vehicle']:
        """找到前方车辆
        
        Args:
            surrounding_vehicles: 周围车辆字典
            
        Returns:
            前方车辆，如果没有则返回None
        """
        # TODO: 实现更复杂的前车查找逻辑
        # 这里简化为找到同一车道上最近的前车
        min_distance = float('inf')
        leader = None
        
        for vehicle in surrounding_vehicles.values():
            # 检查是否在同一车道
            if vehicle.lane_id != self.lane_id:
                continue
            
            # 计算纵向距离
            dx = vehicle.position[0] - self.position[0]
            dy = vehicle.position[1] - self.position[1]
            distance = (dx**2 + dy**2)**0.5
            
            # 检查是否在前方
            if self._is_vehicle_ahead(vehicle) and distance < min_distance:
                min_distance = distance
                leader = vehicle
        
        return leader
    
    def _is_vehicle_ahead(self, other: 'Vehicle') -> bool:
        """检查另一辆车是否在前方
        
        Args:
            other: 另一辆车
            
        Returns:
            是否在前方
        """
        # 简化判断：根据坐标和朝向判断
        dx = other.position[0] - self.position[0]
        dy = other.position[1] - self.position[1]
        
        # 计算相对方向的点积
        dot_product = dx * self._cos_heading() + dy * self._sin_heading()
        
        # 如果点积为正，则表示other在前方
        return dot_product > 0
    
    def _get_gap_and_relative_speed(self, leader: 'Vehicle') -> Tuple[float, float]:
        """获取与前车的距离和相对速度
        
        Args:
            leader: 前车
            
        Returns:
            (距离, 相对速度)元组
        """
        # 计算两车中心点之间的距离
        dx = leader.position[0] - self.position[0]
        dy = leader.position[1] - self.position[1]
        distance = (dx**2 + dy**2)**0.5
        
        # 计算实际车距 (减去两车长度的一半)
        gap = distance - (self.params['length'] + leader.params['length']) / 2
        gap = max(0.1, gap)  # 防止车距为负或零
        
        # 计算相对速度 (前车速度 - 本车速度)
        rel_speed = leader.speed - self.speed
        
        return gap, rel_speed
    
    def _idm_acceleration(self, gap: float, rel_speed: float) -> float:
        """使用IDM模型计算加速度
        
        Args:
            gap: 与前车的距离 (m)
            rel_speed: 相对速度 (m/s)
            
        Returns:
            计算得到的加速度 (m/s²)
        """
        # IDM模型参数
        a = self.params['max_acceleration']  # 最大加速度
        b = self.params['comfortable_deceleration']  # 舒适减速度
        delta = 4.0  # 加速度指数
        s0 = self.params['min_gap']  # 最小车距
        T = self.params['reaction_time']  # 反应时间
        v = self.speed  # 当前速度
        v0 = self.params['max_speed'] / 3.6  # 期望速度 (转换为m/s)
        
        # 计算期望车距
        s_star = s0 + max(0, v * T + (v * rel_speed) / (2 * (a * b)**0.5))
        
        # 计算加速度
        return a * (1 - (v / v0)**delta - (s_star / gap)**2)
    
    def _cos_heading(self) -> float:
        """计算朝向的余弦值"""
        import math
        return math.cos(math.radians(self.heading))
    
    def _sin_heading(self) -> float:
        """计算朝向的正弦值"""
        import math
        return math.sin(math.radians(self.heading))
    
    def to_dict(self) -> Dict[str, Any]:
        """将车辆信息转换为字典
        
        Returns:
            车辆信息字典
        """
        return {
            'id': self.id,
            'type': self.type.name,
            'driving_style': self.driving_style.name,
            'position': self.position,
            'speed': self.speed,
            'acceleration': self.acceleration,
            'heading': self.heading,
            'lane_id': self.lane_id,
            'length': self.params['length'],
            'width': self.params['width']
        }