"""
视频处理模块
直接导入数据库操作函数，不再通过网络请求访问 BackEnd 接口
"""
import os
import time

import cv2

from Model.models.head_on_desk_model import HeadOnDeskModel
from Model.models.look_up_model import LookUpModel
from Model.models.use_phone_model import UsePhoneModel
from Model.models.stand_model import StandModel
from Model.models.yolo_model import YoloModel
from blueprint_dao import models_sql  # 直接导入数据库操作函数


def main():
    """
    视频处理主函数
    轮询获取未处理的视频，使用模型进行分析，并将结果保存到数据库
    """
    device = input('Please input the device you want to use: ')  # 获取推理设备
    video_save_path = input('Please input the video save path: ')  # 获取视频保存路径

    weights_dir = os.path.join(os.path.dirname(__file__), 'weights')  # 获取权重目录路径
    yolo_model = YoloModel(os.path.join(weights_dir, 'all.pt'))  # 加载 YOLO 模型
    print('Loaded yolo model')
    head_on_desk_model = HeadOnDeskModel(os.path.join(weights_dir, 'head_on_desk.pth'), device)  # 加载趴桌模型
    print('Loaded head on desk model')
    use_phone_model = UsePhoneModel(os.path.join(weights_dir, 'play_phone.pth'), device)  # 加载玩手机模型
    print('Loaded use phone model')
    stand_model = StandModel(os.path.join(weights_dir, 'stand.pth'), device)  # 加载站立模型
    print('Loaded stand model')
    look_up_model = LookUpModel(os.path.join(weights_dir, 'look_up.pth'), device)  # 加载抬头模型
    print('Loaded look up model')

    while True:
        try:
            result = models_sql.get_the_not_processed_video_names()  # 直接调用数据库函数获取未处理视频
            if result['TF'] == 'F':
                time.sleep(1)
                continue
            else:
                video_names = result['video_names']
        except Exception as e:
            print(e)
            time.sleep(1)
            continue

        if len(video_names) == 0:
            time.sleep(1)
            continue

        for video_name in video_names:
            video_path = str(os.path.join(video_save_path, video_name))  # 拼接视频完整路径
            user_id, video_name = int(video_name.split("_")[0]), video_name[video_name.find("_") + 1:]  # 解析用户ID和视频名
            sql_result = models_sql.get_video_seconds_and_classes(user_id, video_name)  # 直接调用数据库函数获取视频信息
            classes, seconds = sql_result['classes'], int(sql_result['seconds'])  # 获取类别和时间间隔
            cap = cv2.VideoCapture(video_path)  # 打开视频文件

            result = {'num_of_people': []}  # 初始化结果字典
            for cls in classes:
                result[cls] = []

            while cap.isOpened():

                ret, frame = cap.read()

                if not ret:
                    break

                yolo_model_output = yolo_model.predict(frame, device)  # YOLO 人体检测
                result['num_of_people'].append(len(yolo_model_output))  # 记录人数

                small_images = []
                for x1, y1, x2, y2 in yolo_model_output:  # 裁剪每个人体区域
                    small_image = frame[y1:y2, x1:x2]
                    small_images.append(small_image)

                if len(small_images) == 0:
                    continue

                for cls in classes:  # 对每个行为类别进行检测
                    if cls == 'head_on_desk':
                        head_on_desk_model_output = head_on_desk_model.predict(small_images, device)  # 趴桌检测
                        result[cls].append(head_on_desk_model_output.count(1))
                    if cls == 'use_phone':
                        use_phone_model_output = use_phone_model.predict(small_images, device)  # 玩手机检测
                        result[cls].append(use_phone_model_output.count(1))
                    if cls == 'stand':
                        stand_model_output = stand_model.predict(small_images, device)  # 站立检测
                        result[cls].append(stand_model_output.count(1))
                    if cls == 'look_up':
                        look_up_model_output = look_up_model.predict(small_images, device)  # 抬头检测
                        result[cls].append(look_up_model_output.count(1))

            cap.release()  # 释放视频捕获

            # 直接调用数据库函数保存分析结果
            video_id_result = models_sql.get_video_id_by_user_id_and_video_name(user_id, video_name)  # 获取视频ID
            if video_id_result['TF'] == 'T':
                video_id = video_id_result['video_id']
                add_result = models_sql.add_video_result(video_id, str(result))  # 添加分析结果
                if add_result['TF'] == 'F':
                    print(add_result['error'])
                else:
                    models_sql.update_video_is_processed_to_true(video_id)  # 标记为已处理
            else:
                print(video_id_result['error'])


