# 城市交通微观仿真软件

这是一个基于Python的城市交通微观仿真软件，允许用户通过AI大模型对话框构建仿真场景和调整仿真参数。

## 功能特点

- 交通网络建模：创建和编辑道路网络、交叉口和信号灯
- 车辆行为模型：模拟不同类型车辆的行驶行为和交互
- AI对话界面：通过自然语言对话构建和修改仿真场景
- 参数调整：通过对话方式调整仿真参数
- 可视化界面：实时展示仿真结果和交通状态
- 数据分析：评估不同交通方案的效果

## 技术栈

- Python：核心编程语言
- PyGame：用于可视化界面
- SUMO：交通仿真引擎集成
- LangChain：AI对话框架
- Flask：Web服务器

## 使用

### 环境配置

1. 安装依赖
```
pip install -r requirements.txt
```

2. 配置API密钥
在项目根目录创建`.env`文件，并配置以下内容：
```
# 火山引擎API配置
ARK_API_KEY=your_api_key_here
ARK_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
ARK_MODEL=deepseek-r1-250120
```
请将`your_api_key_here`替换为您的实际API密钥。

### 运行应用
```
python main.py
```

## 项目结构

- `main.py`：应用入口
- `simulation/`：仿真引擎核心代码
- `models/`：交通和车辆行为模型
- `ui/`：用户界面代码
- `ai/`：AI对话接口
- `config/`：配置文件
- `data/`：示例数据和场景