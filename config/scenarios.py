# -*- coding: utf-8 -*-

"""
场景配置模块

该模块提供了预设的交通场景配置，用于快速加载不同类型的仿真场景。
"""

import os
from typing import Dict, Any

# 场景配置目录
SCENARIOS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'scenarios')

# 基础十字路口场景
BASIC_INTERSECTION = {
    'id': 'basic_intersection',
    'name': '基础十字路口',
    'description': '一个简单的四向十字路口，带有交通信号灯',
    'network_file': os.path.join(SCENARIOS_DIR, 'basic_intersection', 'network.net.xml'),
    'route_file': os.path.join(SCENARIOS_DIR, 'basic_intersection', 'routes.rou.xml'),
    'config_file': os.path.join(SCENARIOS_DIR, 'basic_intersection', 'config.sumocfg'),
    'default_params': {
        'vehicle_flow': 800,  # 车辆流量 (辆/小时)
        'traffic_light_duration': 30,  # 信号灯周期 (秒)
        'vehicle_speed_limit': 50,  # 车辆限速 (km/h)
        'pedestrian_density': 10,  # 行人密度 (人/100平方米)
    }
}

# 高速公路场景
HIGHWAY = {
    'id': 'highway',
    'name': '高速公路',
    'description': '一段三车道高速公路，带有匝道和服务区',
    'network_file': os.path.join(SCENARIOS_DIR, 'highway', 'network.net.xml'),
    'route_file': os.path.join(SCENARIOS_DIR, 'highway', 'routes.rou.xml'),
    'config_file': os.path.join(SCENARIOS_DIR, 'highway', 'config.sumocfg'),
    'default_params': {
        'vehicle_flow': 2000,  # 车辆流量 (辆/小时)
        'truck_percentage': 20,  # 卡车百分比 (%)
        'vehicle_speed_limit': 120,  # 车辆限速 (km/h)
        'ramp_flow': 300,  # 匝道流量 (辆/小时)
    }
}

# 城市网格场景
URBAN_GRID = {
    'id': 'urban_grid',
    'name': '城市网格',
    'description': '3x3的城市道路网格，带有多个交叉口和交通信号灯',
    'network_file': os.path.join(SCENARIOS_DIR, 'urban_grid', 'network.net.xml'),
    'route_file': os.path.join(SCENARIOS_DIR, 'urban_grid', 'routes.rou.xml'),
    'config_file': os.path.join(SCENARIOS_DIR, 'urban_grid', 'config.sumocfg'),
    'default_params': {
        'vehicle_flow': 1200,  # 车辆流量 (辆/小时)
        'traffic_light_duration': 45,  # 信号灯周期 (秒)
        'vehicle_speed_limit': 40,  # 车辆限速 (km/h)
        'pedestrian_density': 25,  # 行人密度 (人/100平方米)
        'bus_frequency': 10,  # 公交车频率 (分钟/班)
    }
}

# 场景字典，用于通过ID快速查找场景
SCENARIOS = {
    'basic_intersection': BASIC_INTERSECTION,
    'highway': HIGHWAY,
    'urban_grid': URBAN_GRID,
}

def get_scenario(scenario_id: str) -> Dict[str, Any]:
    """获取指定ID的场景配置
    
    Args:
        scenario_id: 场景ID
        
    Returns:
        场景配置字典
        
    Raises:
        KeyError: 如果指定ID的场景不存在
    """
    if scenario_id not in SCENARIOS:
        raise KeyError(f"场景ID '{scenario_id}' 不存在")
    return SCENARIOS[scenario_id]

def get_all_scenarios() -> Dict[str, Dict[str, Any]]:
    """获取所有场景配置
    
    Returns:
        场景配置字典的字典，键为场景ID
    """
    return SCENARIOS

def create_scenario_from_ai(scenario_data: Dict[str, Any]) -> Dict[str, Any]:
    """从AI对话创建自定义场景
    
    Args:
        scenario_data: AI生成的场景数据
        
    Returns:
        创建的场景配置字典
    """
    # TODO: 实现从AI描述创建场景的逻辑
    # 这里只是一个简单的示例框架
    scenario_id = f"custom_{len(SCENARIOS) + 1}"
    
    # 创建基本场景结构
    scenario = {
        'id': scenario_id,
        'name': scenario_data.get('name', f'自定义场景 {len(SCENARIOS) + 1}'),
        'description': scenario_data.get('description', '通过AI对话创建的自定义场景'),
        'network_file': None,  # 将在生成网络后设置
        'route_file': None,  # 将在生成路径后设置
        'config_file': None,  # 将在生成配置后设置
        'default_params': scenario_data.get('params', {}),
        'is_custom': True
    }
    
    # 将场景添加到字典中
    SCENARIOS[scenario_id] = scenario
    
    return scenario