"""
==============================================================================
EduBot 统一依赖安装脚本
合并自 BackEnd/install_dependencies.py、FrontEnd/install_dependencies.py、
Model/install_dependencies.py。
==============================================================================
"""

import os
import sys
import threading
import time

# ---------------------------------------------------------------------------
# 1. Python 版本检查
# ---------------------------------------------------------------------------
MIN_PYTHON = (3, 12)
CURRENT_PYTHON = (sys.version_info.major, sys.version_info.minor)

if CURRENT_PYTHON < MIN_PYTHON:
    print(
        f'[ERROR] 需要 Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} 或更高版本，'
        f'当前为 {CURRENT_PYTHON[0]}.{CURRENT_PYTHON[1]}'
    )
    sys.exit(1)

print(f'[INFO] Python 版本: {CURRENT_PYTHON[0]}.{CURRENT_PYTHON[1]} (符合要求)')

# ---------------------------------------------------------------------------
# 2. 镜像源配置
# ---------------------------------------------------------------------------
DOWNLOAD_SOURCE = ' -i https://pypi.tuna.tsinghua.edu.cn/simple'

# ---------------------------------------------------------------------------
# 3. 询问设备类型（Model - PyTorch 推理用）
# ---------------------------------------------------------------------------
model_use_device = input(
    '请选择模型推理设备 (cpu / cuda)，回车默认 cpu: '
).strip().lower()
if model_use_device not in ('cpu', 'cuda'):
    model_use_device = 'cpu'
print(f'[INFO] 模型推理设备: {model_use_device}')

# ---------------------------------------------------------------------------
# 4. 依赖包汇总（去重合并）
# ---------------------------------------------------------------------------
# 4a. 先安装 PyTorch（基础依赖，需串行安装）
# ---------------------------------------------------------------------------
def install_torch():
    print('[INFO] 正在安装 PyTorch 与 torchvision ...')
    if model_use_device == 'cuda':
        cmd = (
            'pip install torch==2.5.1 torchvision==0.20.1 '
            '--index-url https://download.pytorch.org/whl/cu124'
        )
    else:
        cmd = (
            'pip install torch==2.5.1 torchvision==0.20.1'
            + DOWNLOAD_SOURCE
        )
    ret = os.system(cmd)
    if ret == 0:
        print('[INFO] PyTorch 安装完成')
    else:
        print('[WARN] PyTorch 安装可能未成功，请检查后重试')

install_torch()

# ---------------------------------------------------------------------------
# 4b. 其余依赖包（去重后顺序安装，利用多线程并行）
# ---------------------------------------------------------------------------
ALL_PACKAGES = [
    # BackEnd 依赖
    'flask==3.1.0',
    'flask-cors==5.0.1',
    'sqlalchemy==2.0.40',
    'pymysql==1.1.1',
    'bcrypt==4.3.0',
    'pyjwt==2.10.1',
    'cryptography==44.0.2',
    'opencv-python==4.11.0.86',
    'requests==2.32.4',
    'pyinstaller==6.14.2',
    # Model 依赖（不含已装的 torch / torchvision）
    'ultralytics==8.3.99',
    'pydantic==2.11.3',
    'langchain==0.3.24',
    'langchain-core==0.3.56',
    'openai==1.78.0',
]

print(f'[INFO] 开始并行安装其余 {len(ALL_PACKAGES)} 个依赖包 ...')

threads = []
for package in ALL_PACKAGES:
    t = threading.Thread(
        target=os.system,
        args=('pip install ' + package + DOWNLOAD_SOURCE, ),
    )
    t.start()
    threads.append(t)

# ---------------------------------------------------------------------------
# 5. 进度显示
# ---------------------------------------------------------------------------
total = len(ALL_PACKAGES)
while True:
    done = sum(1 for t in threads if not t.is_alive())
    progress = int(100 * done / total) if total > 0 else 100
    bar = '█' * (progress // 2) + '░' * (50 - progress // 2)
    print(f'\r[PROGRESS] |{bar}| {progress}% ({done}/{total})', end='')
    if done == total:
        break
    time.sleep(1)

print()
print('[DONE] 所有依赖安装完成！')
