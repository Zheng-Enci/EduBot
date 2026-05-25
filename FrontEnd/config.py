class Config:
    def __init__(self) -> None:
        self.config_dict = {
            'debug': False,
            'host': '0.0.0.0',
            'port': 8080,
            'front_end_domain_name': 'http://10.0.48.241:9004',
            'backend_domain_name': 'http://10.0.48.168:9004/zheng_en_ci',
        }
    
    def get_config(self) -> dict:
        return self.config_dict
