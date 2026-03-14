# SUMO 安装指南

## 简介

SUMO（Simulation of Urban MObility）是一个开源的交通仿真软件包，用于模拟城市交通流。本指南将帮助您正确安装SUMO并配置必要的环境变量。

## 安装步骤

### Windows系统

1. **下载SUMO**
   - 访问SUMO官方网站：https://www.eclipse.org/sumo/
   - 点击"Download"，选择最新版本的Windows安装包
   - 或直接访问：https://sumo.dlr.de/releases/

2. **安装SUMO**
   - 运行下载的安装程序（例如：sumo-win64-1.18.0.msi）
   - 按照安装向导的提示完成安装
   - 建议使用默认安装路径（通常为`C:\Program Files (x86)\Eclipse\Sumo`或`C:\Program Files\Eclipse\Sumo`）

3. **配置环境变量**
   - 右键点击"此电脑"或"我的电脑"，选择"属性"
   - 点击"高级系统设置"
   - 点击"环境变量"
   - 在"系统变量"部分，点击"新建"
   - 变量名输入：`SUMO_HOME`
   - 变量值输入SUMO的安装路径（例如：`C:\Program Files (x86)\Eclipse\Sumo`或`C:\Program Files\Eclipse\Sumo`）
   - 点击"确定"保存
   - 找到系统变量中的"Path"，点击"编辑"
   - 点击"新建"，添加`%SUMO_HOME%\bin`
   - 点击"确定"保存所有更改

4. **验证安装**
   - 打开命令提示符（CMD）或PowerShell
   - 输入命令：`sumo --version`
   - 如果显示SUMO的版本信息，则表示安装和配置成功

### Linux系统

1. **使用包管理器安装**
   - Ubuntu/Debian：
     ```
     sudo apt-get update
     sudo apt-get install sumo sumo-tools sumo-doc
     ```
   - Fedora/CentOS：
     ```
     sudo yum install sumo sumo-tools sumo-doc
     ```

2. **配置环境变量**
   - 编辑`~/.bashrc`或`~/.zshrc`文件：
     ```
     nano ~/.bashrc
     ```
   - 添加以下行：
     ```
     export SUMO_HOME=/usr/share/sumo
     export PATH=$PATH:$SUMO_HOME/bin
     ```
   - 保存并关闭文件
   - 应用更改：
     ```
     source ~/.bashrc
     ```

3. **验证安装**
   - 在终端中输入：`sumo --version`
   - 如果显示SUMO的版本信息，则表示安装和配置成功

## 常见问题

### 找不到sumo命令

如果在命令行中输入`sumo --version`提示找不到命令，可能是以下原因：

1. **SUMO未安装**：请按照上述步骤安装SUMO

2. **环境变量未正确配置**：
   - 确认`SUMO_HOME`环境变量已设置
   - 确认`%SUMO_HOME%\bin`（Windows）或`$SUMO_HOME/bin`（Linux）已添加到PATH中
   - Windows系统可能需要重启计算机使环境变量生效

3. **安装路径包含空格或特殊字符**：
   - 尝试将SUMO安装到不包含空格或特殊字符的路径

### 仿真无法启动

如果仿真无法启动，可能是以下原因：

1. **SUMO配置文件路径错误**：
   - 确认配置文件(.sumocfg)存在且路径正确
   - 确认配置文件中引用的网络文件(.net.xml)和路由文件(.rou.xml)存在且路径正确

2. **SUMO版本不兼容**：
   - 确认使用的SUMO版本与项目要求兼容
   - 本项目推荐使用SUMO 1.10.0或更高版本

## 其他资源

- SUMO官方文档：https://sumo.dlr.de/docs/
- SUMO用户指南：https://sumo.dlr.de/docs/SUMO_User_Documentation.html
- SUMO教程：https://sumo.dlr.de/docs/Tutorials/index.html