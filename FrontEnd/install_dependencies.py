import os
python_version = '3.13'
download_source = ' -i https://pypi.tuna.tsinghua.edu.cn/simple'
os.system('pip install flask==3.1.0' + download_source)
os.system('pip install flask-cors==5.0.1' + download_source)