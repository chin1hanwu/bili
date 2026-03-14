
# -*- coding: utf-8 -*-
"""
打包脚本 - 将Python应用打包为可执行文件

使用PyInstaller将城市交通微观仿真软件打包成独立的可执行文件
"""

import os
import sys
import shutil
import subprocess
import platform
import re

def clean_build_dirs():
    """清理构建目录"""
    dirs_to_clean = ['build', 'dist']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            print(f"清理目录: {dir_name}")
            shutil.rmtree(dir_name)

def check_pyinstaller():
    """检查PyInstaller是否已安装，如果没有则安装"""
    try:
        import PyInstaller
        print("PyInstaller已安装")
    except ImportError:
        print("正在安装PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("PyInstaller安装完成")

def remove_incompatible_packages(venv_path):
    """移除与PyInstaller不兼容的包"""
    print("检查并移除与PyInstaller不兼容的包...")
    
    # 已知的不兼容包列表
    incompatible_packages = [
        "typing",  # typing是Python 3.5+标准库的一部分，旧版本的向后兼容包与PyInstaller不兼容
    ]
    
    # 检测是否是conda环境
    is_conda_env = os.path.exists(os.path.join(venv_path, "conda-meta"))
    
    # 获取pip可执行文件路径
    system = platform.system()
    if system == "Windows":
        pip_path = os.path.join(venv_path, "Scripts", "pip.exe")
        conda_path = os.path.join(venv_path, "Scripts", "conda.exe")
    else:
        pip_path = os.path.join(venv_path, "bin", "pip")
        conda_path = os.path.join(venv_path, "bin", "conda")
    
    if not os.path.exists(pip_path):
        print(f"错误: 找不到pip可执行文件: {pip_path}")
        return False
    
    # 获取已安装的包列表
    try:
        result = subprocess.run(
            [pip_path, "list"], 
            capture_output=True, 
            text=True, 
            check=True
        )
        installed_packages = result.stdout
    except subprocess.CalledProcessError as e:
        print(f"获取已安装包列表失败: {e}")
        return False
    
    # 检查并移除不兼容的包
    packages_removed = False
    for package in incompatible_packages:
        # 使用正则表达式检查包是否已安装
        pattern = re.compile(rf"^{package}\s+", re.MULTILINE)
        if pattern.search(installed_packages):
            print(f"发现不兼容的包: {package}，正在移除...")
            try:
                # 尝试使用conda移除包（如果是conda环境）
                if is_conda_env and os.path.exists(conda_path):
                    print(f"检测到conda环境，使用conda remove移除{package}...")
                    subprocess.check_call([conda_path, "remove", "-y", package])
                else:
                    # 尝试使用pip卸载
                    subprocess.check_call([pip_path, "uninstall", "-y", package])
                
                # 如果上述方法失败或不适用，直接删除包文件夹
                package_path = os.path.join(venv_path, "Lib", "site-packages", package)
                if os.path.exists(package_path):
                    print(f"直接删除包文件夹: {package_path}")
                    shutil.rmtree(package_path)
                
                # 同时删除包的.dist-info或.egg-info目录
                site_packages_dir = os.path.join(venv_path, "Lib", "site-packages")
                for item in os.listdir(site_packages_dir):
                    if item.startswith(f"{package}-") and (item.endswith(".dist-info") or item.endswith(".egg-info")):
                        info_path = os.path.join(site_packages_dir, item)
                        print(f"删除包信息目录: {info_path}")
                        shutil.rmtree(info_path)
                
                print(f"成功移除包: {package}")
                packages_removed = True
            except subprocess.CalledProcessError as e:
                print(f"使用包管理器移除包 {package} 失败: {e}")
                print("尝试直接删除包文件...")
                try:
                    # 直接删除包文件夹
                    package_path = os.path.join(venv_path, "Lib", "site-packages", package)
                    if os.path.exists(package_path):
                        shutil.rmtree(package_path)
                        print(f"成功删除包文件夹: {package_path}")
                        packages_removed = True
                    else:
                        print(f"找不到包文件夹: {package_path}")
                        return False
                except Exception as e:
                    print(f"删除包文件夹失败: {e}")
                    return False
    
    if not packages_removed:
        print("未发现不兼容的包，继续执行...")
    
    return True

def build_executable():
    """构建可执行文件"""
    print("开始构建可执行文件...")
    
    # 确定操作系统类型
    system = platform.system()
    icon_option = []
    if system == "Windows":
        # 如果有图标文件，可以添加图标
        if os.path.exists("ui/static/img/icon.ico"):
            icon_option = ["--icon=ui/static/img/icon.ico"]
    elif system == "Darwin":  # macOS
        if os.path.exists("ui/static/img/icon.icns"):
            icon_option = ["--icon=ui/static/img/icon.icns"]
    
    # 构建PyInstaller命令
    # 使用虚拟环境中的pyinstaller可执行文件的完整路径
    pyinstaller_path = os.path.join(os.path.abspath("traffic-sim-env"), "Scripts", "pyinstaller.exe")
    if not os.path.exists(pyinstaller_path):
        print(f"错误: 找不到PyInstaller可执行文件: {pyinstaller_path}")
        return False
        
    cmd = [
        pyinstaller_path,
        "--name=城市交通微观仿真",
        "--onefile",  # 生成单个可执行文件
        "--windowed",  # 不显示控制台窗口
        "--clean",  # 在构建之前清理PyInstaller缓存
        "--add-data=ui/templates;ui/templates",  # 添加模板文件
        "--add-data=ui/static;ui/static",  # 添加静态文件
        "--add-data=config;config",  # 添加配置文件
        "--add-data=data;data",  # 添加数据文件
    ]
    
    # 添加图标选项（如果有）
    cmd.extend(icon_option)
    
    # 添加主脚本
    cmd.append("main.py")
    
    try:
        # 执行PyInstaller命令
        print(f"执行命令: {' '.join(cmd)}")
        subprocess.check_call(cmd)
        return True
    except subprocess.CalledProcessError as e:
        print(f"构建失败: {e}")
        return False
    except FileNotFoundError as e:
        print(f"文件未找到错误: {e}")
        return False
    
    print("构建完成！")
    
    # 输出可执行文件路径
    if system == "Windows":
        exe_path = os.path.abspath("dist/城市交通微观仿真.exe")
    else:
        exe_path = os.path.abspath("dist/城市交通微观仿真")
    
    print(f"可执行文件已生成: {exe_path}")

def activate_venv(venv_path):
    """激活指定的Python虚拟环境"""
    print(f"激活虚拟环境: {venv_path}")
    system = platform.system()
    
    # 检查虚拟环境是否存在
    if not os.path.exists(venv_path):
        print(f"错误: 虚拟环境路径不存在: {venv_path}")
        return False
    
    # 在Windows下，我们不需要真正激活虚拟环境，因为我们将直接使用完整路径
    if system == "Windows":
        python_path = os.path.join(venv_path, "Scripts", "python.exe")
        if os.path.exists(python_path):
            print(f"找到Python解释器: {python_path}")
            return True
        else:
            print(f"错误: 找不到Python解释器: {python_path}")
            return False
    else:
        # Linux/macOS下激活虚拟环境
        try:
            activate_script = os.path.join(venv_path, "bin", "activate")
            activate_cmd = f"source {activate_script}"
            
            print(f"执行激活命令: {activate_cmd}")
            subprocess.check_call(activate_cmd, shell=True)
            print("虚拟环境激活成功")
            return True
        except subprocess.CalledProcessError as e:
            print(f"激活虚拟环境失败: {e}")
            return False

def main():
    """主函数"""
    print("=== 城市交通微观仿真软件打包工具 ===")
    
    # 设置虚拟环境路径（根据实际情况修改）
    venv_path = os.path.abspath("traffic-sim-env")
    
    # 激活虚拟环境
    if not activate_venv(venv_path):
        print("无法激活虚拟环境，打包过程终止")
        return
    
    # 检查PyInstaller
    check_pyinstaller()
    
    # 移除不兼容的包
    if not remove_incompatible_packages(venv_path):
        print("移除不兼容包失败，打包过程终止")
        return
    
    # 清理构建目录
    clean_build_dirs()
    
    # 构建可执行文件
    if build_executable():
        print("打包过程完成！")
        
        # 输出可执行文件路径
        system = platform.system()
        if system == "Windows":
            exe_path = os.path.abspath("dist/城市交通微观仿真.exe")
        else:
            exe_path = os.path.abspath("dist/城市交通微观仿真")
        
        print(f"可执行文件已生成: {exe_path}")
    else:
        print("打包过程失败！请检查上述错误信息。")

if __name__ == "__main__":
    main()