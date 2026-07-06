"""
图片处理模块
提供图片中人物行为检测的功能，支持直接导入调用
"""
from models.yolo_model import YoloModel
from models.stand_model import StandModel
from models.use_phone_model import UsePhoneModel
from models.look_up_model import LookUpModel
from models.head_on_desk_model import HeadOnDeskModel
from flask import Flask, request, jsonify
import io
import os

import cv2
import numpy
from PIL import Image

from Model.models.head_on_desk_model import HeadOnDeskModel
from Model.models.look_up_model import LookUpModel
from Model.models.use_phone_model import UsePhoneModel
from Model.models.stand_model import StandModel
from Model.models.yolo_model import YoloModel


class ImageProcessor:
    """
    图片处理器
    负责加载所有模型并提供图片检测功能

    属性:
        yolo_model: YOLO 人体检测模型
        head_on_desk_model: 趴桌检测模型
        use_phone_model: 玩手机检测模型
        stand_model: 站立检测模型
        look_up_model: 抬头检测模型
        device: 推理设备(cuda/cpu)
    """

    def __init__(self, device: str = 'cpu'):
        """
        初始化图片处理器，加载所有模型

        参数:
            device: 推理设备，'cuda' 或 'cpu'
        """
        weights_dir = os.path.join(
            os.path.dirname(__file__), 'weights')  # 获取权重目录路径
        self.yolo_model = YoloModel(os.path.join(
            weights_dir, 'all.pt'))  # 加载 YOLO 模型
        self.head_on_desk_model = HeadOnDeskModel(os.path.join(
            weights_dir, 'head_on_desk.pth'), device)  # 加载趴桌模型
        self.use_phone_model = UsePhoneModel(os.path.join(
            weights_dir, 'play_phone.pth'), device)  # 加载玩手机模型
        self.stand_model = StandModel(os.path.join(
            weights_dir, 'stand.pth'), device)  # 加载站立模型
        self.look_up_model = LookUpModel(os.path.join(
            weights_dir, 'look_up.pth'), device)  # 加载抬头模型
        self.device = device  # 保存推理设备

    def process_image(self, image_data: bytes, classes: list) -> dict:
        """
        处理图片，检测图片中人物的行为

        参数:
            image_data: 图片的二进制数据
            classes: 需要检测的行为类别列表，如 ['head_on_desk', 'use_phone', 'stand', 'look_up']

        返回:
            dict: 检测结果字典，包含各类别的检测框坐标
            示例: {'yolo_model_output': [[x1,y1,x2,y2],...], 'head_on_desk': [[x1,y1,x2,y2],...], ...}
        """
        image = Image.open(io.BytesIO(image_data))  # 将二进制数据转为 PIL Image
        image = numpy.array(image)  # 转为 numpy 数组
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)  # RGB 转 BGR

        yolo_model_output = self.yolo_model.predict(
            image, self.device)  # YOLO 人体检测
        if len(yolo_model_output) == 0:
            # 未检测到人体，返回空结果
            return {i: [] for i in classes + ['yolo_model_output']}

        small_images, small_image_boxes = [], []
        for x1, y1, x2, y2 in yolo_model_output:  # 裁剪每个人体区域
            small_image = image[y1:y2, x1:x2]
            small_images.append(small_image)
            small_image_boxes.append([x1, y1, x2, y2])

        result = {'yolo_model_output': small_image_boxes}  # 初始化结果字典
        for cls in classes:  # 对每个行为类别进行检测
            if cls == 'head_on_desk':
                result[cls] = []
                head_on_desk_model_output = self.head_on_desk_model.predict(
                    small_images, self.device)  # 趴桌检测
                for i in range(len(head_on_desk_model_output)):
                    if head_on_desk_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls == 'use_phone':
                result[cls] = []
                use_phone_model_output = self.use_phone_model.predict(
                    small_images, self.device)  # 玩手机检测
                for i in range(len(use_phone_model_output)):
                    if use_phone_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls == 'stand':
                result[cls] = []
                stand_model_output = self.stand_model.predict(
                    small_images, self.device)  # 站立检测
                for i in range(len(stand_model_output)):
                    if stand_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls == 'look_up':
                result[cls] = []
                look_up_model_output = self.look_up_model.predict(
                    small_images, self.device)  # 抬头检测
                for i in range(len(look_up_model_output)):
                    if look_up_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

        return result  # 返回检测结果


