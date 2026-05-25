import os
import threading
import time

download_source = ' -i https://mirrors.aliyun.com/pypi/simple/'
model_use_device = input('Please enter the device you want to use for model inference (cpu or cuda): ')

if model_use_device == 'cuda':
    threading.Thread(
        target = os.system,
        args = ('pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu124', )
    ).start()
else:
    threading.Thread(
        target = os.system,
        args = ('pip install torch==2.5.1 torchvision==0.20.1' + download_source, )
    ).start()

install_requires = [
        'opencv-python==4.11.0.86',
        'ultralytics==8.3.99',
        'flask==3.1.0',
        'pydantic==2.11.3',
        'langchain==0.3.24',
        'langchain-core==0.3.56',
        'openai==1.78.0'
    ]

for package in install_requires:
    threading.Thread(
        target = os.system,
        args = ('pip install ' + package + download_source, )
    ).start()

while threading.active_count() >= 1:
    all_threads = len(install_requires) + 1
    running_nums = threading.active_count()
    already_runed = all_threads - running_nums
    print(f'\rDownloading packages: {'|' * round(100 * already_runed / all_threads)}{'-' * round(100 - 100 * already_runed / all_threads)} {round(100 * already_runed / all_threads, 2)} %\033[k', end = '')
    time.sleep(1)


