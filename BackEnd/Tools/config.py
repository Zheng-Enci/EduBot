"""
项目配置模块
提供项目运行所需的所有配置信息
"""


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
            'MYSQL_PASSWORD': '123456',  # MySQL 密码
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


class Config:
    def __init__(self) -> None:
        self.config_dict = {
            'MYSQL_USER': input('Please enter MySQL user name: '),
            'MYSQL_PASSWORD': input('Please enter MySQL password: '),
            'MYSQL_HOST': input('Please enter MySQL host: '),
            'MYSQL_PORT': input('Please enter MySQL port: '),
            'MYSQL_DATABASE': input('Please enter MySQL database name: '),

            'HOST': '0.0.0.0',
            'PORT': eval(input('Please enter your project desired port: ')),
            'DEBUG': 'False',

            'SECRET_KEY': '5454a4fa4fa4fa5f4e1c14a44fght4ghs7e41',

            'AI_URL': input('Please enter AI URL: '),
            'AI_URL_OF_PPTX_GENERATES_MIND_MAP': input('Please enter AI URL of PPTX generates mind map: '),
            'IMAGE_PROCESSING_BASE_API_URL': input('Please enter image processing API URL: '),
        }

    def get_config(self,) -> dict:
        return self.config_dict
