import cv2
import numpy
from ultralytics import YOLO
class YoloModel:
    def __init__(self, model_path: str):
        self.model = YOLO(model_path)
        self.model.eval()

    def predict(self, frame: cv2.Mat, device: str) -> list:
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = numpy.array(img)
        results = self.model.predict(
            img, imgsz = 512,
            conf = 0.08, iou = 0.16,
            classes = [0], device = device,
            verbose = False
        )
        result = []
        for box in results[0].boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            result.append([int(x1), int(y1), int(x2), int(y2)])

        return result