if __name__ == '__main__':
    main()
"""
视频处理模块
直接导入数据库操作函数，不再通过网络请求访问 BackEnd 接口
"""
import os
import time

import cv2

from Model.models.head_on_desk_model import HeadOnDeskModel
from Model.models.look_up_model import LookUpModel
from Model.models.use_phone_model import UsePhoneModel
from Model.models.stand_model import StandModel
from Model.models.yolo_model import YoloModel
from blueprint_dao import models_sql  # 直接导入数据库操作函数


def main():
    """
    视频处理主函数
    轮询获取未处理的视频，使用模型进行分析，并将结果保存到数据库
    """
    device = input('Please input the device you want to use: ')  # 获取推理设备
    video_save_path = input('Please input the video save path: ')  # 获取视频保存路径

    weights_dir = os.path.join(os.path.dirname(__file__), 'weights')  # 获取权重目录路径
    yolo_model = YoloModel(os.path.join(weights_dir, 'all.pt'))  # 加载 YOLO 模型
    print('Loaded yolo model')
    head_on_desk_model = HeadOnDeskModel(os.path.join(weights_dir, 'head_on_desk.pth'), device)  # 加载趴桌模型
    print('Loaded head on desk model')
    use_phone_model = UsePhoneModel(os.path.join(weights_dir, 'play_phone.pth'), device)  # 加载玩手机模型
    print('Loaded use phone model')
    stand_model = StandModel(os.path.join(weights_dir, 'stand.pth'), device)  # 加载站立模型
    print('Loaded stand model')
    look_up_model = LookUpModel(os.path.join(weights_dir, 'look_up.pth'), device)  # 加载抬头模型
    print('Loaded look up model')

    while True:
        try:
            result = models_sql.get_the_not_processed_video_names()  # 直接调用数据库函数获取未处理视频
            if result['TF'] == 'F':
                time.sleep(1)
                continue
            else:
                video_names = result['video_names']
        except Exception as e:
            print(e)
            time.sleep(1)
            continue

        if len(video_names) == 0:
            time.sleep(1)
            continue

        for video_name in video_names:
            video_path = str(os.path.join(video_save_path, video_name))  # 拼接视频完整路径
            user_id, video_name = int(video_name.split("_")[0]), video_name[video_name.find("_") + 1:]  # 解析用户ID和视频名
            sql_result = models_sql.get_video_seconds_and_classes(user_id, video_name)  # 直接调用数据库函数获取视频信息
            classes, seconds = sql_result['classes'], int(sql_result['seconds'])  # 获取类别和时间间隔
            cap = cv2.VideoCapture(video_path)  # 打开视频文件

            result = {'num_of_people': []}  # 初始化结果字典
            for cls in classes:
                result[cls] = []

            while cap.isOpened():

                ret, frame = cap.read()

                if not ret:
                    break

                yolo_model_output = yolo_model.predict(frame, device)  # YOLO 人体检测
                result['num_of_people'].append(len(yolo_model_output))  # 记录人数

                small_images = []
                for x1, y1, x2, y2 in yolo_model_output:  # 裁剪每个人体区域
                    small_image = frame[y1:y2, x1:x2]
                    small_images.append(small_image)

                if len(small_images) == 0:
                    continue

                for cls in classes:  # 对每个行为类别进行检测
                    if cls == 'head_on_desk':
                        head_on_desk_model_output = head_on_desk_model.predict(small_images, device)  # 趴桌检测
                        result[cls].append(head_on_desk_model_output.count(1))
                    if cls == 'use_phone':
                        use_phone_model_output = use_phone_model.predict(small_images, device)  # 玩手机检测
                        result[cls].append(use_phone_model_output.count(1))
                    if cls == 'stand':
                        stand_model_output = stand_model.predict(small_images, device)  # 站立检测
                        result[cls].append(stand_model_output.count(1))
                    if cls == 'look_up':
                        look_up_model_output = look_up_model.predict(small_images, device)  # 抬头检测
                        result[cls].append(look_up_model_output.count(1))

            cap.release()  # 释放视频捕获

            # 直接调用数据库函数保存分析结果
            video_id_result = models_sql.get_video_id_by_user_id_and_video_name(user_id, video_name)  # 获取视频ID
            if video_id_result['TF'] == 'T':
                video_id = video_id_result['video_id']
                add_result = models_sql.add_video_result(video_id, str(result))  # 添加分析结果
                if add_result['TF'] == 'F':
                    print(add_result['error'])
                else:
                    models_sql.update_video_is_processed_to_true(video_id)  # 标记为已处理
            else:
                print(video_id_result['error'])


