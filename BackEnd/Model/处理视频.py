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