# 模块级单例，供外部直接导入使用
_processor = None  # 全局处理器实例


def get_processor(device: str = 'cpu') -> ImageProcessor:
    """
    获取全局 ImageProcessor 单例（懒加载）

    参数:
        device: 推理设备，仅首次调用时生效

    返回:
        ImageProcessor: 全局处理器实例
    """
    global _processor
    if _processor is None:
        _processor = ImageProcessor(device)  # 首次调用时初始化
    return _processor


def process_image_fun(image_data: bytes, classes: list, device: str = 'cpu') -> dict:
    """
    图片处理便捷函数，直接导入调用

    参数:
        image_data: 图片的二进制数据
        classes: 需要检测的行为类别列表
        device: 推理设备，仅首次调用时生效

    返回:
        dict: 检测结果字典
    """
    processor = get_processor(device)  # 获取全局处理器
    return processor.process_image(image_data, classes)  # 调用处理函数


if __name__ == '__main__':
    from flask import Flask, request, jsonify

    device = input('Please input the device you want to use cuda or cpu: ')
    processor = ImageProcessor(device)  # 独立运行时创建处理器

    app = Flask(__name__)

    @app.route('/process_image', methods=['POST'])
    def process_image():
        image = request.files['image'].read()  # 读取上传的图片
        classes = eval(request.form.get('classes'))  # 解析类别参数
        result = processor.process_image(image, classes)  # 调用处理方法
        return jsonify(result)

    app.run(
        debug=False, host=input('Please input the host you want to run: '),
        port=int(input('Please input the port you want to run: '))
    )


def main() -> None:
    device = input('Please input the device you want to use cuda or cpu: ')

    yolo_model = YoloModel('weights/all.pt')
    print('Success loaded yolo model')
    head_on_desk_model = HeadOnDeskModel('weights/head_on_desk.pth', device)
    print('Success loaded head on_desk model')
    use_phone_model = UsePhoneModel('weights/play_phone.pth', device)
    print('Success loaded phone model')
    stand_model = StandModel('weights/stand.pth', device)
    print('Success loaded stand model')
    look_up_model = LookUpModel('weights/look_up.pth', device)
    print('Success loaded look up model')

    app = Flask(__name__)

    @app.route('/process_image', methods=['POST'])
    def process_image():
        image = request.files['image'].read()
        classes = eval(request.form.get('classes'))

        image = Image.open(io.BytesIO(image))
        image = numpy.array(image)
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        yolo_model_output = yolo_model.predict(image, device)
        if len(yolo_model_output) == 0:
            return {i: [] for i in classes + ['yolo_model_output']}

        small_images, small_image_boxes = [], []
        for x1, y1, x2, y2 in yolo_model_output:
            small_image = image[y1:y2, x1:x2]
            small_images.append(small_image)
            small_image_boxes.append([x1, y1, x2, y2])

        result = {'yolo_model_output': small_image_boxes}
        for cls in classes:
            if cls == 'head_on_desk':
                result[cls] = []
                head_on_desk_model_output = head_on_desk_model.predict(
                    small_images, device)
                for i in range(len(head_on_desk_model_output)):
                    if head_on_desk_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls == 'use_phone':
                result[cls] = []
                use_phone_model_output = use_phone_model.predict(
                    small_images, device)
                for i in range(len(use_phone_model_output)):
                    if use_phone_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls == 'stand':
                result[cls] = []
                stand_model_output = stand_model.predict(small_images, device)
                for i in range(len(stand_model_output)):
                    if stand_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls == 'look_up':
                result[cls] = []
                look_up_model_output = look_up_model.predict(
                    small_images, device)
                for i in range(len(look_up_model_output)):
                    if look_up_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

        return jsonify(result)

    app.run(
        debug=False, host=input('Please input the host you want to run: '),
        port=eval(input('Please input the port you want to run: '))
    )


if __name__ == '__main__':
    main()
