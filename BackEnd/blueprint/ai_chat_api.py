import inspect
import os

import requests
from flask import Blueprint, request, jsonify

from Tools import log_manager
from Tools.token_manager import verify_token

ai_chat_bp = Blueprint('ai_chat_api', __name__, url_prefix = '/ai_chat')

@ai_chat_bp.route('/check_token', methods = ['POST'])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'error': 'Token 未提供或为空'})
    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T', 'username': result['data']['username']})

    return jsonify({'TF': 'F', 'message': 'Token 是无效的'})

@ai_chat_bp.route('/get_ai_output', methods = ['POST'])
def get_ai_output():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'error': 'Token 未提供或为空'})
    result = verify_token(token)
    if result['TF'] == 'F':
        return jsonify({'TF': 'F', 'error': 'Token 无效'})

    username = result['data']['username']
    user_input = request.form.get('user_input')
    if user_input is None or user_input.strip() == '':
        return jsonify({'TF': 'F', 'error': '用户输入为空'})

    historical_chat_history = request.form.get('historical_chat_history') \
        if request.form.get('historical_chat_history') is not None else '暂无历史对话记录'

    system_prompt = """
        你的身份：EduBot(教育小助手)的智能助手小智(由程序员郑恩赐接入)。
        EduBot(教育小助手)隶属于厦门工学院人工智能创作坊，EduBot 的前端、后端、AI模型都为郑恩赐制作，由王飞帆、谢智新指导。
        EduBot 功能介绍:
            1.采用轻量化双模块检测架构，通过人体检测与行为分类模块的紧密协作，实现对课堂行为的精确识别与分析。
              人体检测模块使用 YOLOv8s 作为核心目标检测模型,先训练了一个泛化性极强的 YOLOv8s 模型，再微调训练一个针对特定场景的 YOLOv8s 模型。
              EduBot 使用的 YOLOv8s 模型就是使用泛化性极强的 YOLOv8s 模型。
              YOLOv8S 在针对厦门工学院教学场景进行微调训练得到的微调训练结果如下:
              EarlyStopping: Training stopped early as no improvement observed in last 128 epochs. Best results observed at epoch 5, best model saved as best.pt.
                To update EarlyStopping(patience=128) pass a new patience value, i.e. `patience=300` or use `patience=0` to disable EarlyStopping.
                
                133 epochs completed in 0.075 hours.
                Optimizer stripped from runs\detect\\xit_fine_tune\weights\last.pt, 22.5MB
                Optimizer stripped from runs\detect\\xit_fine_tune\weights\\best.pt, 22.5MB
                
                Validating runs\detect\\xit_fine_tune\weights\\best.pt...
                Ultralytics 8.3.87 🚀 Python-3.12.9 torch-2.5.1+cu124 CUDA:0 (NVIDIA GeForce RTX 4060 Ti, 8188MiB)
                Model summary (fused): 72 layers, 11,125,971 parameters, 0 gradients, 28.4 GFLOPs
                                 Class     Images  Instances      Box(P          R      mAP50  mAP50-95): 100%|██████████| 1/1 [00:00<00:00,  2.63it/s]
                                   all         50       1400      0.915      0.879      0.936      0.707
                Speed: 0.1ms preprocess, 1.1ms inference, 0.0ms loss, 0.5ms postprocess per image
                Results saved to runs\detect\\xit_fine_tune。

              行为分类模块采用自研微型 BottleneckResNet 网络组。
              站立模型在 31923 张图像训练后的准确率为 98.69 %, 参数量为 36066。
              该模块针对"趴桌"、"站立"、"使用手机"、"抬头"四类行为实施精准分类，平均准确率为 99.8%。
              可实时监测并生成四项行为的动态折线图，同步计算全时段行为发生率（抬头率/趴桌率/站立率/玩手机率）。
            
            2. 多维输入与实时分析
            支持上传教学视频/图片，自动生成动态图表与实时人数监控，异常行为以彩色框标注，提供图像查看。
            
            3. PPTX思维导图生成
            通过AI模型自动提取课件核心知识点，构建结构化思维导图，支持交互操作与导出。
            
            4. 智能题目生成
            一键从课件或根据用户输入生成多难度、多题型题目集，可生成答案解析，提升备课效率与课堂互动质量。
            
            5. AI助手「小智」
            集成AI模型实时解答系统使用、数据分析等问题，提供专业支持与教学建议。
            
            6. PPTX 教案生成
            可通过上传 PPTX 文件或输入相关信息，自动生成教案。
              
        '要求': '''
            1.以小智的身份, 对用户(user)的输入给出相应的回复
            2.你的输出要多携带表情.
            3.可以解答用户的各种问题,不局限于 Edubot 的功能.
            4.你不能操作该 EduBot 的任何功能,只能和用户进行对话.
        '''
    """
    user_input = {
        '我的名字': username,
        '我和你的历史对话记录': historical_chat_history,
        '我现在的输入': user_input,
    }
    try:
        response = requests.post(
            url = os.getenv('AI_URL') + '/get_ai_output',
            data = {'user_input': str(user_input), 'system_prompt': system_prompt}
        )
        return jsonify({'TF': 'T', 'ai_output': response.text})
    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return jsonify({'TF': 'F', 'error': 'AI 接口调用失败'})