if __name__ == '__main__':
    main()
import os
import time

import cv2
import requests

from models.head_on_desk_model import HeadOnDeskModel
from models.look_up_model import LookUpModel
from models.use_phone_model import UsePhoneModel
from models.stand_model import StandModel
from models.yolo_model import YoloModel

def main():
    device = input('Please input the device you want to use: ')
    main_project_base_url = input('Please input the main project base url: ')
    video_save_path = input('Please input the video save path: ')

    yolo_model = YoloModel('weights/all.pt')
    print('Loaded yolo model')
    head_on_desk_model = HeadOnDeskModel('weights/head_on_desk.pth', device)
    print('Loaded head on desk model')
    use_phone_model = UsePhoneModel('weights/play_phone.pth', device)
    print('Loaded use phone model')
    stand_model = StandModel('weights/stand.pth', device)
    print('Loaded stand model')
    look_up_model = LookUpModel('weights/look_up.pth', device)
    print('Loaded look up model')

    while True:
        try:
            response = requests.get(main_project_base_url + "/models/get_the_not_processed_video_names")
            if response.json()['TF'] == 'F':
                time.sleep(1)
                continue
            else:
                video_names = response.json()['video_names']
        except Exception as e:
            print(e)
            time.sleep(1)
            continue

        if len(video_names) == 0:
            time.sleep(1)
            continue

        for video_name in video_names:
            video_path = str(os.path.join(video_save_path, video_name))
            user_id, video_name = int(video_name.split("_")[0]), video_name[video_name.find("_") + 1:]
            data = {"user_id": user_id, "video_name": video_name}
            response = requests.post(main_project_base_url + "/models/get_video_seconds_and_classes", data = data)
            classes, seconds = response.json()['classes'], int(response.json()['seconds'])
            cap = cv2.VideoCapture(video_path)

            result = {'num_of_people': []}
            for cls in classes:
                result[cls] = []

            while cap.isOpened():

                ret, frame = cap.read()

                if not ret:
                    break

                yolo_model_output = yolo_model.predict(frame, device)
                result['num_of_people'].append(len(yolo_model_output))

                small_images = []
                for x1, y1, x2, y2 in yolo_model_output:
                    small_image = frame[y1:y2, x1:x2]
                    small_images.append(small_image)

                if len(small_images) == 0:
                    continue

                for cls in classes:
                    if cls == 'head_on_desk':
                        head_on_desk_model_output = head_on_desk_model.predict(small_images, device)
                        result[cls].append(head_on_desk_model_output.count(1))
                    if cls == 'use_phone':
                        use_phone_model_output = use_phone_model.predict(small_images, device)
                        result[cls].append(use_phone_model_output.count(1))
                    if cls =='stand':
                        stand_model_output = stand_model.predict(small_images, device)
                        result[cls].append(stand_model_output.count(1))
                    if cls == 'look_up':
                        look_up_model_output = look_up_model.predict(small_images, device)
                        result[cls].append(look_up_model_output.count(1))

            cap.release()

            data = {'user_id': user_id, 'video_name': video_name, 'video_analysis_result': str(result)}

            try:
                response = requests.post(main_project_base_url + "/models/save_video_analysis_result", data = data)
                if response.json()['TF'] == 'F':
                    print(response.json()['message'])

            except Exception as e:
                print(e)
                continue

if __name__ == '__main__':
    main()