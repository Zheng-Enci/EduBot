"""
项目配置模块
提供项目运行所需的所有配置信息
"""

import os


class Config:
    """
    配置类
    负责管理项目运行所需的所有配置参数

    属性:
        config_dict: 存储所有配置项的字典
    """

    def __init__(self) -> None:
        """
        初始化配置，设置所有配置项的默认值
        """
        self.config_dict = {
            # 数据库配置
            'MYSQL_USER': 'root',  # MySQL 用户名
            'MYSQL_PASSWORD': os.environ.get('MYSQL_PASSWORD', '<MYSQL_PASSWORD>'),  # MySQL 密码（通过环境变量提供）
            'MYSQL_HOST': 'localhost',  # MySQL 主机地址
            'MYSQL_PORT': '3306',  # MySQL 端口
            'MYSQL_DATABASE': 'edubot',  # MySQL 数据库名

            # 服务器配置
            'HOST': '0.0.0.0',  # 服务器监听地址
            'PORT': 9004,  # 服务器端口
            'DEBUG': 'False',  # 是否开启调试模式

            # 安全配置
            'SECRET_KEY': '5454a4fa4fa4fa5f4e1c14a44fght4ghs7e41',  # Flask 密钥
        }

    def get_config(self) -> dict:
        """
        获取配置字典

        返回:
            dict: 包含所有配置项的字典
        """
        return self.config_dict
