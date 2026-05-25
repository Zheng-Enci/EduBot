import io

import cv2
import numpy
from flask import Flask, request, jsonify

from models.head_on_desk_model import HeadOnDeskModel
from models.look_up_model import LookUpModel
from models.use_phone_model import UsePhoneModel
from models.stand_model import StandModel
from models.yolo_model import YoloModel
from PIL import Image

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

    @app.route('/process_image', methods = ['POST'])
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
                head_on_desk_model_output = head_on_desk_model.predict(small_images, device)
                for i in range(len(head_on_desk_model_output)):
                    if head_on_desk_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls == 'use_phone':
                result[cls] = []
                use_phone_model_output = use_phone_model.predict(small_images, device)
                for i in range(len(use_phone_model_output)):
                    if use_phone_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls =='stand':
                result[cls] = []
                stand_model_output = stand_model.predict(small_images, device)
                for i in range(len(stand_model_output)):
                    if stand_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

            elif cls == 'look_up':
                result[cls] = []
                look_up_model_output = look_up_model.predict(small_images, device)
                for i in range(len(look_up_model_output)):
                    if look_up_model_output[i] == 1:
                        result[cls].append(small_image_boxes[i])

        return jsonify(result)

    app.run(
        debug = False, host = input('Please input the host you want to run: '),
        port = eval(input('Please input the port you want to run: '))
    )

if __name__ == '__main__':
    main()





