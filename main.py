#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
城市交通微观仿真软件主入口
"""

import os
import sys
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 导入应用模块
from ui.app import create_app

def main():
    """
    应用主入口函数
    """
    try:
        # 创建并启动应用
        app, socketio = create_app()
        socketio.run(app, debug=True)
    except Exception as e:
        logger.error(f"应用启动失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()