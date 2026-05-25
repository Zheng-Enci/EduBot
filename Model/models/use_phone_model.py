import cv2
import torch
from PIL import Image
from torch import nn
from torchvision import transforms


from torch import nn

class BottleneckResNet(nn.Module):
    def __init__(self, input_channels: int, output_channels: int, stride: int):
        super(BottleneckResNet, self).__init__()
        self.hidden_channels = input_channels // 4
        self.seq1 = nn.Sequential(
            nn.Conv2d(input_channels, self.hidden_channels, kernel_size = 1, bias = False),
            nn.BatchNorm2d(self.hidden_channels),
            nn.LeakyReLU(0.2, inplace = True),
        )
        self.seq2 = nn.Sequential(
            nn.Conv2d(self.hidden_channels, self.hidden_channels, kernel_size = 3, padding = 1, bias = False, stride = stride),
            nn.BatchNorm2d(self.hidden_channels),
            nn.LeakyReLU(0.2, inplace = True),
        )
        self.seq3 = nn.Sequential(
            nn.Conv2d(self.hidden_channels, output_channels, kernel_size = 1, bias = False),
            nn.BatchNorm2d(output_channels),
        )
        self.seq4 = nn.Identity()
        if stride != 1 or input_channels!= output_channels:
            self.seq4 = nn.Sequential(
                nn.Conv2d(input_channels, output_channels, kernel_size = 1, bias = False, stride = stride),
                nn.BatchNorm2d(output_channels),
            )
    def forward(self, x):
        residual = self.seq4(x)
        out = self.seq1(x)
        out = self.seq2(out)
        out = self.seq3(out)
        out += residual
        return nn.LeakyReLU(0.2, inplace = True)(out)

class CustomPlayPhoneModel(nn.Module):
    def __init__(self):
        super(CustomPlayPhoneModel, self).__init__()
        self.seq1 = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size = 3, padding = 1, bias = False, stride = 1),
            nn.BatchNorm2d(32),
            nn.LeakyReLU(0.2, inplace = True),
            nn.AvgPool2d(kernel_size = 2, stride = 2)
        )
        self.seq2 = nn.Sequential(
            BottleneckResNet(32, 32, 1),
            BottleneckResNet(32, 32, 1),

            nn.AvgPool2d(kernel_size = 2, stride = 2),

            BottleneckResNet(32, 64, 2),
            BottleneckResNet(64, 64, 1),

            nn.AvgPool2d(kernel_size = 2, stride = 2),

            BottleneckResNet(64, 128, 2),
            BottleneckResNet(128, 128, 1),
        )
        self.seq3 = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Dropout(0.4),
            nn.Linear(128, 64),
            nn.LeakyReLU(0.2, inplace = True),
            nn.Linear(64, 32),
            nn.LeakyReLU(0.2, inplace = True),
            nn.Linear(32, 2),
        )

    def forward(self, x):
        out = self.seq1(x)
        out = self.seq2(out)
        out = self.seq3(out)
        return out

class UsePhoneModel:
    def __init__(self, path: str, device: str):
        self.model = CustomPlayPhoneModel()
        self.model.load_state_dict(torch.load(path, weights_only = True, map_location = device))
        self.model.eval()
        self.transform = transforms.Compose([
            transforms.Resize((64, 64)),
            transforms.ToTensor(),
            transforms.Normalize(mean = [0.5, 0.5, 0.5], std = [0.5, 0.5, 0.5])
        ])
    def predict(self, images: list, device: str) -> list:
        new_images = []
        for img in images:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            img = self.transform(img)
            img = img.to(device)
            new_images.append(img)
        batch_images = torch.stack(new_images)
        self.model.to(device)
        with torch.no_grad():
            output = self.model(batch_images)
            _, predicted = torch.max(output.data, 1)
            return predicted.tolist()