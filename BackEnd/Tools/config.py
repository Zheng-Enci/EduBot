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